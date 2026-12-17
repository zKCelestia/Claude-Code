"""Generator video explainer gaya v3 untuk HyperFrames.

Gaya v3: latar grid terang + partikel, judul raksasa per kata (blur -> tajam, sinkron narasi),
kartu UI bersih yang hidup (chip pop, bar ngisi, angka naik, kursor klik, stempel),
karakter setengah badan di kiri bawah yang gerak (ganti pose, napas, goyang, angguk tiap kata, lompat).

Pakai:
    python video/explainer/build_v3.py video/<proyek>/spec.json
lalu di folder proyek:
    node ../../.claude/skills/hyperframes/scripts/plugin-cli.mjs render --quality looks -o out.mp4

spec.json (path relatif ke folder spec; file disalin ke assets/ proyek):
{
  "style": "v3",
  "audio": "../x/assets/narasi.mp3", "audio_duration": 80.9, "words": "../x/data/whisper.json",
  "handle": "@arsyacassano", "avatar": "../x/assets/avatar.png",
  "poses": {"smug": "../x/assets/pose/smug.png", ...},
  "music": {"src": "../x/assets/music.mp3", "volume": 0.07},
  "accent": {"red": ["dilarang"], "green": ["boleh"], "glow": ["komentar"]},   # kata judul berwarna
  "scenes": [
    {"narration": "teks persis naskah adegan ini",
     "chr": "small" | "big" | "hide",                     # big = karakter ke tengah, tanpa kartu
     "poses": [{"at": "kata", "pose": "smug", "jump": true, "shake": true}],
     "card": {"title": "Judul", "icon": "yt" | "🤖", "sub": "label mono",
              "items": [ ...lihat ITEM di bawah... ]}}
  ]
}
ITEM ("at" = kata/frasa di narasi adegan; kosong = pas kartu masuk):
  {"type":"row","text":"Pakai AI","chip":"✓ Boleh","tone":"g|r|n","at":"..","strike":false}
  {"type":"bar","label":"Progres","pct":62,"at":".."}
  {"type":"stat","value":54,"decimals":0,"prefix":"","suffix":"%","label":"..","at":".."}
  {"type":"gauge","pct":50,"label":"..","chip":"BENAR","tone":"g","at":".."}
  {"type":"toggle","label":"Monetisasi","at":".."}           # kursor klik -> ON
  {"type":"button","text":"Ajukan monetisasi","at":"..","chip":"✕ Ditolak","tone":"r"}
  {"type":"thumbs","n":5,"label":"template · repetitif","chip":"✕ Nggak dibayar","tone":"r","at":".."}
  {"type":"text","text":"keterangan kecil"}
  {"type":"stamp","text":"NGGAK DIBAYAR","at":".."}           # stempel miring di bawah kartu

MODE GABUNGAN ("look": "gabungan", disetujui bos 15 Des 2026; acuan preview-gaya-v3-acuan2-bg-grid.mp4):
  - subtitle kotak seleksi (kata aktif di kotak biru, yang lewat abu/warna aksen, yang belum diucap blur)
    menggantikan judul raksasa. "accent" boleh pakai kelas: red, green, glow, num.
  - label bab mono di kiri atas: adegan dengan "chapter": "judul" -> "// 01 — judul" (nomor otomatis).
  - ilustrasi flat garis tebal per adegan (pengganti kartu):
      "illus": {"html": "<svg ...>", "js": ["tl.from('#a1',{...},@[kata]);", ...],
                "sfx": [["pop2.mp3", "@[kata]+.1", 0.6]]}
    Penanda waktu di js/sfx: @[frasa] = awal frasa di narasi adegan, @0 = awal adegan, @1 = akhir adegan.
    Helper gambar: video/explainer/v3_illus.py. ID elemen harus unik per video.
  - meme reaksi (MATI default sejak 15 Des, bos bilang ganggu; nyalakan hanya dengan spec "meme_card": true): "meme": {"at": "frasa", "top": "TEKS ATAS", "bottom": "TEKS BAWAH", "pose": "kaget", "dur": 2.2}
  - posisi karakter per adegan: "chr_x", "chr_y" (bawaan gabungan: x 0, y 120).
"""
from __future__ import annotations

import html
import json
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build import align, norm, caption_word  # noqa: E402

HERE = Path(__file__).parent
V3 = HERE / "v3_assets"
SFX_DUR = {"whoosh.wav": 0.6, "pop2.mp3": 0.52, "tick.mp3": 0.52, "ding.mp3": 0.52,
           "levelup.mp3": 0.84, "stamp.wav": 0.25, "swish.mp3": 0.52, "scratch2.mp3": 1.04, "hit.mp3": 0.62}
CARD_TOP = 700          # dalam .cw (skala 0.88)
CW = 0.88
CHR_TOP = 1060
JUMPY = {"shock", "kaget", "facepalm", "ngeledek"}


def esc(s: str) -> str:
    return html.escape(s)


def f3(x: float) -> str:
    return f"{x:.3f}"


class Scene:
    def __init__(self, spec: dict, tokens: list[str], times, a: int, b: int):
        self.spec, self.tokens, self.times, self.a, self.b = spec, tokens, times, a, b

    def at(self, phrase: str | None, default: float) -> float:
        if not phrase:
            return default
        p = [norm(x) for x in phrase.split()]
        toks = [norm(t) for t in self.tokens]
        for i in range(self.a, self.b - len(p) + 1):
            if toks[i:i + len(p)] == p:
                return self.times[i][0]
        raise SystemExit(f"cue tidak ketemu di adegan {self.spec['narration'][:40]!r}: {phrase!r}")


def copy_asset(proj: Path, src: str, dst: str) -> str:
    s = (proj / src).resolve()
    d = proj / "assets" / dst
    d.parent.mkdir(parents=True, exist_ok=True)
    if not d.exists() or d.stat().st_mtime < s.stat().st_mtime:
        shutil.copy2(s, d)
    return f"assets/{dst}"


