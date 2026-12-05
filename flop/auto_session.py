"""Sesi agent FLOP Testnet otomatis: jalan sendiri begitu jalur beli inference dibuka.

Dipanggil dari cron VPS (setelah `agent_http.py claim`). Tiap kali jalan, paling banyak SATU sesi:
1. Cek genesis. Ambil offer dari indexer: indexer resmi testnet dulu, lalu indexer komunitas
   (flopmesh.com, pihak ketiga). CLI resmi tetap memverifikasi tanda tangan miner di chain, jadi
   offer palsu ditolak; risiko terbesar indexer pihak ketiga adalah endpoint yang tidak jalan.
2. Pilih offer: bukan miner kita sendiri, model di katalog gateway, endpoint https,
   minEscrow <= MAX_ESCROW, belum kedaluwarsa, miner tidak gagal dalam 24 jam terakhir.
   Urutan: settledCount terbanyak, lalu minEscrow terkecil.
3. Rem: total escrow 24 jam <= DAILY_BUDGET, jarak antar sesi >= MIN_GAP, berhenti kalau 3 sesi
   gagal dalam 24 jam, saldo final >= escrow + cadangan fee.
4. Jalankan CLI resmi `flop session run` dengan escrow = minEscrow offer (dibayar penuh ke miner
   kalau settle; voucher agent mengikuti FLOP yang dibayar di sesi settled).
5. Hasilnya hanya dicetak ke stdout (masuk log cron). Tidak ada notifikasi keluar.

    python flop/auto_session.py                   # jalan normal (bisa bayar kalau semua syarat terpenuhi)
    python flop/auto_session.py --dry-run         # tunjukkan pilihan tanpa bayar
    python flop/auto_session.py --refund-expired  # hanya refund channel kita yang sudah lewat masa berlaku
Argumen lain apa pun ditolak tanpa melakukan apa-apa.

Sebelum membuka sesi baru, script selalu mencoba me-refund channel kita yang masih Open dan sudah
lewat `opened_at + max_duration` (panggilan permissionless `ComputeChannel.timeout`, lewat
WebSocket RPC). Sesi yang hasilnya belum jelas (proses terputus) memblokir sesi baru sampai
channel-nya selesai atau di-refund.

Password dibaca dari file dan hanya dioper lewat env ke proses CLI. Tidak pernah dicetak.
"""

import json
import os
import subprocess
import sys
import time
from decimal import Decimal
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_http as ah  # noqa: E402

INDEXERS = [u.strip().rstrip("/") for u in os.environ.get(
    "FLOP_TESTNET_INDEXER", "https://testnet.flopscan.io,https://flopmesh.com").split(",") if u.strip()]
GATEWAY = "https://gateway.testnet.flop.network"
EXPLORER = "https://testnet.flopscan.io"
WS_RPC = os.environ.get("FLOP_WS_RPC", "wss://testnet.flop.network")
REFUND_MARGIN = 10                  # blok setelah tenggat sebelum timeout dikirim
PENDING_WINDOW = 6 * 3600           # sesi tanpa hasil jelas di jendela ini memblokir sesi baru
FLOP_BIN = os.environ.get("FLOP_BIN", str(Path.home() / ".local/share/flop-cli/0.10.5/node_modules/.bin/flop"))
STATE = ah.HOME / "auto_session.json"

BASE = Decimal(10) ** 18
MAX_ESCROW = Decimal("3")           # FLOP per sesi (offer flopmesh 30 Nov: 0.85 lalu naik ke 3.0)
DAILY_BUDGET = Decimal("9")         # FLOP total escrow per 24 jam (faucet isi ulang 10/24 jam)
FEE_RESERVE = Decimal("0.5")        # FLOP cadangan untuk fee transaksi
MIN_GAP = 50 * 60                   # detik antar sesi, jadi maksimal satu sesi per putaran cron
MAX_FAILS_24H = 3                   # berhenti sementara kalau sesi gagal sebanyak ini
DAY = 24 * 3600
MAX_TOKENS = 512
PROMPTS = [
    "Ringkas dalam tiga poin apa itu proof-of-inference pada jaringan FLOP.",
    "Jelaskan singkat perbedaan devnet, testnet, dan mainnet pada sebuah blockchain.",
    "Berikan tiga tips aman menyimpan keystore wallet di server Linux.",
    "Jelaskan singkat apa itu payment channel dan kenapa cocok untuk membayar inference AI.",
    "Tulis checklist singkat untuk memantau kesehatan cron job di VPS Ubuntu.",
    "Jelaskan dalam satu paragraf apa itu finality pada blockchain berbasis Substrate.",
]


