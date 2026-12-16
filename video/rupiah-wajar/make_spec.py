#!/usr/bin/env python3
"""Tulis spec.json video "Rupiah wajarnya Rp16.392?" (gaya v3 gabungan, bg grid).
Naskah Liz dari postingan IG hakimson.id 14 Des 2026, angka dicek (lihat SUMBER.md), disetujui bos 16 Des.
python3 make_spec.py && python3 ../explainer/build_v3.py spec.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "explainer"))
from v3_illus import (INK, NAVY, PINK, TEAL, MUST, RED, GREEN, CREAM, GREY, BLUE, OL, ol, stage, g, text, mono, tag, pill,  # noqa: E402
                      person, arrow, bubble, src_note, pop, rise, draw, shake, count)

POSES = ["dadah2", "facepalm", "kaget", "lirik", "mikir", "ngeledek", "nunjuk", "serius", "shock", "smug", "tunjuk", "what"]
scenes = []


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
    return (f'tl.from("#{idn}",{{scale:2.2,opacity:0,transformOrigin:"50% 50%",duration:.2,ease:"power4.in"}},{at});')


def coin(idn, x, y, r=90, s="Rp", col=MUST):
    inner = (f'<circle r="{r}" fill="{col}" {OL}/><circle r="{r - 18}" fill="none" stroke="{INK}" stroke-width="4" stroke-dasharray="10 10"/>'
             + text(0, r * 0.22, s, int(r * 0.62), INK, 800))
    return g(idn, x, y, inner)


def note(idn, x, y, s, col=GREEN, w=300, h=150):
    """Uang kertas flat."""
    inner = (f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="14" fill="{col}" {OL}/>'
             f'<rect x="{-w / 2 + 18}" y="{-h / 2 + 18}" width="{w - 36}" height="{h - 36}" rx="10" fill="none" stroke="{INK}" stroke-width="4"/>'
             f'<circle cx="0" cy="0" r="{h * 0.26}" fill="{CREAM}" {ol(4)}/>' + text(0, h * 0.1, s, int(h * 0.26), INK, 800))
    return g(idn, x, y, inner)


# ======================= BAB 1 — wajarnya berapa =======================
tagp = (f'<path d="M-260 -120 L180 -120 L280 0 L180 120 L-260 120 Q-280 120 -280 100 L-280 -100 Q-280 -120 -260 -120 Z" fill="{CREAM}" {OL}/>'
        f'<circle cx="200" cy="0" r="18" fill="#fff" {ol(5)}/>'
        + text(-40, -52, "NILAI WAJAR", 34, "#6e695f", 600, font="Mono", ls=3)
        + text(-170, 52, "Rp", 54, INK, 800) + text(10, 56, "0", 92, GREEN, 800, idn="fv"))
S("Hitungan Bloomberg: rupiah wajarnya enam belas ribu tiga ratus sembilan puluh dua per dolar.",
  g("tgp", 560, 260, tagp) + f'<path d="M760 140 C 860 40 900 20 960 10" {ol(6)} fill="none"/>'
  + note("usd", 860, 520, "$1", col="#a8d5a2", w=260, h=130) + text(860, 640, "PER 1 DOLAR AS", 30, INK, 800, idn="pd")
  + tag("bl", "BLOOMBERG · MODEL BEER", NAVY, 540, 40, size=30),
  [pop("bl", "@0+.05"), rise("tgp", "@[rupiah]", 80), count("fv", "@[enam]", 16392, 0, 2.2),
   pop("usd", "@[per]"), rise("pd", "@[dolar.]", 20),
   'tl.to("#tgp",{rotation:-3,transformOrigin:"90% 50%",duration:.8,yoyo:true,repeat:3,ease:"sine.inOut"},@[dolar.]);'],
  [("pop2.mp3", "@0+.05", .5), ("swish.mp3", "@[rupiah]", .5), ("levelup.mp3", "@[enam]", .5), ("pop2.mp3", "@[per]", .6)],
  [("_start", "serius"), ("enam", "nunjuk")], chapter="wajarnya berapa")

hF, hM = 300, round(300 * 18413 / 16392)
cal = (f'<rect x="-90" y="-90" width="180" height="180" rx="16" fill="#fff" {OL}/>'
       f'<rect x="-90" y="-90" width="180" height="56" rx="16" fill="{RED}" {OL}/>'
       + text(0, -48, "SENIN", 30, "#fff", 800) + text(0, 50, "14", 84, INK, 800) + text(0, 82, "DES 2026", 20, "#6e695f", 500, font="Mono"))
S("Kenyataannya? Senin, empat belas Desember, delapan belas ribu empat ratusan.",
  f'<path d="M120 560 L940 560" {ol(6)}/>'
  + f'<rect id="bF" x="190" y="{560 - hF}" width="220" height="{hF}" rx="14" fill="{GREEN}" {OL}/>'
  + f'<rect id="bM" x="560" y="{560 - hM}" width="220" height="{hM}" rx="14" fill="{RED}" {OL}/>'
  + text(300, 610, "WAJAR", 34, INK, 800) + text(670, 610, "PASAR", 34, INK, 800)
  + text(300, 560 - hF - 26, "16.392", 50, GREEN, 800) + text(670, 560 - hM - 26, "0", 50, RED, 800, idn="mv")
  + f'<path id="gapl" d="M190 {560 - hF} L800 {560 - hF}" stroke="{GREEN}" stroke-width="5" stroke-dasharray="14 10" fill="none"/>'
  + g("cal", 930, 170, cal)
  + src2("BLOOMBERG TECHNOZ", "14 DES 2026"),
  [rise("bF", "@0+.05", 40), pop("cal", "@[Senin,]"),
   'tl.from("#bM",{scaleY:0,transformOrigin:"50% 100%",duration:.8,ease:"power3.out"},@[delapan]);',
   count("mv", "@[delapan]", 18413, 0, 1.2), 'tl.from("#gapl",{opacity:0,duration:.3},@[ratusan.]);',
   shake("bM", "@[ratusan.]+.2", 6, 5)],
  [("swish.mp3", "@[Kenyataannya?]", .5), ("pop2.mp3", "@[Senin,]", .6), ("levelup.mp3", "@[delapan]", .5), ("hit.mp3", "@[ratusan.]", .5)],
  [("_start", "lirik"), ("delapan", "kaget", 1)])

# ======================= BAB 2 — undervalued itu apa =======================
mug = (f'<rect x="-90" y="-110" width="180" height="230" rx="18" fill="{MUST}" {OL}/>'
       f'<path d="M90 -60 Q160 -60 160 0 Q160 60 90 60" fill="none" {ol(14)}/>'
       f'<path d="M-100 -110 Q-110 -170 -50 -160 Q-30 -200 20 -175 Q60 -205 90 -160 Q130 -150 100 -110 Z" fill="#fff" {OL}/>'
       f'<path d="M-40 -60 L-40 80 M0 -60 L0 80 M40 -60 L40 80" stroke="#c98a12" stroke-width="8" stroke-linecap="round"/>')
S("Angkanya dari model BEER. Bukan bir,",
  g("beer", 330, 380, text(0, 0, "BEER", 150, INK, 800)) + g("mug", 780, 380, mug)
  + f'<g id="mx"><path d="M650 200 L910 560 M910 200 L650 560" stroke="{RED}" stroke-width="22" stroke-linecap="round"/></g>',
  [pop("beer", "@[BEER.]"), rise("mug", "@[Bukan]", 60), 'tl.from("#mx",{opacity:0,scale:1.6,transformOrigin:"780px 380px",duration:.2,ease:"power4.in"},@[bir,]);'],
  [("pop2.mp3", "@[BEER.]", .6), ("swish.mp3", "@[Bukan]", .5), ("stamp.wav", "@[bir,]+.12", .8)],
  [("_start", "mikir"), ("Bukan", "ngeledek")], chapter="undervalued itu apa")

ac = [("B", "Behavioral", NAVY, "Behavioral"), ("E", "Equilibrium", TEAL, "Equilibrium"), ("E", "Exchange", PINK, "Exchange"), ("R", "Rate", MUST, "Rate,")]
acr = ""
ajs, asfx = [], []
for i, (L, wd, col, cue) in enumerate(ac):
    y = 60 + i * 120
    acr += g(f"ac{i}", 200, y, f'<rect x="-52" y="-52" width="104" height="104" rx="16" fill="{col}" {OL}/>' + text(0, 26, L, 72, "#fff" if col != MUST else INK, 800))
    acr += text(280, y + 16, wd, 50, INK, 800, anchor="start", idn=f"aw{i}")
    ajs += [pop(f"ac{i}", f"@[{cue}]"), f'tl.from("#aw{i}",{{x:-40,opacity:0,duration:.3}},@[{cue}]+.05);']
    asfx.append(("tick.mp3", f"@[{cue}]", .45))
box = (f'<rect x="-210" y="-70" width="420" height="140" rx="20" fill="{CREAM}" {OL}/>'
       + text(0, -14, "FUNDAMENTAL", 34, "#6e695f", 600, font="Mono", ls=2) + text(0, 44, "EKONOMI", 50, INK, 800))
res = f'<rect x="-190" y="-56" width="380" height="112" rx="56" fill="{GREEN}" {OL}/>' + text(0, 18, "NILAI WAJAR", 46, "#fff", 800)
S("tapi Behavioral Equilibrium Exchange Rate, nilai tukar wajar menurut fundamental ekonomi.",
  acr + g("fe", 830, 120, box, .9)
  + arrow("fa", "M830 210 L830 400", "M806 376 L830 402 L854 376", INK, 8, 200) + g("nw", 830, 480, res, .9),
  ajs + [rise("fe", "@[fundamental]", 40), draw("fa", "@[fundamental]+.3", .4), pop("nw", "@[ekonomi.]")],
  asfx + [("pop2.mp3", "@[fundamental]", .5), ("ding.mp3", "@[ekonomi.]", .5)],
  [("_start", "serius"), ("nilai", "nunjuk")])

base = 170
d8, d9 = round(8.4 * 42), round(9.6 * 42)
S("Akhir Oktober, rupiah sembilan koma enam persen di bawah nilai wajarnya, lebih dalam dari Agustus.",
  text(120, base - 120, "NILAI WAJAR", 30, GREEN, 800, anchor="start")
  + f'<path d="M120 {base} L960 {base}" stroke="{GREEN}" stroke-width="8" stroke-dasharray="20 12" stroke-linecap="round"/>'
  + f'<rect id="b8" x="230" y="{base}" width="200" height="{d8}" rx="12" fill="{MUST}" {OL}/>'
  + f'<rect id="b9" x="620" y="{base}" width="200" height="{d9}" rx="12" fill="{RED}" {OL}/>'
  + text(330, base + d8 + 56, "−8,4%", 50, "#b06d00", 800, idn="v8") + text(720, base + d9 + 56, "0", 56, RED, 800, idn="v9")
  + text(330, base - 24, "AGUSTUS", 32, INK, 800) + text(720, base - 24, "29 OKTOBER", 32, INK, 800)
  + tag("ud", "UNDERVALUED", RED, 720, 60, size=30)
  + src2("BLOOMBERG TECHNOZ", "14 DES 2026"),
  ['tl.from("#b9",{scaleY:0,transformOrigin:"50% 0%",duration:.8,ease:"power3.out"},@[sembilan]);',
   count("v9", "@[sembilan]", -9.6, 1, .8, "%"), pop("ud", "@[bawah]"),
   'tl.from("#b8",{scaleY:0,transformOrigin:"50% 0%",duration:.6,ease:"power3.out"},@[lebih]);', rise("v8", "@[Agustus.]", 20)],
  [("levelup.mp3", "@[sembilan]", .5), ("pop2.mp3", "@[bawah]", .6), ("swish.mp3", "@[lebih]", .5)],
  [("_start", "mikir"), ("bawah", "serius"), ("lebih", "nunjuk")])

# ======================= BAB 3 — terburuk sedunia? =======================
globe = (f'<circle r="170" fill="#bfe3f0" {OL}/>'
         f'<path d="M-120 -80 Q-60 -120 -10 -90 Q20 -40 -40 -10 Q-90 10 -110 -30 Z" fill="{GREEN}" {ol(5)}/>'
         f'<path d="M30 20 Q90 -10 130 40 Q120 110 60 120 Q20 80 30 20 Z" fill="{GREEN}" {ol(5)}/>'
         f'<path d="M-170 0 Q0 60 170 0" fill="none" stroke="{INK}" stroke-width="4"/>')
S("Katanya juga, terburuk di dunia. Nah, ini lebay.",
  g("gl", 540, 330, globe) + bubble("kb", 540, 70, "Terburuk di dunia?", size=46)
  + stamp("lb", "LEBAY", 760, 560, RED, 70),
  [rise("gl", "@0+.05", 60), pop("kb", "@[terburuk]", origin="20% 100%"),
   'tl.to("#gl",{rotation:360,transformOrigin:"50% 50%",duration:2.2,ease:"power1.inOut"},@0);', slam("lb", "@[lebay.]")],
  [("pop2.mp3", "@[terburuk]", .6), ("stamp.wav", "@[lebay.]+.15", .8)],
  [("_start", "lirik"), ("Nah,", "ngeledek")], chapter="terburuk sedunia?")


def hbars(rows, pre, cue_first, unit=34, x0=330, y0=130, gap=150):
    h, js, sfx = "", [], []
    for i, (lab, v, col, cue) in enumerate(rows):
        y = y0 + i * gap
        w = int(abs(v) * unit)
        h += (text(x0 - 24, y + 50, lab, 38, INK, 800, anchor="end")
              + f'<rect id="{pre}{i}" x="{x0}" y="{y}" width="{w}" height="76" rx="14" fill="{col}" {OL}/>'
              + text(x0 + w + 20, y + 54, "0", 46, col if col != MUST else "#b06d00", 800, anchor="start", idn=f"{pre}v{i}"))
        js += [f'tl.from("#{pre}{i}",{{scaleX:0,transformOrigin:"0% 50%",duration:.6,ease:"power3.out"}},@[{cue}]);',
               count(f"{pre}v{i}", f"@[{cue}]", v, len(repr(abs(v)).split(".")[1].rstrip("0")) if v != int(v) else 0, .6, "%")]
        sfx.append(("levelup.mp3", f"@[{cue}]", .4))
    return h, js, sfx


ah, ajs, asfx = hbars([("RUPIAH", -9.4, RED, "melemah"), ("PESO FILIPINA", -8.27, MUST, "paling"), ("BAHT", -7.06, TEAL, "parah")], "as", "melemah", unit=52)
S("Sejak awal tahun rupiah melemah hampir sepuluh persen, paling parah di Asia.",
  mono(80, 60, "PELEMAHAN SEJAK AWAL 2026 · ASIA", 26, anchor="start") + ah
  + pill("ja", "#1 DI ASIA", RED, 800, 560, 40) + src2("REUTERS VIA KONTAN", "9 DES 2026"),
  ajs + [pop("ja", "@[paling]+.3")],
  asfx + [("ding.mp3", "@[paling]+.3", .6)],
  [("_start", "serius"), ("paling", "nunjuk")])

wh, wjs, wsfx = hbars([("LIRA TURKI", -18, RED, "lira"), ("POUND MESIR", -13, MUST, "anjlok"), ("RUPIAH", -10.31, NAVY, "persen.")], "wd", "lira", unit=26, x0=380)
S("Tapi lira Turki anjlok delapan belas persen.",
  mono(80, 60, "PELEMAHAN SEJAK AWAL 2026 · DUNIA", 26, anchor="start") + wh
  + src2("KATADATA", "2 DES 2026"),
  wjs + [shake("wd0", "@[delapan]", 6, 5)],
  wsfx,
  [("_start", "smug"), ("anjlok", "kaget", 1)])

podium = (f'<rect x="-330" y="0" width="300" height="220" rx="10" fill="{MUST}" {OL}/>'
          f'<rect x="30" y="60" width="300" height="160" rx="10" fill="#d9d3c7" {OL}/>'
          + text(-180, 140, "ASIA", 54, INK, 800) + text(180, 170, "DUNIA", 54, "#8a857c", 800))
cup = (f'<path d="M-70 -110 L70 -110 L60 -20 Q50 30 0 36 Q-50 30 -60 -20 Z" fill="{MUST}" {OL}/>'
       f'<path d="M-66 -90 Q-120 -90 -110 -40 Q-100 -10 -60 -16 M66 -90 Q120 -90 110 -40 Q100 -10 60 -16" fill="none" {ol(8)}/>'
       f'<rect x="-14" y="36" width="28" height="34" fill="{MUST}" {ol(5)}/><rect x="-50" y="70" width="100" height="26" rx="6" fill="{INK}"/>'
       + text(0, -50, "IDR", 34, INK, 800))
S("Juara Asia, bukan juara dunia. Tetap bukan prestasi.",
  g("pd2", 560, 380, podium) + g("cup", 380, 270, cup)
  + g("nx", 740, 350, f'<path d="M-50 -50 L50 50 M50 -50 L-50 50" stroke="{RED}" stroke-width="18" stroke-linecap="round"/>')
  + stamp("bp", "BUKAN PRESTASI", 560, 120, RED, 56, rot=-5),
  [rise("pd2", "@0+.05", 60), pop("cup", "@[Juara]", origin="50% 100%"), pop("nx", "@[dunia.]"), slam("bp", "@[prestasi.]")],
  [("levelup.mp3", "@[Juara]", .5), ("hit.mp3", "@[dunia.]", .5), ("stamp.wav", "@[prestasi.]+.15", .8)],
  [("_start", "ngeledek"), ("Tetap", "facepalm")])

# ======================= BAB 4 — kenapa pasar nggak percaya =======================
label = (f'<path d="M-170 -80 L120 -80 L190 0 L120 80 L-170 80 Z" fill="{CREAM}" {OL}/>'
         f'<circle cx="130" cy="0" r="14" fill="#fff" {ol(5)}/>' + text(-30, 22, "MURAH", 62, GREEN, 800))
btn = (f'<rect x="-150" y="-60" width="300" height="120" rx="30" fill="{RED}" {OL}/>' + text(0, 22, "JUAL", 64, "#fff", 800))
S("Kalau kata model kemurahan, kenapa pasar tetap jual?",
  g("lbl", 300, 220, label) + mono(300, 360, "KATA MODEL", 28)
  + "".join(person(f"tr{i}", 650 + i * 120, 500, [NAVY, TEAL, PINK][i], .9) for i in range(3))
  + g("jb", 770, 160, btn) + text(540, 640, "?", 120, RED, 800, idn="qq"),
  [pop("lbl", "@[model]"), rise("tr0", "@[pasar]", 40), rise("tr1", "@[pasar]+.1", 40), rise("tr2", "@[pasar]+.2", 40),
   pop("jb", "@[jual?]"), 'tl.to("#jb",{scale:.9,transformOrigin:"50% 50%",duration:.1,yoyo:true,repeat:3},@[jual?]+.35);', pop("qq", "@[kenapa]")],
  [("pop2.mp3", "@[model]", .6), ("pop2.mp3", "@[jual?]", .6)],
  [("_start", "mikir"), ("kenapa", "what")], chapter="kenapa pasar nggak percaya")

segs = 5
meter = "".join(f'<rect id="kp{k}" x="{-260 + k * 106}" y="-50" width="94" height="100" rx="12" fill="{[RED, MUST, MUST, GREEN, GREEN][k]}" {OL}/>' for k in range(segs))
S("Karena kurs itu soal kepercayaan.",
  g("kpm", 540, 330, f'<rect x="-290" y="-80" width="580" height="160" rx="24" fill="#fff" {OL}/>' + meter)
  + text(540, 180, "KEPERCAYAAN", 64, INK, 800, idn="kpt")
  + g("kb2", 540, 560, coin("kc", 0, 0, 80)),
  [rise("kpt", "@0+.05", 30), pop("kpm", "@[kurs]")]
  + [f'tl.to("#kp{k}",{{opacity:.15,duration:.15}},@[kepercayaan.]+{(segs - 1 - k) * .14:.2f});' for k in range(1, segs)]
  + ['tl.to("#kb2",{y:60,rotation:-20,duration:.6,ease:"power2.in"},@[kepercayaan.]+.5);'],
  [("pop2.mp3", "@[kurs]", .5), ("tick.mp3", "@[kepercayaan.]", .5), ("tick.mp3", "@[kepercayaan.]+.28", .5), ("hit.mp3", "@[kepercayaan.]+.9", .5)],
  [("_start", "serius"), ("kepercayaan.", "nunjuk")])

r1 = (text(0, 0, "BELANJA NEGARA", 34, INK, 800, anchor="start")
      + f'<rect x="0" y="20" width="560" height="60" rx="12" fill="#ece8e0"/><rect id="r1b" x="0" y="20" width="482" height="60" rx="12" fill="{NAVY}" {OL}/>'
      + f'<rect id="r1c" x="482" y="20" width="78" height="60" rx="12" fill="{RED}" {OL}/>' + text(580, 64, "+16,2%", 44, RED, 800, anchor="start", idn="r1v"))
r2 = (text(0, 0, "PAJAK VS TARGET", 34, INK, 800, anchor="start")
      + f'<rect x="0" y="20" width="560" height="60" rx="12" fill="#ece8e0"/><rect id="r2b" x="0" y="20" width="{int(560 * 2310.8 / 2357)}" height="60" rx="12" fill="{MUST}" {OL}/>'
      + f'<path d="M560 6 L560 94" stroke="{RED}" stroke-width="8" stroke-dasharray="10 8"/>' + text(580, 64, "MELESET", 40, RED, 800, anchor="start", idn="r2v"))
r3 = (text(0, 0, "PREMI RISIKO UTANG (CDS 5TH)", 34, INK, 800, anchor="start")
      + f'<rect x="0" y="20" width="560" height="60" rx="12" fill="#ece8e0"/><rect id="r3b" x="0" y="20" width="520" height="60" rx="12" fill="{PINK}" {OL}/>'
      + text(580, 64, "109,39", 44, PINK, 800, anchor="start", idn="r3v"))
S("Belanja negara naik enam belas persen, pajak diperkirakan meleset dari target, dan premi risiko utang kita tertinggi sejak April tahun lalu.",
  g("r1", 90, 80, r1) + g("r2", 90, 270, r2) + g("r3", 90, 460, r3)
  + tag("tg", "TERTINGGI SEJAK APR 2025", PINK, 700, 620, size=26)
  + src2("BLOOMBERG TECHNOZ", "14 DES 2026"),
  [rise("r1", "@[Belanja]", 30), 'tl.from("#r1c",{scaleX:0,transformOrigin:"0% 50%",duration:.5},@[enam]);', pop("r1v", "@[enam]"),
   rise("r2", "@[pajak]", 30), 'tl.from("#r2b",{scaleX:0,transformOrigin:"0% 50%",duration:.9,ease:"power2.out"},@[pajak]+.1);',
   pop("r2v", "@[meleset]"), shake("r2v", "@[meleset]+.3", 5, 5),
   rise("r3", "@[premi]", 30), 'tl.from("#r3b",{scaleX:0,transformOrigin:"0% 50%",duration:.9,ease:"power2.out"},@[premi]+.1);',
   pop("r3v", "@[tertinggi]"), pop("tg", "@[April]")],
  [("pop2.mp3", "@[enam]", .5), ("hit.mp3", "@[meleset]", .5), ("levelup.mp3", "@[premi]", .4), ("pop2.mp3", "@[April]", .6)],
  [("_start", "serius"), ("pajak", "facepalm"), ("premi", "nunjuk")])

# ======================= BAB 5 — BI bilang apa =======================
gw = 640
S("BI sendiri ngaku rupiah undervalued,",
  mono(540, 40, "INDEKS NILAI TUKAR RIIL (REER)", 28)
  + f'<rect x="220" y="160" width="{gw}" height="90" rx="20" fill="#ece8e0" {OL}/>'
  + f'<rect id="rb" x="220" y="160" width="{int(gw * .8689)}" height="90" rx="20" fill="{RED}" {OL}/>'
  + f'<path d="M{220 + gw} 120 L{220 + gw} 290" stroke="{GREEN}" stroke-width="8" stroke-dasharray="12 8"/>'
  + text(220 + gw, 330, "100 = WAJAR", 30, GREEN, 800) + text(540, 420, "0", 96, RED, 800, idn="rv")
  + tag("bi", "BANK INDONESIA · 7 DES 2026", NAVY, 540, 560, size=26),
  ['tl.from("#rb",{scaleX:0,transformOrigin:"0% 50%",duration:1,ease:"power2.out"},@[ngaku]);',
   count("rv", "@[ngaku]", 86.89, 2, 1), pop("bi", "@[ngaku]+.3")],
  [("levelup.mp3", "@[ngaku]", .5), ("pop2.mp3", "@[undervalued,]", .6)],
  [("_start", "serius"), ("undervalued,", "nunjuk")], chapter="BI bilang apa")

crack = (f'<circle r="190" fill="{MUST}" {OL}/><circle r="160" fill="none" stroke="{INK}" stroke-width="4" stroke-dasharray="12 10"/>'
         + text(0, 40, "Rp", 120, INK, 800)
         + f'<path id="ck" d="M-150 -110 L-60 -30 L-90 20 L10 90 L-10 140 L60 180" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="500" stroke-dashoffset="500"/>')
band = (f'<g transform="rotate(-35)"><rect x="-150" y="-40" width="300" height="80" rx="40" fill="#f3c9a5" {OL}/>'
        f'<rect x="-50" y="-40" width="100" height="80" fill="#e8b48c" {ol(5)}/></g>')
S("tapi bilang intervensi aja nggak cukup.",
  g("rc", 620, 340, crack) + g("bd", 560, 300, band) + text(870, 120, "INTERVENSI", 40, NAVY, 800, idn="it")
  + stamp("nc", "NGGAK CUKUP", 620, 620, RED, 56, rot=-4),
  [rise("rc", "@0+.05", 50), 'tl.to("#ck",{strokeDashoffset:0,duration:.6,ease:"power2.out"},@0+.3);',
   rise("it", "@[intervensi]", 20), 'tl.from("#bd",{x:-300,y:-200,rotation:-40,opacity:0,duration:.4,ease:"back.out(1.5)"},@[intervensi]+.1);',
   slam("nc", "@[cukup.]")],
  [("scratch2.mp3", "@0+.3", .4), ("swish.mp3", "@[intervensi]", .5), ("stamp.wav", "@[cukup.]+.15", .8)],
  [("_start", "lirik"), ("nggak", "facepalm")])

# ======================= BAB 6 — terus gimana =======================
S("Malah ada yang ramal tahun depan sembilan belas ribu.",
  mono(80, 50, "RAMALAN RUPIAH 2027 (RP/US$)", 26, anchor="start")
  + f'<path d="M120 600 L960 600 M120 600 L120 120" {ol(6)}/>'
  + arrow("fc", "M140 470 C 330 450 520 380 860 170", "M828 160 L862 168 L846 202", RED, 10, 820)
  + f'<circle id="d0" cx="140" cy="470" r="16" fill="{NAVY}" {OL}/>' + text(140, 540, "SEKARANG 18.420", 28, NAVY, 800, anchor="start")
  + g("u1", 640, 210, f'<rect x="-140" y="-44" width="280" height="88" rx="16" fill="#fff" {OL}/>' + text(0, 16, "UOB 19.000", 40, INK, 800))
  + g("u2", 880, 90, f'<rect x="-160" y="-44" width="320" height="88" rx="16" fill="{RED}" {OL}/>' + text(0, 16, "MIRAE 19.600", 40, "#fff", 800))
  + src2("BLOOMBERG TECHNOZ", "14–15 DES 2026"),
  [pop("d0", "@0+.05"), draw("fc", "@[ramal]", .9), pop("u1", "@[sembilan]"), pop("u2", "@[ribu.]")],
  [("swish.mp3", "@[ramal]", .5), ("pop2.mp3", "@[sembilan]", .6), ("pop2.mp3", "@[ribu.]", .6)],
  [("_start", "kaget", 1), ("sembilan", "shock")], chapter="terus gimana")

paper = (f'<rect x="-230" y="-260" width="460" height="520" rx="12" fill="{CREAM}" {OL}/>'
         + text(0, -170, "NILAI WAJAR", 40, "#6e695f", 600, font="Mono", ls=3)
         + text(0, -40, "16.392", 110, GREEN, 800)
         + "".join(f'<rect x="-180" y="{40 + k * 40}" width="{360 - (k % 2) * 120}" height="14" rx="7" fill="#d9d3c7"/>' for k in range(5)))
S("Jadi nilai wajar itu angka di kertas.",
  g("pp", 620, 330, paper),
  [rise("pp", "@0+.05", 80), 'tl.to("#pp",{rotation:6,y:20,transformOrigin:"50% 0%",duration:.5,yoyo:true,repeat:3,ease:"sine.inOut"},@[kertas.]);'],
  [("swish.mp3", "@0+.05", .5)],
  [("_start", "smug"), ("kertas.", "ngeledek")])

rope = f'<path d="M292 380 C 420 350 540 410 660 380" fill="none" stroke="#a5713b" stroke-width="18" stroke-linecap="round"/>'
mdl = g("md", 860, 120, f'<rect x="-120" y="-44" width="240" height="88" rx="16" fill="#d9d3c7" {OL}/>' + text(0, 16, "MODEL", 44, "#8a857c", 800)
        + f'<path d="M-110 -34 L110 34" stroke="{RED}" stroke-width="10" stroke-linecap="round"/>')
S("Yang narik rupiah balik bukan model, tapi kepercayaan.",
  coin("rp", 180, 380, 110) + f'<g id="rope">{rope}</g>'
  + g("kp", 830, 380, f'<rect x="-170" y="-56" width="340" height="112" rx="56" fill="{GREEN}" {OL}/>' + text(0, 18, "KEPERCAYAAN", 42, "#fff", 800))
  + mdl,
  [pop("rp", "@[rupiah]"), 'tl.from("#rope",{opacity:0,duration:.3},@[narik]);', pop("md", "@[model,]"),
   pop("kp", "@[kepercayaan.]"), 'tl.to("#rp",{x:120,duration:.6,ease:"power2.out"},@[kepercayaan.]+.3);'],
  [("pop2.mp3", "@[rupiah]", .5), ("hit.mp3", "@[model,]", .5), ("ding.mp3", "@[kepercayaan.]", .6)],
  [("_start", "serius"), ("kepercayaan.", "nunjuk")])

S("Menurut lu, yang dibenerin duluan apa?",
  text(700, 300, "?", 260, RED, 800, idn="bq")
  + g("km", 620, 560, f'<rect x="-330" y="-62" width="660" height="124" rx="62" fill="{GREEN}" {OL}/>' + text(0, 20, "TULIS DI KOMENTAR", 54, "#fff", 800)),
  [pop("bq", "@0+.05"), pop("km", "@[duluan]"), 'tl.to("#km",{scale:1.06,transformOrigin:"50% 50%",duration:.3,yoyo:true,repeat:3},@[apa?]);'],
  [("pop2.mp3", "@0+.05", .6), ("ding.mp3", "@[duluan]", .7)],
  [("_start", "tunjuk"), ("duluan", "dadah2")])

NUM = ["enam", "belas", "ribu", "tiga", "ratus", "sembilan", "puluh", "dua", "empat", "delapan", "ratusan.", "koma", "persen", "persen,",
       "persen.", "sepuluh", "ribu.", "Desember,"]
spec = {
    "style": "v3", "look": "gabungan",
    "audio": "assets/narasi.mp3", "audio_duration": 74.27, "words": "data/whisper.json",
    "handle": "@arsyacassano", "avatar": "../yt-ai-monetisasi/assets/avatar.png",
    "poses": {p: f"../yt-ai-monetisasi/assets/pose/{p}.png" for p in POSES},
    "music": {"src": "../yt-ai-monetisasi/assets/music.mp3", "volume": 0.06, "fade_out": 2.0},
    "accent": {"red": ["lebay.", "prestasi.", "jual?", "meleset", "cukup."], "green": ["kepercayaan."], "num": NUM},
    "scenes": scenes,
}
(HERE / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
print(f"spec.json: {len(scenes)} adegan")
