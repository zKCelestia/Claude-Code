#!/usr/bin/env python3
"""Render video POV dari klip Veo (atau, kalau klip belum ada, gambar tokoh cut-out) + audio per kalimat.

Klip dicari di `folder_klip` dengan nama <id>_a_customer.mp4, <id>_b1_arsya.mp4,
<id>_b2_arsya.mp4, <id>_r_customer.mp4 (bisa ditimpa lewat "klip" di scene). b1 dipakai
sampai titik `ganti` (default = awal kalimat skakmat), lalu b2. Suara klip dibuang.

    python3 video/tools/render_pov.py video/barista/adegan.json            # render penuh
    python3 video/tools/render_pov.py video/barista/adegan.json --cek      # contact sheet saja
    python3 video/tools/render_pov.py video/barista/adegan.json --scene 01 # satu scene

Isi tiap scene (adegan.json):
- shot customer (latar kafe depan, customer di balik meja bar, bahu Arsya di depan),
- shot Arsya close-up (latar bar + mesin espresso), lompat-zoom saat kalimat skakmat,
  zoom hentak + guncang + boom tepat di kata makian (timestamp per kata ElevenLabs),
- shot reaksi customer di akhir, lalu layar hitam singkat.
Gerak tokoh di-"stop-motion"-kan (pose diperbarui 12 fps + getar kecil) biar terasa clay.
Audio: buntut kalimat dibuang di `sampai`, jeda panjang dipadatkan, jeda 0.5 s persis
sebelum kalimat skakmat, lalu tempo dinaikkan (`tempo`).
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SR = 48000
FONT_TEBAL = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
KUNING = (255, 212, 0)


# ---------------------------------------------------------------- audio

def baca_wav(path: Path) -> np.ndarray:
    hasil = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR),
                            "-f", "s16le", "-"], capture_output=True, check=True)
    return np.frombuffer(hasil.stdout, np.int16).astype(np.float32) / 32768


def tulis_wav(path: Path, x: np.ndarray) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


class Peta:
    """Peta waktu file asli -> waktu setelah dipotong/dipadatkan."""

    def __init__(self):
        self.seg: list[tuple[float, float, float]] = []  # (awal_asli, akhir_asli, awal_baru)

    def __call__(self, t: float) -> float:
        for a, b, n in self.seg:
            if t <= b:
                return n + max(0.0, t - a)
        a, b, n = self.seg[-1]
        return n + (b - a)


def padatkan(x: np.ndarray, sampai: float | None, skakmat: float | None,
             jeda_skakmat: float) -> tuple[np.ndarray, Peta]:
    if sampai:
        x = x[: int((sampai + 0.06) * SR)].copy()
        f = int(0.04 * SR)
        x[-f:] *= np.linspace(1, 0, f)
    hop = int(0.01 * SR)
    n = len(x) // hop
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    ambang = max(10 ** (-44 / 20), rms.max() * 10 ** (-34 / 20))
    diam = rms < ambang
    # cari run sunyi
    runs, i = [], 0
    while i < n:
        if diam[i]:
            j = i
            while j < n and diam[j]:
                j += 1
            runs.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    total = len(x) / SR
    potong = []  # (awal, akhir) bagian yang dibuang
    for a, b in runs:
        L = b - a
        if a <= 0.0:
            if L > 0.05:
                potong.append((0.0, b - 0.04))
            continue
        if b >= n * 0.01 - 0.001:
            if L > 0.12:
                potong.append((a + 0.10, total))
            continue
        target = None
        if skakmat is not None and skakmat > 0.4 and abs(b - skakmat) < 0.45:
            target = jeda_skakmat
        elif L > 0.30:
            target = 0.20
        if target is not None and L > target:
            buang = L - target
            m = a + target / 2
            potong.append((m, m + buang))
    # susun ulang
    peta, keping, pos, baru = Peta(), [], 0.0, 0.0
    for a, b in potong + [(total, total)]:
        if a > pos:
            keping.append(x[int(pos * SR): int(a * SR)])
            peta.seg.append((pos, a, baru))
            baru += a - pos
        pos = max(pos, b)
    y = np.concatenate(keping) if keping else x
    # sisipkan jeda skakmat kalau sunyi aslinya terlalu pendek
    if skakmat is not None and skakmat > 0.4:
        ts = peta(skakmat)
        idx = int(ts * SR)
        seg = y[max(0, idx - int(0.6 * SR)): idx]
        hop_rms = np.sqrt(np.convolve(seg ** 2, np.ones(hop) / hop, "same")) if len(seg) else seg
        sunyi = 0.0
        for v in hop_rms[::-1]:
            if v < ambang * 1.5:
                sunyi += 1 / SR
            else:
                break
        kurang = jeda_skakmat - sunyi
        if kurang > 0.05:
            y = np.concatenate([y[:idx], np.zeros(int(kurang * SR), np.float32), y[idx:]])
            peta.seg = [(a, b, n + (kurang if a >= skakmat - 0.001 else 0)) for a, b, n in peta.seg]
            # segmen yang memuat skakmat: pecah supaya waktu setelahnya ikut bergeser
            seg2 = []
            for a, b, n0 in peta.seg:
                if a < skakmat < b:
                    seg2.append((a, skakmat, n0))
                    seg2.append((skakmat, b, n0 + (skakmat - a) + kurang))
                else:
                    seg2.append((a, b, n0))
            peta.seg = seg2
    return y.astype(np.float32), peta


def amplop(x: np.ndarray, fps: float) -> np.ndarray:
    hop = int(SR / fps)
    n = max(1, len(x) // hop)
    r = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1))
    r = r / (np.percentile(r, 95) + 1e-6)
    out = np.zeros_like(r)
    v = 0.0
    for i, s in enumerate(np.clip(r, 0, 1.2)):
        v = s if s > v else v * 0.72 + s * 0.28
        out[i] = v
    return out


# ---------------------------------------------------------------- gambar

def cover(img: Image.Image, w: int, h: int, fx: float) -> Image.Image:
    s = max(w / img.width, h / img.height)
    im = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x0 = int((im.width - w) * fx)
    return im.crop((x0, 0, x0 + w, h))


def skala_lebar(img: Image.Image, lebar: int) -> Image.Image:
    s = lebar / img.width
    return img.resize((lebar, int(img.height * s)), Image.LANCZOS)


def bungkus(teks: str, per_baris: int) -> list[str]:
    kata, baris, cur = teks.split(), [], ""
    for k in kata:
        if cur and len(cur) + 1 + len(k) > per_baris:
            baris.append(cur)
            cur = k
        else:
            cur = f"{cur} {k}".strip()
    baris.append(cur)
    return baris


def gambar_teks(teks: str, gaya: str, lebar_maks: int) -> Image.Image:
    """Teks skakmat: putih, garis hitam tebal; bagian setelah koma terakhir kuning."""
    if gaya == "stiker":
        f = ImageFont.truetype(FONT_TEBAL, 86)
        d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        tw = d0.textlength(teks, font=f)
        pad = 34
        im = Image.new("RGBA", (int(tw + pad * 2 + 20), 86 + pad * 2 + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((10, 10, im.width - 10, im.height - 10), 28, fill=KUNING,
                            outline=(20, 20, 20), width=8)
        d.text((im.width / 2, im.height / 2 + 4), teks, font=f, fill=(20, 20, 20), anchor="mm")
        return im.rotate(3, expand=True, resample=Image.BICUBIC)
    besar = 96 if gaya != "penutup" else 88
    f = ImageFont.truetype(FONT_TEBAL, besar)
    if gaya == "penutup" and "?" in teks:
        kepala, sisa = teks.split("?", 1)
        baris = [(kepala + "?", KUNING, 1.35)] + [(b, (255, 255, 255), 1.0)
                                                  for b in bungkus(sisa.strip(), 19)]
    else:
        pisah = teks.rfind(",")
        a, b = (teks[: pisah + 1], teks[pisah + 1:].strip()) if pisah > 0 else ("", teks)
        baris = [(x, (255, 255, 255), 1.0) for x in bungkus(a, 15)] if a else []
        baris += [(x, KUNING, 1.0) for x in bungkus(b, 15)]
    fonts = {s: ImageFont.truetype(FONT_TEBAL, int(besar * s)) for _, _, s in baris}
    tinggi = [int(besar * s * 1.12) for _, _, s in baris]
    H = sum(tinggi) + 60
    im = Image.new("RGBA", (lebar_maks, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 30
    for (t, warna, s), h in zip(baris, tinggi):
        d.text((lebar_maks / 2, y + h / 2), t, font=fonts[s], fill=warna, anchor="mm",
               stroke_width=int(11 * s), stroke_fill=(15, 15, 15))
        y += h
    bayang = Image.new("RGBA", im.size, (0, 0, 0, 0))
    alpha = im.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * 0.55)
    bayang.putalpha(alpha)
    out = Image.new("RGBA", (im.width, im.height + 10), (0, 0, 0, 0))
    out.alpha_composite(bayang, (0, 10))
    out.alpha_composite(im, (0, 0))
    return out.rotate(-2, expand=True, resample=Image.BICUBIC)


def tempel(canvas: Image.Image, im: Image.Image, x: int, y: int) -> None:
    """alpha_composite yang boleh keluar bingkai (koordinat negatif)."""
    x, y = int(x), int(y)
    sx, sy = max(0, -x), max(0, -y)
    if sx >= im.width or sy >= im.height or x >= canvas.width or y >= canvas.height:
        return
    canvas.alpha_composite(im, (x + sx, y + sy), (sx, sy, min(im.width, canvas.width - x),
                                                 min(im.height, canvas.height - y)))


def ease_back(u: float) -> float:
    u = min(max(u, 0.0), 1.0)
    c = 1.9
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def pulsa(t: float, t0: float, naik: float = 0.05, turun: float = 0.4) -> float:
    if t < t0:
        return 0.0
    d = t - t0
    if d < naik:
        return d / naik
    return math.exp(-(d - naik) / (turun / 3))


# ---------------------------------------------------------------- rencana

def rencana(cfg: dict, base: Path) -> tuple[list[dict], np.ndarray, list[tuple]]:
    """Susun timeline (detik pra-tempo), track suara, dan daftar event SFX."""
    fps = cfg["fps"]
    tempo = cfg["tempo"]
    folder = base / "aset" / "audio"
    t, track, sfx, rencana_scene = 0.0, [], [], []

    def taruh(x, mulai):
        track.append((mulai, x))

    for sc in cfg["scene"]:
        S = t
        info = {"sc": sc, "mulai": S}
        sfx.append(("whoosh", S / tempo + 0.0))
        a = sc["arsya"]
        if "customer" in sc:
            c = sc["customer"]
            xc, _ = padatkan(baca_wav(folder / c["file"]), None, None, cfg["jeda_skakmat"])
            taruh(xc, S)
            info["env_c"] = (S, amplop(xc, fps * tempo))
            akhir_c = S + len(xc) / SR
            awal_skak = a.get("skakmat", 1.0) <= 0.4
            A = akhir_c + (cfg["jeda_skakmat"] if awal_skak else cfg["jeda_dialog"])
        else:
            A = S + 0.1
        xa, peta = padatkan(baca_wav(folder / a["file"]), a.get("sampai"), a.get("skakmat"),
                            cfg["jeda_skakmat"])
        taruh(xa, A)
        info["env_a"] = (A, amplop(xa, fps * tempo))
        E = A + len(xa) / SR
        info.update(A=A, E=E)
        info["skakmat"] = A + peta(a["skakmat"]) if "skakmat" in a else None
        g = a.get("ganti", a.get("skakmat"))
        info["ganti"] = A + peta(g) if g is not None else None
        info["punch"] = [A + peta(p) for p in a.get("punch", [])]
        info["punch_kecil"] = [A + peta(p) for p in a.get("punch_kecil", [])]
        if "teks_mulai" in sc:
            tm = sc["teks_mulai"]
            info["teks_mulai"] = S + tm if tm >= 0 else E + tm
        else:
            info["teks_mulai"] = info["skakmat"]
        akhir = E + sc.get("tahan", 0.8)
        info["akhir"] = akhir
        for p in info["punch"]:
            sfx.append(("boom", p / tempo))
        sfx.append(("pop", info["teks_mulai"] / tempo))
        rencana_scene.append(info)
        t = akhir + cfg["hitam"] * tempo
    total_pra = t - cfg["hitam"] * tempo + cfg["hitam_akhir"] * tempo
    suara = np.zeros(int(total_pra * SR) + SR, np.float32)
    for mulai, x in track:
        i = int(mulai * SR)
        suara[i: i + len(x)] += x
    return rencana_scene, suara[: int(total_pra * SR)], sfx


# ---------------------------------------------------------------- render

class Klip:
    """Baca klip video berurutan, sudah di-scale/crop ke ukuran frame, fps proyek.

    get(t) mengembalikan frame pada detik t (waktu nyata dalam klip). Lewat ujung klip,
    frame terakhir ditahan. Hanya boleh maju (render memang berurutan).
    """

    def __init__(self, path: Path, W: int, H: int, fps: int, mulai: float = 0.0):
        self.W, self.H, self.fps = W, H, fps
        vf = (f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop={W}:{H},setsar=1")
        self.proc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-ss", f"{mulai:.3f}", "-i", str(path), "-an", "-vf", vf,
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL)
        self.idx, self.terakhir, self.habis = -1, None, False

    def get(self, t: float) -> Image.Image:
        mau = max(0, int(t * self.fps))
        n = self.W * self.H * 3
        while self.idx < mau and not self.habis:
            buf = self.proc.stdout.read(n)
            if len(buf) < n:
                self.habis = True
                break
            self.terakhir = buf
            self.idx += 1
        if self.terakhir is None:
            return Image.new("RGB", (self.W, self.H))
        return Image.frombuffer("RGB", (self.W, self.H), self.terakhir, "raw", "RGB", 0, 1)


def nama_klip(sc: dict) -> dict:
    """Nama file klip per peran: a (customer), b1/b2 (Arsya), r (reaksi)."""
    if "klip" in sc:
        return sc["klip"]
    i = sc["id"]
    return {"a": f"{i}_a_customer.mp4", "b1": f"{i}_b1_arsya.mp4",
            "b2": f"{i}_b2_arsya.mp4", "r": f"{i}_r_customer.mp4"}


class Pelukis:
    def __init__(self, cfg: dict, base: Path, info: dict):
        self.cfg, self.base, self.info = cfg, base, info
        self.W, self.H = cfg["ukuran"]
        sc = info["sc"]
        W, H = self.W, self.H
        buka = lambda p: Image.open(base / p).convert("RGBA")  # noqa: E731
        bar = Image.open(base / cfg["latar"]["bar"]).convert("RGB")
        self.latar_bar = cover(bar, W, H, sc.get("latar_bar_x", 0.5)).filter(ImageFilter.GaussianBlur(5))
        wajah = buka(cfg["arsya"]["wajah"])
        self.arsya = skala_lebar(wajah, 1200)
        self.arsya_atas = sc.get("arsya_atas", 170)
        self.teks = gambar_teks(sc["teks"], sc.get("gaya_teks", "skakmat"), 1040)
        self.gaya = sc.get("gaya_teks", "skakmat")
        folder_klip = base / cfg.get("folder_klip", "aset/klip")
        self.klip, self._berkas = {}, {}
        for peran, nama in nama_klip(sc).items():
            if nama and (folder_klip / nama).exists():
                self._berkas[peran] = folder_klip / nama
        self.pakai_klip = bool(self._berkas)
        if "customer" in sc:
            c = sc["customer"]
            depan = Image.open(base / cfg["latar"]["depan"]).convert("RGB")
            ld = cover(depan, W, H, c["latar_x"])
            self.latar_depan = ld.filter(ImageFilter.GaussianBlur(4))
            # lapisan meja bar (bagian bawah latar) di depan customer
            self.garis_meja = int(H * 0.715)
            meja = ld.filter(ImageFilter.GaussianBlur(7)).convert("RGBA")
            m = np.zeros((H, W), np.float32)
            m[self.garis_meja:] = 1
            ramp = np.linspace(0, 1, 26)
            m[self.garis_meja - 26: self.garis_meja] = ramp[:, None]
            meja.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
            self.meja = meja
            self.cust = skala_lebar(buka(c["gambar"]), c["lebar"])
            self.cust_atas = c["atas"]
            pg = buka(cfg["arsya"]["punggung"])
            pg = pg.crop((0, 0, pg.width, int(pg.height * 0.42)))
            pg = skala_lebar(pg, 980).filter(ImageFilter.GaussianBlur(9))
            arr = np.asarray(pg).astype(np.float32)
            arr[..., :3] *= 0.72
            self.punggung = Image.fromarray(arr.astype(np.uint8), "RGBA")
            self.antrean = None
            if c.get("antrean"):
                q = skala_lebar(buka(c["antrean"]), 1000).filter(ImageFilter.GaussianBlur(3.5))
                self.antrean = q
        # vinyet + butiran
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        self.vinyet = np.clip(1.0 - 0.38 * np.clip(r - 0.55, 0, 1) ** 1.4, 0, 1)[..., None]
        rng = np.random.default_rng(int(sc["id"]) + 7)
        self.butir = [rng.normal(0, 5.5, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]

    # --- helper
    def env(self, kunci: str, tp: float) -> float:
        if kunci not in self.info:
            return 0.0
        mulai, e = self.info[kunci]
        i = int((tp - mulai) * self.cfg["fps"] * self.cfg["tempo"])
        return float(e[i]) if 0 <= i < len(e) else 0.0

    def tokoh(self, canvas: Image.Image, img: Image.Image, cx: float, atas: float, tp: float,
              bicara: float, seed: int) -> None:
        pose = math.floor(tp * 12)  # stop-motion: pose ganti 12x per detik
        rng = np.random.default_rng(seed * 100003 + pose)
        jx, jy, jr = rng.normal(0, 2.2), rng.normal(0, 1.6), rng.normal(0, 0.25)
        napas = 0.006 * math.sin(pose / 12 * 2 * math.pi / 3.2)
        sy = 1 + napas + 0.022 * bicara
        sx = 1 + napas * 0.5 - 0.006 * bicara
        rot = jr + 1.4 * bicara * math.sin(pose * 1.7)
        w, h = int(img.width * sx), int(img.height * sy)
        im = img.resize((w, h), Image.BILINEAR)
        if abs(rot) > 0.05:
            im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        x = int(cx - im.width / 2 + jx)
        y = int(atas - (h - img.height) - 14 * bicara + jy - (im.height - h) / 2)
        tempel(canvas, im, x, y)

    def kamera(self, canvas: Image.Image, z: float, dx: float, dy: float) -> Image.Image:
        W, H = self.W, self.H
        a = 1 / z
        c = W / 2 - (W / 2 + dx) / z
        f = H / 2 - (H / 2 + dy) / z
        return canvas.transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BILINEAR)

    # --- shot
    def frame_klip(self, peran: str, t_mulai: float, tp: float) -> Image.Image | None:
        """Frame klip `peran` untuk waktu pra-tempo tp; shot dimulai di t_mulai."""
        if peran not in self._berkas:
            return None
        if peran not in self.klip:
            mulai = self.info["sc"].get("klip_mulai", {}).get(peran, 0.0)
            self.klip[peran] = Klip(self._berkas[peran], self.W, self.H, self.cfg["fps"], mulai)
        return self.klip[peran].get((tp - t_mulai) / self.cfg["tempo"]).convert("RGBA")

    def shot_customer(self, tp: float, reaksi: float) -> Image.Image:
        canvas = self.latar_depan.convert("RGBA")
        if self.antrean is not None:
            tempel(canvas, self.antrean, (self.W - self.antrean.width) // 2, 520)
        bicara = 0.0 if reaksi else self.env("env_c", tp)
        self.tokoh(canvas, self.cust, self.W / 2 + 20, self.cust_atas, tp, bicara, 1)
        canvas.alpha_composite(self.meja)
        if not reaksi:
            tempel(canvas, self.punggung, -380, int(self.H * 0.62))
        return canvas

    def shot_arsya(self, tp: float) -> Image.Image:
        canvas = self.latar_bar.convert("RGBA")
        self.tokoh(canvas, self.arsya, self.W / 2, self.arsya_atas, tp, self.env("env_a", tp), 2)
        return canvas

    def frame(self, tp: float) -> np.ndarray:
        info, sc, cfg = self.info, self.info["sc"], self.cfg
        A, E = info["A"], info["E"]
        z, dx, dy, flash = 1.04, 0.0, 0.0, 0.0
        punya_c = "customer" in sc
        G = info.get("ganti")
        if punya_c and tp < A - 0.02:
            img = self.frame_klip("a", info["mulai"], tp) or self.shot_customer(tp, 0)
            u = (tp - info["mulai"]) / max(0.1, A - info["mulai"])
            z = 1.04 + 0.05 * u
        elif punya_c and tp >= E + 0.12 and ("r" in self._berkas or not self.pakai_klip):
            img = self.frame_klip("r", E + 0.12, tp) or self.shot_customer(tp, 1)
            u = (tp - E) / max(0.1, info["akhir"] - E)
            # reaksi: dorong pelan ke muka customer yang kena skakmat
            z = (1.04 + 0.08 * u) if self.pakai_klip else (1.22 + 0.12 * u)
            dy = 0 if self.pakai_klip else -60
        else:
            img = None
            if self.pakai_klip:
                if G is not None and tp >= G - 0.04 and "b2" in self._berkas:
                    img = self.frame_klip("b2", G - 0.04, tp)
                else:
                    img = self.frame_klip("b1", A - 0.1, tp) or self.frame_klip("b2", A - 0.1, tp)
            if img is None:
                img = self.shot_arsya(tp)
            u = (tp - A) / max(0.1, E - A)
            z = 1.04 + 0.05 * u
            if info["skakmat"] is not None and tp >= info["skakmat"] - 0.25:
                # lompat-zoom: masuk ke mode skakmat
                z = (1.12 if self.pakai_klip else 1.17) + 0.03 * (tp - info["skakmat"])
                dy = -40
        for p in info["punch"]:
            k = pulsa(tp, p, 0.05, 0.45)
            if k:
                z += 0.13 * k
                rng = np.random.default_rng(int(tp * 1000))
                dx += rng.normal(0, 24 * k)
                dy += rng.normal(0, 24 * k)
                flash = max(flash, 0.2 * pulsa(tp, p, 0.02, 0.12))
        for p in info["punch_kecil"]:
            k = pulsa(tp, p, 0.05, 0.3)
            z += 0.05 * k
        out = self.kamera(img.convert("RGB"), z, dx, dy)
        a = np.asarray(out).astype(np.float32)
        # warna: hangat dasar + makin sore makin oranye
        senja = sc.get("warna", 0.0)
        if punya_c and sc["customer"].get("senja") and tp < A and not self.pakai_klip:
            senja = 0.05 + 0.6 * min(1.0, max(0.0, (tp - info["mulai"]) / max(0.1, A - info["mulai"])))
        if punya_c and tp >= E + 0.12:
            a = a * 0.92 + a.mean(-1, keepdims=True) * 0.08
        warna = np.array([1.03 + 0.10 * senja, 1.0 - 0.02 * senja, 0.96 - 0.16 * senja], np.float32)
        a = a * warna * self.vinyet
        i = int(tp * cfg["fps"] * cfg["tempo"]) % len(self.butir)
        a += np.repeat(np.repeat(self.butir[i], 2, 0), 2, 1)
        if flash:
            a = a * (1 - flash) + 255 * flash
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        # teks
        tm = info["teks_mulai"]
        if tm is not None and tp >= tm:
            s = 0.25 + 0.75 * ease_back((tp - tm) / 0.24)
            for p in info["punch"]:
                if p >= tm:
                    s += 0.10 * pulsa(tp, p, 0.04, 0.3)
            t = self.teks
            w, h = max(1, int(t.width * s)), max(1, int(t.height * s))
            ts = t.resize((w, h), Image.BILINEAR)
            if self.gaya == "stiker":
                cy = int(self.H * 0.14)
            else:
                cy = int(self.H * 0.70)
            img = img.convert("RGBA")
            tempel(img, ts, (self.W - w) // 2, cy - h // 2)
            img = img.convert("RGB")
        return np.asarray(img)


def render_scene(args) -> str:
    cfg, base, info, i0, i1, out = args
    fps, tempo = cfg["fps"], cfg["tempo"]
    W, H = cfg["ukuran"]
    p = Pelukis(cfg, base, info)
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
         "-pix_fmt", "yuv420p", "-r", str(fps), out], stdin=subprocess.PIPE)
    hitam = np.zeros((H, W, 3), np.uint8).tobytes()
    for fi in range(i0, i1):
        tp = fi / fps * tempo
        if tp >= info["akhir"]:
            enc.stdin.write(hitam)
        else:
            enc.stdin.write(p.frame(tp).tobytes())
    enc.stdin.close()
    enc.wait()
    for k in p.klip.values():
        k.proc.kill()
    return out


def campur_audio(cfg, base, suara, sfx, durasi, tmp: Path) -> Path:
    tempo = cfg["tempo"]
    pra = tmp / "suara_pra.wav"
    tulis_wav(pra, suara)
    cepat = tmp / "suara.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pra), "-af", f"atempo={tempo}",
                    "-ar", str(SR), str(cepat)], check=True)
    v = baca_wav(cepat)
    n = int(durasi * SR)
    mix = np.zeros(n, np.float32)
    mix[: min(n, len(v))] += v[:n]
    for nama, t in sfx:
        f, vol = cfg["sfx"][nama]
        x = baca_wav(base / f) * vol
        i = int(t * SR)
        if 0 <= i < n:
            m = min(n - i, len(x))
            mix[i: i + m] += x[:m]
    f, vol = cfg["sfx"]["ambience"]
    if (base / f).exists():
        amb = baca_wav(base / f)
        reps = n // len(amb) + 1
        amb = np.tile(amb, reps)[:n] * vol
        fade = int(0.6 * SR)
        amb[-fade:] *= np.linspace(1, 0, fade)
        amb[:fade] *= np.linspace(0, 1, fade)
        mix += amb
    raw = tmp / "mix.wav"
    tulis_wav(raw, mix * 0.8)
    akhir = tmp / "mix_norm.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), str(akhir)], check=True)
    return akhir


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("adegan", type=Path)
    ap.add_argument("--cek", action="store_true", help="contact sheet beberapa frame saja")
    ap.add_argument("--scene", nargs="*", help="render scene tertentu saja (tanpa audio)")
    ap.add_argument("-o", "--output", type=Path)
    a = ap.parse_args()
    cfg = json.loads(a.adegan.read_text())
    base = a.adegan.parent
    fps, tempo = cfg["fps"], cfg["tempo"]
    rs, suara, sfx = rencana(cfg, base)
    total_real = len(suara) / SR / tempo
    print(f"durasi: {total_real:.1f} s (pra-tempo {len(suara) / SR:.1f} s)")
    for info in rs:
        sc = info["sc"]
        print(f"  {sc['id']} {sc['nama']:<16} {info['mulai'] / tempo:6.2f} → {info['akhir'] / tempo:6.2f}"
              f"  skakmat={info['skakmat'] and round(info['skakmat'] / tempo, 2)}"
              f"  punch={[round(p / tempo, 2) for p in info['punch']]}")
    tmp = base / "output" / "_kerja"
    tmp.mkdir(parents=True, exist_ok=True)

    if a.cek:
        thumbs = []
        for info in rs:
            p = Pelukis(cfg, base, info)
            titik = [info["mulai"] + 0.5, info["A"] + 0.3]
            if info["skakmat"]:
                titik.append(info["skakmat"] + 0.4)
            titik += [p2 + 0.03 for p2 in info["punch"]] + [info["akhir"] - 0.2]
            for tp in titik:
                thumbs.append(Image.fromarray(p.frame(tp)).resize((270, 480)))
        kol = 8
        sheet = Image.new("RGB", (270 * kol, 480 * math.ceil(len(thumbs) / kol)), (30, 30, 30))
        for i, t in enumerate(thumbs):
            sheet.paste(t, ((i % kol) * 270, (i // kol) * 480))
        out = tmp / "cek.jpg"
        sheet.save(out, quality=85)
        print(out)
        return

    # batas frame tiap scene (scene + layar hitam sesudahnya)
    batas = []
    for k, info in enumerate(rs):
        i0 = round(info["mulai"] / tempo * fps)
        i1 = round(rs[k + 1]["mulai"] / tempo * fps) if k + 1 < len(rs) else round(total_real * fps)
        batas.append((i0, i1))
    tugas = []
    for info, (i0, i1) in zip(rs, batas):
        if a.scene and info["sc"]["id"] not in a.scene:
            continue
        tugas.append((cfg, base, info, i0, i1, str(tmp / f"scene_{info['sc']['id']}.mp4")))
    with ProcessPoolExecutor(max_workers=4) as ex:
        for hasil in ex.map(render_scene, tugas):
            print("  selesai", hasil, flush=True)
    if a.scene:
        return
    daftar = tmp / "daftar.txt"
    daftar.write_text("".join(f"file '{Path(t[5]).name}'\n" for t in tugas))
    video = tmp / "video.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(daftar),
                    "-c", "copy", str(video)], check=True)
    audio = campur_audio(cfg, base, suara, sfx, total_real, tmp)
    out = a.output or (base / cfg["output"])
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(audio), "-map", "0:v",
                    "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", str(out)], check=True)
    print("jadi:", out)


if __name__ == "__main__":
    sys.exit(main())
