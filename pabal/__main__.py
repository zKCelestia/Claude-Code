"""Jalankan Pabal tanpa bot.py (tanpa Claude/agent), lapor ke Telegram kalau diisi.

    python -m pabal run                  # loop terus (pakai systemd/pm2/tmux)
    python -m pabal status               # laporan hari ini
    python -m pabal on | off
    python -m pabal kuda <nama> <ember|ivory|jade|ruby>
    python -m pabal x <username>
    python -m pabal klaim follow|repost|like
    python -m pabal post <url>
    python -m pabal undangan

Butuh burner_policy.json (bagian giwa_sepolia, sign_in, pabal) dan .env.burner.
Laporan Telegram: TELEGRAM_BOT_TOKEN dan PABAL_TELEGRAM_CHAT_ID (atau ALLOWED_USER_IDS) di .env.
Jangan jalankan bersamaan dengan bot.py yang Pabal-nya aktif: pilih salah satu.
"""

import fcntl
import logging
import os
import sys
import time
from contextlib import contextmanager

import requests
from dotenv import load_dotenv

from .runner import ROOT, PabalRider

LOCK_PATH = ROOT / ".pabal.lock"
USAGE = __doc__.split("\n\n")[1]
log = logging.getLogger("pabal")


@contextmanager
def file_lock():
    """Satu pemakai wallet pada satu waktu, antar proses (loop vs perintah manual)."""
    with open(LOCK_PATH, "w") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Menunggu loop Pabal selesai (mis. sedang spur)...", flush=True)
            fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def chat_ids() -> list[str]:
    raw = os.environ.get("PABAL_TELEGRAM_CHAT_ID") or os.environ.get("ALLOWED_USER_IDS", "")
    return [x for x in raw.replace(" ", "").split(",") if x]


def notify(text: str) -> None:
    print(text, flush=True)
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        return
    for chat in chat_ids():
        try:
            requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": chat, "text": text[:4000], "disable_web_page_preview": True},
                timeout=20,
            )
        except requests.RequestException as e:
            log.warning("Gagal kirim Telegram: %s", e)


def make_rider() -> PabalRider:
    from burner.tools import Burner

    return PabalRider(Burner())


def run_forever(rider: PabalRider) -> None:
    if not rider.cfg()["enabled"]:
        sys.exit('"pabal.enabled" di burner_policy.json masih false.')
    notify(f"▶️ Pabal jalan untuk {rider.address}")
    while True:
        wait = 300.0
        try:
            with file_lock():
                msgs, wait = rider.tick()
            for m in msgs:
                notify(m)
        except Exception:
            log.exception("Pabal error")
        time.sleep(wait)


def main(argv: list[str]) -> None:
    logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
    load_dotenv(ROOT / ".env")
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(USAGE)
        return
    cmd, args = argv[0].lower(), argv[1:]
    rider = make_rider()
    if cmd == "run":
        run_forever(rider)
        return
    with file_lock():
        if cmd == "status":
            try:
                rider.last_me = rider._api(rider.client.race_me)
            except Exception as e:
                print(f"(info kuda belum bisa diambil: {e})")
            out = rider.report_text(balance=rider._balance(rider.cfg()))
        elif cmd in ("on", "off"):
            rider.set_off(cmd == "off")
            out = "Pabal jalan." if cmd == "on" else "Pabal berhenti (loop tetap hidup, tapi diam)."
        elif cmd == "kuda" and len(args) >= 2:
            out = rider.enter_horse(" ".join(args[:-1]), args[-1])
        elif cmd == "x" and len(args) == 1:
            out = rider.link_x(args[0])
        elif cmd == "klaim" and len(args) == 1:
            out = rider.claim_x(args[0].lower())
        elif cmd == "post" and len(args) == 1:
            out = rider.submit_post(args[0])
        elif cmd == "undangan" and not args:
            out = rider.claim_invitation()
        else:
            out = USAGE
    print(out)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except KeyboardInterrupt:
        pass
    except Exception as e:  # PabalError, PolicyError, file belum ada
        sys.exit(f"Pabal: {e}")
