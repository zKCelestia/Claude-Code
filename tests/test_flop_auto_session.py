import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "flop"))
import auto_session as a  # noqa: E402

ME = "5FbXs9twtnVtSTweiFiYW3phbBTmZKnR1azMG77WjUhhyCx1"
H8 = "0xaaa"
MODELS = {H8: "qwen/qwen3-8b"}
F = 10**18


def row(miner="5Miner", escrow=F, venue="https://m.example", verified=False, settled=0,
        model=H8, expiry=10_000, blacklisted=False, key="venue", slug=None):
    r = {"offer": {"miner": miner, "modelHash": model, "minEscrow": str(escrow), "expiry": expiry},
         key: venue, "venueVerified": verified,
         "onChainFacts": {"active": True, "blacklisted": blacklisted, "reliability": {"settledCount": settled}}}
    if slug:
        r["model_slug"] = slug
    return r


def test_skips_self_expensive_unknown_model_blacklisted_expired_failed():
    rows = [row(miner=ME), row(escrow=4 * F), row(model="0xbbb"), row(blacklisted=True), row(expiry=5),
            row(miner="BAD")]
    cand, why = a.choose(rows, MODELS, ME, block=100, skip={"BAD"})
    assert cand is None and "belum ada offer" in why


def test_reports_missing_endpoint():
    cand, why = a.choose([row(venue=None)], MODELS, ME, block=100)
    assert cand is None and "endpoint" in why


def test_community_indexer_format_endpoint_and_model_slug():
    r = row(model="0xccc", key="endpoint", venue="https://m29.example/", slug="qwen/qwen3-8b")
    cand, _ = a.choose([r], MODELS, ME, block=100)
    assert cand["endpoint"] == "https://m29.example" and cand["model"] == "qwen/qwen3-8b"
    # slug di luar katalog gateway ditolak
    r2 = row(model="0xccc", key="endpoint", slug="evil/model")
    assert a.choose([r2], MODELS, ME, block=100)[0] is None


def test_prefers_settled_then_cheapest():
    rows = [row(miner="A", settled=0, escrow=85 * 10**16),
            row(miner="B", settled=9, escrow=11 * 10**17),
            row(miner="C", settled=9, escrow=9 * 10**17)]
    cand, _ = a.choose(rows, MODELS, ME, block=100)
    assert cand["miner"] == "C"


def test_ceil6():
    assert a.ceil6(Decimal("0.8500000001")) == Decimal("0.850001")


def test_brakes(monkeypatch):
    t = 1_000_000.0
    monkeypatch.setattr(a, "now", lambda: t)
    e = Decimal("1")
    assert a.brakes({"sessions": []}, Decimal("10"), e) == ""
    assert "50 menit" in a.brakes({"sessions": [{"ts": t - 600, "escrow": "1"}]}, Decimal("10"), e)
    day = [{"ts": t - 3600 * h, "escrow": "1"} for h in range(1, 10)]
    assert "budget" in a.brakes({"sessions": day}, Decimal("10"), e)
    fails = [{"ts": t - 3600 * h, "escrow": "0", "ok": False} for h in range(1, 4)]
    assert "gagal" in a.brakes({"sessions": fails}, Decimal("10"), e)
    assert "saldo" in a.brakes({"sessions": []}, Decimal("1.2"), e)
    old = [{"ts": t - a.DAY - 10, "escrow": "9"}]
    assert a.brakes({"sessions": old}, Decimal("10"), e) == ""


def test_rejects_unknown_args(monkeypatch, capsys):
    called = []
    monkeypatch.setattr(a.ah, "check_network", lambda: called.append(1))
    for argv in (["x", "--help"], ["x", "--dry-run", "--help"], ["x", "run"]):
        monkeypatch.setattr(a.sys, "argv", argv)
        assert a.main() == 2
    assert not called and "ditolak" in capsys.readouterr().out


def test_pending_blocks_and_mark_resolves(monkeypatch):
    t = 1_000_000.0
    monkeypatch.setattr(a, "now", lambda: t)
    st = {"sessions": [{"ts": t - 600, "escrow": "0.85", "miner": "M"}]}
    assert a.pending(st)
    a.mark(st, "0xabc", "refunded")
    assert not a.pending(st) and st["sessions"][0]["channel"] == "0xabc" and st["sessions"][0]["ok"] is False
    st2 = {"sessions": [{"ts": t - 600, "escrow": "1", "channel": "0xdef"}]}
    a.mark(st2, "0xdef", "Settled")
    assert st2["sessions"][0]["ok"] is True


def test_closed_needs_payment_status():
    st = {"sessions": [{"ts": 1, "escrow": "0.85", "channel": "0x1"},
                       {"ts": 2, "escrow": "0.85", "channel": "0x2"},
                       {"ts": 3, "escrow": "0.85", "channel": "0x3"}]}
    a.mark(st, "0x1", "PAID")
    a.mark(st, "0x2", "REFUNDED")
    a.mark(st, "0x3", "Closed")
    assert [x["ok"] for x in st["sessions"]] == [True, False, False]


def test_skips_offers_we_cannot_afford():
    rows = [row(miner="RICH", settled=50, escrow=3 * F), row(miner="CHEAP", settled=0, escrow=5 * 10**16)]
    cand, _ = a.choose(rows, MODELS, ME, block=100, afford=Decimal("1.47"))
    assert cand["miner"] == "CHEAP"
    assert a.choose(rows, MODELS, ME, block=100, afford=Decimal("0.01"))[0] is None
