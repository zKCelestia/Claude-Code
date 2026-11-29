"""Test otomasi Pabal: guard login SIWE, penjadwal ronde, dan runner (dengan klien/burner tiruan).

    pytest tests/test_pabal.py
"""

import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from eth_account import Account
from eth_account.messages import encode_defunct

import burner.policy as policy_mod
from burner.evm import EvmWallet
from burner.policy import Guard, PolicyError
from pabal import plan
from pabal.client import PabalError
from pabal.runner import ENTER, SPUR, PabalRider, enter_calldata

RACE = "0x37cD68C3aa5CbB95918844F0Cc341d1905F4fCbd"
TANK = "0x000000000000000000000000000000000000dEaD"


# ---------------------------------------------------------------- guard: login SIWE
def siwe(address, domain="pabal.ai", chain=91342, now=None, uri=None, ttl=5, extra=""):
    now = now or datetime.now(timezone.utc)
    iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S.000Z")  # noqa: E731
    return (
        f"{domain} wants you to sign in with your Ethereum account:\n{address}\n\n"
        "Sign in to Pabal and link your invitations. This does not send a transaction.\n\n"
        f"URI: {uri or 'https://' + domain}\nVersion: 1\nChain ID: {chain}\nNonce: abc123\n"
        f"Issued At: {iso(now)}\nExpiration Time: {iso(now + timedelta(minutes=ttl))}{extra}"
    )


@pytest.fixture
def guard(tmp_path, monkeypatch):
    monkeypatch.setattr(policy_mod, "POLICY_PATH", tmp_path / "burner_policy.json")
    monkeypatch.setattr(policy_mod, "LEDGER_PATH", tmp_path / "burner_ledger.json")
    (tmp_path / "burner_policy.json").write_text(json.dumps({"evm": {}, "sign_in": {"pabal.ai": {"chain_id": 91342}}}))
    return Guard()


def test_sign_in_signature_recovers_to_burner(guard):
    acct = Account.create()
    wallet = EvmWallet(acct.key.hex(), guard)
    msg = siwe(acct.address)
    sig = wallet.sign_in(msg)
    assert Account.recover_message(encode_defunct(text=msg), signature=sig) == acct.address


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"domain": "evil.ai"}, "tidak ada di sign_in"),
        ({"chain": 1}, "Chain ID"),
        ({"uri": "https://evil.ai"}, "URI"),
        ({"ttl": 600}, "kedaluwarsa atau berlaku terlalu lama"),
        ({"now": datetime.now(timezone.utc) - timedelta(hours=1)}, "Issued At"),
        ({"extra": "\nResources:\n- urn:recap:eyJhdHQiOnt9fQ"}, "Resources"),
    ],
)
def test_sign_in_rejects_bad_messages(guard, kwargs, match):
    acct = Account.create()
    with pytest.raises(PolicyError, match=match):
        guard.check_sign_in(siwe(acct.address, **kwargs), acct.address)


def test_sign_in_rejects_other_address_and_plain_messages(guard):
    acct, other = Account.create(), Account.create()
    with pytest.raises(PolicyError, match="bukan alamat burner"):
        guard.check_sign_in(siwe(other.address), acct.address)
    with pytest.raises(PolicyError, match="bukan login"):
        guard.check_sign_in("Permit: spend all my tokens", acct.address)
    with pytest.raises(PolicyError, match="bukan login"):
        EvmWallet(acct.key.hex(), guard).sign_in("0x" + "ab" * 32)


def test_sign_in_blocked_when_paused(guard):
    acct = Account.create()
    guard.set_paused(True)
    with pytest.raises(PolicyError, match="pause"):
        guard.check_sign_in(siwe(acct.address), acct.address)


# ---------------------------------------------------------------- calldata
def test_enter_calldata_matches_site_encoding():
    # Meniru encodeEnter() di race.js: selector + offset 0x40 + coat + panjang + bytes (pad 32).
    name, coat = "Bori", 2
    raw = name.encode().hex()
    js = (
        ENTER + f"{64:064x}" + f"{coat:064x}" + f"{len(name.encode()):064x}" + raw.ljust(64, "0")
    )
    assert enter_calldata(name, coat) == js
    assert SPUR == "0x1272dc25"


