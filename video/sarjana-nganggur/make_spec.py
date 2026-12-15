#!/usr/bin/env python3
"""Tulis spec.json video "Sarjana nganggur sejuta" (gaya v3 gabungan, bg grid).
Naskah Muse (Drive PAPER EXPLAINER, 15 Des 2026) dengan 4 revisi yang disetujui bos.
python3 make_spec.py && python3 ../explainer/build_v3.py spec.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "explainer"))
from v3_illus import (INK, NAVY, PINK, TEAL, MUST, RED, GREEN, CREAM, GREY, OL, ol, stage, g, text, mono, tag, pill,  # noqa: E402
                      person, arrow, chair, bubble, src_note, pop, rise, draw, shake, count)

POSES = ["dadah2", "facepalm", "kaget", "lirik", "mikir", "ngeledek", "nunjuk", "serius", "shock", "smug", "tunjuk", "what"]
scenes = []


def S(narr, illus_html, js, sfx=(), poses=(), chapter=None, meme=None, **kw):
    sc = {"narration": narr, "illus": {"html": stage(illus_html), "js": list(js), "sfx": [list(x) for x in sfx]},
          "poses": [{"at": a, "pose": p, **({"shake": True} if sh else {})} for a, p, *rest in poses for sh in [bool(rest)]]}
    if chapter:
        sc["chapter"] = chapter
    if meme:
        sc["meme"] = meme
    sc.update(kw)
    scenes.append(sc)


# ======================= BAB 1 =======================
q = "".join(person(f"q{i}", 300 + i * 105, 560 - i * 8, [NAVY, TEAL, PINK, MUST, NAVY, TEAL, PINK][i], 0.92 - i * 0.05,
                   toga=True, item="map") for i in range(7))
board = g("lw", 950, 300, f'<rect x="-70" y="-60" width="140" height="110" rx="10" fill="{CREAM}" {OL}/>'
          f'<path d="M0 50 L0 190" {ol(10)}/>' + text(0, -18, "LOWONGAN", 22, RED, 800) + text(0, 26, "1", 50, INK, 800))
S("Lebih dari sejuta sarjana nganggur.",
  person("q0big", 170, 600, PINK, 1.25, toga=True, item="ijazah") + q + board
  + tag("tg1", "1,03 JUTA SARJANA", PINK, 540, 70, size=34) + mono(540, 140, "BPS · SAKERNAS MEI 2026", 26, idn="tg1m"),
  [pop("q0big", "@0+.1", origin="50% 100%")]
  + [f'tl.from("#q{i}",{{y:80,opacity:0,duration:.3,ease:"back.out(1.8)"}},@0+{.25 + i * .09:.2f});' for i in range(7)]
  + [pop("tg1", "@[sejuta]"), rise("tg1m", "@[sejuta]+.2", 20), pop("lw", "@[nganggur.]", origin="50% 100%"),
     shake("q0big", "@[nganggur.]+.2", 6, 3)],
  [("pop2.mp3", "@0+.15", .5), ("hit.mp3", "@[sejuta]", .6), ("pop2.mp3", "@[nganggur.]", .6)],
  [("_start", "serius"), ("sejuta", "kaget", 1)], chapter="sejuta nganggur")

blocks = "".join(f'<rect id="yb{i}" x="{80 + i * 105}" y="200" width="95" height="70" rx="10" fill="{TEAL}" {OL}/>'
                 + text(127 + i * 105, 246, str(i + 1), 34, "#fff", 800) for i in range(4))
paper = (f'<rect x="-150" y="-190" width="300" height="380" rx="12" fill="{CREAM}" {OL}/>'
         + text(0, -130, "SKRIPSI", 40, INK, 800)
         + "".join(f'<rect x="-110" y="{-90 + k * 34}" width="{220 - (k % 3) * 40}" height="12" rx="6" fill="#d9d3c7"/>' for k in range(7)))
stamps = "".join(g(f"rv{k}", 40 + (k % 3) * 24 - 24, -40 + k * 38,
                   f'<rect x="-120" y="-30" width="240" height="60" rx="10" fill="rgba(255,255,255,.85)" stroke="{RED}" stroke-width="6"/>'
                   + text(0, 14, f"REVISI {k + 1}", 34, RED, 800)) for k in range(6))
S("Empat tahun kuliah, skripsi revisi berkali-kali,",
  mono(270, 170, "4 TAHUN KULIAH", 28) + blocks + f'<rect x="80" y="300" width="410" height="16" rx="8" fill="#e5e1d8"/>'
  f'<rect id="ybar" x="80" y="300" width="410" height="16" rx="8" fill="{GREEN}"/>'
  + g("pap", 780, 330, paper + stamps),
  [rise("pap", "@0+.05", 80)]
  + [f'tl.from("#yb{i}",{{y:40,opacity:0,duration:.25,ease:"back.out(2)"}},@[Empat]+{i * .18:.2f});' for i in range(4)]
  + ['tl.fromTo("#ybar",{scaleX:0},{scaleX:1,transformOrigin:"0% 50%",duration:.9,ease:"power2.inOut"},@[Empat]);']
  + [f'tl.from("#rv{k}",{{scale:2,opacity:0,rotation:-12,transformOrigin:"50% 50%",duration:.16,ease:"power4.in"}},@[revisi]+{k * .22:.2f});' for k in range(6)]
  + [shake("pap", "@[berkali-kali,]", 6, 5)],
  [("tick.mp3", "@[Empat]", .6), ("tick.mp3", "@[Empat]+.36", .6)] + [("stamp.wav", f"@[revisi]+{k * .22 + .14:.2f}", .55) for k in range(0, 6, 2)],
  [("_start", "mikir"), ("berkali-kali,", "facepalm")])

house = (f'<path d="M-170 -140 L0 -280 L170 -140 Z" fill="{RED}" {OL}/>'
         f'<rect x="-150" y="-140" width="300" height="240" fill="{CREAM}" {OL}/>'
         f'<rect x="-100" y="-100" width="120" height="100" rx="8" fill="#bfe3f0" {OL}/>'
         f'<circle cx="-40" cy="-46" r="28" fill="#f3c9a5" {OL}/><circle cx="-48" cy="-50" r="3.5" fill="{INK}"/><circle cx="-31" cy="-50" r="3.5" fill="{INK}"/>'
         f'<rect x="50" y="-10" width="70" height="110" rx="6" fill="{NAVY}" {OL}/>')
scroll = (f'<rect x="-170" y="-80" width="340" height="160" rx="70" fill="{CREAM}" {OL}/>'
          f'<rect x="-14" y="-80" width="28" height="160" fill="{RED}" stroke="{INK}" stroke-width="5"/>'
          + text(0, -100, "IJAZAH", 34, INK, 800))
S("ujungnya ijazah cuma menang lawan pertanyaan tetangga: kerja di mana?",
  g("ij", 250, 330, scroll) + g("vs", 520, 330, f'<circle r="52" fill="{MUST}" {OL}/>' + text(0, 16, "VS", 44, INK, 800))
  + g("hs", 820, 470, house) + bubble("bb", 790, 90, "Kerja di mana?", size=44, tail="left")
  + mono(250, 470, "PENANTANG", 24, idn="ijl") + mono(820, 640, "TETANGGA", 24, idn="hsl"),
  [rise("ij", "@[ijazah]-.1"), rise("ijl", "@[ijazah]", 20), pop("vs", "@[lawan]"), rise("hs", "@[pertanyaan]", 80),
   rise("hsl", "@[tetangga:]", 20), pop("bb", "@[tetangga:]+.1", origin="20% 100%"),
   'tl.to("#ij",{rotation:-8,y:40,duration:.3,ease:"power2.in",transformOrigin:"50% 50%"},@[kerja]);'],
  [("pop2.mp3", "@[lawan]", .6), ("pop2.mp3", "@[tetangga:]+.1", .7)],
  [("_start", "lirik"), ("pertanyaan", "what")],
  meme={"at": "kerja di mana?", "top": "Baru wisuda", "bottom": "Langsung ditanya kerja", "pose": "kaget", "dur": 2.0})

# ======================= BAB 2 =======================
news = (f'<rect x="-300" y="-230" width="600" height="460" rx="10" fill="#f4f1ea" {OL}/>'
        + text(0, -170, "KORAN NETIZEN", 26, "#6e695f", 500, font="Mono", ls=3)
        + f'<path d="M-260 -150 L260 -150" {ol(4)}/>'
        + text(0, -78, "SEJUTA SARJANA", 56, INK, 800) + text(0, -12, "NGANGGUR!", 66, RED, 800)
        + "".join(f'<rect x="-260" y="{40 + k * 30}" width="{520 - (k % 2) * 140}" height="12" rx="6" fill="#d9d3c7"/>' for k in range(5))
        + text(-80, 210, "data: Mei 2026", 24, "#8a857c", 500, font="Mono"))
mag = (f'<circle r="74" fill="rgba(191,227,240,.35)" stroke="{INK}" stroke-width="10"/>'
       f'<path d="M52 52 L120 120" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>')
S("Tapi jangan telan headline mentah-mentah.",
  g("nw", 540, 330, news) + g("mg", 760, 140, mag)
  + g("ck", 540, 640, f'<rect x="-220" y="-40" width="440" height="80" rx="14" fill="rgba(255,255,255,.9)" stroke="{RED}" stroke-width="7"/>'
      + text(0, 16, "CEK BULANNYA", 46, RED, 800)),
  [rise("nw", "@0+.05", 80), 'tl.from("#mg",{x:260,y:-120,opacity:0,duration:.5,ease:"power3.out"},@[headline]);',
   'tl.to("#mg",{x:-380,y:380,duration:.9,ease:"power2.inOut"},@[mentah-mentah.]-.2);',
   'tl.from("#ck",{scale:2.2,opacity:0,rotation:-14,transformOrigin:"50% 50%",duration:.2,ease:"power4.in"},@[mentah-mentah.]+.35);'],
  [("swish.mp3", "@[headline]", .5), ("stamp.wav", "@[mentah-mentah.]+.52", .8)],
  [("_start", "nunjuk"), ("mentah-mentah.", "serius")], chapter="angkanya beda bulan")

hM, hA = 400, round(400 * 880.43 / 1033.0)
S("Satu koma nol tiga juta itu data Mei. Agustus turun jadi delapan ratus delapan puluh ribu.",
  f'<path d="M140 570 L940 570" {ol(6)}/>'
  + f'<rect id="bm" x="230" y="{570 - hM}" width="200" height="{hM}" rx="14" fill="{NAVY}" {OL}/>'
  + f'<rect id="ba" x="650" y="{570 - hA}" width="200" height="{hA}" rx="14" fill="{TEAL}" {OL}/>'
  + text(330, 615, "MEI 2026", 34, INK, 800) + text(750, 615, "AGUSTUS 2026", 34, INK, 800)
  + text(330, 570 - hM - 30, "0", 56, NAVY, 800, idn="nm") + text(750, 570 - hA - 30, "0", 56, TEAL, 800, idn="na")
  + arrow("ar", f"M440 {570 - hM - 40} C 540 {570 - hM - 120} 600 {570 - hA - 120} 680 {570 - hA - 60}",
          f"M650 {570 - hA - 92} L682 {570 - hA - 58} L640 {570 - hA - 44}", RED, 8, 420)
  + tag("dn", "TURUN ±150 RIBU", RED, 560, 40, size=30)
  + src_note("BPS · SAKERNAS MEI & AGUSTUS 2026"),
  ['tl.from("#bm",{scaleY:0,transformOrigin:"50% 100%",duration:.6,ease:"power3.out"},@[Satu]);',
   count("nm", "@[Satu]", 1.03, 2, .7, " jt"),
   'tl.from("#ba",{scaleY:0,transformOrigin:"50% 100%",duration:.6,ease:"power3.out"},@[Agustus]);',
   count("na", "@[delapan]", 880, 0, .8, " rb"), draw("ar", "@[turun]", .5), pop("dn", "@[turun]+.45")],
  [("levelup.mp3", "@[Satu]", .5), ("levelup.mp3", "@[delapan]", .5), ("swish.mp3", "@[turun]", .5), ("pop2.mp3", "@[turun]+.45", .6)],
  [("_start", "mikir"), ("Agustus", "nunjuk"), ("turun", "smug")])

pts = [(140, 120), (420, 120), (700, 120), (950, 150), (950, 330), (700, 340), (420, 340), (140, 360), (140, 540), (420, 560), (700, 560), (950, 560)]
snake = "M140 160 L950 160 Q1010 160 1010 230 L1010 290 Q1010 360 940 360 L140 380 Q80 380 80 450 L80 520 Q80 580 150 580 L960 590"
ppl = "".join(person(f"sn{i}", x, y + 40, [NAVY, TEAL, PINK, MUST][i % 4], .62, toga=True) for i, (x, y) in enumerate(pts))
S("Turun, iya. Lega? Belum, antreannya masih mengular.",
  f'<path id="snp" d="{snake}" fill="none" stroke="#c9c2b6" stroke-width="10" stroke-dasharray="18 16" stroke-linecap="round"/>'
  + ppl + bubble("lg", 300, -10, "Lega?", size=44) + g("bl", 760, -10, f'<rect x="-150" y="-42" width="300" height="84" rx="14" fill="rgba(255,255,255,.92)" stroke="{RED}" stroke-width="7"/>'
                                                        + text(0, 18, "BELUM", 54, RED, 800)),
  [f'tl.from("#snp",{{opacity:0,duration:.3}},@0+.05);', 'tl.fromTo("#snp",{strokeDashoffset:0},{strokeDashoffset:-170,duration:5,ease:"none"},@0);']
  + [f'tl.from("#sn{i}",{{y:40,opacity:0,duration:.22,ease:"back.out(2)"}},@0+{.1 + i * .08:.2f});' for i in range(len(pts))]
  + [pop("lg", "@[Lega?]", origin="20% 100%"), 'tl.from("#bl",{scale:2.2,opacity:0,rotation:-14,transformOrigin:"50% 50%",duration:.2,ease:"power4.in"},@[Belum,]);']
  + [f'tl.fromTo("#sn{i}",{{x:-6}},{{x:6,duration:.18,yoyo:true,repeat:3,ease:"sine.inOut",immediateRender:false}},@[mengular.]+{i * .03:.2f});' for i in range(len(pts))],
  [("pop2.mp3", "@[Lega?]", .6), ("stamp.wav", "@[Belum,]+.15", .8)],
  [("_start", "smug"), ("Belum,", "ngeledek")],
  meme={"at": "masih mengular.", "top": "Angkanya turun", "bottom": "Antreannya nggak", "pose": "ngeledek", "dur": 1.9})

# ======================= BAB 3 =======================
rows = [("SARJANA", 5.09, PINK, "lima"), ("NASIONAL", 4.75, NAVY, "empat"), ("SMK", 8.20, MUST, "SMK")]
rh = ""
rjs, rsfx = [], []
for i, (lab, v, col, cue) in enumerate(rows):
    y = 170 + i * 170
    w = int(560 * v / 8.2)
    rh += (text(80, y - 26, lab, 36, INK, 800, anchor="start")
           + f'<rect x="80" y="{y}" width="640" height="76" rx="16" fill="#ece8e0"/>'
           + f'<rect id="hb{i}" x="80" y="{y}" width="{w}" height="76" rx="16" fill="{col}" {OL}/>'
           + text(80 + w + 24, y + 54, "0", 50, col if col != MUST else "#b06d00", 800, anchor="start", idn=f"hv{i}"))
    rjs += [f'tl.from("#hb{i}",{{scaleX:0,transformOrigin:"0% 50%",duration:.7,ease:"power3.out"}},@[{cue}]);',
            count(f"hv{i}", f"@[{cue}]", v, 2, .7, "%")]
    rsfx.append(("levelup.mp3", f"@[{cue}]", .45))
S("Pengangguran sarjana lima koma nol sembilan persen, di atas nasional empat koma tujuh lima. SMK malah delapan koma dua.",
  mono(80, 60, "TINGKAT PENGANGGURAN TERBUKA", 26, anchor="start") + mono(80, 96, "MENURUT PENDIDIKAN · AGUSTUS 2026", 26, anchor="start")
  + rh + tag("hi", "TERTINGGI", RED, 900, 570, size=26) + src_note("BPS · SAKERNAS AGUSTUS 2026"),
  rjs + [pop("hi", "@[malah]+.3")], rsfx + [("pop2.mp3", "@[malah]+.3", .6)],
  [("_start", "serius"), ("SMK", "nunjuk")], chapter="di atas rata-rata")

steps = "".join(f'<rect x="{60 + k * 110}" y="{560 - k * 90}" width="{440 - k * 110}" height="90" fill="{["#e5e1d8", "#d9d3c7", "#cdc6b8", "#c1b9a9"][k]}" {OL}/>'
                + text(115 + k * 110, 620 - k * 90, ["SD", "SMP", "SMA", "S1"][k], 28, INK, 800) for k in range(4))
qq = "".join(person(f"ln{i}", 640 + i * 70, 640, [NAVY, TEAL, PINK, MUST, NAVY][i], .6) for i in range(5))
S("Gelar naik, antrean tetap panjang. Keren, sistemnya konsisten.",
  steps + person("cl", 120, 560, PINK, .75, toga=True) + qq + tag("tp", "ANTREAN TETAP", RED, 780, 330, size=28)
  + g("kr", 540, 120, f'<rect x="-230" y="-48" width="460" height="96" rx="48" fill="{GREEN}" {OL}/>' + text(0, 18, "KONSISTEN ✓", 50, "#fff", 800)),
  ['tl.to("#cl",{x:110,y:-90,duration:.25,ease:"power2.out"},@[Gelar]);', 'tl.to("#cl",{x:220,y:-180,duration:.25,ease:"power2.out"},@[Gelar]+.3);',
   'tl.to("#cl",{x:330,y:-270,duration:.25,ease:"power2.out"},@[naik,]);']
  + [f'tl.from("#ln{i}",{{y:40,opacity:0,duration:.22,ease:"back.out(2)"}},@[antrean]+{i * .07:.2f});' for i in range(5)]
  + [pop("tp", "@[panjang.]"), pop("kr", "@[Keren,]")],
  [("tick.mp3", "@[Gelar]", .5), ("tick.mp3", "@[Gelar]+.3", .5), ("tick.mp3", "@[naik,]", .5), ("pop2.mp3", "@[panjang.]", .6)],
  [("_start", "smug")],
  meme={"at": "Keren,", "top": "Bukan lomba", "bottom": "Siapa paling sengsara", "pose": "serius", "dur": 2.0})

# ======================= BAB 4 =======================
campus = (f'<path d="M-260 -170 L0 -290 L260 -170 Z" fill="{NAVY}" {OL}/>'
          f'<rect x="-240" y="-170" width="480" height="40" fill="{CREAM}" {OL}/>'
          + "".join(f'<rect x="{-215 + k * 95}" y="-130" width="50" height="230" fill="{CREAM}" {OL}/>' for k in range(5))
          + f'<rect x="-270" y="100" width="540" height="40" fill="{CREAM}" {OL}/>' + text(0, -146, "KAMPUS", 30, INK, 800))
crane = (f'<path d="M0 0 L0 -470 L330 -470" fill="none" stroke="{MUST}" stroke-width="18" stroke-linecap="round"/>'
         f'<path d="M0 -470 L-60 -470" stroke="{MUST}" stroke-width="18" stroke-linecap="round"/>')
block = (f'<path d="M0 -440 L0 -300" stroke="{INK}" stroke-width="4"/>'
         f'<rect x="-120" y="-300" width="240" height="70" rx="10" fill="{PINK}" {OL}/>' + text(0, -254, "KURIKULUM", 32, "#fff", 800))
cal = (f'<rect x="-110" y="-110" width="220" height="230" rx="20" fill="{CREAM}" {OL}/>'
       f'<path d="M-110 -86 Q-110 -110 -86 -110 L86 -110 Q110 -110 110 -86 L110 -40 L-110 -40 Z" fill="{RED}" {OL}/>'
       + text(0, -58, "TARGET", 32, "#fff", 800) + text(0, 74, "2027", 80, INK, 800))
S("Pemerintah minta kampus berbenah, targetnya 2027.",
  g("cr", 70, 690, crane) + g("cb", 400, 690, block) + g("cp", 400, 540, campus)
  + g("cl7", 860, 330, cal) + mono(860, 500, "TAHUN PERBAIKAN", 26, idn="cl7m"),
  [rise("cp", "@0+.05", 100), 'tl.from("#cr",{scaleY:0,transformOrigin:"50% 100%",duration:.5,ease:"power3.out"},@[kampus]);',
   'tl.from("#cb",{y:-300,opacity:0,duration:.6,ease:"bounce.out"},@[berbenah,]);',
   pop("cl7", "@[targetnya]"), rise("cl7m", "@[2027.]", 20)],
  [("whoosh.wav", "@[kampus]", .4), ("hit.mp3", "@[berbenah,]+.4", .5), ("pop2.mp3", "@[targetnya]", .7)],
  [("_start", "serius"), ("2027.", "nunjuk")], chapter="kampus berbenah")

S("Netizen nanya balik: kampus disuruh siapin lulusan, tapi lapangan kerjanya disiapin siapa?",
  g("n1", 170, 400, f'<rect x="-130" y="-90" width="260" height="180" rx="24" fill="{NAVY}" {OL}/>' + text(0, 14, "KAMPUS", 40, "#fff", 800))
  + person("n2", 540, 500, PINK, .9, toga=True, item="ijazah")
  + g("n3", 900, 400, f'<rect x="-140" y="-120" width="280" height="240" rx="24" fill="#fff" stroke="{INK}" stroke-width="6" stroke-dasharray="20 14"/>'
      + text(0, -50, "LAPANGAN", 30, INK, 800) + text(0, -12, "KERJA", 30, INK, 800) + text(0, 92, "?", 110, RED, 800, idn="qm"))
  + arrow("a1", "M310 400 L430 400", "M410 382 L432 400 L410 418", TEAL, 8, 140)
  + arrow("a2", "M640 400 L740 400", "M720 382 L742 400 L720 418", GREY, 8, 120)
  + mono(540, 560, "LULUSAN", 26, idn="n2l")
  + bubble("nt", 300, 80, "@netizen: terus kerjanya?", size=34, tail="left"),
  [pop("nt", "@[Netizen]", origin="20% 100%"), rise("n1", "@[kampus]"), draw("a1", "@[siapin]", .35),
   pop("n2", "@[lulusan,]", origin="50% 100%"), rise("n2l", "@[lulusan,]", 20), draw("a2", "@[tapi]", .35),
   rise("n3", "@[lapangan]"), 'tl.fromTo("#qm",{scale:.3,transformOrigin:"50% 50%"},{scale:1,duration:.35,ease:"back.out(3)"},@[siapa?]);',
   shake("n3", "@[siapa?]+.3", 8, 5)],
  [("pop2.mp3", "@[Netizen]", .6), ("swish.mp3", "@[siapin]", .4), ("swish.mp3", "@[tapi]", .4), ("hit.mp3", "@[siapa?]", .6)],
  [("_start", "mikir"), ("siapa?", "what", 1)])

S("Masa lulusan disuruh bikin lowongan sendiri?",
  g("bd", 700, 330, f'<rect x="-230" y="-220" width="460" height="400" rx="16" fill="#c9a77a" {OL}/>'
    f'<rect x="-200" y="-190" width="400" height="340" rx="8" fill="#e8d3b0"/>' + text(0, -140, "PAPAN LOWONGAN", 28, INK, 500, font="Mono", ls=2)
    + g("pst", 0, 30, f'<rect x="-130" y="-110" width="260" height="210" rx="6" fill="#fff" {ol(5)}/><circle cx="0" cy="-100" r="10" fill="{RED}"/>'
        + text(0, -40, "DICARI:", 36, RED, 800) + text(0, 14, "SAYA", 54, INK, 800) + text(0, 66, "pengalaman 0 thn", 22, "#8a857c", 500, font="Mono")))
  + person("gr", 300, 620, PINK, 1.0, toga=True),
  [rise("bd", "@0+.05", 80), rise("gr", "@[lulusan]", 60),
   'tl.from("#pst",{rotation:-30,y:-200,opacity:0,transformOrigin:"50% 0%",duration:.5,ease:"back.out(1.6)"},@[bikin]);'],
  [("swish.mp3", "@[bikin]", .5)],
  [("_start", "ngeledek")],
  meme={"at": "lowongan sendiri?", "top": "Kampus berbenah", "bottom": "Kerjaannya mana", "pose": "nunjuk", "dur": 1.9})

# ======================= BAB 5 =======================
grads = "".join(person(f"gd{i}", 120 + i * 94, 300, [NAVY, TEAL, PINK, MUST][i % 4], .68, toga=True) for i in range(10))
chairs = "".join(chair(f"kc{i}", 440 + i * 200, 640, TEAL, 1.1) for i in range(2))
S("Hitung kursinya. Lulusan sedikitnya dua juta per tahun, pekerja formal cuma nambah sekitar empat ratus sepuluh ribu.",
  grads + tag("gl", "2 JUTA LULUSAN / TAHUN", NAVY, 540, 30, size=30) + chairs
  + tag("chl", "+410 RIBU PEKERJA FORMAL", TEAL, 540, 420, size=30)
  + mono(540, 505, "1 IKON ≈ 200 RIBU ORANG", 24, idn="lgd") + src_note("BPS AGU 2025-2026 · WAMENDIKTISAINTEK"),
  [pop("gl", "@[Lulusan]")] + [f'tl.from("#gd{i}",{{y:50,opacity:0,duration:.2,ease:"back.out(2)"}},@[dua]+{i * .07:.2f});' for i in range(10)]
  + [rise("lgd", "@[dua]+.6", 20), pop("chl", "@[pekerja]")]
  + [f'tl.from("#kc{i}",{{scale:0,transformOrigin:"50% 100%",duration:.3,ease:"back.out(2.4)"}},@[empat]+{i * .25:.2f});' for i in range(2)],
  [("pop2.mp3", "@[Lulusan]", .6), ("tick.mp3", "@[dua]", .5), ("tick.mp3", "@[dua]+.35", .5), ("pop2.mp3", "@[pekerja]", .6),
   ("pop2.mp3", "@[empat]", .6), ("pop2.mp3", "@[empat]+.25", .6)],
  [("_start", "nunjuk"), ("pekerja", "serius")], chapter="kursi formal kurang")

crowd = "".join(person(f"cw{i}", 300 + (i % 6) * 95 + (i // 6) * 40, 560 + (i // 6) * 60, [NAVY, TEAL, PINK, MUST][i % 4], .6, toga=True) for i in range(12))
S("Ini bukan seleksi alam, ini rebutan kursi yang kursinya memang kurang.",
  g("sa", 540, 80, f'<rect x="-230" y="-44" width="460" height="88" rx="16" fill="{GREEN}" {OL}/>' + text(0, 18, "SELEKSI ALAM", 46, "#fff", 800)
    + f'<path id="sas" d="M-250 0 L250 0" stroke="{RED}" stroke-width="9" stroke-linecap="round"/>')
  + chair("c2a", 460, 470, TEAL, 1.1) + chair("c2b", 640, 470, TEAL, 1.1) + crowd
  + g("rb", 540, 250, f'<rect x="-240" y="-42" width="480" height="84" rx="14" fill="rgba(255,255,255,.92)" stroke="{RED}" stroke-width="7"/>'
      + text(0, 18, "REBUTAN KURSI", 50, RED, 800)),
  [pop("sa", "@0+.05"), 'tl.from("#sas",{scaleX:0,transformOrigin:"0% 50%",duration:.3,ease:"power2.out"},@[bukan]);',
   rise("c2a", "@[rebutan]-.2"), rise("c2b", "@[rebutan]-.1")]
  + [f'tl.from("#cw{i}",{{x:{(-1) ** i * 300},opacity:0,duration:.35,ease:"power3.out"}},@[rebutan]+{i * .04:.2f});' for i in range(12)]
  + [shake(f"cw{i}", f"@[kursi]+{.3 + i * .02:.2f}", 7, 7) for i in range(12)]
  + ['tl.from("#rb",{scale:2.2,opacity:0,rotation:-14,transformOrigin:"50% 50%",duration:.2,ease:"power4.in"},@[kursi]);'],
  [("swish.mp3", "@[bukan]", .5), ("whoosh.wav", "@[rebutan]", .5), ("stamp.wav", "@[kursi]+.18", .8)],
  [("_start", "serius"), ("rebutan", "shock")],
  meme={"at": "memang kurang.", "top": "Lulusan dua juta", "bottom": "Kursi empat ratus ribu", "pose": "facepalm", "dur": 2.0})

# ======================= BAB 6 =======================
wheel = (f'<circle r="150" fill="none" stroke="{INK}" stroke-width="34"/><circle r="150" fill="none" stroke="{NAVY}" stroke-width="20"/>'
         f'<circle r="44" fill="{NAVY}" {OL}/><path d="M-140 0 L-44 0 M44 0 L140 0 M0 44 L0 140" stroke="{NAVY}" stroke-width="22" stroke-linecap="round"/>')
sign = (f'<path d="M0 0 L0 330" {ol(12)}/>'
        f'<g id="sgK"><path d="M-10 -10 L-260 -10 L-300 30 L-260 70 L-10 70 Z" fill="#d9d3c7" {OL}/>' + text(-150, 45, "KANTOR", 36, "#8a857c", 800)
        + f'<path d="M-230 -6 L-70 66 M-70 -6 L-230 66" stroke="{RED}" stroke-width="10" stroke-linecap="round"/></g>'
        f'<g id="sgI"><path d="M10 110 L260 110 L300 150 L260 190 L10 190 Z" fill="{PINK}" {OL}/>' + text(150, 165, "INFORMAL", 36, "#fff", 800) + "</g>")
S("Akhirnya banyak yang banting setir ke informal.",
  g("wh", 300, 360, wheel) + g("sg", 780, 220, sign),
  [rise("wh", "@0+.05"), 'tl.to("#wh",{rotation:200,transformOrigin:"50% 50%",duration:.6,ease:"back.out(1.4)"},@[banting]);',
   pop("sgK", "@[banting]+.2"), 'tl.from("#sgI",{x:-120,opacity:0,duration:.35,ease:"back.out(2)"},@[informal.]);'],
  [("swish.mp3", "@[banting]", .6), ("hit.mp3", "@[setir]", .5), ("pop2.mp3", "@[informal.]", .6)],
  [("_start", "mikir"), ("banting", "shock", 1)], chapter="banting setir")

R, C = 210, 2 * 3.14159 * 210
S("Pekerja informal sekarang lima puluh tujuh koma sembilan tiga persen dari semua pekerja.",
  g("dn0", 340, 360, f'<circle r="{R}" fill="none" stroke="{TEAL}" stroke-width="90"/>'
    f'<circle id="dnI" r="{R}" fill="none" stroke="{PINK}" stroke-width="90" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}" transform="rotate(-90)"/>'
    f'<circle r="{R + 45}" fill="none" {ol(6)}/><circle r="{R - 45}" fill="{CREAM}" {ol(6)}/>'
    + text(0, 20, "0", 70, INK, 800, idn="dnv"))
  + g("lg1", 720, 230, f'<rect x="-30" y="-30" width="60" height="60" rx="10" fill="{PINK}" {OL}/>' + text(50, 0, "INFORMAL", 32, INK, 800, anchor="start") + text(50, 44, "57,93%", 40, PINK, 800, anchor="start"))
  + g("lg2", 720, 380, f'<rect x="-30" y="-30" width="60" height="60" rx="10" fill="{TEAL}" {OL}/>' + text(50, 0, "FORMAL", 32, INK, 800, anchor="start") + text(50, 44, "42,07%", 40, TEAL, 800, anchor="start"))
  + tag("sm", "DARI SEMUA PEKERJA", NAVY, 540, 680, size=32) + src_note("BPS · SAKERNAS AGUSTUS 2026"),
  [pop("dn0", "@0+.05"), f'tl.to("#dnI",{{strokeDashoffset:{C * (1 - .5793):.1f},duration:1.1,ease:"power2.inOut"}},@[lima]);',
   count("dnv", "@[lima]", 57.93, 2, 1.1, "%"), rise("lg1", "@[lima]+.4", 20), rise("lg2", "@[lima]+.6", 20), pop("sm", "@[semua]")],
  [("levelup.mp3", "@[lima]+.2", .5), ("pop2.mp3", "@[semua]", .7)],
  [("_start", "serius"), ("semua", "nunjuk")])

office = (f'<rect x="-130" y="-240" width="260" height="300" rx="10" fill="#bfe3f0" {OL}/>'
          + "".join(f'<rect x="{-100 + (k % 3) * 75}" y="{-210 + (k // 3) * 80}" width="50" height="50" rx="6" fill="#fff" {ol(4)}/>' for k in range(9)))
load = (f'<rect x="-230" y="-60" width="460" height="120" rx="20" fill="#fff" {OL}/>'
        + text(-200, -16, "Revisi kurikulum...", 28, INK, 600, anchor="start")
        + f'<rect x="-200" y="10" width="400" height="26" rx="13" fill="#ece8e0"/>'
        f'<rect id="ldb" x="-200" y="10" width="48" height="26" rx="13" fill="{MUST}"/>' + text(215, 34, "12%", 26, "#b06d00", 800, anchor="end"))
plate = (f'<ellipse cx="0" cy="0" rx="150" ry="60" fill="#fff" {OL}/><ellipse cx="0" cy="-4" rx="100" ry="36" fill="#f1ede5" {ol(4)}/>'
         + text(0, -110, "KRUUUK", 48, RED, 800, idn="kr2"))
S("Bukan nggak mau kerja kantoran. Perut nggak bisa disuruh nunggu kurikulum selesai direvisi.",
  g("of", 230, 430, office) + pill("mk", "MAU KOK", GREEN, 230, 560, 36)
  + g("pl", 760, 300, plate) + g("ld", 700, 590, load),
  [rise("of", "@0+.05"), pop("mk", "@[kantoran.]"), rise("pl", "@[Perut]"), pop("kr2", "@[bisa]"), shake("kr2", "@[bisa]+.3", 6, 7),
   rise("ld", "@[nunggu]"), 'tl.fromTo("#ldb",{attr:{width:20}},{attr:{width:48},duration:3,ease:"none"},@[nunggu]);'],
  [("pop2.mp3", "@[kantoran.]", .6), ("pop2.mp3", "@[Perut]", .5), ("hit.mp3", "@[bisa]", .5)],
  [("_start", "mikir"), ("Perut", "ngeledek")],
  meme={"at": "kurikulum", "top": "Nunggu kurikulum", "bottom": "Perut nggak ikut", "pose": "ngeledek", "dur": 2.0})

# ======================= BAB 7 =======================
nodes = [("k1", "KAMPUS", NAVY, 540, 90, "kampus,"), ("k2", "PERUSAHAAN", MUST, 250, 560, "perusahaan,"), ("k3", "NEGARA", PINK, 830, 560, "negara?")]
nh = "".join(g(i, x, y, f'<rect x="-170" y="-60" width="340" height="120" rx="60" fill="{c}" {OL}/>' + text(0, 16, lab, 40, "#fff" if c != MUST else INK, 800))
             for i, lab, c, x, y, _ in nodes)
cyc = (arrow("cy1", "M690 150 C 830 220 880 360 860 470", "M836 450 L860 474 L882 446", INK, 8, 420)
       + arrow("cy2", "M650 590 L440 590", "M466 568 L438 590 L466 612", INK, 8, 240)
       + arrow("cy3", "M220 470 C 200 340 260 200 390 140", "M362 128 L392 138 L378 166", INK, 8, 420))
S("Jadi yang berbenah kampus, perusahaan, atau negara?",
  nh + cyc + text(540, 400, "?", 160, RED, 800, idn="bq"),
  [pop(i, f"@[{cue}]") for i, _, _, _, _, cue in nodes] + [draw("cy1", "@[negara?]", .35), draw("cy2", "@[negara?]+.25", .3), draw("cy3", "@[negara?]+.5", .35),
                                                           pop("bq", "@[negara?]+.7")],
  [("pop2.mp3", "@[kampus,]", .6), ("pop2.mp3", "@[perusahaan,]", .6), ("pop2.mp3", "@[negara?]", .6), ("swish.mp3", "@[negara?]+.3", .5)],
  [("_start", "mikir"), ("negara?", "what")], chapter="salah siapa?")

lq = "".join(person(f"lq{i}", 90 + i * 82, 420, [NAVY, TEAL, PINK, MUST][i % 4], .6, toga=True) for i in range(12))
S("Kalau semua saling tunjuk, yang bergerak cuma antreannya, makin panjang. Tulis di komentar.",
  mono(120, 300, "ANTREAN KERJA", 28, anchor="start") + f'<path d="M60 430 L1040 430" stroke="#c9c2b6" stroke-width="8" stroke-dasharray="18 14"/>'
  + lq + g("pj", 900, 250, f'<rect x="-80" y="-38" width="160" height="76" rx="38" fill="{RED}" {OL}/>' + text(0, 14, "+++", 40, "#fff", 800))
  + g("km", 540, 120, f'<rect x="-330" y="-62" width="660" height="124" rx="62" fill="{GREEN}" {OL}/>'
      + text(0, 20, "TULIS DI KOMENTAR", 54, "#fff", 800)),
  [f'tl.from("#lq{i}",{{x:60,opacity:0,duration:.25,ease:"back.out(2)"}},@[antreannya,]+{i * .12:.2f});' for i in range(12)]
  + [pop("pj", "@[makin]"), pop("km", "@[Tulis]"), 'tl.to("#km",{scale:1.06,transformOrigin:"50% 50%",duration:.3,yoyo:true,repeat:3},@[komentar.]);'],
  [("tick.mp3", "@[antreannya,]", .5), ("tick.mp3", "@[antreannya,]+.6", .5), ("pop2.mp3", "@[makin]", .6), ("ding.mp3", "@[Tulis]", .7)],
  [("_start", "tunjuk"), ("antreannya,", "facepalm"), ("Tulis", "dadah2")],
  meme={"at": "saling tunjuk,", "top": "Semua nunjuk", "bottom": "Nggak ada yang gerak", "pose": "facepalm", "dur": 1.9})

NUM = ["sejuta", "satu", "koma", "nol", "tiga", "juta", "delapan", "ratus", "puluh", "ribu", "ribu.", "lima", "sembilan", "tujuh", "dua",
       "2027.", "persen,", "persen", "dua.", "lima."]
spec = {
    "style": "v3", "look": "gabungan",
    "audio": "assets/narasi.mp3", "audio_duration": 86.16, "words": "data/whisper.json",
    "handle": "@arsyacassano", "avatar": "../yt-ai-monetisasi/assets/avatar.png",
    "poses": {p: f"../yt-ai-monetisasi/assets/pose/{p}.png" for p in POSES},
    "music": {"src": "../yt-ai-monetisasi/assets/music.mp3", "volume": 0.06, "fade_out": 2.0},
    "accent": {"red": ["nganggur.", "Belum,", "kurang.", "sendiri?", "siapa?", "mengular."], "green": ["komentar."], "num": NUM},
    "scenes": scenes,
}
(HERE / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
print(f"spec.json: {len(scenes)} adegan")
