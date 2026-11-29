"""Penggerak harian Pabal: check-in, isi gas tank, ikut ronde terjadwal + spur, laporan.

Dipanggil dari bot.py (`tick()` di thread terpisah, berulang). Semua transaksi lewat
`Burner.run_tool("burner_evm_send", ...)`, jadi tetap kena allowlist, batas harian,
simulasi, dan kill switch /stop. Login lewat `Burner.sign_in` (hanya domain di policy).
"""

import json
import logging
import random
import threading
import time
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Callable

from eth_abi import encode

from . import plan
from .client import PabalClient, PabalError

log = logging.getLogger("pabal")
ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "pabal_state.json"

SPUR = "0x1272dc25"  # spur()
ENTER = "0xbab3ec92"  # enter(string,uint8)
COATS = {"ember": 0, "ivory": 1, "jade": 2, "ruby": 3}
X_QUESTS = ("follow", "repost", "like")

DEFAULTS = {
    "enabled": False,
    "chain": "giwa_sepolia",
    "races_per_day": 16,
    "prime_races": 6,
    "spurs_per_race": 30,  # minimal; ikut naik dengan level stamina (30 + 3/level)
    "auto_upgrade": True,  # latih kuda pakai hay (tanpa transaksi)
    "upgrade_order": ["stamina", "speed", "grit"],
    "active_hours_kst": [8, 24],
    "gas_eth_per_day": "0.005",  # 0.005 ETH = batas harian gas quest (1.000 PT)
    "report_hour_kst": 23,
    "low_balance_eth": "0.002",
}


def enter_calldata(name: str, coat: int) -> str:
    return ENTER + encode(["string", "uint8"], [name, coat]).hex()


