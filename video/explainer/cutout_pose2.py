"""Potong latar abu-abu studio dari foto pose (termasuk sela kaki dan bayangan lantai).

Latar = piksel netral (abu-abu), cukup terang, dan halus (gradien kecil) yang tersambung ke tepi gambar.
Garis tepi karakter (kontras tinggi) jadi pembatas, jadi sol sepatu putih, gelang, dan putih mata aman.
pakai: python3 cutout_pose2.py src.jpg dst.png
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

src, dst = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert("RGB")).astype(float)[:-6]
lum = a.mean(2)
sat = a.max(2) - a.min(2)
H, W = lum.shape
bgrow = np.median(np.concatenate([lum[:, :12], lum[:, -12:]], axis=1), axis=1)[:, None]
blue = ndi.gaussian_filter(a[..., 2] - a[..., 0], 1.5)   # latar studio sedikit kebiruan; gelang/sol putih netral
g = ndi.gaussian_filter(lum, 1.0)
grad = np.hypot(ndi.sobel(g, 0), ndi.sobel(g, 1)) / 8.0
base = (sat < 18) & (lum > 70) & (grad < 6)
# perkiraan puncak kepala dari baris yang punya piksel gelap/berwarna (bukan latar)
obj = (sat >= 18) | (lum < 70)
obj[:, :12] = False; obj[:, -12:] = False
orow = np.where(obj.sum(1) > 4)[0]
orow = orow[orow > int(0.08 * H)]                 # lewati label teks "POSE n" di atas
top = orow[0] if len(orow) else 0
split = top + int(0.66 * (H - top))               # di bawah ini zona kaki: lantai netral, sol putih
rowidx = np.arange(H)[:, None]
passable = base & ((blue > 1.0) | ((rowidx >= split) & (grad < 2.5) & (sat < 12) & (lum < 230)))
lab, n = ndi.label(passable)
edge_ids = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(edge_ids))
pocket = np.zeros_like(bg)
# kantong latar terkurung (sela rambut-leher, sela lengan-badan), hanya di bawah mata
chin = top + int(0.12 * (H - top))
minarea = max(40, int(6e-5 * H * W))
for i in range(1, n + 1):
    if i in edge_ids:
        continue
    m = lab == i
    ys = np.where(m.any(1))[0]
    if ys[0] < chin or ys[-1] >= split or m.sum() < minarea:
        continue
    d = (lum - bgrow)[m].mean()                   # kantong asli: warnanya sama dengan latar di baris itu, rata
    if blue[m].mean() > 3.0 and abs(d) < 12 and lum[m].std() < 5:
        bg |= m
        pocket |= m
bg = ndi.binary_dilation(bg, iterations=1)       # buang pinggiran abu-abu sisa antialias
fg = ndi.binary_opening(~bg, iterations=2)
cl, k = ndi.label(fg)
if k > 1:
    sizes = ndi.sum(fg, cl, range(1, k + 1))
    fg = cl == (1 + int(np.argmax(sizes)))
# lubang kecil di dalam badan (mis. gelang yang ikut kebanjiran) dikembalikan, kecuali kantong latar asli
holes = ndi.binary_fill_holes(fg) & ~fg
hl, hn = ndi.label(holes)
for i in range(1, hn + 1):
    m = hl == i
    if m.sum() < 6e-4 * H * W and (pocket & m).sum() < 0.3 * m.sum():
        fg |= m
alpha = ndi.gaussian_filter(fg.astype(float), 0.9)
alpha = np.clip((alpha - 0.3) / 0.45, 0, 1)
out = np.dstack([a.astype(np.uint8), (alpha * 255).astype(np.uint8)])
Image.fromarray(out, "RGBA").save(dst, optimize=True)
print(dst, out.shape)
