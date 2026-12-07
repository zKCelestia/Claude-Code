#!/usr/bin/env python3
"""Generate satu gambar lewat Gemini image API, opsional dengan gambar referensi.

Pemakaian:
    python3 video/tools/gemini_image.py OUT.png "prompt" [--ref a.png --ref b.png]
        [--model gemini-3.1-flash-image] [--rasio 9:16]

Gambar referensi dipakai buat menjaga wajah/baju tokoh tetap sama.
Kunci API ditambahkan proxy sesi (header x-goog-api-key).
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import subprocess
import sys
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("prompt")
    ap.add_argument("--ref", type=Path, action="append", default=[])
    ap.add_argument("--model", default="gemini-3.1-flash-image")
    ap.add_argument("--rasio", default="9:16")
    a = ap.parse_args()

    parts = []
    for r in a.ref:
        mime = mimetypes.guess_type(r.name)[0] or "image/png"
        parts.append({"inline_data": {"mime_type": mime,
                                      "data": base64.b64encode(r.read_bytes()).decode()}})
    parts.append({"text": a.prompt})
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE", "TEXT"],
                                 "imageConfig": {"aspectRatio": a.rasio}}}
    hasil = subprocess.run(
        ["curl", "-sS", "-X", "POST", API.format(model=a.model),
         "-H", "Content-Type: application/json", "--data-binary", "@-"],
        input=json.dumps(body).encode(), capture_output=True)
    data = json.loads(hasil.stdout or b"{}")
    if "error" in data or hasil.returncode:
        sys.exit(f"Gagal: {json.dumps(data.get('error', data))[:800]} {hasil.stderr.decode()}")
    for part in data.get("candidates", [{}])[0].get("content", {}).get("parts", []):
        if "inlineData" in part:
            a.out.parent.mkdir(parents=True, exist_ok=True)
            a.out.write_bytes(base64.b64decode(part["inlineData"]["data"]))
            print(f"Tersimpan: {a.out}")
            return
    sys.exit(f"Tidak ada gambar di respons: {json.dumps(data)[:800]}")


if __name__ == "__main__":
    main()
