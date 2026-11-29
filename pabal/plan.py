"""Jadwal harian: ronde mana yang diikuti dan kapan spur dikirim. Fungsi murni, mudah dites.

Satu hari Pabal = 00:00-24:00 KST (daily quest dan gas quest reset di 00:00 KST).
Ronde berdurasi `rules.roundDuration` detik (600) dan bernomor urut.
"""

import random
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))


def kst_day(ts: float) -> str:
    return datetime.fromtimestamp(ts, KST).strftime("%Y-%m-%d")


def kst_hour(ts: float) -> int:
    return datetime.fromtimestamp(ts, KST).hour


def day_bounds(day: str) -> tuple[int, int]:
    start = datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=KST)
    return int(start.timestamp()), int((start + timedelta(days=1)).timestamp())


def round_start(state: dict, number: int) -> int:
    cur = state["round"]
    return int(cur["startsAt"]) + (number - int(cur["number"])) * int(state["rules"]["roundDuration"])


def rounds_of_day(state: dict, day: str) -> list[int]:
    """Semua nomor ronde yang mulai di hari KST itu."""
    start, end = day_bounds(day)
    dur = int(state["rules"]["roundDuration"])
    cur_n, cur_s = int(state["round"]["number"]), int(state["round"]["startsAt"])
    first = cur_n + -(-(start - cur_s) // dur)  # ronde pertama dengan startsAt >= start
    out, n = [], first
    while cur_s + (n - cur_n) * dur < end:
        out.append(n)
        n += 1
    return out


def prime_rounds(state: dict) -> list[int]:
    p = state.get("primeTime") or {}
    if not p.get("firstRound") or not p.get("lastRound"):
        return []
    return list(range(int(p["firstRound"]), int(p["lastRound"]) + 1))


def choose_rounds(
    state: dict,
    day: str,
    seed: str,
    races: int,
    prime: int,
    active_hours: tuple[int, int] = (8, 24),
) -> list[int]:
    """Pilih ronde untuk hari itu. Deterministik per (seed, hari), jadi restart tidak mengacak ulang.

    Ronde prime time (poin x2) diambil dulu, sisanya acak di jam aktif (bukan tengah malam),
    supaya polanya mirip pemain biasa dan tidak ikut semua 144 ronde.
    """
    rng = random.Random(f"{seed}:{day}")
    all_rounds = rounds_of_day(state, day)
    in_day = set(all_rounds)
    primes = [n for n in prime_rounds(state) if n in in_day]
    lo, hi = active_hours
    awake = [n for n in all_rounds if n not in primes and lo <= kst_hour(round_start(state, n)) < hi]
    picked = rng.sample(primes, min(prime, len(primes), races))
    picked += rng.sample(awake, min(races - len(picked), len(awake)))
    return sorted(picked)


def spur_count(seed: str, number: int, base: int) -> int:
    """Jumlah spur per ronde: base +-20%, minimal 1. Stamina penuh = 30 spur (+3 per level)."""
    rng = random.Random(f"{seed}:spurs:{number}")
    return max(1, round(base * rng.uniform(0.8, 1.2)))


def spur_window(state: dict, number: int, seed: str) -> tuple[int, int]:
    """(mulai, berhenti) untuk mengirim spur di ronde itu.

    Grit menambah jarak di menit terakhir, jadi spur dikumpulkan di 2-4 menit terakhir.
    Berhenti 15 detik sebelum ronde selesai supaya transaksi masih masuk.
    """
    rng = random.Random(f"{seed}:window:{number}")
    end = round_start(state, number) + int(state["rules"]["roundDuration"])
    return end - rng.randint(120, 240), end - 15
