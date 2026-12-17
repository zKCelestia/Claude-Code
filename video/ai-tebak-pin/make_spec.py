#!/usr/bin/env python3
"""Tulis spec.json video "AI tebak PIN dari video" (gaya v3 gabungan, bg grid, tanpa kartu meme).
Naskah Liz dari postingan IG akademicryptocom 17 Des 2026, angka dicek (lihat SUMBER.md), disetujui bos 17 Des ("Gas narasi").
python3 make_spec.py && python3 ../explainer/build_v3.py spec.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "explainer"))
from v3_illus import (INK, NAVY, PINK, TEAL, MUST, RED, GREEN, CREAM, GREY, BLUE, OL, ol, g, stage, text, mono, tag, pill,  # noqa: E402
                      person, arrow, bubble, pop, rise, draw, shake, count)

POSES = ["dadah2", "facepalm", "kaget", "lirik", "mikir", "ngeledek", "nunjuk", "serius", "shock", "smug", "tunjuk", "what"]
scenes = []
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 80.0


def S(narr, illus_html, js, sfx=(), poses=(), chapter=None, **kw):
    sc = {"narration": narr, "illus": {"html": stage(illus_html), "js": list(js), "sfx": [list(x) for x in sfx]},
          "poses": [{"at": a, "pose": p, **({"shake": True} if sh else {})} for a, p, *rest in poses for sh in [bool(rest)]]}
    if chapter:
        sc["chapter"] = chapter
    sc.update(kw)
    scenes.append(sc)


def src2(a, b):
    return mono(880, 700, a, 24, "#7d7a72", "end") + mono(880, 735, b, 24, "#7d7a72", "end")


def stamp(idn, s, x, y, color=RED, size=54, rot=-8):
    w = int(len(s) * size * 0.66 + 70)
    inner = (f'<rect x="{-w / 2}" y="-46" width="{w}" height="92" rx="14" fill="rgba(255,255,255,.92)" stroke="{color}" stroke-width="8"/>'
             + text(0, size * 0.36, s, size, color, 800))
    return f'<g transform="translate({x},{y}) rotate({rot})"><g id="{idn}">{inner}</g></g>'


def slam(idn, at):
    return f'tl.from("#{idn}",{{scale:2.2,opacity:0,transformOrigin:"50% 50%",duration:.2,ease:"power4.in"}},{at});'


def phone(idn, x, y, s=1.0, cover=True, label=None):
    """HP flat, layar ditutup kotak hitam."""
    inner = (f'<rect x="-110" y="-200" width="220" height="400" rx="34" fill="{INK}" {OL}/>'
             f'<rect x="-94" y="-182" width="188" height="364" rx="22" fill="#cfe4f2"/>'
             f'<rect x="-30" y="-176" width="60" height="16" rx="8" fill="{INK}"/>')
    if cover:
        inner += (f'<rect x="-94" y="-182" width="188" height="364" rx="22" fill="#2b2b33" {ol(4)}/>'
                  + text(0, 10, "?", 120, "#55556a", 800))
    if label:
        inner += text(0, 250, label, 30, INK, 800)
    return g(idn, x, y, inner, s)


def thumb_hand(idn, x, y, s=1.0):
    inner = (f'<path d="M-60 120 Q-70 40 -40 0 L-10 -40 Q10 -66 30 -50 Q44 -36 30 -14 L10 20 Q60 10 80 40 Q96 70 70 120 Z" '
             f'fill="{CREAM}" {OL}/>'
             f'<path d="M-6 -30 Q8 -40 20 -30" fill="none" {ol(4)}/>')
    return g(idn, x, y, inner, s)


def laptop(idn, x, y, s=1.0):
    inner = (f'<rect x="-170" y="-150" width="340" height="220" rx="16" fill="{GREY}" {OL}/>'
             f'<rect x="-150" y="-130" width="300" height="180" rx="8" fill="#e8f1f6" {ol(4)}/>'
             f'<circle cx="0" cy="-140" r="7" fill="{INK}"/>'
             f'<path d="M-210 70 L210 70 L190 100 L-190 100 Z" fill="#c7ccc9" {OL}/>')
    return g(idn, x, y, inner, s)


def clip_tile(idn, x, y, n, ok):
    col = GREEN if ok else RED
    mark = (f'<path d="M-26 2 L-6 22 L28 -18" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
            if ok else f'<path d="M-20 -20 L20 20 M20 -20 L-20 20" stroke="#fff" stroke-width="12" stroke-linecap="round"/>')
    tile = (f'<rect x="-80" y="-110" width="160" height="220" rx="18" fill="#2b2b33" {OL}/>'
            f'<path d="M-18 -46 L22 -20 L-18 6 Z" fill="#fff"/>' + text(0, 70, f"VIDEO {n}", 24, "#d9d3c7", 500, font="Mono"))
    badge = g(f"{idn}b", 0, -110, f'<circle r="40" fill="{col}" {OL}/>' + mark)
    return g(idn, x, y, tile + badge)


# ======================= BAB 1 — lagi viral =======================
S("Tutup layar HP lu, terus ketik PIN di depan kamera.",
  phone("ph1", 640, 330) + thumb_hand("th1", 700, 480, 1.1)
  + g("cam1", 240, 150, f'<rect x="-90" y="-60" width="180" height="120" rx="20" fill="{NAVY}" {OL}/>'
      f'<circle r="38" fill="#fff" {ol(5)}/><circle r="18" fill="{INK}"/><circle cx="56" cy="-34" r="9" fill="{RED}"/>')
  + f'<path id="cl1" d="M330 170 L520 250" stroke="{RED}" stroke-width="6" stroke-dasharray="14 10" fill="none"/>'
  + tag("rec", "● REC", RED, 240, 260, size=26),
  [rise("ph1", "@0+.05", 80), 'tl.from("#th1",{x:120,y:120,opacity:0,duration:.4,ease:"back.out(1.6)"},@[ketik]);',
   'tl.to("#th1",{y:-18,duration:.12,yoyo:true,repeat:7,ease:"sine.inOut"},@[ketik]+.4);',
   pop("cam1", "@[kamera.]"), 'tl.from("#cl1",{opacity:0,duration:.2},@[kamera.]+.2);', pop("rec", "@[kamera.]+.3"),
   'tl.to("#rec",{opacity:.3,duration:.35,yoyo:true,repeat:5},@[kamera.]+.6);'],
  [("swish.mp3", "@0+.05", .5), ("tick.mp3", "@[ketik]+.4", .4), ("tick.mp3", "@[ketik]+.64", .4), ("pop2.mp3", "@[kamera.]", .6)],
  [("_start", "serius"), ("ketik", "nunjuk")], chapter="lagi viral")

S("Kata tes yang lagi viral, AI tetap bisa nebak.",
  phone("ph2", 300, 330, .85)
  + g("bot", 760, 300, f'<rect x="-130" y="-110" width="260" height="210" rx="40" fill="{TEAL}" {OL}/>'
      f'<circle cx="-50" cy="-20" r="26" fill="#fff" {ol(5)}/><circle cx="50" cy="-20" r="26" fill="#fff" {ol(5)}/>'
      f'<circle id="ey1" cx="-44" cy="-20" r="11" fill="{INK}"/><circle id="ey2" cx="56" cy="-20" r="11" fill="{INK}"/>'
      f'<path d="M-50 50 Q0 80 50 50" fill="none" {ol(6)}/><path d="M0 -110 L0 -150" {ol(6)}/><circle cx="0" cy="-160" r="14" fill="{MUST}" {OL}/>'
      + text(0, 160, "AI", 56, INK, 800))
  + bubble("bv", 760, 40, "PIN kamu: ••••", size=40, tail="left")
  + tag("vr", "VIRAL · 4 JUTA+ VIEW DI X", PINK, 540, 650, size=26),
  [rise("ph2", "@0+.05", 60), pop("vr", "@[viral,]"), rise("bot", "@[AI]", 60),
   'tl.to(["#ey1","#ey2"],{x:-14,duration:.3,yoyo:true,repeat:3,ease:"sine.inOut"},@[AI]+.3);',
   pop("bv", "@[nebak.]", origin="20% 100%")],
  [("pop2.mp3", "@[viral,]", .6), ("swish.mp3", "@[AI]", .5), ("ding.mp3", "@[nebak.]", .6)],
  [("_start", "lirik"), ("nebak.", "kaget", 1)])

tiles = "".join(clip_tile(f"vt{i}", 150 + i * 195, 300, i + 1, i != 3) for i in range(5))
S("GPT enam koma tiga Astra dari OpenAI benar di empat dari lima video.",
  pill("gpt", "GPT-6.3 ASTRA", NAVY, 540, 60, 44) + mono(540, 150, "OPENAI · RILIS 11 DES 2026", 26)
  + tiles + text(540, 560, "0/5", 110, GREEN, 800, idn="sc5")
  + src2("ANDROID AUTHORITY", "16 DES 2026"),
  [pop("gpt", "@[GPT]"), 'tl.from("#vt0,#vt1,#vt2,#vt3,#vt4",{y:60,opacity:0,stagger:.08,duration:.35,ease:"back.out(1.6)"},@[OpenAI]);']
  + [pop(f"vt{i}b", f"@[empat]+{k * .18:.2f}") for k, i in enumerate([0, 1, 2, 4])] + [pop("vt3b", "@[lima]")]
  + [count("sc5", "@[empat]", 4, 0, .7, "/5")],
  [("pop2.mp3", "@[GPT]", .6), ("swish.mp3", "@[OpenAI]", .5)] + [("ding.mp3", f"@[empat]+{k * .18:.2f}", .4) for k in range(4)]
  + [("hit.mp3", "@[lima]", .5)],
  [("_start", "serius"), ("empat", "shock", 1)])

# ======================= BAB 2 — tesnya gimana =======================
cal = (f'<rect x="-90" y="-90" width="180" height="180" rx="16" fill="#fff" {OL}/>'
       f'<rect x="-90" y="-90" width="180" height="56" rx="16" fill="{RED}" {OL}/>'
       + text(0, -48, "RABU", 30, "#fff", 800) + text(0, 50, "16", 84, INK, 800) + text(0, 82, "DES 2026", 20, "#6e695f", 500, font="Mono"))
lab = (f'<rect x="-240" y="-120" width="480" height="240" rx="24" fill="{CREAM}" {OL}/>'
       + text(0, -50, "STARTUP AI", 32, "#6e695f", 600, font="Mono", ls=3) + text(0, 30, "Intelligence", 64, NAVY, 800)
       + text(0, 84, "peneliti: John Fish", 30, INK, 600))
S("Yang ngetes startup AI bernama Intelligence, enam belas Desember.",
  g("lab", 380, 260, lab) + g("cal2", 840, 260, cal) + person("jf", 380, 600, NAVY, .9),
  [rise("lab", "@[startup]", 60), rise("jf", "@[Intelligence,]", 40), pop("cal2", "@[enam]")],
  [("swish.mp3", "@[startup]", .5), ("pop2.mp3", "@[Intelligence,]", .5), ("pop2.mp3", "@[enam]", .6)],
  [("_start", "serius"), ("Intelligence,", "nunjuk")], chapter="tesnya gimana")

digs = "".join(g(f"dg{i}", 150 + i * 120, 120, f'<rect x="-50" y="-60" width="100" height="120" rx="16" fill="#fff" {OL}/>'
                 + text(0, 26, "0", 72, INK, 800, idn=f"dv{i}")) for i in range(4))
cams = (arrow("ar1", "M700 140 L700 230", "M680 210 L700 232 L720 210", RED, 8, 100)
        + arrow("ar2", "M540 300 L610 340", "M584 344 L612 342 L600 316", RED, 8, 100)
        + arrow("ar3", "M870 300 L800 340", "M808 316 L798 342 L826 344", RED, 8, 100)
        + text(700, 120, "DEPAN", 28, RED, 800, idn="lD") + text(520, 290, "KIRI", 28, RED, 800, anchor="end", idn="lK") + text(890, 290, "KANAN", 28, RED, 800, anchor="start", idn="lN"))
rnd = "".join(f'(()=>{{const o={{v:0}};tl.to(o,{{v:1,duration:.6,ease:"none",onUpdate:()=>{{document.getElementById("dv{i}").textContent=Math.floor(o.v*37+{i * 3})%10}}}},@[acak,]+{i * .05:.2f})}})();' for i in range(4))
final = "".join(f'tl.set("#dv{i}",{{textContent:"{d}"}},@[acak,]+.7);' for i, d in enumerate("7391"))
S("PIN-nya acak, empat digit, direkam webcam MacBook dari depan, kiri, dan kanan.",
  digs + text(330, 250, "4 DIGIT · ACAK", 32, INK, 800, idn="d4")
  + laptop("mb", 700, 480, .9) + cams + mono(700, 640, "WEBCAM MACBOOK PRO", 26),
  [rise("dg0", "@0+.05", 40), rise("dg1", "@0+.1", 40), rise("dg2", "@0+.15", 40), rise("dg3", "@0+.2", 40), rnd, final,
   pop("d4", "@[empat]"), rise("mb", "@[webcam]", 60),
   draw("ar1", "@[depan,]", .3), draw("ar2", "@[kiri,]", .3), draw("ar3", "@[kanan.]", .3),
   pop("lD", "@[depan,]"), pop("lK", "@[kiri,]"), pop("lN", "@[kanan.]")],
  [("tick.mp3", "@[acak,]", .5), ("tick.mp3", "@[acak,]+.3", .5), ("pop2.mp3", "@[empat]", .5), ("swish.mp3", "@[webcam]", .5),
   ("pop2.mp3", "@[depan,]", .5), ("pop2.mp3", "@[kiri,]", .5), ("pop2.mp3", "@[kanan.]", .5)],
  [("_start", "mikir"), ("webcam", "nunjuk")])

S("Layar ditutup penuh.",
  phone("ph3", 540, 320, 1.0, cover=False)
  + f'<rect id="cv3" x="446" y="138" width="188" height="364" rx="22" fill="#2b2b33" {ol(4)}/>'
  + stamp("lt", "LAYAR DITUTUP", 540, 580, NAVY, 52, rot=-5),
  [rise("ph3", "@0+.05", 60), 'tl.from("#cv3",{scaleY:0,transformOrigin:"50% 0%",duration:.4,ease:"power3.out"},@[ditutup]);',
   slam("lt", "@[penuh.]")],
  [("swish.mp3", "@[ditutup]", .5), ("stamp.wav", "@[penuh.]+.15", .8)],
  [("_start", "serius")])

rows = "".join(g(f"gs{k}", 300 + (k // 5) * 300, 70 + (k % 5) * 92,
                 f'<rect x="-120" y="-36" width="240" height="72" rx="14" fill="#fff" {ol(5)}/>'
                 + text(-80, 12, f"{k + 1}.", 30, "#8a857c", 700) + text(30, 14, "• • • •", 34, INK, 800)) for k in range(10))
S("Tiap video, AI boleh kasih sepuluh tebakan sekaligus, tanpa tahu mana yang benar.",
  mono(450, 10, "10 TEBAKAN · SEKALI JAWAB", 26) + rows
  + g("nf", 860, 300, f'<rect x="-120" y="-120" width="240" height="240" rx="30" fill="{MUST}" {OL}/>' + text(0, 50, "?", 150, INK, 800))
  + text(860, 480, "TANPA", 34, INK, 800) + text(860, 520, "PETUNJUK", 34, INK, 800),
  ['tl.from("#gs0,#gs1,#gs2,#gs3,#gs4,#gs5,#gs6,#gs7,#gs8,#gs9",{x:-40,opacity:0,stagger:.07,duration:.25},@[sepuluh]);',
   pop("nf", "@[tanpa]"), shake("nf", "@[benar.]", 6, 5)],
  [("levelup.mp3", "@[sepuluh]", .5), ("pop2.mp3", "@[tanpa]", .6)],
  [("_start", "mikir"), ("tanpa", "what")])

# ======================= BAB 3 — pembanding =======================
def brow(idn, y, name, col, val_id, sub):
    return (text(330, y + 12, name, 40, INK, 800, anchor="end")
            + f'<rect x="360" y="{y - 40}" width="500" height="80" rx="16" fill="#ece8e0" {OL}/>'
            + f'<rect id="{idn}" x="360" y="{y - 40}" width="{int(500 * sub)}" height="80" rx="16" fill="{col}" {OL}/>'
            + text(940, y + 16, "", 48, col, 800, idn=val_id))


S("Gemini empat Neon cuma kena satu dari lima. Claude Opus lima koma lima nolak ngerjain.",
  mono(540, 60, "PIN BENAR DARI 5 VIDEO", 28)
  + brow("bA", 180, "ASTRA", GREEN, "vA", .8) + brow("bG", 340, "GEMINI", MUST, "vG", .2)
  + text(330, 512, "CLAUDE", 40, INK, 800, anchor="end")
  + f'<rect x="360" y="460" width="500" height="80" rx="16" fill="#ece8e0" {OL}/>'
  + stamp("nl", "NOLAK", 610, 500, RED, 50, rot=-4)
  + src2("ANDROID AUTHORITY", "CYBERNEWS · 16 DES"),
  [rise("bA", "@0+.05", 0), 'tl.set("#vA",{textContent:"4/5"},@0+.05);', pop("vA", "@0+.05"),
   'tl.from("#bG",{scaleX:0,transformOrigin:"0% 50%",duration:.6,ease:"power3.out"},@[satu]);',
   'tl.set("#vG",{textContent:"1/5"},@[satu]);', pop("vG", "@[satu]"), slam("nl", "@[nolak]")],
  [("pop2.mp3", "@0+.05", .5), ("levelup.mp3", "@[satu]", .5), ("stamp.wav", "@[nolak]+.15", .8)],
  [("_start", "serius"), ("satu", "lirik"), ("Claude", "mikir")], chapter="pembanding")

# ======================= BAB 4 — jangan panik dulu =======================
lock = (f'<rect x="-44" y="-10" width="88" height="70" rx="12" fill="{MUST}" {OL}/>'
        f'<path d="M-26 -10 L-26 -34 Q-26 -60 0 -60 Q26 -60 26 -34 L26 -10" fill="none" {ol(8)}/>')
chk = [("vd", "5 VIDEO", "cuma", f'<rect x="-50" y="-36" width="100" height="72" rx="12" fill="#2b2b33" {OL}/><path d="M-12 -18 L20 0 L-12 18 Z" fill="#fff"/>'),
       ("or", "1 ORANG", "orangnya", ""),
       ("pr", "PROMPT DIKUNCI", "prompt-nya", lock)]
ch_html, ch_js, ch_sfx = "", [], []
for k, (idn, lbl, cue, icon) in enumerate(chk):
    y = 120 + k * 170
    ic = person(f"{idn}i", 0, 70, PINK, .55) if idn == "or" else icon
    ch_html += g(f"{idn}r", 540, y, f'<rect x="-380" y="-70" width="760" height="140" rx="24" fill="#fff" {OL}/>'
                 + g(f"{idn}c", -290, 0, ic) + text(-190, 20, lbl, 50, INK, 800, anchor="start"))
    ch_js.append(rise(f"{idn}r", f"@[{cue}]", 40))
    ch_sfx.append(("pop2.mp3", f"@[{cue}]", .5))
S("Tapi tunggu. Videonya cuma lima, orangnya satu, prompt-nya nggak dibuka.",
  pill("tg", "TAPI TUNGGU", RED, 540, -10, 40) + ch_html,
  [pop("tg", "@0+.05")] + ch_js,
  [("hit.mp3", "@0+.05", .5)] + ch_sfx,
  [("_start", "tunjuk"), ("cuma", "serius"), ("prompt-nya", "smug")], chapter="jangan panik dulu")

X0, W = 140, 800
S("Dengan sampel sekecil ini, tingkat keberhasilan aslinya bisa di mana aja, dari dua puluh delapan sampai sembilan puluh sembilan persen.",
  mono(540, 60, "TINGKAT BERHASIL ASLI ASTRA (95%)", 26)
  + f'<rect x="{X0}" y="220" width="{W}" height="90" rx="20" fill="#ece8e0" {OL}/>'
  + f'<rect id="rg" x="{X0 + W * .28}" y="220" width="{W * .71}" height="90" rx="20" fill="{TEAL}" opacity=".85" {OL}/>'
  + text(X0, 370, "0%", 30, "#8a857c", 700) + text(X0 + W, 370, "100%", 30, "#8a857c", 700)
  + text(X0 + W * .28, 190, "28%", 48, TEAL, 800, idn="lo") + text(X0 + W * .99, 190, "99%", 48, TEAL, 800, idn="hi")
  + g("dot", X0 + W * .8, 265, f'<circle r="30" fill="{MUST}" {OL}/>') + text(X0 + W * .8, 440, "4/5 = 80%", 36, INK, 800, idn="d80")
  + stamp("lb2", "LEBAR BANGET", 540, 560, RED, 50, rot=-4)
  + src2("HITUNGAN i10X", "16 DES 2026"),
  [pop("dot", "@[sampel]"), rise("d80", "@[sampel]+.2", 20),
   'tl.from("#rg",{scaleX:0,transformOrigin:"50% 50%",duration:.9,ease:"power2.out"},@[di]);',
   pop("lo", "@[dua]"), pop("hi", "@[sembilan]"), slam("lb2", "@[persen.]")],
  [("pop2.mp3", "@[sampel]", .5), ("swish.mp3", "@[di]", .5), ("pop2.mp3", "@[dua]", .5), ("pop2.mp3", "@[sembilan]", .5),
   ("stamp.wav", "@[persen.]+.15", .8)],
  [("_start", "mikir"), ("dua", "nunjuk"), ("persen.", "ngeledek")])

wave = "".join(f'<rect x="{-90 + k * 30}" y="{-h / 2}" width="16" height="{h}" rx="8" fill="{PINK}"/>' for k, h in enumerate([30, 70, 110, 60, 90, 40, 20]))
ear = (f'<path d="M-40 -80 Q50 -110 60 -10 Q64 50 20 70 Q0 80 -6 110 Q-50 110 -50 60" fill="{CREAM}" {OL}/>'
       f'<path d="M-10 -40 Q30 -50 30 0" fill="none" {ol(5)}/>')
S("Suara ketikan juga ikut terekam, jadi belum jelas AI-nya baca jempol atau dengar bunyi.",
  g("wv", 540, 120, wave) + mono(540, 220, "AUDIO IKUT TEREKAM", 26)
  + g("jp", 0, 0, thumb_hand("th2i", 300, 420, .9) + text(300, 600, "BACA JEMPOL", 36, INK, 800))
  + text(540, 450, "ATAU", 40, "#8a857c", 800, idn="atau")
  + g("ear", 0, 0, g("eari", 790, 420, ear) + text(790, 600, "DENGAR BUNYI", 36, INK, 800)),
  [pop("wv", "@[Suara]"), 'tl.to("#wv",{scaleY:.4,transformOrigin:"50% 50%",duration:.15,yoyo:true,repeat:9},@[Suara]+.3);',
   rise("jp", "@[jempol]", 40), pop("atau", "@[atau]"), rise("ear", "@[dengar]", 40)],
  [("pop2.mp3", "@[Suara]", .5), ("pop2.mp3", "@[jempol]", .5), ("pop2.mp3", "@[dengar]", .5)],
  [("_start", "lirik"), ("belum", "mikir"), ("dengar", "what")])

# ======================= BAB 5 — sepuluh tebakan nggak gratis =======================
delays = ["", "", "", "1m", "5m", "15m", "1j", "3j", "8j"]
tl_html, tl_js = "", []
for k in range(9):
    x = 110 + k * 105
    col = GREEN if k < 3 else (MUST if k < 5 else RED)
    tl_html += g(f"tq{k}", x, 220, f'<circle r="38" fill="{col}" {OL}/>' + text(0, 14, str(k + 1), 38, "#fff" if col != MUST else INK, 800)
                 + (text(0, 96, delays[k], 30, RED, 800) if delays[k] else ""))
tl_js.append('tl.from("#tq0,#tq1,#tq2,#tq3,#tq4,#tq5,#tq6,#tq7,#tq8",{scale:0,opacity:0,stagger:.1,duration:.25,ease:"back.out(2)"},@[salah]);')
tl_js.append('tl.fromTo("#tq3",{scale:1},{scale:1.25,transformOrigin:"50% 50%",duration:.2,yoyo:true,repeat:3},@[disuruh]);')
S("Terus, sepuluh tebakan itu di dunia nyata nggak gratis. Di iPhone, setelah salah empat kali, lu disuruh nunggu.",
  mono(540, 70, "SALAH KE-", 26) + tl_html + text(540, 400, "JEDA SETELAH SALAH", 34, INK, 800, idn="jd")
  + stamp("ng", "NGGAK GRATIS", 540, 540, RED, 54, rot=-5)
  + src2("PANDUAN KEAMANAN", "APPLE"),
  [slam("ng", "@[gratis.]"), 'tl.to("#ng",{opacity:0,duration:.2},@[iPhone,]);'] + tl_js + [pop("jd", "@[disuruh]")],
  [("stamp.wav", "@[gratis.]+.15", .8), ("swish.mp3", "@[iPhone,]", .5), ("tick.mp3", "@[salah]", .5), ("hit.mp3", "@[disuruh]", .5)],
  [("_start", "ngeledek"), ("iPhone,", "serius"), ("nunggu.", "nunjuk")], chapter="sepuluh tebakan nggak gratis")

clock = (f'<circle r="170" fill="#fff" {OL}/>'
         + "".join(f'<path d="M0 -150 L0 -130" {ol(6)} transform="rotate({k * 30})"/>' for k in range(12))
         + f'<path id="hh" d="M0 0 L0 -80" {ol(12)}/><path id="mh" d="M0 0 L0 -130" {ol(8)}/><circle r="12" fill="{INK}"/>')
S("Sebelum tebakan kesepuluh, total nunggunya lebih dari dua belas jam.",
  g("clk", 340, 300, clock) + text(780, 280, "0", 110, RED, 800, idn="hrs") + text(780, 360, "JAM NUNGGU", 36, INK, 800)
  + mono(780, 430, "TOTAL: 12 JAM 21 MENIT", 26)
  + src2("PANDUAN KEAMANAN", "APPLE · TABEL JEDA"),
  [rise("clk", "@0+.05", 60), 'tl.to("#mh",{rotation:360*12,transformOrigin:"0px 0px",duration:2.2,ease:"power2.inOut"},@[total]);',
   'tl.to("#hh",{rotation:360,transformOrigin:"0px 0px",duration:2.2,ease:"power2.inOut"},@[total]);',
   count("hrs", "@[total]", 12, 0, 2.2, "+")],
  [("swish.mp3", "@0+.05", .5), ("scratch2.mp3", "@[total]", .4), ("ding.mp3", "@[jam.]", .6)],
  [("_start", "mikir"), ("dua", "shock", 1)])

# ======================= BAB 6 — terus gimana =======================
S("Jadi ini belum bukti AI bisa bobol HP siapa aja.",
  phone("ph4", 540, 300, .9) + g("sh", 540, 300, f'<path d="M0 -150 L120 -100 L120 10 Q120 110 0 160 Q-120 110 -120 10 L-120 -100 Z" fill="{GREEN}" opacity=".9" {OL}/>'
                                  f'<path d="M-50 10 L-10 50 L60 -30" fill="none" stroke="#fff" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>')
  + stamp("bt", "BELUM TERBUKTI", 540, 580, NAVY, 52, rot=-4),
  [rise("ph4", "@0+.05", 60), pop("sh", "@[belum]"), slam("bt", "@[bukti]")],
  [("pop2.mp3", "@[belum]", .5), ("stamp.wav", "@[bukti]+.15", .8)],
  [("_start", "serius"), ("bobol", "smug")], chapter="terus gimana")

S("Tapi kalau kamera bisa baca jempol, mending siap-siap. PIN enam digit kombinasinya seratus kali lebih banyak.",
  text(280, 110, "4 DIGIT", 44, INK, 800) + text(800, 110, "6 DIGIT", 44, INK, 800)
  + g("k4", 280, 250, f'<rect x="-200" y="-70" width="400" height="140" rx="24" fill="#fff" {OL}/>' + text(0, 26, "0", 72, MUST, 800, idn="n4"))
  + g("k6", 800, 250, f'<rect x="-240" y="-70" width="480" height="140" rx="24" fill="{GREEN}" {OL}/>' + text(0, 26, "0", 72, "#fff", 800, idn="n6"))
  + mono(540, 380, "KOMBINASI", 30) + pill("x100", "×100", RED, 540, 500, 70),
  [rise("k4", "@[siap-siap.]", 40), count("n4", "@[siap-siap.]", 10000, 0, .8),
   rise("k6", "@[enam]", 40), count("n6", "@[enam]", 1000000, 0, 1.2), pop("x100", "@[seratus]")],
  [("swish.mp3", "@[siap-siap.]", .5), ("levelup.mp3", "@[enam]", .5), ("ding.mp3", "@[seratus]", .6)],
  [("_start", "lirik"), ("mending", "nunjuk"), ("seratus", "kaget", 1)])

hand = (f'<path d="M-160 40 Q-170 -60 -90 -90 L120 -100 Q170 -96 166 -60 Q160 -30 120 -30 L40 -26 L170 -10 Q196 10 180 40 Q160 70 40 70 Z" '
        f'fill="{CREAM}" {OL}/>')
S("Dan tutup tangan pas buka HP di tempat umum. Lu masih pakai empat digit?",
  phone("ph5", 420, 270, .8, cover=False) + g("hd", 470, 230, hand)
  + "".join(person(f"pp{k}", 760 + k * 90, 330, [NAVY, TEAL, PINK][k], .75) for k in range(3))
  + g("km", 540, 560, f'<rect x="-330" y="-62" width="660" height="124" rx="62" fill="{GREEN}" {OL}/>' + text(0, 20, "TULIS DI KOMENTAR", 54, "#fff", 800)),
  [rise("ph5", "@0+.05", 40), 'tl.from("#hd",{x:300,opacity:0,duration:.4,ease:"back.out(1.5)"},@[tutup]);',
   rise("pp0", "@[umum.]", 30), rise("pp1", "@[umum.]+.1", 30), rise("pp2", "@[umum.]+.2", 30),
   pop("km", "@[masih]"), 'tl.to("#km",{scale:1.06,transformOrigin:"50% 50%",duration:.3,yoyo:true,repeat:3},@[digit?]);'],
  [("swish.mp3", "@[tutup]", .5), ("pop2.mp3", "@[umum.]", .5), ("ding.mp3", "@[masih]", .7)],
  [("_start", "nunjuk"), ("Lu", "tunjuk"), ("digit?", "dadah2")])

NUM = ["enam", "koma", "tiga", "empat", "lima", "lima.", "belas", "sepuluh", "satu", "dua", "puluh", "delapan", "sembilan",
       "persen.", "kali,", "kesepuluh,", "jam.", "seratus", "digit,", "digit?"]
spec = {
    "style": "v3", "look": "gabungan",
    "audio": "assets/narasi.mp3", "audio_duration": DUR, "words": "data/whisper.json",
    "handle": "@arsyacassano", "avatar": "../yt-ai-monetisasi/assets/avatar.png",
    "poses": {p: f"../yt-ai-monetisasi/assets/pose/{p}.png" for p in POSES},
    "music": {"src": "../yt-ai-monetisasi/assets/music.mp3", "volume": 0.06, "fade_out": 2.0},
    "accent": {"red": ["nolak", "gratis.", "nunggu.", "dibuka."], "green": ["benar"], "num": NUM},
    "scenes": scenes,
}
(HERE / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
print(f"spec.json: {len(scenes)} adegan")