def norm_pose(proj: Path, name: str, src: str) -> str:
    """Semua pose ke kanvas sama 616x1100 (tinggi 1100, tengah) supaya kepala nggak loncat."""
    from PIL import Image
    s = (proj / src).resolve()
    d = proj / "assets" / "pose_v3" / f"{name}.png"
    d.parent.mkdir(parents=True, exist_ok=True)
    if d.exists() and d.stat().st_mtime >= s.stat().st_mtime:
        return f"assets/pose_v3/{name}.png"
    im = Image.open(s).convert("RGBA")
    w = round(im.width * 1100 / im.height)
    im = im.resize((w, 1100), Image.LANCZOS)
    out = Image.new("RGBA", (616, 1100), (0, 0, 0, 0))
    out.paste(im, ((616 - w) // 2, 0), im)
    out.save(d)
    return f"assets/pose_v3/{name}.png"


# ---------- judul per kata ----------

def phrases(tokens, times, accent):
    acc = {norm(w): cls for cls, ws in accent.items() for w in ws}
    out, cur = [], []
    for i, t in enumerate(tokens):
        cur.append(i)
        chars = sum(len(caption_word(tokens[k])) for k in cur)
        end_punct = bool(re.search(r"[.,!?;:]$", t))
        nxt_len = len(caption_word(tokens[i + 1])) if i + 1 < len(tokens) else 0
        if end_punct or len(cur) >= 3 or (len(cur) == 2 and chars + nxt_len > 11):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    html_out, js = [], []
    for pi, idx in enumerate(out):
        words = [caption_word(tokens[k]) for k in idx]
        longest = max(len(w) for w in words)
        total = sum(len(w) for w in words) + len(words) - 1
        size = min(176, int(960 / (max(longest, 3) * 0.60)))
        if total * 0.60 * size > 960 * 2:
            size = int(960 * 2 / (total * 0.60))
        spans = " ".join(f'<span class="w {acc.get(norm(tokens[k]), "")}" id="w{k}">{esc(caption_word(tokens[k]))}</span>'
                         for k in idx)
        html_out.append(f'<div class="ph" id="ph{pi}" style="font-size:{size}px">{spans}</div>')
        for k in idx:
            js.append(f'tl.fromTo("#w{k}",{{opacity:0,filter:"blur(18px)",y:34,scale:1.08}},'
                      f'{{opacity:1,filter:"blur(0px)",y:0,scale:1,duration:0.24,ease:"power3.out"}},{f3(max(0, times[k][0] - 0.04))});')
            if acc.get(norm(tokens[k])) == "glow":
                js.append(f'tl.fromTo("#w{k}",{{textShadow:"0 0 0px rgba(61,220,151,0)"}},{{textShadow:"0 0 46px rgba(61,220,151,.75)",'
                          f'duration:0.5,yoyo:true,repeat:1,ease:"sine.inOut",immediateRender:false}},{f3(times[k][0] + 0.2)});')
        if pi + 1 < len(out):
            t_out = times[out[pi + 1][0]][0] - 0.06
            js.append(f'tl.to("#ph{pi}",{{opacity:0,filter:"blur(16px)",y:-26,duration:0.16,ease:"power2.in"}},{f3(t_out)});')
    return "\n        ".join(html_out), "\n".join(js)


# ---------- mode gabungan: subtitle kotak seleksi ----------

ACC_COL = {"red": "#e5484d", "green": "#0e8a63", "glow": "#0e8a63", "num": "#b06d00"}
CAP_GREY = "#9aa39f"


def group_words(tokens):
    out, cur = [], []
    for i, t in enumerate(tokens):
        cur.append(i)
        chars = sum(len(caption_word(tokens[k])) for k in cur)
        end_punct = bool(re.search(r"[.,!?;:]$", t))
        nxt_len = len(caption_word(tokens[i + 1])) if i + 1 < len(tokens) else 0
        if end_punct or len(cur) >= 4 or chars + nxt_len > 22:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    # satu kata tanpa tanda baca di belakang frasa lain: gabung ke frasa sebelumnya
    res = []
    for grp in out:
        prev_ok = res and not re.search(r"[.!?;:]$", tokens[res[-1][-1]])
        if len(grp) == 1 and prev_ok and sum(len(caption_word(tokens[k])) for k in res[-1] + grp) <= 28:
            res[-1] = res[-1] + grp
        else:
            res.append(grp)
    return res


def captions_select(tokens, times, accent, total):
    acc = {norm(w): ACC_COL[cls] for cls, ws in accent.items() for w in ws}
    groups = group_words(tokens)
    html_out, js = [], []
    for pi, idx in enumerate(groups):
        spans = " ".join(f'<span class="sw" id="c{k}"><span class="sel" id="sl{k}"><i></i><b></b></span>'
                         f'<span class="tx" id="t{k}">{esc(caption_word(tokens[k]))}</span></span>' for k in idx)
        html_out.append(f'<div class="cap" id="cp{pi}">{spans}</div>')
        t_in = max(0.0, times[idx[0]][0] - 0.12)
        js.append(f'tl.fromTo("#cp{pi}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.12}},{f3(t_in)});')
        for k in idx:
            js.append(f'tl.set("#t{k}",{{color:"{CAP_GREY}",filter:"blur(7px)",opacity:.55}},{f3(t_in)});')
        for n, k in enumerate(idx):
            col = acc.get(norm(tokens[k]), "#1f2233")
            on = max(0.0, times[k][0] - 0.03)
            js.append(f'tl.to("#t{k}",{{color:"{col}",filter:"blur(0px)",opacity:1,duration:.14}},{f3(on)});')
            js.append(f'tl.fromTo("#sl{k}",{{opacity:0,scaleX:.6}},{{opacity:1,scaleX:1,duration:.12,ease:"power2.out"}},{f3(on)});')
            if n + 1 < len(idx):
                off = times[idx[n + 1]][0] - 0.03
                js.append(f'tl.to("#t{k}",{{color:"{acc.get(norm(tokens[k]), "#8f8b84")}",duration:.1}},{f3(off)});')
            elif pi + 1 < len(groups):
                off = times[groups[pi + 1][0]][0] - 0.15
            else:
                off = total - 0.3
            js.append(f'tl.to("#sl{k}",{{opacity:0,duration:.08}},{f3(off)});')
        if pi + 1 < len(groups):
            js.append(f'tl.to("#cp{pi}",{{opacity:0,y:-18,duration:.12}},{f3(times[groups[pi + 1][0]][0] - 0.14)});')
    return "\n    ".join(html_out), "\n".join(js)


def chapters(items):
    """items: [(t, teks)] -> label mono yang diketik."""
    h, js = [], []
    for i, (t, txt) in enumerate(items):
        full = f"// {i + 1:02d} — {txt}"
        h.append(f'<div class="chp" id="ch{i}">' + "".join(f'<span id="ch{i}_{j}">{esc(c)}</span>' for j, c in enumerate(full)) + "</div>")
        for j in range(len(full)):
            js.append(f'tl.fromTo("#ch{i}_{j}",{{opacity:0}},{{opacity:1,duration:.01}},{f3(t + .05 + j * .022)});')
        if i + 1 < len(items):
            js.append(f'tl.to("#ch{i}",{{opacity:0,duration:.1}},{f3(items[i + 1][0] - .02)});')
    return "\n    ".join(h), "\n".join(js)


CUE = re.compile(r"@\[([^\]]+)\]|@0|@1")


def cue_sub(text: str, sc: "Scene", t0: float, t1: float) -> str:
    def rep(m):
        if m.group(1):
            return f3(sc.at(m.group(1), t0))
        return f3(t0 if m.group(0) == "@0" else t1)
    return CUE.sub(rep, text)


def cue_num(expr, sc, t0, t1) -> float:
    if isinstance(expr, (int, float)):
        return float(expr)
    e = cue_sub(expr, sc, t0, t1)
    if not re.fullmatch(r"[0-9.+\- ]+", e):
        raise SystemExit(f"waktu sfx tak valid: {expr!r}")
    return float(eval(e))  # hanya angka dan +/-


def illus(sid, sc, t0, t1, sfx):
    il = sc.spec["illus"]
    js = [cue_sub(x, sc, t0, t1) for x in il.get("js", [])]
    for f, t, v in il.get("sfx", []):
        if f not in SFX_DUR:
            raise SystemExit(f"sfx tak dikenal: {f}")
        sfx.append((f, max(0.0, cue_num(t, sc, t0, t1)), v))
    js.append(f'tl.to("#ill{sid}",{{opacity:0,filter:"blur(10px)",duration:.18,ease:"power2.in"}},{f3(t1 - .18)});')
    return f'<div class="ill" id="ill{sid}">{il["html"]}</div>', js


def meme(k, sc, t0, t1, sfx):
    m = sc.spec["meme"]
    t = sc.at(m.get("at"), t0)
    dur = min(float(m.get("dur", 2.2)), max(0.8, t1 - t + 0.6))
    mid = f"mm{k}"
    html_out = (f'<div id="{mid}" class="clip full" data-start="{f3(t)}" data-duration="{f3(dur)}" data-track-index="6" data-layout-allow-overlap style="z-index:60">'
                f'<div class="mmdim" id="{mid}d"></div><div class="meme" id="{mid}c">'
                f'<div class="mimg"><img src="assets/pose_v3/meme{k}.png"></div>'
                f'<div class="mt top">{esc(m["top"])}</div><div class="mt bot">{esc(m["bottom"])}</div></div></div>')
    js = [f'tl.fromTo("#{mid}d",{{opacity:0}},{{opacity:1,duration:.15}},{f3(t)});',
          f'tl.fromTo("#{mid}c",{{scale:.4,rotation:-8,opacity:0}},{{scale:1,rotation:-2,opacity:1,duration:.32,ease:"back.out(1.8)"}},{f3(t)});',
          f'tl.to("#{mid}c",{{scale:.9,opacity:0,duration:.16,ease:"power2.in"}},{f3(t + dur - .18)});',
          f'tl.to("#{mid}d",{{opacity:0,duration:.16}},{f3(t + dur - .18)});']
    sfx.append(("scratch2.mp3", t, 0.55))
    return html_out, js, m["pose"], t


# ---------- kartu ----------

ITEM_H = {"row": 110, "bar": 40, "stat": 200, "gauge": 410, "toggle": 112, "button": 126, "thumbs": 200, "text": 0}


def chip(cid, text, tone, hidden=True):
    if not text:
        return ""
    return f'<span class="chip {tone or "n"}" id="{cid}"{" style=\"opacity:0\"" if hidden else ""}>{esc(text)}</span>'


def card(sid: str, sc: Scene, t0: float, t1: float, sfx: list):
    c = sc.spec["card"]
    body, js = [], []
    h = 88
    icon = c.get("icon")
    ic = '<span class="yt"></span>' if icon == "yt" else (f'<span class="emo">{esc(icon)}</span>' if icon else "")
    if c.get("title"):
        body.append(f'<div class="ttl">{ic}{esc(c["title"])}</div>')
        h += 70
    if c.get("sub"):
        body.append(f'<div class="mono" style="margin-top:12px">{esc(c["sub"])}</div>')
        h += 52
    stamps = []
    first = True
    for j, it in enumerate(c.get("items", [])):
        iid = f"{sid}i{j}"
        kind = it["type"]
        at = sc.at(it.get("at"), t0 + 0.5)
        tone = it.get("tone", "g")
        bt = ' style="border-top:none;margin-top:18px"' if first else ""
        if kind == "row":
            txt = esc(it["text"])
            strike = f'<i class="strk" id="{iid}s"></i>' if it.get("strike") else ""
            body.append(f'<div class="row"{bt}><span class="rt">{txt}{strike}</span>{chip(iid + "c", it.get("chip"), tone)}</div>')
            if it.get("chip"):
                js.append(f'tl.fromTo("#{iid}c",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.4)"}},{f3(at)});')
                sfx.append(("pop2.mp3", at, 0.7))
            if it.get("strike"):
                js.append(f'tl.fromTo("#{iid}s",{{scaleX:0}},{{scaleX:1,duration:.3,ease:"power2.out"}},{f3(at)});')
        elif kind == "bar":
            body.append(f'<div class="mono" style="margin-top:22px">{esc(it.get("label", ""))}</div><div class="bar"><i id="{iid}"></i></div>')
            js.append(f'tl.fromTo("#{iid}",{{scaleX:0}},{{scaleX:{it.get("pct", 100) / 100:.3f},duration:1.0,ease:"power2.inOut"}},{f3(at)});')
            h += 34
        elif kind == "stat":
            dec = int(it.get("decimals", 0))
            body.append(f'<div class="stat"{bt}><div class="sv">{esc(it.get("prefix", ""))}<span id="{iid}">0</span>{esc(it.get("suffix", ""))}</div>'
                        f'<div class="mono">{esc(it.get("label", ""))}</div></div>')
            js.append(f'(()=>{{const o={{v:0}};tl.to(o,{{v:{it["value"]},duration:.8,ease:"power2.out",onUpdate:()=>{{'
                      f'document.getElementById("{iid}").textContent=o.v.toLocaleString("id-ID",{{minimumFractionDigits:{dec},maximumFractionDigits:{dec}}})}}}},{f3(at)})}})();')
            sfx.append(("levelup.mp3", at + 0.1, 0.5))
        elif kind == "gauge":
            body.append(f'<div class="gauge"{bt}><div class="mono">{esc(it.get("label", ""))}</div>'
                        f'<svg width="520" height="290" viewBox="0 0 520 290" style="margin-top:8px">'
                        f'<path d="M40 260 A220 220 0 0 1 480 260" fill="none" stroke="#edf1f0" stroke-width="34" stroke-linecap="round"/>'
                        f'<path id="{iid}a" d="M40 260 A220 220 0 0 1 480 260" fill="none" stroke="#0e8a63" stroke-width="34" stroke-linecap="round" stroke-dasharray="691" stroke-dashoffset="691"/></svg>'
                        f'<div class="gn"><span id="{iid}">0</span>%</div>{chip(iid + "c", it.get("chip"), tone)}</div>')
            pct = it.get("pct", 50)
            js.append(f'tl.to("#{iid}a",{{attr:{{"stroke-dashoffset":{691 * (1 - pct / 100):.1f}}},duration:.75,ease:"power2.out"}},{f3(at)});')
            js.append(f'(()=>{{const o={{v:0}};tl.to(o,{{v:{pct},duration:.75,ease:"power2.out",onUpdate:()=>{{document.getElementById("{iid}").textContent=Math.round(o.v)}}}},{f3(at)})}})();')
            if it.get("chip"):
                js.append(f'tl.fromTo("#{iid}c",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.4)"}},{f3(at + .5)});')
            sfx.append(("levelup.mp3", at + 0.3, 0.55))
        elif kind in ("toggle", "button"):
            cur = (f'<div class="rip" id="{iid}r"></div><svg class="cur" id="{iid}k" viewBox="0 0 64 80">'
                   f'<path d="M6 4 L6 66 L22 52 L33 76 L44 71 L33 48 L54 48 Z" fill="#121614" stroke="#fff" stroke-width="4" stroke-linejoin="round"/></svg>')
            if kind == "toggle":
                body.append(f'<div class="row"{bt}><span style="font-size:40px;font-weight:700">{esc(it["label"])}</span>'
                            f'<div class="tg" id="{iid}"><b id="{iid}b"></b>{cur}</div></div>')
            else:
                body.append(f'<div class="btn" id="{iid}">{esc(it["text"])}{cur}</div>')
                if it.get("chip"):
                    body.append(f'<div style="margin-top:18px;text-align:center">{chip(iid + "c", it["chip"], it.get("tone", "r"))}</div>')
                    h += 64
            ka = max(t0 + 0.4, at - 0.9)
            js.append(f'tl.fromTo("#{iid}k",{{x:440,y:720,opacity:1}},{{immediateRender:false,x:0,y:0,duration:{f3(at - ka)},ease:"power2.inOut"}},{f3(ka)});')
            js.append(f'tl.to("#{iid}k",{{scale:.84,duration:.08,yoyo:true,repeat:1,transformOrigin:"10% 10%"}},{f3(at)});')
            js.append(f'tl.fromTo("#{iid}r",{{scale:.2,opacity:.9}},{{immediateRender:false,scale:1.3,opacity:0,duration:.45,ease:"power2.out"}},{f3(at + .02)});')
            js.append(f'tl.to("#{iid}k",{{x:440,y:520,duration:.6,ease:"power2.in"}},{f3(min(at + .6, t1 - .7))});')
            sfx.append(("tick.mp3", at, 0.9))
            if kind == "toggle":
                js.append(f'tl.to("#{iid}",{{backgroundColor:"#0e8a63",duration:.2}},{f3(at + .04)});')
                js.append(f'tl.to("#{iid}b",{{x:66,duration:.22,ease:"back.out(2)"}},{f3(at + .04)});')
                sfx.append(("ding.mp3", at + 0.08, 0.7))
            else:
                js.append(f'tl.to("#{iid}",{{scale:.96,duration:.08,yoyo:true,repeat:1}},{f3(at)});')
                if it.get("chip"):
                    js.append(f'tl.fromTo("#{iid}c",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.4)"}},{f3(at + .13)});')
                    js.append(f'tl.to("#{iid}c",{{x:-10,duration:.05,yoyo:true,repeat:5}},{f3(at + .45)});')
                    sfx.append(("pop2.mp3", at + 0.13, 0.8))
        elif kind == "thumbs":
            n = int(it.get("n", 5))
            ths = "".join(f'<div class="th" id="{iid}t{k}"><b></b><i></i><u></u></div>' for k in range(n))
            body.append(f'<div style="border-top:1px solid #edf0ef;padding-top:24px;margin-top:4px"><div style="display:flex;gap:16px">{ths}</div>'
                        f'<div style="margin-top:20px;display:flex;justify-content:space-between;align-items:center">'
                        f'<span class="mono">{esc(it.get("label", ""))}</span>{chip(iid + "c", it.get("chip"), it.get("tone", "r"))}</div></div>')
            for k in range(n):
                js.append(f'tl.fromTo("#{iid}t{k}",{{opacity:0,scale:.5,y:20}},{{opacity:1,scale:1,y:0,duration:.22,ease:"back.out(2)"}},{f3(at + k * .17)});')
                if k < 3:
                    sfx.append(("tick.mp3", at + k * .25, 0.55))
            if it.get("chip"):
                ct = at + n * .17 + .25
                js.append(f'tl.fromTo("#{iid}c",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.4)"}},{f3(ct)});')
                sfx.append(("pop2.mp3", ct, 0.75))
        elif kind == "text":
            body.append(f'<div class="small">{esc(it["text"])}</div>')
            h += 24 + 46 * (len(it["text"]) // 40 + 1)
        elif kind == "stamp":
            stamps.append((iid, it["text"], at))
            continue
        else:
            raise SystemExit(f"tipe item tak dikenal: {kind}")
        h += ITEM_H[kind]
        first = False
    # stat berurutan -> sejajar dalam satu baris
    merged, k = [], 0
    while k < len(body):
        if body[k].startswith('<div class="stat"') and k + 1 < len(body) and body[k + 1].startswith('<div class="stat"'):
            grp = []
            while k < len(body) and body[k].startswith('<div class="stat"'):
                grp.append(body[k]); k += 1
            merged.append('<div class="stats">' + "".join(grp) + '</div>')
            h -= ITEM_H["stat"] * (len(grp) - 1) - 30
        else:
            merged.append(body[k]); k += 1
    body = merged
    bottom = CARD_TOP + h
    st_html = ""
    for k, (iid, text, at) in enumerate(stamps):
        top = min(bottom + 24, 1420)
        st_html += f'<div class="stamp" id="{iid}" style="left:{max(100, min(470, 980 - int(len(text) * 37 + 82)))}px;top:{top}px;opacity:0">{esc(text)}</div>'
        js.append(f'tl.fromTo("#{iid}",{{opacity:0,scale:2.2,rotation:-14}},{{opacity:1,scale:1,rotation:-7,duration:.22,ease:"power4.in"}},{f3(at)});')
        js.append(f'tl.to("#cam{sid}",{{x:-8,y:6,duration:.04,yoyo:true,repeat:3}},{f3(at + .22)});')
        sfx.append(("stamp.wav", at + 0.2, 0.9))
    html_out = (f'<div class="card" id="c{sid}" style="top:{CARD_TOP}px">{"".join(body)}</div>{st_html}')
    js.insert(0, f'tl.from("#c{sid}",{{y:140,opacity:0,scale:.94,duration:.5,ease:"power3.out"}},{f3(t0 + .02)});')
    js.append(f'tl.to("#c{sid}",{{opacity:0,filter:"blur(10px)",y:-40,duration:.2,ease:"power2.in"}},{f3(t1 - .2)});')
    sfx.append(("pop2.mp3", t0 + 0.15, 0.6))
    return html_out, js, CW * (bottom + (150 if stamps else 0))


# ---------- karakter ----------

def character(events, words, total, scene_moves):
    names = sorted({p for _, p, _, _ in events})
    imgs = "".join(f'<img id="pz_{p}" src="assets/pose_v3/{p}.png">' for p in names)
    html_out = (f'<div id="chrL" class="clip full" data-start="0" data-duration="{total}" data-track-index="5" data-layout-allow-overlap data-layout-allow-overflow>'
                f'<div id="chr"><div id="chrBreath"><div id="chrSway"><div id="chrTalk"><div id="chrPop">{imgs}</div></div></div></div></div></div>')
    js = ['tl.fromTo("#chr",{y:760},{y:0,duration:.6,ease:"back.out(1.3)"},0.05);',
          f'tl.fromTo("#chrBreath",{{scaleX:1,scaleY:1}},{{scaleX:.992,scaleY:1.018,duration:.8,yoyo:true,repeat:{int(total / .8)},ease:"sine.inOut"}},0);',
          f'tl.fromTo("#chrSway",{{rotation:-1.4}},{{rotation:1.4,duration:1.5,yoyo:true,repeat:{int(total / 1.5)},ease:"sine.inOut"}},0);']
    js += scene_moves
    for s, e in words:
        if s < total - 0.4:
            js.append(f'tl.to("#chrTalk",{{y:-11,duration:.07,ease:"power2.out",overwrite:"auto"}},{f3(s)});')
            js.append(f'tl.to("#chrTalk",{{y:0,duration:.11,ease:"power2.in"}},{f3(s + .07)});')
    prev = None
    for t, p, jump, shake in events:
        if p != prev:
            js.append(f'tl.set("#pz_{p}",{{opacity:1}},{f3(t)});')
            if prev:
                js.append(f'tl.set("#pz_{prev}",{{opacity:0}},{f3(t)});')
                js.append(f'tl.fromTo("#chrPop",{{scaleX:1.07,scaleY:.92}},{{scaleX:1,scaleY:1,duration:.5,ease:"elastic.out(1,0.45)",immediateRender:false}},{f3(t)});')
        if jump:
            js.append(f'tl.to("#chrPop",{{y:-46,duration:.12,ease:"power2.out"}},{f3(t)});')
            js.append(f'tl.to("#chrPop",{{y:0,duration:.22,ease:"bounce.out"}},{f3(t + .12)});')
        if shake:
            js.append(f'tl.to("#chrPop",{{rotation:3,duration:.05,yoyo:true,repeat:5}},{f3(t + .1)});')
        prev = p
    return html_out, "\n".join(js)


def particles(total):
    random.seed(11)
    h, js = [], []
    for i in range(22):
        x, y = random.randint(40, 1040), random.randint(200, 1880)
        s, c = random.choice([8, 10, 12, 14, 18]), random.choice(["m", "m", "g"])
        h.append(f'<i class="pt {c}" id="pt{i}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"></i>')
        dy, dx = random.randint(300, 700), random.randint(-60, 60)
        js.append(f'tl.fromTo("#pt{i}",{{x:0,y:0,opacity:0}},{{x:{dx},y:-{dy},opacity:{random.uniform(.35, .8):.2f},duration:{total},ease:"none"}},0);')
    return "\n      ".join(h), "\n".join(js)


# ---------- utama ----------

def build(spec_path: Path) -> Path:
    spec = json.loads(spec_path.read_text())
    proj = spec_path.parent
    if spec.get("style") != "v3":
        raise SystemExit("spec ini bukan style v3; pakai build.py")
    whisper = json.loads((proj / spec["words"]).read_text())
    audio_dur = float(spec["audio_duration"])
    total = round(audio_dur + 1.6, 2)

    # aset
    (proj / "assets").mkdir(exist_ok=True)
    for f in ("gsap.min.js", "bg.png"):
        shutil.copy2(V3 / f, proj / "assets" / f)
    for sub in ("fonts", "sfx"):
        shutil.copytree(V3 / sub, proj / "assets" / sub, dirs_exist_ok=True)
    vo = copy_asset(proj, spec["audio"], "narasi.mp3")
    av = copy_asset(proj, spec["avatar"], "avatar.png")
    mus = spec.get("music")
    mus_src = copy_asset(proj, mus["src"], "music.mp3") if mus else None
    for name, src in spec["poses"].items():
        norm_pose(proj, name, src)

    # token per adegan + timing
    tokens, ranges = [], []
    for sc in spec["scenes"]:
        t = sc["narration"].split()
        ranges.append((len(tokens), len(tokens) + len(t)))
        tokens += t
    times = align(tokens, whisper)
    scenes = [Scene(s, tokens, times, a, b) for s, (a, b) in zip(spec["scenes"], ranges)]
    starts = [0.0] + [max(0.0, times[a][0] - 0.15) for a, _ in ranges[1:]]
    ends = starts[1:] + [total]

    gab = spec.get("look") == "gabungan"
    sfx: list = []
    scene_html, scene_js, moves, pose_ev, meme_html, chap = [], [], [], [], [], []
    for k, (sc, t0, t1) in enumerate(zip(scenes, starts, ends)):
        sid = f"s{k}"
        mode = sc.spec.get("chr", "small")
        if sc.spec.get("chapter"):
            chap.append((t0, sc.spec["chapter"]))
        if k:
            sfx.append(("whoosh.wav", max(0, t0 - 0.02), 0.4))
        inner, js = "", []
        chr_y = 120 if gab else 0
        if sc.spec.get("illus"):
            ill_html, js = illus(sid, sc, t0, t1, sfx)
            scene_html.append(f'<div id="{sid}" class="clip full" data-start="{f3(t0)}" data-duration="{f3(t1 - t0)}" data-track-index="2">'
                              f'<div class="cam" id="cam{sid}">{ill_html}</div></div>')
        else:
            if sc.spec.get("card") and mode != "big":
                inner, js, bottom = card(sid, sc, t0, t1, sfx)
                chr_y = int(min(max(0, (bottom - 864) * 1.05 + 864 + 20 - CHR_TOP), 480))
            scene_html.append(f'<div id="{sid}" class="clip full" data-start="{f3(t0)}" data-duration="{f3(t1 - t0)}" data-track-index="2">'
                              f'<div class="cam" id="cam{sid}"><div class="cw">{inner}</div></div></div>')
        chr_y = sc.spec.get("chr_y", chr_y)
        # Kartu meme pop-up dimatikan (bos 15 Des: "ganggu"); hanya jalan kalau spec "meme_card": true.
        if sc.spec.get("meme") and spec.get("meme_card") is True:
            mh, mjs, mpose, mt = meme(k, sc, t0, t1, sfx)
            # salinan per meme: img sama dengan pose karakter bikin lint duplicate_media
            shutil.copyfile(proj / "assets" / "pose_v3" / f"{mpose}.png", proj / "assets" / "pose_v3" / f"meme{k}.png")
            meme_html.append(mh)
            js += mjs
        scene_js.append(f'tl.fromTo("#cam{sid}",{{scale:1}},{{scale:1.045,duration:{f3(t1 - t0)},ease:"none"}},{f3(t0)});')
        scene_js += js
        if mode == "big":
            moves.append(f'tl.to("#chr",{{x:272,y:-180,scale:1.15,opacity:1,duration:.45,ease:"power3.out"}},{f3(t0 + .05)});')
        elif mode == "hide":
            moves.append(f'tl.to("#chr",{{x:0,y:900,scale:1,duration:.4,ease:"power3.in"}},{f3(t0 + .05)});')
        else:
            moves.append(f'tl.to("#chr",{{x:{sc.spec.get("chr_x", 0)},y:{chr_y},scale:1,duration:.45,ease:"power3.inOut"}},{f3(t0 + .05)});')
        for p in sc.spec.get("poses", []):
            t = sc.at(p.get("at"), t0) if p.get("at") not in (None, "_start") else t0
            if p["pose"] not in spec["poses"]:
                raise SystemExit(f"pose tak ada di spec.poses: {p['pose']}")
            pose_ev.append((t, p["pose"], p.get("jump", p["pose"] in JUMPY), p.get("shake", False)))
    # klip video asli (mis. rekaman sumber), di atas lapisan adegan, di bawah karakter.
    # spec "videos": [{"id","src","from_scene","to_scene","media_start","box":[x,y,w,h]}]
    for v in spec.get("videos", []):
        vsrc = copy_asset(proj, v["src"], Path(v["src"]).name)
        vs, ve = starts[v["from_scene"]], ends[v.get("to_scene", v["from_scene"])]
        x, y, w, h = v["box"]
        scene_html.append(f'<video id="{v["id"]}" class="clip vclip" src="{vsrc}" muted playsinline data-start="{f3(vs)}" '
                          f'data-duration="{f3(ve - vs)}" data-media-start="{f3(v.get("media_start", 0))}" data-track-index="3" '
                          f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></video>')
        scene_js.append(f'tl.fromTo("#{v["id"]}",{{opacity:0}},{{opacity:1,duration:.25,ease:"power2.out"}},{f3(vs + .05)});')
        scene_js.append(f'tl.to("#{v["id"]}",{{opacity:0,duration:.18,ease:"power2.in"}},{f3(ve - .18)});')
    moves[0] = moves[0].replace(f",{f3(0.05)});", ",0.7);") if "big" not in moves[0] else moves[0]
    pose_ev.sort(key=lambda e: e[0])
    if not pose_ev or pose_ev[0][0] > 0.01:
        pose_ev.insert(0, (0.0, pose_ev[0][1] if pose_ev else next(iter(spec["poses"])), False, False))

    if gab:
        ph_html, ph_js = captions_select(tokens, times, spec.get("accent", {}), total)
        ch_html, ch_js = chapters(chap)
        ph_html = ch_html + "\n    " + ph_html
        ph_js = ch_js + "\n" + ph_js
    else:
        ph_html, ph_js = phrases(tokens, times, spec.get("accent", {}))
    chr_html, chr_js = character(pose_ev, times, total, moves)
    pt_html, pt_js = particles(total)

    vo_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(proj / vo)],
                                  capture_output=True, text=True).stdout.strip() or audio_dur)
    audio = [f'<audio id="vo" src="{vo}" data-start="0" data-duration="{min(audio_dur, vo_len):.2f}" data-track-index="8"></audio>']
    if mus_src:
        audio.append(f'<audio id="bgm" src="{mus_src}" data-start="0" data-duration="{total}" data-volume="{mus.get("volume", 0.07)}" '
                     f'data-fade-in="0.6" data-fade-out="{mus.get("fade_out", 1.5)}" data-track-index="7"></audio>')
    sfx.sort(key=lambda e: e[1])
    for i, (f, s, v) in enumerate(sfx):
        audio.append(f'<audio id="sfx{i}" src="assets/sfx/{f}" data-start="{f3(s)}" data-duration="{SFX_DUR[f]}" data-volume="{v}" data-track-index="{9 + i % 3}"></audio>')

    page = TEMPLATE.format(
        total=total, pts=pt_html, scenes="\n  ".join(scene_html), chr=chr_html + "\n  " + "\n  ".join(meme_html), avatar=av,
        handle=esc(spec.get("handle", "")), heads=ph_html, audio="\n  ".join(audio),
        js="\n".join(["// partikel", pt_js, "// adegan", *scene_js, "// judul", ph_js, "// karakter", chr_js]))
    out = proj / "index.html"
    dup = [k for k, v in __import__("collections").Counter(re.findall(r'id="([^"]+)"', page)).items() if v > 1]
    if dup:  # id ganda bikin tween nyasar (mis. kursi "ch0" vs label bab "ch0")
        raise SystemExit(f"id ganda di index.html: {dup[:10]}")
    out.write_text(page)
    for name, body in (("hyperframes.json", json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                                                        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
                                                        "media": {"autoProxy": True}}, indent=2)),
                       ("meta.json", json.dumps({"id": "", "name": ""})),
                       ("package.json", json.dumps({"name": proj.name, "private": True, "type": "module"}, indent=2)),
                       (".gitignore", "work-*/\n.out_raw.hf-transaction-*/\n.hyperframes/\nout.mp4\nout_raw.mp4\nrender.log\n")):
        if not (proj / name).exists():
            (proj / name).write_text(body)
    print(f"{out} ditulis: {len(scenes)} adegan, {total} dtk, {len(sfx)} sfx, {len(pose_ev)} pose")
    return out


