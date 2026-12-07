#!/usr/bin/env python3
"""Potong latar abu-abu polos dari gambar tokoh (flood-fill dari tepi, alpha halus).

    python3 video/tools/potong_latar.py video/barista/aset/karakter video/barista/aset/potong
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage


def potong(img: Image.Image, grad_max: float = 2.2) -> Image.Image:
    """Latar = area halus, tak berwarna, cukup terang, yang tersambung ke tepi atas/samping.

    Garis tepi tokoh punya gradien tinggi, jadi flood-fill berhenti di sana. Lantai
    (sapuan latar studio) ikut terbuang karena tersambung mulus ke dinding latar.
    """
    rgb = img.convert("RGB")
    a = np.asarray(rgb).astype(np.float32)
    h, w, _ = a.shape
    g = ndimage.gaussian_filter(a.mean(-1), 1.5)
    grad = np.hypot(ndimage.sobel(g, 0), ndimage.sobel(g, 1)) / 8
    sat = a.max(-1) - a.min(-1)
    terang = a.mean(-1)
    mirip = (grad < grad_max) & (sat < 32) & (terang > 120)
    lab, _ = ndimage.label(mirip)
    benih = np.concatenate([lab[0], lab[: h * 2 // 3, 0], lab[: h * 2 // 3, -1]])
    ids = np.unique(benih[benih > 0])
    bg = np.isin(lab, ids)
    bg = ndimage.binary_dilation(bg, iterations=2) & (sat < 40) & (terang > 110) | bg
    fg = ndimage.binary_opening(~bg, iterations=2)
    lab2, n = ndimage.label(fg)
    if n:
        ukuran = ndimage.sum(fg, lab2, range(1, n + 1))
        keep = np.zeros(n + 1, bool)
        keep[1:] = ukuran > ukuran.max() * 0.02
        fg = keep[lab2]
    fg = ndimage.binary_fill_holes(fg)
    m = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4))
    out = img.convert("RGBA")
    out.putalpha(m)
    bbox = m.point(lambda v: 255 if v > 8 else 0).getbbox()
    return out.crop(bbox) if bbox else out


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob("*.png")):
        o = potong(Image.open(f))
        o.save(dst / f.name)
        print(f.name, o.size)