class PabalRider:
    def __init__(
        self,
        burner,
        client: PabalClient | None = None,
        state_path: Path = STATE_PATH,
        clock: Callable[[], float] = time.time,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        if not getattr(burner, "evm", None):
            raise PabalError("Burner EVM belum ada. Jalankan: python -m burner.create_wallets")
        self.burner = burner
        self.client = client or PabalClient()
        self.state_path = state_path
        self.clock = clock
        self.sleep = sleep
        self.lock = threading.RLock()
        self.address = burner.evm.address
        self.last_me: dict = {}
        self._load()

    # ---------- util ----------
    @property
    def day(self) -> dict:
        return self.store["day"]

    def cfg(self) -> dict:
        return {**DEFAULTS, **(self.burner.guard.policy.get("pabal") or {})}

    def _load(self) -> None:
        """Baca ulang state dari disk (bisa diubah proses lain, mis. perintah CLI)."""
        self.store = json.loads(self.state_path.read_text()) if self.state_path.exists() else {}
        self.store.setdefault("off", False)
        self.store.setdefault("day", {})

    def _save(self) -> None:
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.store, indent=2))
        tmp.replace(self.state_path)

    def _notice_once(self, key: str, text: str) -> list[str]:
        seen = self.day.setdefault("notices", [])
        if key in seen:
            return []
        seen.append(key)
        return [text]

    def _api(self, fn: Callable, *args):
        """Panggil API; kalau sesi habis (401), login ulang sekali lalu ulangi."""
        if self.client.wallet is None:
            self.client.login(self.address, self.burner.sign_in)
        try:
            return fn(*args)
        except PabalError as e:
            if e.status != 401:
                raise
            self.client.login(self.address, self.burner.sign_in)
            return fn(*args)

    def _send(self, to: str, value: str, data: str, reason: str) -> tuple[bool, str, dict | None]:
        text, tx = self.burner.run_tool(
            "burner_evm_send",
            {"chain": self.cfg()["chain"], "to": to, "value": value, "data": data, "reason": reason},
        )
        ok = bool(tx) and not tx.get("rejected") and tx.get("status") == "sukses"
        return ok, text, tx

    def _new_day(self, st: dict, day: str, cfg: dict) -> None:
        lo, hi = cfg["active_hours_kst"]
        chosen = plan.choose_rounds(
            st, day, self.address, int(cfg["races_per_day"]), int(cfg["prime_races"]), (int(lo), int(hi))
        )
        self.store["day"] = {
            "day": day,
            "plan": chosen,
            "ridden": {},
            "checkin": False,
            "checkin_tries": 0,
            "gas": None,
            "reported": False,
            "notices": [],
        }

    # ---------- satu langkah ----------
    def tick(self) -> tuple[list[str], float]:
        """Kerjakan yang jatuh tempo. Return (pesan untuk pemilik, detik sampai tick berikutnya)."""
        with self.lock:
            self._load()
            self.burner.guard.reload()
            cfg = self.cfg()
            if not cfg["enabled"] or self.store["off"] or self.burner.guard.paused:
                return [], 300
            st = self.client.state()
            if not st.get("enabled") or not st.get("ready") or not st.get("round"):
                return [], 120
            now = float(st.get("now") or self.clock())
            today = plan.kst_day(now)
            if self.day.get("day") != today:
                self._new_day(st, today, cfg)
            msgs: list[str] = []
            try:
                if not self.day["checkin"] and self.day["checkin_tries"] < 3:
                    msgs += self._checkin()
                gas_state = self.day["gas"]
                # needs_x: X bisa ditautkan lewat situs kapan saja. retry: mis. saldo kurang, coba tiap jam.
                # sent: dicek ulang tiap jam, kalau target gas_eth_per_day dinaikkan di tengah hari.
                if gas_state in (None, "needs_x") or (
                    gas_state in ("retry", "sent") and now - self.day.get("gas_at", 0) >= 3600
                ):
                    self.day["gas_at"] = now
                    msgs += self._gas(cfg)
                me = self._api(self.client.race_me)
                self.last_me = me
                wait = 300.0
                horse = me.get("horse") or {}
                if not horse.get("exists"):
                    msgs += self._notice_once(
                        "no_horse",
                        "🐎 Pabal: burner belum punya kuda. Bikin dulu: /pabal kuda <nama> <ember|ivory|jade|ruby>",
                    )
                else:
                    if cfg["auto_upgrade"] and now - self.day.get("train_at", 0) >= 1800:
                        self.day["train_at"] = now
                        msgs += self._train(horse, st, cfg)
                    m, wait = self._race(st, now, cfg, horse)
                    msgs += m
                msgs += self._maybe_report(now, cfg, horse)
            except PabalError as e:
                log.warning("Pabal: %s", e)
                msgs += self._notice_once(f"api:{e}", f"⚠️ Pabal: {e}")
                wait = 300.0
            self._save()
            return msgs, max(5.0, min(wait, 300.0))

    # ---------- bagian-bagian ----------
    def _ensure_farm(self) -> None:
        """Daftar waitlist (join farm) kalau belum. Situs mewajibkannya sebelum check-in/quest/X."""
        if not self._api(self.client.farm).get("farm"):
            self._api(self.client.join, None)

    def _checkin(self) -> list[str]:
        self.day["checkin_tries"] += 1
        self._ensure_farm()
        res = self._api(self.client.claim, "checkin")
        self.day["checkin"] = True
        self.day["checkin_points"] = res.get("points", 0)
        return []

    def _gas(self, cfg: dict) -> list[str]:
        try:
            amount = Decimal(str(cfg["gas_eth_per_day"]))
        except InvalidOperation:
            amount = Decimal(0)
        if amount <= 0:
            self.day["gas"] = "off"
            return []
        mq = self._api(self.client.market_quests)
        gas = mq.get("gas")
        if not gas or not (gas.get("tank") or {}).get("address"):
            self.day["gas"] = "unavailable"
            return []
        farm = self._api(self.client.farm).get("farm") or {}
        if not farm.get("handle"):
            self.day["gas"] = "needs_x"
            return self._notice_once(
                "needs_x", "⛽ Pabal: gas tank cuma dihitung kalau X sudah ditautkan. Pakai /pabal x <username>."
            )
        limits = (mq.get("limits") or {}).get("gas") or {}
        day_eth = Decimal(str(limits.get("dayEth", "0.005")))
        min_eth = Decimal(str(limits.get("minEth", "0.001")))
        counting = sum(Decimal(str(r.get("eth", 0))) for r in gas.get("activity") or [] if r.get("state") == "counting")
        left = Decimal(str((gas.get("today") or {}).get("leftEth", 0))) - counting
        # Yang sudah terkirim hari ini dihitung dari situs, jadi menaikkan gas_eth_per_day di tengah hari
        # langsung menambah kekurangannya (mis. 0.001 terkirim, target 0.005 -> kirim 0.004).
        sent_today = max(Decimal(0), day_eth - left)
        want = min(amount, day_eth) - sent_today
        if want < min_eth:
            self.day["gas"] = "sent" if sent_today > 0 else "full"
            return []
        want = want.quantize(Decimal("0.000001"))
        tank = gas["tank"]["address"]
        ok, text, tx = self._send(tank, str(want), "0x", "pabal: isi gas tank harian")
        if ok:
            self.day["gas"] = "sent"
            return [f"⛽ Pabal: isi gas tank {want} ETH. tx {tx['tx_hash']}"]
        self.day["gas"] = "rejected"
        if tx and "allowed_contracts" in str(tx.get("reason", "")):
            explorer = (gas.get("network") or {}).get("explorer", "https://sepolia-explorer.giwa.io").rstrip("/")
            return self._notice_once(
                "tank",
                f"⛽ Pabal: alamat gas tank dari situs: {tank}\nCek dulu: {explorer}/address/{tank}\n"
                f"Kalau benar, tambahkan ke allowed_contracts '{cfg['chain']}' di burner_policy.json. "
                "Sampai itu, gas tank dilewati.",
            )
        self.day["gas"] = "retry"  # mis. saldo kurang: dicoba lagi tiap jam sampai hari berganti
        return self._notice_once(
            "gas_err", f"⛽ Pabal: isi gas tank gagal, dicoba lagi tiap jam (cek saldo/faucet): {text}"
        )

    def _train(self, horse: dict, st: dict, cfg: dict) -> list[str]:
        """Naikkan stat kuda dengan hay, urut `upgrade_order`, selama hay cukup.

        Gagal tetap memakan hay, tapi peluang berikutnya naik. Hari "Free training"
        (rotasi mingguan situs) mengembalikan hay percobaan pertama.
        """
        maxes = {k: int(v.get("max", 10)) for k, v in ((st.get("rules") or {}).get("stats") or {}).items()}
        results: list[str] = []
        for _ in range(5):
            stats, costs = horse.get("stats") or {}, horse.get("statCosts") or {}
            hay = int(horse.get("hay") or 0)
            stat = next(
                (
                    k
                    for k in cfg["upgrade_order"]
                    if k in costs and int(stats.get(k, 0)) < maxes.get(k, 10) and int(costs[k]) <= hay
                ),
                None,
            )
            if stat is None:
                break
            before = int(stats.get(stat, 0))
            try:
                res = self._api(self.client.upgrade, stat)
            except PabalError as e:
                results.append(f"{stat} ditolak: {e}")
                break
            horse.update(res.get("horse") or {})
            after = int((res.get("stats") or horse.get("stats") or {}).get(stat, before))
            if res.get("success"):
                results.append(f"{stat.capitalize()} {before}→{after} ✅")
            else:
                results.append(f"{stat.capitalize()} gagal (peluang berikutnya {res.get('nextChance', '?')}%)")
        if not results:
            return []
        return [f"💪 Pabal latihan: {', '.join(results)}. Hay sisa {horse.get('hay', '?')}."]

    def _race(self, st: dict, now: float, cfg: dict, horse: dict | None = None) -> tuple[list[str], float]:
        dur = int(st["rules"]["roundDuration"])
        ridden = self.day["ridden"]
        pending = [
            r for r in self.day["plan"] if str(r) not in ridden and plan.round_start(st, r) + dur - 15 > now
        ]
        if not pending:
            return [], 300
        r = pending[0]
        start, stop = plan.spur_window(st, r, self.address)
        if r != int(st["round"]["number"]) or now < start:
            return [], start - now
        return self._ride(st, r, stop, cfg, horse or {}), 5

    @staticmethod
    def full_power(st: dict, horse: dict) -> int:
        """Spur bertenaga penuh per ronde: stamina.full + level stamina x perLevel (30 + 3/level)."""
        rules = st.get("rules") or {}
        base = int((rules.get("stamina") or {}).get("full", 30))
        per = int(((rules.get("stats") or {}).get("stamina") or {}).get("perLevel", 3))
        return base + int((horse.get("stats") or {}).get("stamina", 0)) * per

    def _ride(self, st: dict, number: int, stop: float, cfg: dict, horse: dict | None = None) -> list[str]:
        base = max(int(cfg["spurs_per_race"]), self.full_power(st, horse or {}))
        want = plan.spur_count(self.address, number, base)
        offset = self.clock() - float(st.get("now") or self.clock())  # jam lokal vs server
        sent, error = 0, ""
        while sent < want and self.clock() - offset < stop:
            ok, text, _ = self._send(st["address"], "0", SPUR, f"pabal: spur ronde {number}")
            if not ok:
                error = text
                break
            sent += 1
            self.sleep(random.uniform(0.3, 1.5))
        self.day["ridden"][str(number)] = sent
        log.info("Pabal ronde %s: %s/%s spur", number, sent, want)
        if error and sent == 0:
            return self._notice_once(f"spur:{error[:60]}", f"🐎 Pabal: spur ronde {number} gagal: {error}")
        return []

    def _balance(self, cfg: dict) -> Decimal | None:
        try:
            return self.burner.evm.balance(cfg["chain"])
        except Exception as e:  # RPC mati, chain belum ada di policy
            log.warning("Pabal: cek saldo gagal: %s", e)
            return None

    def _maybe_report(self, now: float, cfg: dict, horse: dict) -> list[str]:
        out: list[str] = []
        bal = None
        if "low" not in self.day.get("notices", []) and now - self.day.get("balance_at", 0) >= 1800:
            self.day["balance_at"] = now
            bal = self._balance(cfg)
            if bal is not None and bal < Decimal(str(cfg["low_balance_eth"])):
                out += self._notice_once(
                    "low",
                    f"🚰 Pabal: saldo burner tinggal {bal:.5f} ETH di GIWA Sepolia. "
                    f"Klaim faucet manual di https://faucet.giwa.io ke {self.address}",
                )
        if not self.day["reported"] and plan.kst_hour(now) >= int(cfg["report_hour_kst"]):
            self.day["reported"] = True
            out.append(self.report_text(horse, bal if bal is not None else self._balance(cfg)))
        return out

    # ---------- teks ----------
    def report_text(self, horse: dict | None = None, balance: Decimal | None = None) -> str:
        d = self.day
        horse = horse if horse is not None else (self.last_me.get("horse") or {})
        ridden = d.get("ridden", {})
        lines = [
            f"🐎 Pabal {d.get('day', '-')}" + ("  (OFF)" if self.store["off"] else ""),
            f"Ronde: {sum(1 for v in ridden.values() if v)}/{len(d.get('plan', []))} | spur {sum(ridden.values())}",
            f"Check-in: {'✅' if d.get('checkin') else '❌'} | gas tank: {d.get('gas') or '-'}",
        ]
        if horse.get("exists"):
            lines.append(
                f"Kuda {horse.get('name', '?')}: {horse.get('points', '?')} PT minggu ini, "
                f"total {horse.get('totalPoints', '?')}, tier {horse.get('tier', '?')}, hay {horse.get('hay', '?')}"
            )
            stats = horse.get("stats") or {}
            if stats:
                lines.append("Stat: " + ", ".join(f"{k} {v}/10" for k, v in stats.items()))
        else:
            lines.append("Kuda: belum ada")
        if balance is not None:
            lines.append(f"Saldo: {balance:.5f} ETH")
        lines.append(f"Wallet: {self.address}")
        return "\n".join(lines)

    # ---------- perintah dari pemilik ----------
    def set_off(self, off: bool) -> None:
        with self.lock:
            self._load()
            self.store["off"] = off
            self._save()

    def link_x(self, handle: str) -> str:
        with self.lock:
            self._load()
            self._ensure_farm()
            res = self._api(self.client.link_handle, handle)
            if self.day.get("gas") == "needs_x":  # gas tank dicoba lagi hari ini juga
                self.day["gas"] = None
                self.day["notices"] = [n for n in self.day.get("notices", []) if n != "needs_x"]
                self._save()
            return f"X @{(res.get('profile') or {}).get('handle', handle.lstrip('@'))} tertaut."

    def claim_x(self, quest: str) -> str:
        """Klaim quest X yang SUDAH dikerjakan pemilik di akun X-nya."""
        if quest not in X_QUESTS:
            return f"Quest harus salah satu: {', '.join(X_QUESTS)}"
        with self.lock:
            self._ensure_farm()
            res = self._api(self.client.claim, quest)
            note = ""
            if quest in ("follow", "repost"):
                try:
                    self._api(self.client.gear, quest)
                    note = " (+hay)"
                except PabalError as e:
                    note = f" (hay: {e})"
            return f"{quest}: +{res.get('points', 0)} PT{note}"

    def submit_post(self, url: str) -> str:
        with self.lock:
            self._ensure_farm()
            res = self._api(self.client.submit_post, url)
            return f"Post terverifikasi: +{res.get('points', 0)} PT"

    def claim_invitation(self) -> str:
        with self.lock:
            self._ensure_farm()
            res = self._api(self.client.claim_invitation)
            return "Undangan race diklaim." + (" Akun aktif." if res.get("account") else "")

    def enter_horse(self, name: str, coat: str) -> str:
        name = name.strip()
        if coat.lower() not in COATS:
            return f"Warna harus salah satu: {', '.join(COATS)}"
        if not name or len(name.encode()) > 20:
            return "Nama kuda 1-20 byte."
        with self.lock:
            self._load()
            st = self.client.state()
            ok, text, tx = self._send(st["address"], "0", enter_calldata(name, COATS[coat.lower()]), "pabal: bikin kuda")
            if ok and "no_horse" in self.day.get("notices", []):
                self.day["notices"].remove("no_horse")
            self._save()
            return f"Kuda {name} dibuat. tx {tx['tx_hash']}" if ok else f"Gagal bikin kuda: {text}"
