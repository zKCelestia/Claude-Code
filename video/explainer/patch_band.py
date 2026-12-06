"""Tambal gelang putih yang ikut terhapus: isi convex hull siluet di kotak sekitar gelang.
Pakai: python patch_band.py asli.jpg keluar.png cx,cy[,r] [cx,cy[,r] ...]   (koordinat di skala lebar 1000)"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull
src, dst, boxes = sys.argv[1], sys.argv[2], sys.argv[3:]
tmp = dst + ".full.png"
subprocess.run([sys.executable, __file__.replace("patch_band.py", "cutout_pose.py"), src, tmp], check=True, capture_output=True)
a = np.array(Image.open(tmp)); f = a.shape[1] / 1000
for b in boxes:
    v = [float(x) for x in b.split(",")]; cx, cy = v[0], v[1]; r = v[2] if len(v) > 2 else 60
    x0, x1, y0, y1 = [round(t * f) for t in (cx - r, cx + r, cy - r, cy + r)]
    ys, xs = np.nonzero(a[y0:y1, x0:x1, 3] > 128)
    pts = np.c_[xs + x0, ys + y0]; h = ConvexHull(pts)
    m = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(m).polygon([tuple(map(int, pts[i])) for i in h.vertices], fill=255)
    a[..., 3] = np.maximum(a[..., 3], np.array(m))
o = Image.fromarray(a); o = o.resize((1000, round(o.height * 1000 / o.width)), Image.LANCZOS); o.save(dst, optimize=True)
import os; os.remove(tmp)