TEMPLATE = """<!doctype html>
<html><head><meta charset="utf-8">
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-500-normal.woff2);font-weight:500}}
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-600-normal.woff2);font-weight:600}}
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-700-normal.woff2);font-weight:700}}
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:"Mono";src:url(assets/fonts/jetbrains-mono-latin-500-normal.woff2);font-weight:500}}
:root{{--ink:#121614;--green:#0e8a63;--mint:#3ddc97;--red:#e5484d}}
*{{box-sizing:border-box;margin:0;padding:0}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#eef2f1;font-family:"Pop",sans-serif;color:var(--ink)}}
.full{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.vclip{{position:absolute;object-fit:cover;border:10px solid #121614;border-radius:30px;background:#121614;box-shadow:0 30px 60px rgba(20,50,40,.22)}}
.pt{{position:absolute;border-radius:2px}} .pt.m{{background:#5fd9a8}} .pt.g{{background:#b9c3c0}}
#hdr{{position:absolute;top:92px;left:0;width:1080px;display:flex;justify-content:center}}
.pill{{display:flex;align-items:center;gap:16px;padding:10px 30px 10px 10px;background:rgba(255,255,255,.78);border:1px solid rgba(0,0,0,.06);border-radius:60px;box-shadow:0 10px 30px rgba(20,40,35,.08);font-weight:600;font-size:30px}}
.pill img{{width:58px;height:58px;border-radius:50%;object-fit:cover}}
#hl{{position:absolute;top:236px;left:60px;width:960px;height:400px}}
.ph{{position:absolute;left:0;top:0;width:960px;text-align:center;font-weight:800;line-height:1.02;letter-spacing:-0.035em}}
.w{{display:inline-block;opacity:0}}
.w.red{{color:var(--red)}} .w.green,.w.glow{{color:var(--green)}}
.cam{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:50% 45%}}
.cw{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform:scale(.88);transform-origin:50% 0}}
.card{{position:absolute;left:90px;width:900px;background:#fff;border-radius:40px;border:1px solid rgba(10,40,30,.07);box-shadow:0 40px 80px rgba(20,50,40,.13),0 4px 14px rgba(20,50,40,.06);padding:44px 48px}}
.mono{{font-family:"Mono",monospace;font-size:32px;letter-spacing:.12em;text-transform:uppercase;color:#7d8a86}}
.ttl{{font-size:44px;font-weight:700;display:flex;align-items:center;gap:20px}}
.emo{{font-size:46px}}
.small{{margin-top:22px;font-size:33px;font-weight:500;color:#66716d;line-height:1.35}}
.chip{{display:inline-flex;align-items:center;gap:10px;padding:8px 22px;border-radius:40px;font-weight:600;font-size:32px;white-space:nowrap}}
.chip.g{{background:#e3f7ee;color:var(--green);border:1px solid #bfe9d6}}
.chip.r{{background:#fde8e8;color:var(--red);border:1px solid #f5c2c2}}
.chip.n{{background:#f1f4f3;color:#55605c}}
.row{{display:flex;justify-content:space-between;align-items:center;gap:20px;padding:26px 0;border-top:1px solid #edf0ef;font-size:36px;font-weight:600}}
.rt{{position:relative}}
.strk{{position:absolute;left:-6px;right:-6px;top:52%;height:7px;border-radius:4px;background:var(--red);transform-origin:0 50%}}
.bar{{height:16px;border-radius:10px;background:#edf1f0;overflow:hidden;margin-top:14px}}
.bar i{{display:block;height:100%;width:100%;background:var(--green);transform-origin:0 50%}}
.stats{{display:flex;gap:28px;margin-top:18px}} .stats .stat{{flex:1;border-top:none;background:#f5f8f7;border-radius:28px;padding:22px 26px}}
.stat{{padding:24px 0 10px;border-top:1px solid #edf0ef}} .stat .sv{{font-size:104px;font-weight:800;letter-spacing:-0.04em;line-height:1.1;white-space:nowrap}} .stat .mono{{margin-top:8px}}
.gauge{{text-align:center;padding-top:20px}} .gauge .gn{{margin-top:-120px;font-weight:800;font-size:96px}}
.btn{{position:relative;margin-top:30px;height:96px;border-radius:24px;background:var(--ink);color:#fff;font-weight:700;font-size:34px;display:flex;align-items:center;justify-content:center}}
.yt{{width:64px;height:46px;border-radius:12px;background:var(--red);display:flex;align-items:center;justify-content:center;flex:none}}
.yt:after{{content:"";border-left:18px solid #fff;border-top:11px solid transparent;border-bottom:11px solid transparent;margin-left:4px}}
.th{{width:136px;height:92px;border-radius:16px;background:linear-gradient(135deg,#7c8784,#a9b3b0);position:relative;overflow:hidden}}
.th b{{position:absolute;left:50%;top:50%;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.85)}}
.th i{{position:absolute;left:12px;bottom:12px;width:70px;height:8px;border-radius:4px;background:rgba(255,255,255,.7)}}
.th u{{position:absolute;left:12px;bottom:26px;width:100px;height:8px;border-radius:4px;background:rgba(255,255,255,.85)}}
.tg{{position:relative;width:150px;height:84px;border-radius:50px;background:#d9dfdd;flex:none}}
.tg b{{position:absolute;top:8px;left:8px;width:68px;height:68px;border-radius:50%;background:#fff;box-shadow:0 4px 10px rgba(0,0,0,.15)}}
.cur{{position:absolute;left:58%;top:40%;width:64px;height:80px;opacity:0;z-index:3}}
.rip{{position:absolute;left:58%;top:40%;width:150px;height:150px;margin:-75px 0 0 -75px;border-radius:50%;border:5px solid var(--mint);opacity:0}}
.stamp{{position:absolute;padding:14px 34px;border:7px solid var(--red);color:var(--red);font-weight:800;font-size:54px;border-radius:18px;background:rgba(255,255,255,.92);letter-spacing:.02em;white-space:nowrap}}
.chp{{position:absolute;left:24px;top:-40px;font-family:"Mono",monospace;font-size:32px;color:#6e695f;letter-spacing:.04em}}
.cap{{position:absolute;left:30px;top:14px;width:900px;text-align:center;font-weight:700;font-size:82px;letter-spacing:-0.03em;line-height:1.16;opacity:0;color:#1f2233}}
.sw{{position:relative;display:inline-block;padding:0 6px}}
.tx{{position:relative;z-index:2}}
.sel{{position:absolute;left:-4px;right:-4px;top:8px;bottom:2px;background:rgba(77,138,240,.16);border:3px solid #4d8af0;border-radius:6px;opacity:0;z-index:1;transform-origin:0 50%}}
.sel i,.sel b{{position:absolute;width:16px;height:16px;border-radius:50%;background:#4d8af0}}
.sel i{{left:-9px;top:-9px}} .sel b{{right:-9px;bottom:-9px}}
.ill{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.ill svg{{position:absolute;overflow:visible}}
.mmdim{{position:absolute;left:0;top:0;width:1080px;height:1920px;background:rgba(20,24,30,.42)}}
.meme{{position:absolute;left:170px;top:430px;width:740px;height:800px;background:#ffe9a8;border:8px solid #1f2233;border-radius:22px;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,.35)}}
.mimg{{position:absolute;left:0;top:0;width:740px;height:800px;overflow:hidden}}
.mimg img{{position:absolute;left:70px;top:70px;width:600px;height:1071px}}
.mt{{position:absolute;left:20px;width:700px;text-align:center;font-weight:800;font-size:66px;line-height:1.05;color:#fff;text-transform:uppercase;letter-spacing:-0.01em;-webkit-text-stroke:12px #111;paint-order:stroke fill}}
.mt.top{{top:26px}} .mt.bot{{bottom:30px}}
#chr{{position:absolute;left:-40px;top:1060px;width:616px;height:1100px;transform-origin:50% 100%}}
#chr div{{position:absolute;left:0;top:0;width:616px;height:1100px;transform-origin:50% 100%}}
#chr img{{position:absolute;left:0;top:0;width:616px;height:1100px;opacity:0}}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
  <img id="bg" class="clip full" src="assets/bg.png" data-start="0" data-duration="{total}" data-track-index="0">
  <div id="pts" class="clip full" data-start="0" data-duration="{total}" data-track-index="1">
      {pts}
  </div>
  {scenes}
  {chr}
  <div id="hdrL" class="clip full" data-start="0" data-duration="{total}" data-track-index="3" data-layout-allow-overlap>
    <div id="hdr"><div class="pill"><img src="{avatar}">{handle}</div></div>
    <div id="hl">
        {heads}
    </div>
  </div>
  {audio}
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{js}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body></html>
"""


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("pakai: python video/explainer/build_v3.py <spec.json>")
    build(Path(sys.argv[1]))
