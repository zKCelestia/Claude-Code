#!/usr/bin/env python3
"""Generate audio scene dari naskah-suara-gemini-tts.md lewat Gemini TTS API.

Pemakaian:
    python3 video/tools/gemini_tts.py video/barista/naskah-suara-gemini-tts.md            # semua scene
    python3 video/tools/gemini_tts.py video/barista/naskah-suara-gemini-tts.md 01 03      # scene tertentu
    python3 video/tools/gemini_tts.py ... --model gemini-2.5-pro-preview-tts --arsya Charon

Kunci API tidak dibaca dari sini: proxy sesi menambahkan header x-goog-api-key.
File hasil masuk ke <folder naskah>/aset/audio/. Scene dialog jadi 2 file:
<nama>_customer.wav dan <nama>_arsya.wav (digenerate terpisah biar titik potongnya pasti).
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def baca_naskah(md: Path) -> list[dict]:
    teks = md.read_text(encoding="utf-8")
    arsya = re.search(r"\*\*Arsya → `(\w+)`", teks)
    suara_arsya = arsya.group(1) if arsya else "Algenib"
    scene = []
    for blok in re.split(r"\n## ", teks)[1:]:
        kepala = re.match(r"(\d\d) — .*?→ file `([^`]+)`", blok)
        kode = re.search(r"```\n(.*?)\n```", blok, re.S)
        if not (kepala and kode):
            continue
        cust = re.search(r"Customer: \*\*(\w+)\*\*", blok)
        tunggal = re.search(r"suara \*\*(\w+)\*\*", blok)
        scene.append({
            "id": kepala.group(1), "file": kepala.group(2), "teks": kode.group(1),
            "customer": cust.group(1) if cust else None,
            "suara_tunggal": tunggal.group(1) if tunggal else suara_arsya,
            "arsya": suara_arsya,
        })
    return scene


def pecah_dialog(teks: str) -> tuple[str, dict[str, str]]:
    """Pisahkan arahan (baris awal) dari kalimat tiap speaker."""
    arahan, baris = [], {}
    for line in teks.splitlines():
        m = re.match(r"(Customer|Arsya): (.+)", line)
        if m:
            baris[m.group(1)] = m.group(2)
        elif line.strip():
            arahan.append(line.strip())
    return " ".join(arahan), baris


def generate(teks: str, suara: str, model: str, label: str) -> bytes:
    speech = {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": suara}}}
    body = {
        "contents": [{"parts": [{"text": teks}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": speech},
    }
    hasil = subprocess.run(
        ["curl", "-sS", "--fail-with-body", "-X", "POST", API.format(model=model),
         "-H", "Content-Type: application/json", "--data-binary", "@-"],
        input=json.dumps(body).encode(), capture_output=True)
    if hasil.returncode != 0:
        sys.exit(f"{label} gagal: {hasil.stdout.decode()[:800]} {hasil.stderr.decode()}")
    data = json.loads(hasil.stdout)
    try:
        part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
    except (KeyError, IndexError):
        sys.exit(f"{label}: respons tanpa audio: {json.dumps(data)[:800]}")
    return base64.b64decode(part["data"])


def simpan_wav(pcm: bytes, path: Path, rate: int = 24000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("naskah", type=Path)
    ap.add_argument("scene", nargs="*", help="id scene, mis. 00 01 (default semua)")
    ap.add_argument("--model", default="gemini-2.5-flash-preview-tts")
    ap.add_argument("--arsya", help="ganti suara Arsya (default dari naskah)")
    ap.add_argument("--akhiran", default="", help="tambahan nama file, mis. _v2")
    a = ap.parse_args()

    folder = a.naskah.parent / "aset" / "audio"
    for sc in baca_naskah(a.naskah):
        if a.scene and sc["id"] not in a.scene:
            continue
        arsya = a.arsya or sc["arsya"]
        if sc["customer"]:
            arahan, baris = pecah_dialog(sc["teks"])
            tugas = [("customer", sc["customer"], baris["Customer"]),
                     ("arsya", arsya, baris["Arsya"])]
            for peran, suara, kalimat in tugas:
                nama = "Customer" if peran == "customer" else "Arsya"
                prompt = (f"{arahan}\nPerform only {nama}'s line, in {nama}'s tone "
                          f"as described above:\n{kalimat}")
                out = folder / sc["file"].replace(".wav", f"_{peran}{a.akhiran}.wav")
                print(f"  scene {sc['id']} {peran} ({suara}) → {out.name}", flush=True)
                pcm = generate(prompt, suara, a.model, f"Scene {sc['id']} {peran}")
                simpan_wav(pcm, out)
                print(f"    {len(pcm) / 48000:.1f} detik")
        else:
            suara = arsya if sc["suara_tunggal"] == sc["arsya"] else sc["suara_tunggal"]
            out = folder / sc["file"].replace(".wav", f"{a.akhiran}.wav")
            print(f"  scene {sc['id']} ({suara}) → {out.name}", flush=True)
            pcm = generate(sc["teks"], suara, a.model, f"Scene {sc['id']}")
            simpan_wav(pcm, out)
            print(f"    {len(pcm) / 48000:.1f} detik")


if __name__ == "__main__":
    main()