def now() -> float:
    return time.time()


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {"sessions": [], "notified": {}}


def save_state(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(STATE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(state, f, indent=1)


def venue_url(row: dict) -> str | None:
    v = row.get("venue") or row.get("endpoint")
    if isinstance(v, dict):
        v = v.get("url") or v.get("endpoint") or v.get("sessionEndpoint")
    if isinstance(v, str) and v.startswith("https://"):
        return v.rstrip("/")
    return None


def catalog() -> dict[str, str]:
    """model_hash (lowercase) -> slug, dari gateway testnet."""
    try:
        data = requests.get(f"{GATEWAY}/v1/models", headers=ah.UA, timeout=30).json()["data"]
    except Exception:  # noqa: BLE001
        return {}
    return {m["x-flop"]["model_hash"].lower(): m["id"] for m in data if m.get("x-flop", {}).get("model_hash")}


def fetch_offers() -> tuple[list[dict] | None, str | None]:
    """(rows, indexer) dari indexer pertama yang menjawab dengan offer."""
    for url in INDEXERS:
        try:
            r = requests.get(f"{url}/api/session-offers", params={"limit": "100"}, headers=ah.UA, timeout=30)
            rows = r.json().get("data", []) if r.status_code == 200 else None
        except (requests.RequestException, ValueError):
            rows = None
        if rows:
            return rows, url
    return None, None


def ceil6(x: Decimal) -> Decimal:
    q = Decimal("0.000001")
    return x.quantize(q, rounding="ROUND_CEILING")


def failed_miners(state: dict) -> set[str]:
    t = now()
    return {s["miner"] for s in state.get("sessions", []) if t - s["ts"] < DAY and s.get("ok") is False}


def choose(rows: list[dict], models: dict[str, str], me: str, block: int,
           skip: set[str] = frozenset(), afford: Decimal | None = None) -> tuple[dict | None, str]:
    """afford: escrow maksimal yang kebayar sekarang (saldo - cadangan fee); offer di atasnya dibuang."""
    """Kembalikan (kandidat, alasan kalau tidak ada)."""
    ok = []
    no_venue = 0
    known = set(models.values())
    for row in rows:
        o = row.get("offer", {})
        facts = row.get("onChainFacts") or {}
        slug = models.get(str(o.get("modelHash", "")).lower())
        if not slug and row.get("model_slug") and (not known or row["model_slug"] in known):
            slug = row["model_slug"]
        url = venue_url(row)
        try:
            min_escrow = Decimal(str(o["minEscrow"])) / BASE
            expiry = int(o.get("expiry", 0))
        except (KeyError, ValueError, ArithmeticError):
            continue
        if o.get("miner") == me or o.get("miner") in skip or not slug or facts.get("blacklisted") \
                or facts.get("active") is False:
            continue
        if expiry and expiry <= block:
            continue
        if min_escrow > MAX_ESCROW or (afford is not None and min_escrow > afford):
            continue
        if not url:
            no_venue += 1
            continue
        settled = int((facts.get("reliability") or {}).get("settledCount") or 0)
        ok.append({"miner": o["miner"], "model": slug, "endpoint": url, "min_escrow": min_escrow,
                   "verified": bool(row.get("venueVerified")), "settled": settled})
    if not ok:
        if no_venue:
            return None, f"{no_venue} offer cocok tapi belum mencantumkan endpoint (venue)"
        return None, ("belum ada offer yang cocok (model katalog, escrow <= batas dan kebayar dari saldo, "
                      "bukan miner sendiri/gagal)")
    ok.sort(key=lambda c: (-c["settled"], c["min_escrow"], not c["verified"]))
    return ok[0], ""


def brakes(state: dict, balance: Decimal, escrow: Decimal) -> str:
    t = now()
    day = [s for s in state.get("sessions", []) if t - s["ts"] < DAY]
    if any(t - s["ts"] < MIN_GAP for s in day):
        return "sesi terakhir belum lewat 50 menit"
    if sum(1 for s in day if s.get("ok") is False) >= MAX_FAILS_24H:
        return f"{MAX_FAILS_24H} sesi gagal dalam 24 jam, berhenti sementara"
    spent = sum(Decimal(s["escrow"]) for s in day)
    if spent + escrow > DAILY_BUDGET:
        return f"budget 24 jam tercapai ({spent} dari {DAILY_BUDGET} FLOP)"
    if balance < escrow + FEE_RESERVE:
        return f"saldo {balance} FLOP kurang dari escrow {escrow} + cadangan fee"
    return ""


def pending(state: dict) -> list[dict]:
    """Sesi yang dicatat tapi hasilnya belum jelas (proses terputus / channel belum selesai)."""
    t = now()
    return [s for s in state.get("sessions", []) if t - s["ts"] < PENDING_WINDOW and "ok" not in s]


def my_open_channels(me: str, state: dict) -> set[str]:
    ids = {s["channel"] for s in state.get("sessions", []) if s.get("channel") and s.get("resolved") is None}
    try:
        rows = requests.get(f"{EXPLORER}/api/compute-channels", params={"limit": "100"},
                            headers=ah.UA, timeout=30).json().get("data", [])
        ids |= {r["channelId"] for r in rows if r.get("agent") == me and r.get("status") == "open"}
    except Exception:  # noqa: BLE001 - explorer kadang error; pakai catatan lokal saja
        pass
    return ids


def refund_expired(me: str, state: dict, dry: bool) -> list[str]:
    """Kirim ComputeChannel.timeout untuk channel kita yang Open dan sudah lewat tenggat."""
    ids = my_open_channels(me, state)
    if not ids:
        return []
    from substrateinterface import SubstrateInterface
    s = SubstrateInterface(url=WS_RPC, ss58_format=42)
    if s.get_block_hash(0) != ah.GENESIS:
        raise ah.Stop("genesis WebSocket RPC beda")
    head = s.get_block_number(s.get_chain_finalised_head())
    done = []
    kp = None
    for cid in sorted(ids):
        ch = s.query("ComputeChannel", "Channels", [cid]).value
        if not ch:
            mark(state, cid, payment_status(cid) or "closed")
            continue
        if ch.get("agent") != me or ch.get("state") != "Open":
            mark(state, cid, payment_status(cid) or str(ch.get("state")))
            continue
        deadline = int(ch["opened_at"]) + int(ch["sla"]["max_duration"]) + REFUND_MARGIN
        if head < deadline:
            print(f"channel {cid[:12]}… masih berlaku sampai blok ~{deadline} (final sekarang {head})")
            continue
        if dry:
            print(f"dry-run: akan refund channel {cid[:12]}… escrow {int(ch['escrow']) / 10**18} FLOP")
            continue
        kp = kp or ah.keypair()
        call = s.compose_call("ComputeChannel", "timeout", {"channel_id": cid})
        rec = s.submit_extrinsic(s.create_signed_extrinsic(call=call, keypair=kp), wait_for_finalization=True)
        ok = bool(rec.is_success)
        print(f"refund channel {cid[:12]}… {'BERHASIL' if ok else 'GAGAL'} tx {rec.extrinsic_hash}"
              + ("" if ok else f" error {rec.error_message}"))
        if ok:
            mark(state, cid, "refunded")
            done.append(cid)
    return done


# "Closed" bisa berarti settled (miner dibayar) ATAU di-refund lewat timeout, jadi hasilnya
# ditentukan dari paymentStatus di explorer (PAID = sukses, REFUNDED = gagal).
OK_STATES = {"Settled", "PAID"}


def payment_status(cid: str) -> str | None:
    try:
        r = requests.get(f"{EXPLORER}/api/compute-channels/{cid}", headers=ah.UA, timeout=30).json()
        r = r.get("data", r) if isinstance(r, dict) else {}
        return r.get("paymentStatus")
    except Exception:  # noqa: BLE001
        return None


def mark(state: dict, cid: str, how: str) -> None:
    hit = False
    for s in state.get("sessions", []):
        if s.get("channel") == cid:
            s["resolved"] = how
            s.setdefault("ok", how in OK_STATES)
            hit = True
    if not hit:
        # sesi terputus yang channel-nya belum tercatat: tandai entri tanpa hasil yang paling lama
        for s in state.get("sessions", []):
            if "ok" not in s:
                s.update({"channel": cid, "resolved": how, "ok": how in OK_STATES})
                break


def note_once(state: dict, key: str, text: str) -> None:
    if state.setdefault("notified", {}).get(key):
        return
    state["notified"][key] = int(now())
    print(text)


def run_session(cand: dict, escrow: Decimal, indexer: str, n: int) -> tuple[int, str]:
    env = dict(os.environ)
    env["FLOP_PW"] = ah.PW_FILE.read_text().strip()
    env["FLOP_INDEXER_URL"] = indexer
    prompt = PROMPTS[n % len(PROMPTS)]
    cmd = [FLOP_BIN, "--network", "testnet", "--keystore", str(ah.KEYSTORE), "--password-env", "FLOP_PW",
           "session", "run", "--miner", cand["miner"], "--endpoint", cand["endpoint"], "--model", cand["model"],
           "--prompt", prompt, "--max-flop", str(escrow), "--max-tokens", str(MAX_TOKENS),
           "--max-duration", "1200", "--via", "auto", "--json"]
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=1800)
    return p.returncode, (p.stdout or p.stderr)[-3000:]


USAGE = "pakai: auto_session.py [--dry-run | --refund-expired]"


def main() -> int:
    args = sys.argv[1:]
    if args not in ([], ["--dry-run"], ["--refund-expired"]):
        print(f"argumen ditolak, tidak ada yang dijalankan. {USAGE}")
        return 2
    dry = args == ["--dry-run"]
    try:
        ah.check_network()
        me = ah.address()
    except ah.Stop as e:
        print(f"STOP: {e}")
        return 2
    state = load_state()
    try:
        refund_expired(me, state, dry)
    except ah.Stop as e:
        print(f"STOP: {e}")
        return 2
    except Exception as e:  # noqa: BLE001 - refund gagal tidak boleh menghentikan laporan
        print(f"refund dilewati: {e}")
    if not dry:
        save_state(state)
    if args == ["--refund-expired"]:
        return 0
    if pending(state):
        print("ada sesi sebelumnya yang hasilnya belum jelas; tunggu channel-nya selesai atau di-refund")
        return 0
    rows, indexer = fetch_offers()
    if rows is None:
        print("indexer offer testnet belum ada")
        return 0
    note_once(state, f"indexer_open:{indexer}", f"indexer offer terbaca dari {indexer}")
    balance_f, _, block = ah.finalized_balance(me)
    balance = Decimal(str(balance_f))
    afford = min(MAX_ESCROW, balance - FEE_RESERVE)
    cand, why = choose(rows, catalog(), me, block, failed_miners(state), afford)
    if not cand:
        print(f"belum ada kandidat: {why}")
        if not dry:
            save_state(state)
        return 0
    print(f"kandidat: miner {cand['miner']} model {cand['model']} endpoint {cand['endpoint']} "
          f"minEscrow {cand['min_escrow']} verified={cand['verified']} settled={cand['settled']} via {indexer}")
    escrow = ceil6(cand["min_escrow"])
    stop = brakes(state, balance, escrow)
    if stop:
        print(f"rem: {stop}")
        if not dry:
            save_state(state)
        return 0
    if dry:
        print(f"dry-run: akan membuka sesi escrow {escrow} FLOP (saldo {balance})")
        return 0
    entry = {"ts": int(now()), "miner": cand["miner"], "model": cand["model"], "escrow": str(escrow),
             "block": block, "indexer": indexer}
    state["sessions"].append(entry)  # dicatat dulu supaya rem tetap berlaku kalau proses terputus
    save_state(state)
    rc, out = run_session(cand, escrow, indexer, len(state["sessions"]))
    entry["rc"] = rc
    try:
        res = json.loads(out[out.index("{"):])
        entry["channel"] = res.get("channel") or res.get("channel_id")
        entry["ok"] = bool(res.get("ok", rc == 0))
    except (ValueError, AttributeError):
        entry["ok"] = rc == 0
    save_state(state)
    status = "BERHASIL" if entry["ok"] else "GAGAL"
    print(f"sesi {status} rc={rc} miner {cand['miner']} model {cand['model']} escrow {escrow} "
          f"channel {entry.get('channel')}\n{out[-1500:]}")
    return 0 if entry["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
