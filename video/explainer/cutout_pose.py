import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
a = np.asarray(im).astype(float)
a = a[:-6]                                     # buang garis hijau 1-2 px di dasar gambar
H, W, _ = a.shape
edge = np.concatenate([a[:, :12], a[:, -12:]], axis=1)          # latar per baris dari kedua tepi
bgrow = np.median(edge, axis=1)                                  # (H,3)
diff = np.abs(a - bgrow[:, None, :]).max(2)
neutral = (a.max(2) - a.min(2)) < 14
bglike = (diff < 14) & neutral
lab, n = ndi.label(bglike)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border))
fg = ndi.binary_opening(~bg, iterations=1)
fg = ndi.binary_fill_holes(fg)
# sela rambut/tangan yang terkurung: sangat mirip latar (putih mata ~10, jadi aman)
for i in range(1, n + 1):
    if i in border: continue
    m = lab == i
    if m.sum() > 1000 and diff[m].mean() < 7.5 and a[m].std() < 5.5:   # gelang putih bertekstur (std > 6) jangan dihapus
        fg &= ~ndi.binary_dilation(m, iterations=1)
cl, k = ndi.label(fg)
if k > 1:
    sizes = ndi.sum(fg, cl, range(1, k + 1)); fg = cl == (1 + int(np.argmax(sizes)))
alpha = ndi.gaussian_filter(fg.astype(float), 1.0)
alpha = np.clip((alpha - 0.25) / 0.5, 0, 1)
out = np.dstack([a.astype(np.uint8), (alpha * 255).astype(np.uint8)])
Image.fromarray(out, "RGBA").save(dst, optimize=True)
print(dst, out.shape)