# ---------------------------------------------------------------- penjadwal
DAY = "2026-11-29"
DAY_START = plan.day_bounds(DAY)[0]
BASE_ROUND, BASE_START = 1000, DAY_START + 10 * 3600  # ronde 1000 mulai 10:00 KST


def make_state(now, extra=None):
    n = BASE_ROUND + int((now - BASE_START) // 600)
    start = BASE_START + (n - BASE_ROUND) * 600
    prime_first = BASE_ROUND + (21 - 10) * 6  # 21:00 KST
    st = {
        "enabled": True,
        "ready": True,
        "now": int(now),
        "address": RACE,
        "round": {"number": n, "startsAt": start, "endsAt": start + 600},
        "primeTime": {"firstRound": prime_first, "lastRound": prime_first + 11},
        "rules": {"roundDuration": 600},
    }
    st.update(extra or {})
    return st


def test_rounds_of_day_covers_whole_kst_day():
    st = make_state(BASE_START)
    rounds = plan.rounds_of_day(st, DAY)
    assert len(rounds) == 144
    assert plan.round_start(st, rounds[0]) == DAY_START
    assert plan.kst_day(plan.round_start(st, rounds[-1])) == DAY


def test_choose_rounds_deterministic_prime_and_awake():
    st = make_state(BASE_START)
    a = plan.choose_rounds(st, DAY, "0xabc", 16, 6, (8, 24))
    assert a == plan.choose_rounds(st, DAY, "0xabc", 16, 6, (8, 24))
    assert len(a) == 16
    primes = set(plan.prime_rounds(st))
    assert len([n for n in a if n in primes]) == 6
    assert all(plan.kst_hour(plan.round_start(st, n)) >= 8 for n in a)
    assert a != plan.choose_rounds(st, DAY, "0xdef", 16, 6, (8, 24))


def test_spur_window_is_at_end_of_round():
    st = make_state(BASE_START)
    start, stop = plan.spur_window(st, 1005, "0xabc")
    end = plan.round_start(st, 1005) + 600
    assert end - 240 <= start <= end - 120 and stop == end - 15
    assert 24 <= plan.spur_count("0xabc", 1005, 30) <= 36


# ---------------------------------------------------------------- runner
class Clock:
    def __init__(self, t):
        self.t = float(t)

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


class FakeGuard:
    def __init__(self, pabal_cfg):
        self.policy = {"pabal": pabal_cfg}
        self.paused = False

    def reload(self):
        pass


class FakeEvm:
    address = Account.create().address

    def balance(self, chain):
        return Decimal("0.05")


class FakeBurner:
    def __init__(self, clock, pabal_cfg, allow_tank=True, fail_spur=False):
        self.evm = FakeEvm()
        self.guard = FakeGuard(pabal_cfg)
        self.clock, self.allow_tank, self.fail_spur = clock, allow_tank, fail_spur
        self.calls, self.signed = [], []

    def sign_in(self, message):
        self.signed.append(message)
        return "0xsig"

    def run_tool(self, name, args):
        self.calls.append(args)
        self.clock.t += 2  # satu transaksi butuh ~2 detik
        if self.guard.paused:
            return "DITOLAK", {"rejected": True, "reason": "pause"}
        if args["to"] == TANK and not self.allow_tank:
            return "DITOLAK", {"rejected": True, "reason": f"Alamat {TANK} tidak ada di allowed_contracts"}
        if self.fail_spur and args["data"] == SPUR:
            return "DITOLAK oleh guard: Simulasi gagal", {"rejected": True, "reason": "Simulasi gagal"}
        if args["to"] == TANK and getattr(self, "client", None):
            day = plan.kst_day(self.clock())
            self.client.gas_sent[day] = self.client.gas_sent.get(day, 0) + float(args["value"])
        return "ok", {"status": "sukses", "tx_hash": "0x" + "11" * 32}


class FakeClient:
    def __init__(self, clock, horse=True, handle="bos"):
        self.clock, self.horse, self.handle = clock, horse, handle
        self.wallet = None
        self.claims, self.logins, self.joined = [], 0, False
        self.gas_sent = {}  # hari KST -> ETH yang sudah masuk gas tank (situs menghitung leftEth dari ini)
        self.expire_once = False

    def state(self):
        return make_state(self.clock())

    def login(self, address, sign):
        sign("msg")
        self.logins += 1
        self.wallet = address

    def _auth(self):
        if self.expire_once:
            self.expire_once = False
            raise PabalError("Sign in with your wallet to see your horse.", 401)

    def farm(self):
        return {"farm": {"handle": self.handle} if self.joined else None}

    def join(self, ref):
        self.joined = True
        return {"farm": {}}

    def claim(self, quest):
        self.claims.append(quest)
        return {"points": 10, "fresh": True}

    def market_quests(self):
        return {
            "gas": {
                "tank": {"address": TANK},
                "today": {"leftEth": 0.005 - self.gas_sent.get(plan.kst_day(self.clock()), 0)},
                "activity": [],
                "network": {"explorer": "https://sepolia-explorer.giwa.io"},
            }
        }

    def race_me(self):
        self._auth()
        return {"horse": {"exists": self.horse, "name": "Bori", "points": 120, "totalPoints": 900, "tier": "bronze", "hay": 40}}


CFG = {
    "enabled": True,
    "races_per_day": 16,
    "prime_races": 6,
    "spurs_per_race": 30,
    "gas_eth_per_day": "0.005",
    "report_hour_kst": 23,
}


@pytest.fixture
def rider(tmp_path):
    def make(start=BASE_START + 60, cfg=None, **kw):
        clock = Clock(start)
        b = FakeBurner(clock, {**CFG, **(cfg or {})}, **{k: kw.pop(k) for k in list(kw) if k in ("allow_tank", "fail_spur")})
        c = FakeClient(clock, **kw)
        b.client = c
        r = PabalRider(b, c, state_path=tmp_path / "pabal_state.json", clock=clock, sleep=clock.sleep)
        return r, b, c, clock

    return make


def spurs(b):
    return [x for x in b.calls if x["data"] == SPUR]


def test_disabled_does_nothing(rider):
    r, b, c, _ = rider(cfg={"enabled": False})
    assert r.tick() == ([], 300)
    assert not b.calls and not b.signed


def test_first_tick_logs_in_checks_in_and_fills_tank_once(rider):
    r, b, c, _ = rider()
    msgs, _ = r.tick()
    assert c.logins == 1 and c.joined and c.claims == ["checkin"]
    tank_tx = [x for x in b.calls if x["to"] == TANK]
    assert len(tank_tx) == 1 and tank_tx[0]["value"] == "0.005000" and tank_tx[0]["chain"] == "giwa_sepolia"
    assert any("gas tank" in m for m in msgs)
    r.tick()
    assert c.claims == ["checkin"] and len([x for x in b.calls if x["to"] == TANK]) == 1


def test_tank_not_allowlisted_reports_address_once(rider):
    r, b, c, _ = rider(allow_tank=False)
    msgs, _ = r.tick()
    assert any(TANK in m and "allowed_contracts" in m for m in msgs)
    msgs2, _ = r.tick()
    assert not any(TANK in m for m in msgs2)


def test_rides_planned_round_in_spur_window_only(rider):
    r, b, c, clock = rider()
    r.tick()  # check-in + gas, menyusun rencana
    first = next(n for n in r.day["plan"] if plan.round_start(c.state(), n) + 585 > clock())
    st = c.state()
    start, stop = plan.spur_window(st, first, b.evm.address)
    clock.t = start - 30
    r.tick()
    assert not spurs(b)  # belum waktunya
    clock.t = start + 1
    _, wait = r.tick()
    sent = spurs(b)
    want = plan.spur_count(b.evm.address, first, 30)
    assert 0 < len(sent) <= want and all(x["to"] == RACE and x["value"] == "0" for x in sent)
    assert clock() <= stop + 3
    assert r.day["ridden"][str(first)] == len(sent)
    r.tick()
    assert len(spurs(b)) == len(sent)  # ronde yang sama tidak diulang


def test_failed_spur_stops_round_and_reports(rider):
    r, b, c, clock = rider(fail_spur=True)
    r.tick()
    first = next(n for n in r.day["plan"] if plan.round_start(c.state(), n) + 585 > clock())
    clock.t = plan.spur_window(c.state(), first, b.evm.address)[0] + 1
    msgs, _ = r.tick()
    assert len(spurs(b)) == 1 and r.day["ridden"][str(first)] == 0
    assert any("Simulasi gagal" in m for m in msgs)


def test_no_horse_asks_once_and_never_spurs(rider):
    r, b, c, clock = rider(horse=False)
    msgs, _ = r.tick()
    assert any("/pabal kuda" in m for m in msgs)
    clock.t += 3600
    msgs, _ = r.tick()
    assert not any("/pabal kuda" in m for m in msgs) and not spurs(b)


def test_relogin_on_401(rider):
    r, b, c, _ = rider()
    r.tick()
    c.expire_once = True
    r.tick()
    assert c.logins == 2


def test_paused_guard_and_off_switch_stop_everything(rider):
    r, b, c, _ = rider()
    b.guard.paused = True
    assert r.tick() == ([], 300) and not b.calls
    b.guard.paused = False
    r.set_off(True)
    assert r.tick() == ([], 300) and not b.calls


def test_new_kst_day_resets_checkin_and_report_at_23(rider):
    r, b, c, clock = rider()
    r.tick()
    clock.t = DAY_START + 23 * 3600 + 120
    msgs, _ = r.tick()
    assert any(m.startswith(f"🐎 Pabal {DAY}") for m in msgs)
    clock.t = DAY_START + 86400 + 10 * 3600
    r.tick()
    assert r.day["day"] == plan.kst_day(clock()) and c.claims == ["checkin", "checkin"]


def test_state_survives_restart(rider, tmp_path):
    r, b, c, clock = rider()
    r.tick()
    r2 = PabalRider(b, c, state_path=tmp_path / "pabal_state.json", clock=clock, sleep=clock.sleep)
    r2.tick()
    assert c.claims == ["checkin"] and len([x for x in b.calls if x["to"] == TANK]) == 1


def test_owner_commands(rider):
    r, b, c, _ = rider()
    assert "Warna" in r.enter_horse("Bori", "pink")
    assert "1-20 byte" in r.enter_horse("x" * 21, "jade")
    assert "dibuat" in r.enter_horse("Bori", "jade")
    assert b.calls[-1]["data"] == enter_calldata("Bori", 2) and b.calls[-1]["to"] == RACE
    assert "Quest harus" in r.claim_x("checkin")


def test_linking_x_later_retries_gas_same_day(rider):
    r, b, c, _ = rider(handle=None)
    msgs, _ = r.tick()
    assert any("/pabal x" in m for m in msgs) and not [x for x in b.calls if x["to"] == TANK]
    c.handle = "bos"
    c.link_handle = lambda h: {"profile": {"handle": h}}
    assert "tertaut" in r.link_x("bos")
    r.tick()
    assert len([x for x in b.calls if x["to"] == TANK]) == 1


def test_owner_commands_join_farm_first(rider):
    r, b, c, _ = rider()

    def link(h):
        if not c.joined:
            raise PabalError("Connect your wallet and join the farm first.", 400)
        return {"profile": {"handle": h}}

    c.link_handle = link
    assert "tertaut" in r.link_x("arsya") and c.joined


def test_x_linked_on_website_is_picked_up_same_day(rider):
    r, b, c, clock = rider(handle=None)
    r.tick()
    assert r.day["gas"] == "needs_x"
    c.handle = "bos"  # ditautkan lewat pabal.ai, bukan lewat bot
    clock.t += 300
    msgs, _ = r.tick()
    assert r.day["gas"] == "sent" and len([x for x in b.calls if x["to"] == TANK]) == 1
    assert not any("/pabal x" in m for m in msgs)


def horse_with(stats, hay, costs=None):
    return {
        "exists": True, "name": "Bori", "points": 1, "totalPoints": 1, "tier": "bronze",
        "stats": dict(stats), "hay": hay, "statCosts": costs or {"speed": 30, "stamina": 40, "grit": 30},
    }


def test_training_spends_hay_in_priority_order(rider):
    r, b, c, _ = rider()
    horse = horse_with({"speed": 0, "stamina": 0, "grit": 0}, hay=100)
    c.race_me = lambda: {"horse": horse}
    tries = []

    def upgrade(stat):
        tries.append(stat)
        ok = len(tries) != 2  # percobaan kedua gagal
        h = dict(horse)
        h["hay"] = horse["hay"] - h["statCosts"][stat]
        h["stats"] = dict(horse["stats"])
        if ok:
            h["stats"][stat] += 1
        return {"success": ok, "horse": h, "stats": h["stats"], "nextChance": 70}

    c.upgrade = upgrade
    msgs, _ = r.tick()
    # 100 hay: stamina 40 (naik), stamina 40 (gagal), sisa 20 < semua biaya -> berhenti
    assert tries == ["stamina", "stamina"]
    assert any("Stamina 0→1 ✅" in m and "gagal (peluang berikutnya 70%)" in m and "Hay sisa 20" in m for m in msgs)
    r.tick()
    assert tries == ["stamina", "stamina"]  # paling cepat 30 menit lagi


def test_training_skips_maxed_stat_and_can_be_disabled(rider):
    r, b, c, _ = rider(cfg={"auto_upgrade": False})
    horse = horse_with({"speed": 0, "stamina": 10, "grit": 0}, hay=100)
    c.race_me = lambda: {"horse": horse}
    c.upgrade = lambda stat: (_ for _ in ()).throw(AssertionError("tidak boleh latihan"))
    r.tick()
    r2, _, c2, _ = rider(cfg={"upgrade_order": ["stamina", "speed"]})
    c2.race_me = lambda: {"horse": horse_with({"speed": 0, "stamina": 10, "grit": 0}, hay=35)}
    picked = []
    c2.upgrade = lambda stat: picked.append(stat) or {"success": True, "horse": {"hay": 5}, "stats": {stat: 1}}
    r2.tick()
    assert picked == ["speed"]


def test_spurs_follow_stamina_level():
    st = {"rules": {"stamina": {"full": 30}, "stats": {"stamina": {"perLevel": 3}}}}
    assert PabalRider.full_power(st, {"stats": {"stamina": 0}}) == 30
    assert PabalRider.full_power(st, {"stats": {"stamina": 4}}) == 42
    assert PabalRider.full_power({}, {}) == 30


def test_gas_failure_is_retried_hourly_until_it_works(rider):
    r, b, c, clock = rider()
    real = b.run_tool
    b.run_tool = lambda name, args: (
        ("DITOLAK oleh guard: Simulasi gagal (insufficient funds)", {"rejected": True, "reason": "Simulasi gagal"})
        if args["to"] == TANK else real(name, args)
    )
    msgs, _ = r.tick()
    assert r.day["gas"] == "retry" and any("dicoba lagi tiap jam" in m for m in msgs)
    clock.t += 600
    r.tick()
    assert r.day["gas"] == "retry"  # belum sejam
    b.run_tool = real  # faucet sudah diklaim
    clock.t += 3600
    msgs, _ = r.tick()
    assert r.day["gas"] == "sent" and any("isi gas tank" in m for m in msgs)



def test_raising_gas_target_mid_day_tops_up_the_difference(rider):
    r, b, c, clock = rider(cfg={"gas_eth_per_day": "0.001"})
    r.tick()
    tank = lambda: [x["value"] for x in b.calls if x["to"] == TANK]  # noqa: E731
    assert tank() == ["0.001000"]
    b.guard.policy["pabal"]["gas_eth_per_day"] = "0.005"
    clock.t += 600
    r.tick()
    assert tank() == ["0.001000"]  # dicek ulang paling cepat sejam sekali
    clock.t += 3600
    msgs, _ = r.tick()
    assert tank() == ["0.001000", "0.004000"] and any("0.004000 ETH" in m for m in msgs)
    clock.t += 3600
    r.tick()
    assert len(tank()) == 2  # batas harian situs (0.005) sudah penuh
