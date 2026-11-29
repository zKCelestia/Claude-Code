"""Klien HTTP untuk API pabal.ai (yang dipakai situsnya sendiri)."""

from typing import Callable

import requests

BASE = "https://pabal.ai"
HEADERS = {
    # Situs menolak POST tanpa header ini dan tanpa Origin pabal.ai (proteksi CSRF).
    "X-Pabal-Request": "1",
    "Origin": BASE,
    "Referer": BASE + "/race",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0 (compatible; pabal-rider/1.0)",
}


class PabalError(Exception):
    def __init__(self, message: str, status: int = 0) -> None:
        super().__init__(message)
        self.status = status


class PabalClient:
    def __init__(self, session: requests.Session | None = None, timeout: float = 20) -> None:
        self.http = session or requests.Session()
        self.http.headers.update(HEADERS)
        self.timeout = timeout
        self.wallet: str | None = None

    # ---------- dasar ----------
    def _call(self, path: str, body: dict | None = None) -> dict:
        try:
            if body is None:
                r = self.http.get(BASE + path, timeout=self.timeout)
            else:
                r = self.http.post(BASE + path, json=body, timeout=self.timeout)
        except requests.RequestException as e:
            raise PabalError(f"Koneksi ke pabal.ai gagal: {e}") from e
        try:
            data = r.json()
        except ValueError:
            raise PabalError(f"Respons pabal.ai bukan JSON (HTTP {r.status_code}).", r.status_code) from None
        if not r.ok:
            raise PabalError(str(data.get("error") or f"HTTP {r.status_code}"), r.status_code)
        return data

    # ---------- publik ----------
    def state(self) -> dict:
        """Status race: ronde sekarang, prime time, aturan, alamat kontrak race."""
        return self._call("/api/race/state")

    # ---------- login ----------
    def me(self) -> dict:
        return self._call("/api/me")

    def login(self, address: str, sign: Callable[[str], str]) -> None:
        """SIWE: minta challenge, tanda tangani lewat Guard (`sign`), verifikasi."""
        if "pabal_session" not in self.http.cookies:
            self.me()  # /api/me memberi cookie sesi; tanpa itu challenge menjawab "session expired"
        challenge = self._call("/api/auth/challenge", {"address": address})
        signature = sign(challenge["message"])
        self._call("/api/auth/verify", {"signature": signature})
        self.wallet = address

    def logged_in(self) -> bool:
        try:
            return bool(self.me().get("wallet"))
        except PabalError:
            return False

    # ---------- farm (halaman /earn) ----------
    def farm(self) -> dict:
        return self._call("/api/race/farm")

    def join(self, ref: str | None = None) -> dict:
        return self._call("/api/race/farm/join", {"ref": ref})

    def claim(self, quest: str) -> dict:
        """Klaim quest farm: 'checkin', 'follow', 'repost', 'like', ..."""
        return self._call("/api/race/farm/claim", {"quest": quest})

    def link_handle(self, handle: str) -> dict:
        return self._call("/api/race/farm/handle", {"handle": handle.lstrip("@")})

    def submit_post(self, url: str) -> dict:
        return self._call("/api/race/farm/post", {"url": url})

    def claim_invitation(self) -> dict:
        return self._call("/api/race/farm/invitation", {})

    def market_quests(self) -> dict:
        return self._call("/api/race/market-quests")

    # ---------- race (halaman /race) ----------
    def race_me(self) -> dict:
        return self._call("/api/race/me")

    def upgrade(self, stat: str) -> dict:
        """Latih stat kuda ('speed', 'stamina', 'grit') pakai hay. Bisa gagal (success=False)."""
        return self._call("/api/race/upgrade", {"stat": stat})

    def gear(self, quest: str) -> dict:
        """Hay bonus untuk follow/repost (setelah benar-benar dilakukan di X)."""
        return self._call("/api/race/gear", {"quest": quest})
