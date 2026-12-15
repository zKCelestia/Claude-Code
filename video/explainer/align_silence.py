"""Timing per kata tanpa Whisper: jeda (silencedetect) dicocokkan ke tanda baca naskah lewat DP,
lalu kata dibagi rata per suku kata di dalam tiap potongan. Dipakai kalau model Whisper nggak bisa diunduh.
python3 align_silence.py narasi.mp3 narasi.txt out.json"""
import json, re, subprocess, sys

SPOKEN = {"54": "lima puluh empat", "30": "tiga puluh", "86": "delapan puluh enam", "12": "dua belas",
          "366": "tiga ratus enam puluh enam", "2030": "dua ribu tiga puluh", "10,88": "sepuluh koma delapan delapan",
          "AI": "e ai", "4": "empat", "1": "satu", "8": "delapan", "20": "dua puluh",
          "2026": "dua ribu dua puluh enam", "2027": "dua ribu dua puluh tujuh", "YouTube": "yutub",
          "ngaku-ngakunya": "ngaku ngakunya", "AI-nya": "e ai nya", "ASEAN": "a se an", "PDB": "pe de be", "AS": "a es", "SMK": "es em ka", "headline": "hedlain"}

def syl(word):
    w = word.strip(".,?:!")
    w = SPOKEN.get(w, w)
    n = len(re.findall(r"[aiueoy]+", w.lower()))
    return max(1, n)

audio, txt, out = sys.argv[1:4]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio], capture_output=True, text=True).stdout)
log = subprocess.run(["ffmpeg", "-i", audio, "-af", "silencedetect=noise=-38dB:d=0.15", "-f", "null", "-"], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
se = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
sil = [(a, b) for a, b in zip(ss, se)]
# potongan bicara
start = 0.0
segs = []
for a, b in sil:
    if a - start > 0.05:
        segs.append((start, a))
    start = b
if dur - start > 0.15:
    segs.append((start, dur))
words = open(txt).read().split()
# frasa: batas di kata yang diakhiri tanda baca
phr = [[i] for i in range(len(words))]  # tiap kata satu unit; jeda tanpa tanda baca kena penalti
pw = [sum(syl(words[i]) for i in p) for p in phr]
m, n = len(segs), len(phr)
total_syl = sum(pw); total_t = sum(b - a for a, b in segs)
rate = total_t / total_syl
import math
INF = 1e18
# dp[j][k] = biaya: j potongan pertama memakai k frasa pertama
dp = [[INF] * (n + 1) for _ in range(m + 1)]
bk = [[0] * (n + 1) for _ in range(m + 1)]
dp[0][0] = 0
pre = [0]
for x in pw: pre.append(pre[-1] + x)
for j in range(1, m + 1):
    d = segs[j - 1][1] - segs[j - 1][0]
    for k in range(1, n + 1):
        if k < n and words[k - 1][-1] not in ".,?:!" and j < m:
            pen = 0.6
        else:
            pen = 0.0
        for k0 in range(max(0, k - 30), k):
            if dp[j - 1][k0] >= INF: continue
            est = (pre[k] - pre[k0]) * rate
            c = dp[j - 1][k0] + math.log(d / est) ** 2 + pen
            if c < dp[j][k]:
                dp[j][k] = c; bk[j][k] = k0
res = []
k = n
assign = []
for j in range(m, 0, -1):
    k0 = bk[j][k]; assign.append((segs[j - 1], list(range(k0, k)))); k = k0
assign.reverse()
for (a, b), ps in assign:
    idx = [i for p in ps for i in phr[p]]
    ws = [syl(words[i]) for i in idx]
    t = a; per = (b - a) / sum(ws)
    for i, s in zip(idx, ws):
        res.append({"w": words[i], "s": round(t, 3), "e": round(t + s * per, 3)}); t += s * per
    print(f"{a:6.2f}-{b:6.2f}  {' '.join(words[i] for i in idx)}")
json.dump(res, open(out, "w"), ensure_ascii=False, indent=0)
print(len(res), "kata, biaya", round(dp[m][n], 3))
