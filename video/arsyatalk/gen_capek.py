#!/usr/bin/env python3
"""Generator HyperFrames 'Capek Jadi Kuat Terus' (naskah: Muse, suara: ARSYACASSANO, animasi: Liz).
Latar dibuat bervariasi: kampus siang, halte kota, kamar kos, layar HP, dinding kalender, dapur kos pagi.
Pemakaian: python3 gen_capek.py <folder-proyek>"""
import json, math, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hfkit import *  # noqa
from cast import ARSYA, CEWEK, place2

OUT = sys.argv[1]
os.makedirs(f"{OUT}/compositions", exist_ok=True)
json.dump({"id": "capek-jadi-kuat", "name": "capek-jadi-kuat", "createdAt": "2026-12-08T15:00:00.000Z"},
          open(f"{OUT}/meta.json", "w"), indent=2)

SPEED = 1.2
SC = []
CSS_X = ("\n    .sub .three .ln { font-size: 46px; }"
         "\n    .tag { left: 50%; width: auto; transform: translateX(-50%); padding: 7px 14px 8px 22px; border-radius: 999px; background: rgba(12, 10, 16, 0.5); white-space: nowrap; color: #fff6e8; }")

# teman-teman (rig yang sama dengan Arsya, warna berbeda, tanpa aksesori khas Arsya)
def pal(base, **kw):
    d = dict(base); d.update(kw); return d
F_DIMAS = pal(ARSYA, skin="#c98f6c", skin_d="#b07a58", hair="#1f1a1c", hair_hi="#3a3034", iris="#4a3426", top="#d9a441", dark="#b8862e", rim="#b8862e", pants="#3b4a66", plain=True, style="short")
F_BAYU = pal(ARSYA, skin="#f0c6a5", skin_d="#d9a88a", hair="#3a2a22", hair_hi="#55402f", iris="#4a3426", top="#5b7fb8", dark="#4a6a9c", rim="#4a6a9c", pants="#2d3242", plain=True, style="short")
F_RINA = pal(CEWEK, skin="#e8b896", skin_d="#cf9d7c", hair="#2a1c1a", hair_hi="#3e2a26", top="#7da35a", dark="#668a48", rim="#668a48", pants="#3a3346")
F_SARI = pal(CEWEK, skin="#c98f6c", skin_d="#b07a58", hair="#5a3426", hair_hi="#734634", top="#c25b3f", dark="#a24a33", rim="#a24a33", pants="#2d3242")
SK = ARSYA["skin"]

def write(cid, body, js, css=""):
    js = [j.rstrip(",") for j in js]
    html = scene(cid, body, js, CSS_X + css)
    html = html.replace(f'window.__timelines["{cid}"] = tl;',
        f'tl.paused(false); tl.timeScale({SPEED});\n    const outer = gsap.timeline({{ paused: true }}); outer.add(tl, 0);\n    window.__timelines["{cid}"] = outer;')
    open(f"{OUT}/compositions/{cid}.html", "w").write(html)

def mtx(s, ex, ey):
    return f'attr: {{ transform: "matrix({s} 0 0 {s} {ex:.1f} {ey:.1f})" }}'

def cam(tx, ty, s, sx=540, sy=1300):
    return mtx(s, sx - s * tx, sy - s * ty)

def CAM(sc, a, b, dur, at, ease="power2.inOut"):
    return FT(f"#{sc}-cam", a, f'{b}, duration: {dur}, ease: "{ease}"', at)

def SET(sel, props, at):
    return f'tl.set("{sel}", {{ {props} }}, {at:.2f});'

def add_to_head(s, p, extra):
    return re.sub(rf'(<path id="{p}-mouth-laugh"[^>]*/>)', lambda m: m.group(1) + extra, s, count=1)

def wet_eyes(p):
    return (f'<g id="{p}-wet" opacity="0"><circle cx="-20" cy="-556" r="4" fill="#fff" /><circle cx="24" cy="-556" r="4" fill="#fff" />'
            f'<path d="M-34,-546 q12,6 24,0 M10,-546 q12,6 24,0" fill="none" stroke="#a9d4ff" stroke-width="3" stroke-linecap="round" /></g>'
            f'<ellipse id="{p}-tear" cx="-30" cy="-538" rx="5" ry="7" fill="#bfe3ff" opacity="0" />')

def talk(p, times, rest="smile", eyes="open"):
    out = [f'faceSet(tl, "{p}", {t:.2f}, "{eyes}", "{"talk" if i % 2 == 0 else rest}", false);' for i, t in enumerate(times)]
    out.append(f'faceSet(tl, "{p}", {times[-1] + 0.18:.2f}, "{eyes}", "{rest}", false);')
    return out

def laughs(p, times, eyes="happy"):
    out = [f'faceSet(tl, "{p}", {t:.2f}, "{eyes}", "{"laugh" if i % 2 == 0 else "smile"}", false);' for i, t in enumerate(times)]
    return out

def cup(x, y, fill="#e8d9c4", tea="#a8642c", id_=""):
    i = f' id="{id_}"' if id_ else ""
    return (f'<g{i}><path d="M{x-20},{y-40} L{x+20},{y-40} L{x+16},{y} L{x-16},{y}Z" fill="{fill}" />'
            f'<ellipse cx="{x}" cy="{y-40}" rx="20" ry="5" fill="{tea}" />'
            f'<path d="M{x+19},{y-32} q16,3 11,18 q-4,7 -14,5" fill="none" stroke="{fill}" stroke-width="5" /></g>')

def breathe(p, d, rep, at, amt=1.012, ax="scaleY"):
    return f'tl.fromTo("#{p}-torso", {{ {ax}: 1, svgOrigin: "{PV["torso"]}" }}, {{ {ax}: {amt}, duration: {d}, ease: "sine.inOut", yoyo: true, repeat: {rep}, svgOrigin: "{PV["torso"]}", immediateRender: false }}, {at});'

def rig(*ps):
    js = []
    for p in ps:
        js += base_js(p) + base_face(p)
    return js

def tree(id_, x, y, r, c1="#6f9a5a", c2="#5d8a4c"):
    return (f'<rect x="{x-12}" y="{y}" width="24" height="{1420-y}" fill="#6b4a32" />'
            f'<g id="{id_}"><circle cx="{x}" cy="{y-10}" r="{r}" fill="{c2}" /><circle cx="{x-r*0.55:.0f}" cy="{y+20}" r="{r*0.7:.0f}" fill="{c1}" />'
            f'<circle cx="{x+r*0.55:.0f}" cy="{y+14}" r="{r*0.72:.0f}" fill="{c1}" /><circle cx="{x}" cy="{y-r*0.45:.0f}" r="{r*0.62:.0f}" fill="{c1}" /></g>')

def sway(id_, ox, oy, a=2.5, d=1.8, rep=5, at=0):
    return f'tl.fromTo("#{id_}", {{ rotation: -{a}, svgOrigin: "{ox} {oy}" }}, {{ rotation: {a}, svgOrigin: "{ox} {oy}", duration: {d}, ease: "sine.inOut", yoyo: true, repeat: {rep} }}, {at});'

def bird(id_, x, y, s=1.0):
    return f'<g id="{id_}"><path d="M{x},{y} q{8*s:.0f},{-8*s:.0f} {16*s:.0f},0 q{8*s:.0f},{-8*s:.0f} {16*s:.0f},0" fill="none" stroke="#2c3442" stroke-width="3.5" stroke-linecap="round" /></g>'

def fly(id_, dx, dur, at, dy=-40):
    return FT(f"#{id_}", "x: 0, y: 0", f'x: {dx}, y: {dy}, duration: {dur}, ease: "none"', at)

def rain_lines(sc, x0, x1, y0, y1, n, seed, col="#a9bde3"):
    return rain(sc, x0, x1, y0, y1, n, seed=seed)

def string_lights(sc, x0, x1, y, n=11):
    path = f'<path d="M{x0},{y} Q{(x0+x1)/2},{y+70} {x1},{y}" fill="none" stroke="#2a2420" stroke-width="3" />'
    bulbs = ""
    for i in range(n):
        t = (i + 0.5) / n
        bx = (1-t)**2*x0 + 2*(1-t)*t*(x0+x1)/2 + t*t*x1
        by = (1-t)**2*y + 2*(1-t)*t*(y+70) + t*t*y
        bulbs += f'<circle class="{sc}-bulb" cx="{bx:.0f}" cy="{by+10:.0f}" r="8" fill="#ffd98a" /><circle cx="{bx:.0f}" cy="{by+10:.0f}" r="20" fill="#ffd98a" opacity="0.18" />'
    return path + bulbs

def bulbs_js(sc, D):
    return f'''gsap.utils.toArray("#root .{sc}-bulb").forEach((el, i) => {{
      tl.fromTo(el, {{ opacity: 1 }}, {{ opacity: 0.55, duration: 0.6 + (i % 3) * 0.25, ease: "sine.inOut", yoyo: true, repeat: {int(D)} }}, (i % 4) * 0.2);
    }});'''

# =====================================================================
# DATA SUARA
# =====================================================================
RAW = json.load(open(f"{HERE}/capek/words.json"))
GOLDW = {"c1": "baik", "c2": "sandaran.", "c3": "gimana,", "c4": "kapan.", "c5": "lemah,", "c6": "istirahat"}
VO = {k: [(w, s, e, "hl" if w == GOLDW[k] else "") for w, s, e in v] for k, v in RAW.items()}
LAYOUT = {
 "c1": [[3, 2], [3, 3], [3]],
 "c2": [[2, 2], [3, 2], [3, 3], [2], [3, 4]],
 "c3": [[3, 3], [5, 2], [2, 3]],
 "c4": [[3, 3], [3], [4, 2, 2]],
 "c5": [[2, 2], [2], [4], [3, 3]],
 "c6": [[2], [4, 3], [3, 3, 3], [2, 2], [3, 4], [3, 2, 2]],
}
VO_DUR = {"c1": 6.61, "c2": 11.96, "c3": 7.08, "c4": 6.77, "c5": 9.25, "c6": 17.24}

# =====================================================================
# KAMAR KOS (malam) — dipakai adegan 1B, 3, 5
# =====================================================================
def kos_room(sc, lamp=0.5, rain_n=30):
    cty, lts = city(sc, 380, 700, 1200, 60, 200, 14, prob=0.35)
    svg = f'''
  <defs>
    <linearGradient id="{sc}-nsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1226" /><stop offset="1" stop-color="#28345a" /></linearGradient>
    <radialGradient id="{sc}-dl" cx="930" cy="1330" r="560" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffcf7a" stop-opacity="{lamp}" /><stop offset="1" stop-color="#ffcf7a" stop-opacity="0" /></radialGradient>
    <clipPath id="{sc}-kw"><rect x="380" y="900" width="320" height="300" /></clipPath>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2040" fill="#2c3442" />
  <rect x="-400" y="1640" width="1880" height="900" fill="#221c22" />
  <rect x="-400" y="1630" width="1880" height="12" fill="#3a3038" />
  {string_lights(sc, 40, 1040, 850)}
  <g clip-path="url(#{sc}-kw)"><rect x="380" y="900" width="320" height="300" fill="url(#{sc}-nsky)" />{cty}{rain(sc, 380, 700, 840, 1210, rain_n, seed=4)}</g>
  <rect x="372" y="892" width="336" height="316" fill="none" stroke="#151a24" stroke-width="16" /><line x1="540" y1="892" x2="540" y2="1208" stroke="#151a24" stroke-width="9" />
  <rect x="356" y="1206" width="368" height="16" fill="#3a3038" />
  <g><rect x="770" y="930" width="130" height="170" fill="#c25b3f" /><circle cx="835" cy="1000" r="34" fill="#f2c14e" /><rect x="790" y="1050" width="90" height="10" fill="#f3e6d0" /><rect x="790" y="1070" width="60" height="8" fill="#f3e6d0" /></g>
  <g><rect x="150" y="960" width="110" height="140" fill="#5b7fb8" /><path d="M160,1090 L205,1010 L250,1090Z" fill="#e9e4da" opacity="0.8" /></g>
  <rect x="780" y="1420" width="290" height="22" rx="6" fill="#6b4a32" /><rect x="800" y="1442" width="20" height="200" fill="#4f3624" /><rect x="1030" y="1442" width="20" height="200" fill="#4f3624" />
  <g><rect x="830" y="1380" width="90" height="40" rx="4" fill="#3b4a66" /><rect x="840" y="1356" width="80" height="24" rx="4" fill="#c25b3f" /></g>
  <g id="{sc}-dlamp"><path d="M960,1420 L1000,1420 L990,1300 L970,1300Z" fill="#2a2420" /><path d="M940,1300 L1020,1300 L1000,1250 L960,1250Z" fill="#f3d79a" /></g>'''
    return svg, lts

def kos_bed():
    return '''
  <rect x="20" y="1400" width="560" height="70" rx="16" fill="#3f3a4a" />
  <rect x="30" y="1452" width="540" height="200" rx="14" fill="#5a6d9c" />
  <path d="M30,1480 L570,1480 M30,1530 L570,1530 M30,1580 L570,1580" stroke="#4a5c88" stroke-width="10" />
  <rect x="30" y="1452" width="540" height="16" rx="8" fill="#7d8fbd" />
  <rect x="40" y="1650" width="20" height="30" fill="#1a1418" /><rect x="540" y="1650" width="20" height="30" fill="#1a1418" />'''

# =====================================================================
# ADEGAN 1 — kampus siang (ramai) -> kamar kos malam (sendiri)
# =====================================================================
def scene1():
    sc, D, O, SW = "s1", 8.4, 0.35, 5.55
    a, f1, f2, f3, an = "s1a", "s1d", "s1r", "s1b", "s1n"
    w = mkwords(O, VO["c1"])
    win = "".join(f'<rect x="{x}" y="{y}" width="70" height="90" rx="4" fill="#9fc8e8" /><rect x="{x}" y="{y}" width="70" height="20" fill="#cfe6f6" opacity="0.6" />'
                  for x in range(150, 1000, 120) for y in (880, 1020))
    walkers = (f'<g id="{sc}-wk1">{place2("s1w1", F_SARI, -120, 1440, 0.5)}</g>'
               f'<g id="{sc}-wk2">{place2("s1w2", F_BAYU, 1200, 1446, 0.5)}</g>')
    day = f'''
  <defs><linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7cc4ea" /><stop offset="1" stop-color="#d8f0f8" /></linearGradient></defs>
  <g id="{sc}-A">
  <rect x="-400" y="-400" width="1880" height="1400" fill="url(#{sc}-sky)" />
  <circle id="{sc}-sun" cx="960" cy="760" r="70" fill="#fff4c8" />
  <rect x="90" y="820" width="900" height="600" fill="#efe2c6" /><rect x="70" y="800" width="940" height="34" fill="#d9c49a" />
  {win}
  <rect x="470" y="1180" width="140" height="240" fill="#8a5a3a" /><rect x="480" y="1190" width="58" height="230" fill="#9fc8e8" opacity="0.7" /><rect x="542" y="1190" width="58" height="230" fill="#9fc8e8" opacity="0.7" />
  <rect x="-400" y="1400" width="1880" height="1100" fill="#d9c7a8" /><rect x="-400" y="1400" width="1880" height="40" fill="#9cc36b" />
  <path d="M-400,1600 L1480,1600" stroke="#cbb796" stroke-width="6" /><path d="M-400,1760 L1480,1760" stroke="#cbb796" stroke-width="6" />
  {tree(sc + "-t1", 40, 1080, 130)}{tree(sc + "-t2", 1040, 1060, 140, "#7fae62", "#6a9850")}
  <g><rect x="700" y="1376" width="190" height="16" rx="5" fill="#8a5a3a" /><rect x="712" y="1392" width="10" height="34" fill="#5c3c2b" /><rect x="868" y="1392" width="10" height="34" fill="#5c3c2b" /></g>
  {walkers}
  {bird(sc + "-b1", 200, 900)}{bird(sc + "-b2", 250, 930, 0.8)}{bird(sc + "-b3", 140, 950, 0.7)}
  {place2(f1, F_DIMAS, 200, 1800)}
  {place2(f3, F_RINA, 1010, 1800)}
  {place2(a, ARSYA, 470, 1800)}
  {place2(f2, F_BAYU, 800, 1800)}
  </g>'''
    room, lts = kos_room(sc)
    night = f'''<g id="{sc}-B" opacity="0">{room}{kos_bed()}{add_to_head(place2(an, ARSYA, 330, 1706), an, wet_eyes(an))}
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-dl)" /><rect x="-400" y="-400" width="1880" height="2720" fill="#070a16" opacity="0.25" /></g>'''
    fh, fj = frame_common(sc, D, "SIANG · HALAMAN KAMPUS", "MALAM · KAMAR KOS", SW)
    body = svg_open(sc) + day + night + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c1"])
    js = rig(a, f1, f2, f3, an, "s1w1", "s1w2") + [
        f'faceSet(tl, "{a}", 0, "happy", "laugh", false);', f'faceSet(tl, "{f1}", 0, "happy", "laugh", false);',
        f'faceSet(tl, "{f2}", 0, "happy", "smile", false);', f'faceSet(tl, "{f3}", 0, "happy", "laugh", false);',
        f'faceSet(tl, "s1w1", 0, "open", "smile", false);', f'faceSet(tl, "s1w2", 0, "open", "smile", false);',
        SET(f"#{f2}-flip", f'scaleX: -1, svgOrigin: "{PV["flip"]}"', 0),
        CAM(sc, cam(470, 1400, 1.12, 470, 1400), cam(640, 1400, 1.12, 560, 1400), SW, 0, "sine.inOut"),
        sway(sc + "-t1", 40, 1420), sway(sc + "-t2", 1040, 1420, 2, 2.1, 4, 0.3),
        FT(f"#{sc}-sun", 'scale: 1, svgOrigin: "960 760"', 'scale: 1.06, svgOrigin: "960 760", duration: 1.5, yoyo: true, repeat: 3, ease: "sine.inOut"', 0),
        fly(sc + "-b1", 700, SW, 0), fly(sc + "-b2", 680, SW, 0.1, -60), fly(sc + "-b3", 720, SW, 0.2, -30),
        FT(f"#{sc}-wk1", "x: 0", f'x: 700, duration: {SW}, ease: "none"', 0), FT(f"#{sc}-wk2", "x: 0", f'x: -760, duration: {SW}, ease: "none"', 0),
        SET("#s1w2-flip", f'scaleX: -1, svgOrigin: "{PV["flip"]}"', 0),
    ] + walk_js("s1w1", 0, SW, step=0.55, amp=14, bob=4) + walk_js("s1w2", 0, SW, step=0.55, amp=14, bob=4) + [
        # tertawa bareng, Arsya menepuk bahu Bayu
        R(a, "armR", 0, -78, 0.35, 0.6), R(a, "armR", -78, -66, 0.12, 1.2), R(a, "armR", -66, -78, 0.12, 1.32), R(a, "armR", -78, -66, 0.12, 1.6), R(a, "armR", -66, -78, 0.12, 1.72),
        R(a, "armR", -78, 0, 0.4, 3.4),
        R(a, "head", 0, 5, 0.3, 0.5), R(a, "head", 5, -4, 0.4, 2.2),
        R(f1, "head", 0, 6, 0.3, 0.7), R(f2, "head", 0, -6, 0.3, 0.9), R(f3, "head", 0, -5, 0.3, 1.1),
        FT(f"#{a}-body", "y: 0", 'y: -8, duration: 0.18, yoyo: true, repeat: 5, ease: "sine.inOut"', 0.4),
        FT(f"#{f1}-body", "y: 0", 'y: -6, duration: 0.2, yoyo: true, repeat: 5, ease: "sine.inOut"', 0.6),
        FT(f"#{f3}-body", "y: 0", 'y: -6, duration: 0.2, yoyo: true, repeat: 3, ease: "sine.inOut"', 2.4),
        R(f1, "armL", 0, 20, 0.3, 2.3), R(f1, "armL", 20, 0, 0.4, 3.3),
    ] + laughs(a, [0.4, 1.3, 2.1, 2.9, 3.7]) + laughs(f1, [0.5, 1.5, 2.6]) + laughs(f3, [1.0, 2.3, 3.3]) + talk(f2, [2.0, 2.2, 2.4, 2.6], rest="smile", eyes="happy") + [
        f'faceSet(tl, "{a}", 4.5, "happy", "smile", false);',
        # MALAM
        SET(f"#{sc}-A", "opacity: 0", SW), SET(f"#{sc}-B", "opacity: 1", SW),
        CAM(sc, cam(400, 1300, 1.25, 540, 1330), cam(360, 1200, 1.5, 540, 1330), D - SW, SW, "sine.inOut"),
        f'faceSet(tl, "{an}", {SW}, "open", "smile", false);', SET(f"#{an}-eyeballs", "x: 3", SW),
        rain_js(sc, D, 380, 700), bulbs_js(sc, D),
        f'faceSet(tl, "{an}", {SW+0.55:.2f}, "open", "soft", false);',
        f'faceSet(tl, "{an}", {SW+1.0:.2f}, "open", "flat", true);',
        FT(f"#{an}-eyeballs", "x: 3, y: 0", 'x: 0, y: 6, duration: 0.5', SW + 1.0), R(an, "head", 0, -5, 0.6, SW + 1.0),
        FT(f"#{an}-body", "y: 0", 'y: 8, duration: 0.8, ease: "sine.inOut"', SW + 1.0),
        FT(f"#{an}-wet", "opacity: 0", "opacity: 1, duration: 0.6", SW + 1.6),
        f'blink(tl, "{an}", {SW+2.2:.2f});',
    ] + city_js(sc, lts, D) + fj + sub_js(sc + "-sub", w, LAYOUT["c1"], D)
    write("k1", body, js)
    SC.append(("k1", D, "c1", O))

# =====================================================================
# ADEGAN 2 — halte kota siang (jadi sandaran) -> kasur lantai malam (dari atas)
# =====================================================================
def motor(id_, x, y, body="#c25b3f", helm="#f3e6d0"):
    return (f'<g id="{id_}"><circle cx="{x-40}" cy="{y}" r="18" fill="#1d1a1f" /><circle cx="{x+40}" cy="{y}" r="18" fill="#1d1a1f" />'
            f'<path d="M{x-56},{y-8} L{x+50},{y-8} L{x+40},{y-40} L{x-30},{y-40}Z" fill="{body}" />'
            f'<rect x="{x-16}" y="{y-100}" width="34" height="62" rx="12" fill="#3b4a66" /><circle cx="{x}" cy="{y-118}" r="22" fill="{helm}" />'
            f'<rect x="{x+30}" y="{y-60}" width="8" height="26" fill="#1d1a1f" /></g>')

def scene2():
    sc, D, O, SW = "s2", 13.1, 0.35, 5.9
    a, f1, f2, f3, f4, an = "s2a", "s2d", "s2b", "s2r", "s2s", "s2n"
    w = mkwords(O, VO["c2"])
    shops = ""
    for i, (x, c, nm) in enumerate([(-60, "#c25b3f", "WARUNG"), (300, "#5f8a4a", "FOTOKOPI"), (660, "#5b7fb8", "LAUNDRY")]):
        stripes = "".join(f'<rect x="{x + k*40}" y="1010" width="20" height="56" fill="#fff" opacity="0.85" />' for k in range(9))
        shops += (f'<rect x="{x}" y="900" width="350" height="360" fill="#f0e4cc" /><rect x="{x}" y="1010" width="350" height="56" fill="{c}" />{stripes}'
                  f'<rect x="{x+30}" y="930" width="290" height="60" rx="8" fill="{c}" /><text x="{x+175}" y="972" text-anchor="middle" font-family="Poppins" font-size="34" font-weight="700" fill="#fff">{nm}</text>'
                  f'<rect x="{x+40}" y="1090" width="270" height="170" fill="#9fc8e8" opacity="0.8" /><rect x="{x+40}" y="1090" width="270" height="30" fill="#fff" opacity="0.3" />')
    day = f'''
  <defs><linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fd0f0" /><stop offset="1" stop-color="#e2f3fa" /></linearGradient></defs>
  <g id="{sc}-A">
  <rect x="-400" y="-400" width="1880" height="1700" fill="url(#{sc}-sky)" />
  <g fill="#fff" opacity="0.9"><ellipse id="{sc}-cl1" cx="200" cy="780" rx="110" ry="34" /><ellipse id="{sc}-cl2" cx="820" cy="840" rx="90" ry="28" /></g>
  {shops}
  <rect x="-400" y="1260" width="1880" height="170" fill="#5c5f6a" /><path d="M-400,1345 L1480,1345" stroke="#e9e4da" stroke-width="6" stroke-dasharray="40 30" />
  {motor(sc + "-m1", -200, 1380)}{motor(sc + "-m2", 1300, 1330, "#2d6a8a", "#d9a441")}
  <rect x="-400" y="1430" width="1880" height="1100" fill="#cdbfa6" /><rect x="-400" y="1430" width="1880" height="14" fill="#a89a82" />
  <g><rect x="110" y="1080" width="16" height="600" fill="#3a4258" /><rect x="954" y="1080" width="16" height="600" fill="#3a4258" />
    <rect x="80" y="1062" width="920" height="30" rx="6" fill="#3a4258" /><rect x="80" y="1092" width="920" height="10" fill="#5b7fb8" />
    <rect x="200" y="1560" width="680" height="18" rx="6" fill="#8a5a3a" /></g>
  {bird(sc + "-b1", 900, 880)}{bird(sc + "-b2", 950, 910, 0.8)}
  {place2(f3, F_RINA, 40, 1820, 0.98)}
  {place2(f4, F_SARI, 1040, 1820, 0.98)}
  {place2(f1, F_DIMAS, 240, 1820)}
  {place2(f2, F_BAYU, 840, 1820)}
  {place2(a, ARSYA, 540, 1820)}
  </g>'''
    rr = random.Random(5)
    planks = "".join(f'<path d="M-400,{y} L1480,{y}" stroke="#2e2634" stroke-width="4" />' for y in range(820, 2000, 90))
    lights = "".join(f'<rect id="{sc}-cl{i}" x="{rr.randint(870, 1010)}" y="{rr.randint(1500, 1760)}" width="14" height="10" fill="{c}" opacity="0.6" />'
                     for i, c in enumerate(["#ffd27a", "#9fc0ff", "#ff9f6b", "#ffd27a", "#bfe0ff", "#ffd27a"]))
    ghost = (f'<g id="{sc}-ghost" opacity="0">'
             f'<path d="M300,1196 L440,1250" stroke="{F_DIMAS["skin"]}" stroke-width="26" stroke-linecap="round" /><circle cx="442" cy="1252" r="17" fill="{F_DIMAS["skin"]}" />'
             f'<path d="M780,1196 L640,1250" stroke="{F_BAYU["skin"]}" stroke-width="26" stroke-linecap="round" /><circle cx="638" cy="1252" r="17" fill="{F_BAYU["skin"]}" /></g>')
    fan = (f'<g id="{sc}-fan" opacity="0.22">' + "".join(f'<ellipse cx="540" cy="1000" rx="46" ry="210" fill="#000" transform="rotate({ang} 540 1210)" />' for ang in (0, 120, 240))
           + '<circle cx="540" cy="1210" r="30" fill="#000" /></g>')
    night = f'''<g id="{sc}-B" opacity="0">
  <rect x="-400" y="-400" width="1880" height="2720" fill="#3a3140" />{planks}
  <path d="M860,1400 L1080,1360 L1080,1840 L900,1880Z" fill="#9fc0ff" opacity="0.12" />{lights}
  <rect x="200" y="900" width="680" height="1000" rx="30" fill="#5e6a8a" /><rect x="214" y="914" width="652" height="972" rx="24" fill="#8e9ab8" />
  <rect x="330" y="950" width="420" height="140" rx="50" fill="#c3cadb" />
  {place2(an, ARSYA, 540, 1630, 0.95)}
  <path d="M214,1420 L866,1420 L866,1886 L214,1886Z" fill="#4a5c88" /><path d="M214,1420 L866,1420 L866,1452 L214,1452Z" fill="#e2e6f0" opacity="0.7" />
  {ghost}
  <g><circle cx="980" cy="1160" r="34" fill="#efe6d6" /><circle cx="980" cy="1160" r="24" fill="#7a4a26" /><path d="M1012,1152 q18,4 12,20" fill="none" stroke="#efe6d6" stroke-width="7" /></g>
  <g><circle cx="110" cy="1420" r="44" fill="#efe4d1" stroke="#1a1410" stroke-width="6" /><line x1="110" y1="1420" x2="110" y2="1394" stroke="#1a1410" stroke-width="5" />
    <line x1="110" y1="1420" x2="128" y2="1430" stroke="#1a1410" stroke-width="4" /><line id="{sc}-sec" x1="110" y1="1426" x2="110" y2="1386" stroke="#b5452f" stroke-width="2.5" /></g>
  <g><rect x="60" y="1620" width="70" height="120" rx="10" fill="#15171f" /><rect x="66" y="1628" width="58" height="104" rx="6" fill="#26304a" /></g>
  <g><rect x="930" y="1700" width="130" height="30" fill="#c25b3f" /><rect x="936" y="1672" width="120" height="28" fill="#d9a441" /></g>
  {fan}
  <rect x="-400" y="-400" width="1880" height="2720" fill="#060914" opacity="0.32" /></g>'''
    fh, fj = frame_common(sc, D, "SIANG · HALTE DEPAN KAMPUS", "MALAM · LANGIT-LANGIT KAMAR", SW)
    body = svg_open(sc) + day + night + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c2"])
    js = rig(a, f1, f2, f3, f4, an) + [
        f'faceSet(tl, "{a}", 0, "happy", "laugh", false);',
        f'faceSet(tl, "{f1}", 0, "happy", "smile", false);', f'faceSet(tl, "{f2}", 0, "happy", "smile", false);',
        f'faceSet(tl, "{f3}", 0, "open", "smile", false);', f'faceSet(tl, "{f4}", 0, "open", "smile", false);',
        CAM(sc, cam(540, 1450, 1.0, 540, 1450), cam(540, 1400, 1.12, 540, 1420), SW, 0, "sine.inOut"),
        FT(f"#{sc}-m1", "x: 0", f'x: 1500, duration: 2.6, ease: "none"', 0.2), FT(f"#{sc}-m2", "x: 0", f'x: -1600, duration: 3.0, ease: "none"', 2.0),
        FT(f"#{sc}-cl1", "x: 0", f'x: 60, duration: {SW}, ease: "none"', 0), FT(f"#{sc}-cl2", "x: 0", f'x: -50, duration: {SW}, ease: "none"', 0),
        fly(sc + "-b1", -800, SW, 0), fly(sc + "-b2", -760, SW, 0.2, -70),
    ] + laughs(a, [0.3, 1.2, 1.9, 2.7]) + [
        # bantuin semua orang: tangan-tangan bersandar di bahunya
        R(f1, "armR", 0, -78, 0.4, 2.9), R(f2, "armL", 0, 78, 0.4, 3.25),
        R(f3, "armR", 0, -76, 0.4, 3.55), R(f4, "armL", 0, 76, 0.4, 3.85),
        R(f1, "head", 0, 8, 0.4, 2.9), R(f2, "head", 0, -8, 0.4, 3.25), R(f3, "head", 0, 6, 0.4, 3.55), R(f4, "head", 0, -6, 0.4, 3.85),
        f'faceSet(tl, "{f1}", 3.0, "closed", "smile", false);', f'faceSet(tl, "{f2}", 3.4, "closed", "smile", false);',
        f'faceSet(tl, "{f3}", 3.7, "happy", "smile", false);', f'faceSet(tl, "{f4}", 4.0, "happy", "smile", false);',
        # "sandaran": dia menahan semuanya, bahu ditegakkan
        FT(f"#{a}-body", "y: 0", 'y: 10, duration: 0.25, ease: "power2.out"', 4.75),
        FT(f"#{a}-body", "y: 10", 'y: 2, duration: 0.6, ease: "sine.inOut"', 5.05),
        R(a, "armL", 0, 10, 0.3, 4.75), R(a, "armR", 0, -10, 0.3, 4.75),
        f'faceSet(tl, "{a}", 4.8, "happy", "smile", false);',
        # MALAM: dari atas, menatap langit-langit
        SET(f"#{sc}-A", "opacity: 0", SW), SET(f"#{sc}-B", "opacity: 1", SW),
        CAM(sc, cam(540, 1300, 1.0, 540, 1350), cam(540, 1100, 1.55, 540, 1330), D - SW, SW, "sine.inOut"),
        f'faceSet(tl, "{an}", {SW}, "open", "flat", true);',
        SET(f"#{an}-armL", f'rotation: 8, svgOrigin: "{PV["armL"]}"', SW), SET(f"#{an}-armR", f'rotation: -8, svgOrigin: "{PV["armR"]}"', SW),
        FT(f"#{sc}-ghost", "opacity: 0.55", 'opacity: 0, duration: 1.2, ease: "power1.in"', SW + 0.2),
        f'tl.fromTo("#{sc}-fan", {{ rotation: 0, svgOrigin: "540 1210" }}, {{ rotation: 360 * {round((D-SW)*0.9)}, svgOrigin: "540 1210", duration: {D-SW:.2f}, ease: "none" }}, {SW});',
        tick_js(f"#{sc}-sec", "110 1420", D),
        breathe(an, 1.6, 3, SW, 1.02, "scaleX"),
        f'blink(tl, "{an}", {SW+1.4:.2f});', f'blink(tl, "{an}", {SW+4.0:.2f});',
        FT(f"#{an}-eyeballs", "x: 0, y: 0", 'x: -6, y: 4, duration: 0.4', 10.4), FT(f"#{an}-eyeballs", "x: -6, y: 4", 'x: 0, y: 0, duration: 0.5', 11.4),
    ] + [FT(f"#{sc}-cl{i}", "opacity: 0.6", f'opacity: 0.1, duration: 0.3, yoyo: true, repeat: 5, repeatDelay: {0.4 + i*0.13:.2f}', SW + 0.3 + i * 0.4) for i in range(6)] + fj + sub_js(sc + "-sub", w, LAYOUT["c2"], D)
    write("k2", body, js)
    SC.append(("k2", D, "c2", O))

# =====================================================================
# ADEGAN 3 — layar HP penuh chat minta tolong
# =====================================================================
CHATS = [("Dimas", "bro sabtu bisa bantu pindahan?", "#d9a441", "3"), ("Grup Kelas", "tolong kerjain bagian PPT ya", "#5f8a4a", "12"),
         ("Rina", "temenin aku ke klinik besok ya", "#7da35a", "2"), ("Bayu", "pinjem catatan dong, urgent", "#5b7fb8", "1"),
         ("Sari", "aku butuh saran, bisa telpon?", "#c25b3f", "4"), ("Kak Nia", "bisa jemput adek jam 4?", "#8c6a5d", "1"),
         ("Andi", "dengerin curhatku bentar ya", "#6f8f7a", "6"), ("Bu Kos", "titip benerin keran depan ya", "#a8565a", "1"),
         ("Raka", "besok bantuin lagi ya, makasih!", "#3b4a66", "2")]

def chat_rows(sc, x0, y0, w_):
    s = ""
    for i, (nm, msg, c, n) in enumerate(CHATS):
        y = y0 + i * 132
        s += (f'<g><rect x="{x0}" y="{y}" width="{w_}" height="132" fill="#fff" /><path d="M{x0+120},{y+131} L{x0+w_},{y+131}" stroke="#e6e8ee" stroke-width="2" />'
              f'<circle cx="{x0+62}" cy="{y+66}" r="40" fill="{c}" /><text x="{x0+62}" y="{y+80}" text-anchor="middle" font-family="Poppins" font-size="36" font-weight="700" fill="#fff">{nm[0]}</text>'
              f'<text x="{x0+122}" y="{y+56}" font-family="Poppins" font-size="30" font-weight="700" fill="#1d1a1f">{nm}</text>'
              f'<text x="{x0+122}" y="{y+98}" font-family="Poppins" font-size="25" font-weight="500" fill="#6b7080">{msg}</text>'
              f'<text x="{x0+w_-26}" y="{y+52}" text-anchor="end" font-family="Poppins" font-size="21" font-weight="500" fill="#2fa56a">23.{40 - i*3:02d}</text>'
              f'<circle cx="{x0+w_-44}" cy="{y+92}" r="19" fill="#2fa56a" /><text x="{x0+w_-44}" y="{y+101}" text-anchor="middle" font-family="Poppins" font-size="21" font-weight="700" fill="#fff">{n}</text></g>')
    return s

def face_close(sc, p, x=540, y=1900, s=1.25, phone=True):
    ph = ('<g><rect x="-34" y="-330" width="68" height="112" rx="10" fill="#15171f" /><rect x="-28" y="-322" width="56" height="94" rx="6" fill="#bfe0ff" /></g>' if phone else "")
    return place2(p, ARSYA, x, y, s, extra=ph)

def scene3():
    sc, D, O = "s3", 8.4, 0.35
    p = "s3a"
    w = mkwords(O, VO["c3"])
    room, lts = kos_room(sc, lamp=0.25, rain_n=26)
    PX, PY0, PW = 190, 880, 700
    banners = "".join(f'<g id="{sc}-ban{i}" opacity="0"><rect x="{PX+30}" y="{PY0+40}" width="{PW-60}" height="110" rx="22" fill="#f4f6fb" stroke="#d6dae4" stroke-width="2" />'
                      f'<circle cx="{PX+86}" cy="{PY0+95}" r="28" fill="{c}" /><text x="{PX+130}" y="{PY0+86}" font-family="Poppins" font-size="25" font-weight="700" fill="#1d1a1f">{nm}</text>'
                      f'<text x="{PX+130}" y="{PY0+122}" font-family="Poppins" font-size="23" font-weight="500" fill="#6b7080">{msg}</text></g>'
                      for i, (nm, msg, c) in enumerate([("Dimas", "bro, jadi bisa kan?", "#d9a441"), ("Grup Kelas", "@kamu bagianmu udah?", "#5f8a4a"), ("Rina", "kamu yang paling ngerti aku", "#7da35a")]))
    ui = f'''<g id="{sc}-ui" opacity="0">
    <defs><clipPath id="{sc}-scr"><rect x="{PX+20}" y="{PY0+20}" width="{PW-40}" height="1200" rx="40" /></clipPath></defs>
    <rect x="-400" y="-400" width="1880" height="2720" fill="#141826" />
    <rect x="{PX}" y="{PY0}" width="{PW}" height="1300" rx="70" fill="#15171f" />
    <g clip-path="url(#{sc}-scr)">
      <rect x="{PX+20}" y="{PY0+20}" width="{PW-40}" height="1200" fill="#fff" />
      <g id="{sc}-list">{chat_rows(sc, PX+20, PY0+200, PW-40)}</g>
      <rect x="{PX+20}" y="{PY0+20}" width="{PW-40}" height="180" fill="#2fa56a" />
      <text x="{PX+60}" y="{PY0+130}" font-family="Poppins" font-size="46" font-weight="700" fill="#fff">Chat</text>
      <text x="{PX+PW-60}" y="{PY0+130}" text-anchor="end" font-family="Poppins" font-size="30" font-weight="600" fill="#e2f5ea">41 belum dibaca</text>
      {banners}
    </g></g>'''
    glow = (f'<defs><radialGradient id="{sc}-bg"><stop offset="0" stop-color="#9fc0ff" stop-opacity="0.9" /><stop offset="1" stop-color="#9fc0ff" stop-opacity="0" /></radialGradient></defs>'
            f'<ellipse id="{sc}-blue" cx="540" cy="1300" rx="300" ry="360" fill="url(#{sc}-bg)" opacity="0.4" />')
    world = f'<g id="{sc}-room">{room}<rect x="-400" y="-400" width="1880" height="2720" fill="#060914" opacity="0.4" />{add_to_head(face_close(sc, p), p, wet_eyes(p))}{glow}</g>' + ui
    fh, fj = frame_common(sc, D, "KAMAR KOS · 23.40")
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c3"])
    U1, U2 = 1.05, 4.85
    js = rig(p) + [
        SET(f"#{p}-armR", f'rotation: 32, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{p}-armL", f'rotation: -26, svgOrigin: "{PV["armL"]}"', 0),
        f'faceSet(tl, "{p}", 0, "open", "soft", false);', SET(f"#{p}-eyeballs", "y: 6", 0), SET(f"#{p}-head", f'rotation: 0, svgOrigin: "{PV["head"]}"', 0),
        CAM(sc, cam(540, 1250, 1.05, 540, 1300), cam(540, 1250, 1.12, 540, 1300), U1, 0, "sine.inOut"),
        rain_js(sc, D, 380, 700), bulbs_js(sc, D),
        f'faceSet(tl, "{p}", 0.4, "open", "smile", false);',
        # masuk ke layar
        SET(f"#{sc}-ui", "opacity: 1", U1), SET(f"#{sc}-room", "opacity: 0", U1),
        CAM(sc, cam(540, 1300, 1.25, 540, 1300), cam(540, 1300, 1.0, 540, 1300), 0.35, U1, "power2.out"),
        CAM(sc, cam(540, 1300, 1.0, 540, 1300), cam(540, 1300, 1.04, 540, 1300), U2 - U1 - 0.4, U1 + 0.4, "sine.inOut"),
        FT(f"#{sc}-list", "y: 0", f'y: -560, duration: {U2 - U1 - 0.3:.2f}, ease: "power1.inOut"', U1 + 0.2),
    ] + sum([[FT(f"#{sc}-ban{i}", "opacity: 0, y: -60", 'opacity: 1, y: 0, duration: 0.25, ease: "power3.out"', t),
              FT(f"#{sc}-ban{i}", "opacity: 1, y: 0", 'opacity: 0, y: -60, duration: 0.25, ease: "power2.in"', t + 0.85)] for i, t in enumerate([1.5, 2.55, 3.6])], []) + [
        # kembali ke wajah: senyum hilang, mata berkaca
        SET(f"#{sc}-ui", "opacity: 0", U2), SET(f"#{sc}-room", "opacity: 1", U2),
        CAM(sc, cam(540, 1240, 1.35, 540, 1300), cam(540, 1220, 1.6, 540, 1300), D - U2, U2, "sine.inOut"),
        f'faceSet(tl, "{p}", {U2}, "open", "soft", false);',
        f'faceSet(tl, "{p}", {U2+0.5:.2f}, "open", "flat", true);',
        FT(f"#{p}-wet", "opacity: 0", "opacity: 1, duration: 0.7", U2 + 0.7),
        FT(f"#{sc}-blue", "opacity: 0.4", 'opacity: 0.55, duration: 0.4, yoyo: true, repeat: 3, ease: "sine.inOut"', U2),
        f'blink(tl, "{p}", {U2+1.6:.2f});',
        FT(f"#{p}-eyeballs", "x: 0, y: 6", 'x: -4, y: 2, duration: 0.4', U2 + 2.3),
    ] + city_js(sc, lts, D) + fj + sub_js(sc + "-sub", w, LAYOUT["c3"], D)
    write("k3", body, js)
    SC.append(("k3", D, "c3", O))

# =====================================================================
# ADEGAN 4 — menyusuri dinding: papan gabus, kalender penuh janji, foto lama
# =====================================================================
def scene4():
    sc, D, O = "s4", 8.2, 0.35
    p, q1, q2 = "s4a", "s4p1", "s4p2"
    w = mkwords(O, VO["c4"])
    notes = [("bantu Dimas", "pindahan", "#ffe08a", -4), ("fotokopi", "materi Rina", "#bfe3c0", 3), ("anter Bayu", "ke stasiun", "#ffc7b8", -2), ("ajarin Andi", "statistik", "#c7d7ff", 5)]
    cork = '<rect x="40" y="880" width="380" height="420" rx="10" fill="#b0855a" /><rect x="52" y="892" width="356" height="396" fill="#c99a6a" />'
    for i, (l1, l2, c, rot) in enumerate(notes):
        x, y = 70 + (i % 2) * 170, 910 + (i // 2) * 190
        cork += (f'<g transform="rotate({rot} {x+75} {y+80})"><rect x="{x}" y="{y}" width="150" height="150" fill="{c}" /><circle cx="{x+75}" cy="{y+10}" r="7" fill="#c0392b" />'
                 f'<text x="{x+75}" y="{y+70}" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="600" fill="#3a2a25">{l1}</text>'
                 f'<text x="{x+75}" y="{y+100}" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="600" fill="#3a2a25">{l2}</text></g>')
    tasks = ["bantu", "anter", "temenin", "rapat", "jemput", "bantu", "ngajar", "anter", "dengerin", "bantu", "jemput", "temenin", "rapat", "bantu",
             "anter", "nolongin", "temenin", "bantu", "ngajar", "jemput", "anter", "bantu", "dengerin", "rapat", "bantu", "temenin", "anter", "bantu"]
    cal = '<rect x="470" y="860" width="420" height="460" rx="10" fill="#f6efe2" /><rect x="470" y="860" width="420" height="70" rx="10" fill="#3b4a66" /><rect x="470" y="900" width="420" height="30" fill="#3b4a66" />'
    cal += '<text x="680" y="910" text-anchor="middle" font-family="Poppins" font-size="30" font-weight="700" fill="#fff" letter-spacing="4">DESEMBER</text>'
    for k, t in enumerate(tasks):
        r, c = divmod(k, 7)
        cx, cy = 482 + c * 57, 944 + r * 92
        col = ["#ffe08a", "#ffc7b8", "#c7d7ff", "#bfe3c0"][k % 4]
        cal += (f'<rect x="{cx}" y="{cy}" width="54" height="86" rx="4" fill="#fff" stroke="#e2d8c4" stroke-width="2" />'
                f'<text x="{cx+6}" y="{cy+22}" font-family="Poppins" font-size="17" font-weight="600" fill="#7a6a5a">{k+1}</text>'
                f'<rect id="{sc}-tg{k}" x="{cx+3}" y="{cy+34}" width="48" height="40" rx="4" fill="{col}" />'
                f'<text x="{cx+27}" y="{cy+59}" text-anchor="middle" font-family="Poppins" font-size="11.5" font-weight="700" fill="#3a2a25">{t}</text>')
    photo = f'''<g id="{sc}-pol" transform="rotate(6 1060 1060)"><rect x="950" y="900" width="230" height="270" fill="#fbf7ee" /><rect x="966" y="916" width="198" height="190" fill="#f3d79a" />
    <g clip-path="url(#{sc}-pc)">{place2(q1, ARSYA, 1030, 1250, 0.42)}{place2(q2, F_DIMAS, 1105, 1250, 0.42)}</g>
    <path d="M1080,940 q36,-20 66,0 q-6,26 -40,24 l-12,12 l2,-14 q-18,-6 -16,-22Z" fill="#fff" opacity="0.92" />
    <text x="1112" y="952" text-anchor="middle" font-family="Poppins" font-size="12" font-weight="700" fill="#3a2a25">kamu ok?</text>
    <text x="1065" y="1146" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="600" fill="#5a4a3a">2019</text></g>'''
    world = f'''
  <defs><clipPath id="{sc}-pc"><rect x="966" y="916" width="198" height="190" /></clipPath>
    <radialGradient id="{sc}-lg" cx="1240" cy="1380" r="700" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffcf7a" stop-opacity="0.55" /><stop offset="1" stop-color="#ffcf7a" stop-opacity="0" /></radialGradient></defs>
  <rect x="-600" y="-400" width="2400" height="2040" fill="#5a4a40" />
  {"".join(f'<rect x="{x}" y="-400" width="3" height="2040" fill="#000" opacity="0.08" />' for x in range(-600, 1800, 64))}
  <rect x="-600" y="1640" width="2400" height="900" fill="#2a2024" />
  {cork}{cal}{photo}
  {clock(sc, 1330, 960, 48)}
  <rect x="1140" y="1460" width="520" height="24" rx="6" fill="#6b4a32" /><rect x="1160" y="1484" width="20" height="160" fill="#4f3624" /><rect x="1620" y="1484" width="20" height="160" fill="#4f3624" />
  <g><path d="M1520,1460 L1560,1460 L1550,1330 L1530,1330Z" fill="#2a2420" /><path d="M1490,1330 L1590,1330 L1568,1270 L1512,1270Z" fill="#f3d79a" /></g>
  <rect x="1300" y="1420" width="120" height="40" rx="4" fill="#3b4a66" />
  {add_to_head(place2(p, ARSYA, 1280, 1846, 1.0), p, wet_eyes(p))}
  <rect x="1060" y="1600" width="640" height="300" rx="20" fill="#3f3a4a" /><rect x="1060" y="1600" width="640" height="18" rx="8" fill="#5a5368" />
  <rect x="-600" y="-400" width="2400" height="2720" fill="url(#{sc}-lg)" />
  <rect x="-600" y="-400" width="2400" height="2720" fill="#0a0812" opacity="0.18" />'''
    fh, fj = frame_common(sc, D, "KAMAR KOS · DINDING MEJA")
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c4"])
    js = rig(p, q1, q2) + [
        f'faceSet(tl, "{q1}", 0, "happy", "smile", false);', f'faceSet(tl, "{q2}", 0, "happy", "laugh", false);',
        SET(f"#{q2}-armL", f'rotation: 70, svgOrigin: "{PV["armL"]}"', 0),
        f'faceSet(tl, "{p}", 0, "open", "flat", true);', SET(f"#{p}-eyeballs", "x: -7, y: -3", 0), SET(f"#{p}-head", f'rotation: -6, svgOrigin: "{PV["head"]}"', 0),
        # kamera menyusuri dinding kiri -> kanan
        CAM(sc, cam(230, 1090, 1.35, 540, 1260), cam(680, 1090, 1.3, 540, 1240), 2.7, 0, "sine.inOut"),
        CAM(sc, cam(680, 1090, 1.3, 540, 1240), cam(1065, 1040, 1.6, 540, 1240), 1.5, 3.9),
        CAM(sc, cam(1065, 1040, 1.6, 540, 1240), cam(1150, 1300, 0.95, 540, 1330), 1.2, 6.0),
        tick_js(f"#{sc}-sec", "1330 960", D),
    ] + [FT(f"#{sc}-tg{k}", 'scale: 1.4, opacity: 0, svgOrigin: "{0} {1}"'.format(485 + (k % 7) * 57 + 24, 978 + (k // 7) * 92 + 20),
            'scale: 1, opacity: 1, svgOrigin: "{0} {1}", duration: 0.18, ease: "power3.out"'.format(485 + (k % 7) * 57 + 24, 978 + (k // 7) * 92 + 20), 1.2 + k * 0.08)
         for k in range(len(tasks))] + [
        f'blink(tl, "{q1}", 4.6);',
        # menunduk, mengusap mata
        FT(f"#{p}-eyeballs", "x: -7, y: -3", 'x: 0, y: 6, duration: 0.4', 6.6), R(p, "head", -6, 4, 0.5, 6.6),
        FT(f"#{p}-wet", "opacity: 0", "opacity: 1, duration: 0.5", 6.4),
        R(p, "armL", 0, -150, 0.5, 6.95), R(p, "armL", -150, -138, 0.2, 7.45), R(p, "armL", -138, -150, 0.2, 7.65),
        f'faceSet(tl, "{p}", 7.0, "closed", "sad", true);',
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c4"], D, gap=0.06)
    write("k4", body, js)
    SC.append(("k4", D, "c4", O))

# =====================================================================
# ADEGAN 5 — gelap total: "aku capek" diketik lalu dihapus
# =====================================================================
def scene5():
    sc, D, O = "s5", 11.0, 0.5
    p = "s5a"
    w = mkwords(O, VO["c5"])
    txt = "aku capek"
    PX, PY0, PW = 170, 860, 740
    letters = ""
    lx = PX + 70
    for i, ch in enumerate(txt):
        letters += f'<text id="{sc}-ch{i}" x="{lx}" y="{PY0+1104}" font-family="Poppins" font-size="38" font-weight="500" fill="#1d1a1f" opacity="0">{ch if ch != " " else "&#160;"}</text>'
        lx += 22 if ch == " " else (20 if ch in "il" else 24 if ch in "k" else 23)
    ui = f'''<g id="{sc}-ui" opacity="0">
    <defs><clipPath id="{sc}-scr"><rect x="{PX+20}" y="{PY0+20}" width="{PW-40}" height="1160" rx="40" /></clipPath></defs>
    <rect x="-400" y="-400" width="1880" height="2720" fill="#06070c" />
    <g id="{sc}-phone">
    <rect x="{PX}" y="{PY0}" width="{PW}" height="1200" rx="70" fill="#15171f" />
    <g clip-path="url(#{sc}-scr)">
      <rect x="{PX+20}" y="{PY0+20}" width="{PW-40}" height="1160" fill="#efe9df" />
      <rect x="{PX+20}" y="{PY0+20}" width="{PW-40}" height="150" fill="#2f6f58" />
      <circle cx="{PX+100}" cy="{PY0+100}" r="40" fill="#3b4a66" /><text x="{PX+100}" y="{PY0+114}" text-anchor="middle" font-family="Poppins" font-size="36" font-weight="700" fill="#fff">R</text>
      <text x="{PX+160}" y="{PY0+96}" font-family="Poppins" font-size="34" font-weight="700" fill="#fff">Raka</text>
      <text x="{PX+160}" y="{PY0+132}" font-family="Poppins" font-size="22" font-weight="500" fill="#cfe9dd">terakhir dilihat 02.10</text>
      <rect x="{PX+50}" y="{PY0+230}" width="470" height="80" rx="22" fill="#fff" /><text x="{PX+76}" y="{PY0+280}" font-family="Poppins" font-size="25" font-weight="500" fill="#1d1a1f">bro besok bantuin lagi ya</text>
      <rect x="{PX+50}" y="{PY0+330}" width="560" height="80" rx="22" fill="#fff" /><text x="{PX+76}" y="{PY0+380}" font-family="Poppins" font-size="25" font-weight="500" fill="#1d1a1f">kamu emang paling bisa diandelin</text>
      <rect x="{PX+330}" y="{PY0+440}" width="340" height="80" rx="22" fill="#d6f5c9" /><text x="{PX+356}" y="{PY0+490}" font-family="Poppins" font-size="25" font-weight="500" fill="#1d1a1f">siap, aman kok</text>
      <rect x="{PX+40}" y="{PY0+1050}" width="{PW-190}" height="84" rx="42" fill="#fff" />
      {letters}
      <rect id="{sc}-caret" x="{PX+70}" y="{PY0+1072}" width="3" height="42" fill="#2f6f58" />
      <circle id="{sc}-send" cx="{PX+PW-90}" cy="{PY0+1092}" r="42" fill="#2f6f58" /><path d="M{PX+PW-108},{PY0+1074} L{PX+PW-66},{PY0+1092} L{PX+PW-108},{PY0+1110} L{PX+PW-100},{PY0+1092}Z" fill="#fff" />
    </g>
    <g id="{sc}-thumb"><path d="M{PX+PW-40},{PY0+1500} Q{PX+PW-150},{PY0+1300} {PX+PW-110},{PY0+1150} Q{PX+PW-80},{PY0+1110} {PX+PW-50},{PY0+1150} Q{PX+PW+10},{PY0+1300} {PX+PW+40},{PY0+1500}Z" fill="{SK}" />
      <ellipse cx="{PX+PW-82}" cy="{PY0+1150}" rx="18" ry="12" fill="#f6dccb" /></g>
    </g></g>'''
    rr = random.Random(8)
    rshadow = "".join(f'<line class="{sc}-rs" x1="{x:.0f}" y1="{y:.0f}" x2="{x-5:.0f}" y2="{y+60:.0f}" stroke="#000" stroke-width="7" opacity="0.28" />'
                      for x, y in [(rr.uniform(200, 900), rr.uniform(800, 1900)) for _ in range(34)])
    face = f'''<g id="{sc}-face">
    <rect x="-400" y="-400" width="1880" height="2720" fill="#141622" />
    <rect x="-400" y="-400" width="1880" height="2720" fill="#1d2236" />
    {rshadow}
    <g><rect x="840" y="1420" width="220" height="230" rx="10" fill="#1a141a" /><rect x="870" y="1380" width="140" height="44" rx="8" fill="#0c0d12" />
      <text x="940" y="1412" text-anchor="middle" font-family="Poppins" font-size="28" font-weight="600" fill="#ff9f6b">02<tspan id="{sc}-colon">.</tspan>14</text>
      <g id="{sc}-down" opacity="0"><rect x="880" y="1440" width="120" height="16" rx="5" fill="#0d0e14" /></g></g>
    {add_to_head(face_close(sc, p, 470, 2000, 1.45), p, wet_eyes(p))}
    <defs><radialGradient id="{sc}-bg"><stop offset="0" stop-color="#9fc0ff" stop-opacity="0.9" /><stop offset="1" stop-color="#9fc0ff" stop-opacity="0" /></radialGradient></defs>
    <ellipse id="{sc}-blue" cx="470" cy="1320" rx="290" ry="360" fill="url(#{sc}-bg)" opacity="0.42" />
    <rect id="{sc}-dark" x="-400" y="-400" width="1880" height="2720" fill="#020308" opacity="0" />
    </g>'''
    world = face + ui
    fh, fj = frame_common(sc, D, "KAMAR · LAMPU MATI")
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c5"])
    U1, U2 = 2.3, 7.15
    T0 = 2.85  # mulai mengetik (dekat "ketik, aku capek")
    DEL0 = 5.45  # mulai menghapus ("Lalu kamu hapus lagi")
    js = rig(p) + [
        SET(f"#{p}-armR", f'rotation: 32, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{p}-armL", f'rotation: -26, svgOrigin: "{PV["armL"]}"', 0),
        f'faceSet(tl, "{p}", 0, "open", "flat", true);', SET(f"#{p}-eyeballs", "y: 6", 0),
        f'''gsap.utils.toArray("#root .{sc}-rs").forEach((el) => {{ tl.fromTo(el, {{ y: 0 }}, {{ y: {int(D*200)}, duration: {D}, ease: "none", modifiers: {{ y: wrapY(1100) }} }}, 0); }});''',
        f'tl.fromTo("#{sc}-colon", {{ opacity: 1 }}, {{ opacity: 0.15, duration: 0.5, ease: "steps(1)", yoyo: true, repeat: {int(D/0.5)} }}, 0);',
        CAM(sc, cam(470, 1250, 1.2, 540, 1300), cam(470, 1230, 1.35, 540, 1300), U1, 0, "sine.inOut"),
        f'blink(tl, "{p}", 1.2);',
        # close-up layar
        SET(f"#{sc}-ui", "opacity: 1", U1), SET(f"#{sc}-face", "opacity: 0", U1),
        CAM(sc, cam(540, 1460, 0.8, 540, 1450), cam(540, 1500, 0.88, 540, 1480), U2 - U1, U1, "sine.inOut"),
        FT(f"#{sc}-caret", "opacity: 1", 'opacity: 0, duration: 0.4, ease: "steps(1)", yoyo: true, repeat: 11', U1),
        FT(f"#{sc}-thumb", "y: 120", 'y: 0, duration: 0.3, ease: "power2.out"', U1 + 0.2),
    ]
    # ketik huruf demi huruf, lalu hapus huruf demi huruf
    xs, lx = [], PX + 70
    for ch in txt:
        lx += 22 if ch == " " else (20 if ch in "il" else 24 if ch in "k" else 23); xs.append(lx)
    for i in range(len(txt)):
        js.append(SET(f"#{sc}-ch{i}", "opacity: 1", T0 + i * 0.13))
        js.append(SET(f"#{sc}-caret", f"x: {xs[i] - (PX + 70)}", T0 + i * 0.13))
        js.append(FT(f"#{sc}-thumb", "y: 0", 'y: 8, duration: 0.06, yoyo: true, repeat: 1', T0 + i * 0.13))
    for k, i in enumerate(reversed(range(len(txt)))):
        t = DEL0 + k * 0.12
        js.append(SET(f"#{sc}-ch{i}", "opacity: 0", t))
        js.append(SET(f"#{sc}-caret", f"x: {(xs[i-1] if i > 0 else PX + 70) - (PX + 70)}", t))
    js += [
        # jari berhenti di tombol kirim
        FT(f"#{sc}-thumb", "x: 0, y: 0", 'x: -10, y: -40, duration: 0.5, ease: "sine.inOut"', 4.3),
        FT(f"#{sc}-send", 'scale: 1, svgOrigin: "820 1952"', 'scale: 1.08, svgOrigin: "820 1952", duration: 0.3, yoyo: true, repeat: 1, ease: "sine.inOut"', 4.55),
        FT(f"#{sc}-thumb", "x: -10, y: -40", 'x: 0, y: 0, duration: 0.4, ease: "sine.inOut"', 5.15),
        FT(f"#{sc}-thumb", "x: 0, y: 0", 'x: 0, y: 200, duration: 0.5, ease: "power2.in"', 6.7),
        # HP ditelungkupkan, kembali ke wajah dalam gelap
        SET(f"#{sc}-ui", "opacity: 0", U2), SET(f"#{sc}-face", "opacity: 1", U2),
        CAM(sc, cam(470, 1250, 1.5, 540, 1300), cam(560, 1300, 1.15, 540, 1330), D - U2, U2, "sine.inOut"),
        FT(f"#{p}-wet", "opacity: 0", "opacity: 1, duration: 0.6", U2),
        f'faceSet(tl, "{p}", {U2}, "open", "sad", true);',
        FT(f"#{p}-tear", "opacity: 0, y: 0", 'keyframes: [{ opacity: 1, duration: 0.3 }, { y: 26, duration: 1.3, ease: "sine.in" }, { opacity: 0, duration: 0.4 }]', 7.7),
        f'tl.fromTo("#{p}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ keyframes: [{{ scaleY: 1.05, duration: 0.8, ease: "sine.out" }}, {{ scaleY: 1, duration: 1.0, ease: "sine.inOut" }}], svgOrigin: "{PV["torso"]}", immediateRender: false }}, 7.4);',
        R(p, "armR", 32, 0, 0.6, 8.9),
        FT(f"#{sc}-blue", "opacity: 0.42", "opacity: 0, duration: 0.6", 9.0),
        FT(f"#{sc}-down", "opacity: 0", "opacity: 1, duration: 0.3", 9.3),
        FT(f"#{sc}-dark", "opacity: 0", "opacity: 0.35, duration: 0.8", 9.2),
        f'faceSet(tl, "{p}", 9.8, "closed", "sad", true);', SET(f"#{p}-wet", "opacity: 0", 9.8),
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c5"], D)
    write("k5", body, js)
    SC.append(("k5", D, "c5", O))

# =====================================================================
# ADEGAN 6 — dapur kos pagi: satu gelas teh untuk dirinya sendiri
# =====================================================================
def scene6():
    sc, D, O = "s6", 19.0, 0.35
    a, s_, r = "s6a", "s6s", "s6r"
    w = mkwords(O, VO["c6"])
    tiles = "".join(f'<rect x="{x}" y="{y}" width="58" height="38" fill="#8fbf9f" stroke="#7aaa8a" stroke-width="3" />' for x in range(-20, 620, 60) for y in range(1140, 1440, 40))
    rays = "".join(f'<path class="{sc}-ray" d="M{x0},880 L{x0+100},880 L{x0-260},1900 L{x0-460},1900Z" fill="#fff1c4" opacity="0.14" />' for x0 in (700, 830, 940))
    mug_hand = cup(0, -290, fill="#f3ece0")
    world = f'''
  <defs>
    <linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd9a0" /><stop offset="1" stop-color="#cfe6f0" /></linearGradient>
    <radialGradient id="{sc}-sun" cx="860" cy="1000" r="1000" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.5" /><stop offset="1" stop-color="#ffd98a" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-gg"><stop offset="0" stop-color="#fff4d0" stop-opacity="1" /><stop offset="0.35" stop-color="#ffd27a" stop-opacity="0.8" /><stop offset="1" stop-color="#ffb347" stop-opacity="0" /></radialGradient>
    <clipPath id="{sc}-gl"><rect x="650" y="900" width="380" height="560" /></clipPath>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#f0dcc0" />
  <rect x="-400" y="1780" width="1880" height="800" fill="#b89470" />
  {tiles}
  <rect x="-20" y="960" width="600" height="18" fill="#8a5a3a" />
  <rect x="20" y="900" width="46" height="60" rx="8" fill="#d9a441" /><rect x="80" y="910" width="40" height="50" rx="8" fill="#c25b3f" /><rect x="440" y="904" width="44" height="56" rx="8" fill="#7da35a" />
  <g id="{sc}-plant"><path d="M300,960 q-30,60 -10,140 M300,960 q20,70 0,150 M300,960 q40,40 50,110" fill="none" stroke="#5f8a4a" stroke-width="6" />
    <ellipse cx="290" cy="1100" rx="14" ry="8" fill="#6f9a5a" /><ellipse cx="300" cy="1110" rx="14" ry="8" fill="#6f9a5a" /><ellipse cx="350" cy="1070" rx="14" ry="8" fill="#6f9a5a" /><rect x="280" y="930" width="40" height="32" rx="6" fill="#b5654a" /></g>
  {clock(sc, 470, 1050, 40, face_c="#fbf2e2", rim="#5a4030")}
  <rect x="642" y="892" width="396" height="576" fill="#fbf2e2" />
  <g clip-path="url(#{sc}-gl)">
    <rect x="650" y="900" width="380" height="560" fill="url(#{sc}-sky)" />
    <circle id="{sc}-sunc" cx="930" cy="1000" r="48" fill="#fff4d0" />
    <circle cx="720" cy="1300" r="90" fill="#9cc36b" /><circle cx="800" cy="1340" r="80" fill="#8ab35a" /><circle cx="990" cy="1320" r="100" fill="#9cc36b" />
    <g id="{sc}-refl" opacity="0">{place2(r, ARSYA, 860, 1640, 0.7, glow=False, extra=mug_hand)}</g>
    <circle id="{sc}-rglow" cx="860" cy="1374" r="60" fill="url(#{sc}-gg)" opacity="0" />
  </g>
  <line x1="840" y1="892" x2="840" y2="1468" stroke="#fbf2e2" stroke-width="12" />
  {rays}
  <rect x="-20" y="1440" width="620" height="30" rx="6" fill="#f3e6d0" /><rect x="-10" y="1470" width="600" height="320" fill="#8a6a4a" />
  <rect x="20" y="1500" width="170" height="260" rx="8" fill="#7a5a3c" /><rect x="210" y="1500" width="170" height="260" rx="8" fill="#7a5a3c" /><rect x="400" y="1500" width="170" height="260" rx="8" fill="#7a5a3c" />
  <g><rect x="40" y="1420" width="180" height="22" rx="4" fill="#3a3a44" /><circle cx="90" cy="1424" r="18" fill="#26262c" /><circle cx="170" cy="1424" r="18" fill="#26262c" /></g>
  <g id="{sc}-ket"><path d="M50,1412 L130,1412 L122,1340 Q90,1316 58,1340Z" fill="#5f8a4a" /><path d="M54,1366 L14,1340" stroke="#5f8a4a" stroke-width="12" stroke-linecap="round" /><path d="M66,1330 q24,-30 48,0" fill="none" stroke="#3a2a25" stroke-width="7" /></g>
  {steam(sc, "kt", 20, 1330, 1)}
  <g id="{sc}-ph"><rect x="470" y="1426" width="80" height="16" rx="5" fill="#15171f" /><rect id="{sc}-phs" x="476" y="1424" width="68" height="6" rx="3" fill="#bfe0ff" opacity="0" /></g>
  <g id="{sc}-mug0"><rect id="{sc}-tf" x="306" y="1400" width="32" height="38" fill="#b86a2c" />{cup(322, 1440, fill="#f3ece0", tea="none")}</g>
  <g id="{sc}-stand">{place2(a, ARSYA, 300, 1860, extra=f'<g id="{a}-carry" opacity="0">{cup(100, -264, fill="#f3ece0")}</g>')}</g>
  <g id="{sc}-seat" opacity="0">
    <rect x="640" y="1480" width="420" height="40" rx="10" fill="#c99a6a" />
    {place2(s_, ARSYA, 760, 1756, extra=mug_hand)}
    <rect x="620" y="1510" width="460" height="290" rx="16" fill="#a87a4c" /><rect x="620" y="1510" width="460" height="22" rx="8" fill="#c99a6a" />
  </g>
  {steam(sc, "mg", 750, 1440, 2)}
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sun)" />'''
    fh, fj = frame_common(sc, D, "DAPUR KOS · PAGI", hold=True)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c6"], big_last=True)
    WALK_A, WALK_D, SIT = 4.5, 1.6, 6.25
    js = rig(a, s_, r) + [
        f'faceSet(tl, "{a}", 0, "open", "soft", true);', SET(f"#{a}-eyeballs", "x: 2, y: 6", 0),
        SET(f"#{sc}-tf", 'scaleY: 0, svgOrigin: "0 1438"', 0),
        SET(f"#{s_}-armR", f'rotation: 30, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{s_}-armL", f'rotation: -30, svgOrigin: "{PV["armL"]}"', 0),
        SET(f"#{r}-armR", f'rotation: 30, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{r}-armL", f'rotation: -30, svgOrigin: "{PV["armL"]}"', 0),
        SET(f"#{s_}-glow", f'scale: 0.6, svgOrigin: "{PV["glow"]}"', 0),
        f'gsap.utils.toArray("#root .{sc}-ray").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0.14 }}, {{ opacity: 0.26, duration: 2.2 + i * 0.4, ease: "sine.inOut", yoyo: true, repeat: 6 }}, i * 0.3); }});',
        FT(f"#{sc}-sunc", 'scale: 1, svgOrigin: "930 1000"', 'scale: 1.08, svgOrigin: "930 1000", duration: 2, yoyo: true, repeat: 8, ease: "sine.inOut"', 0),
        sway(sc + "-plant", 300, 960, 2, 2.2, 7),
        tick_js(f"#{sc}-sec", "470 1050", D),
        steam_js(sc, "kt", 4.0, 0.5),
        # kamera: tangan & teh -> jendela -> lebar
        CAM(sc, cam(240, 1380, 1.45, 540, 1350), cam(260, 1380, 1.5, 540, 1350), WALK_A, 0, "sine.inOut"),
        # satu gelas teh, untuk dirinya sendiri
        R(a, "armR", 0, -26, 0.4, 0.5), R(a, "armL", 0, 30, 0.4, 0.6),
        FT(f"#{sc}-ket", 'rotation: 0, svgOrigin: "130 1412"', 'rotation: 28, svgOrigin: "130 1412", duration: 0.5, ease: "power2.inOut"', 1.0),
        FT(f"#{sc}-tf", 'scaleY: 0, svgOrigin: "0 1438"', 'scaleY: 1, svgOrigin: "0 1438", duration: 1.4, ease: "sine.inOut"', 1.4),
        FT(f"#{sc}-ket", 'rotation: 28, svgOrigin: "130 1412"', 'rotation: 0, svgOrigin: "130 1412", duration: 0.5, ease: "power2.inOut"', 2.9),
        R(a, "armL", 30, 0, 0.4, 3.0),
        f'faceSet(tl, "{a}", 3.3, "open", "soft", false);',
        FT(f"#{a}-eyeballs", "x: 2, y: 6", 'x: 6, y: 0, duration: 0.3', 3.6),
        # bawa ke bangku jendela
        SET(f"#{sc}-mug0", "opacity: 0", WALK_A - 0.1), SET(f"#{a}-carry", "opacity: 1", WALK_A - 0.1), R(a, "armR", -26, -20, 0.2, WALK_A - 0.1),
        FT(f"#{sc}-stand", "x: 0", f'x: 420, duration: {WALK_D}, ease: "power1.inOut"', WALK_A),
        CAM(sc, cam(260, 1380, 1.5, 540, 1350), cam(820, 1300, 1.3, 540, 1330), 1.8, WALK_A),
    ] + walk_js(a, WALK_A, WALK_D, step=0.5, amp=14, bob=6, arms=False) + [
        SET(f"#{sc}-stand", "opacity: 0", SIT), SET(f"#{sc}-seat", "opacity: 1", SIT),
        steam_js(sc, "mg", D - SIT, 0.5).replace("tl.add(s, i * 0.55)", f"tl.add(s, {SIT + 0.2} + i * 0.55)"),
        f'faceSet(tl, "{s_}", {SIT}, "open", "soft", true);', SET(f"#{s_}-eyeballs", "x: 0, y: 6", SIT),
        breathe(s_, 1.4, 8, SIT, 1.012),
        f'blink(tl, "{s_}", {SIT+0.9:.2f});',
        # HP di dapur menyala, tidak disentuh
        FT(f"#{sc}-phs", "opacity: 0", 'opacity: 1, duration: 0.1', 7.0), FT(f"#{sc}-phs", "opacity: 1", 'opacity: 0, duration: 0.8', 8.3),
        FT(f"#{sc}-ph", "x: 0", 'keyframes: [{ x: -3, duration: 0.05 }, { x: 3, duration: 0.05 }, { x: -3, duration: 0.05 }, { x: 0, duration: 0.05 }]', 7.0),
        FT(f"#{s_}-eyeballs", "x: 0, y: 6", 'x: -5, y: 3, duration: 0.3', 7.1), FT(f"#{s_}-eyeballs", "x: -5, y: 3", 'x: 0, y: 6, duration: 0.4', 7.7),
        # menatap refleksi di jendela
        FT(f"#{s_}-eyeballs", "x: 0, y: 6", 'x: 6, y: -2, duration: 0.4', 8.9), R(s_, "head", 0, 8, 0.5, 8.9),
        FT(f"#{sc}-refl", "opacity: 0", 'opacity: 0.4, duration: 0.8', 8.9),
        f'faceSet(tl, "{r}", 8.9, "open", "soft", true);', SET(f"#{r}-eyeballs", "x: -6, y: -2", 8.9), SET(f"#{r}-head", f'rotation: -8, svgOrigin: "{PV["head"]}"', 8.9),
        CAM(sc, cam(820, 1300, 1.3, 540, 1330), cam(830, 1240, 1.45, 540, 1300), 1.6, 8.9),
        f'faceSet(tl, "{r}", 10.2, "open", "smile", false);', f'faceSet(tl, "{s_}", 10.5, "open", "smile", false);',
        FT(f"#{sc}-rglow", 'opacity: 0, scale: 0.5, svgOrigin: "860 1374"', 'opacity: 0.85, scale: 1.2, svgOrigin: "860 1374", duration: 2.4, ease: "power2.out"', 11.0),
        FT(f"#{s_}-glow", f'opacity: 0, scale: 0.6, svgOrigin: "{PV["glow"]}"', f'opacity: 0.95, scale: 1.3, svgOrigin: "{PV["glow"]}", duration: 3.0, ease: "power2.out"', 11.3),
        # penutup: kamera mundur, pagi makin terang
        CAM(sc, cam(830, 1240, 1.45, 540, 1300), cam(640, 1330, 1.08, 540, 1330), 2.2, 13.9),
        FT(f"#{s_}-eyeballs", "x: 6, y: -2", 'x: 0, y: 0, duration: 0.4', 14.0), R(s_, "head", 8, 0, 0.6, 14.0),
        f'faceSet(tl, "{s_}", 14.4, "happy", "smile", false);',
        f'faceSet(tl, "{s_}", 16.6, "closed", "smile", false);',
        R(s_, "head", 0, -4, 0.8, 16.6, "sine.inOut"),
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c6"], D, hold_last=True, gap=0.06)
    css = ("\n    #s6-scrim { background: radial-gradient(closest-side, rgba(46, 26, 12, 0.78), rgba(46, 26, 12, 0)); top: 600px; height: 340px; }"
           "\n    .sub .big.three .ln { font-size: 54px; line-height: 80px; }"
           "\n    .sub .big.three .ln0 { top: -48px; } .sub .big.three .ln1 { top: 32px; } .sub .big.three .ln2 { top: 112px; }")
    write("k6", body, js, css)
    SC.append(("k6", D, "c6", O))


for fn in (scene1, scene2, scene3, scene4, scene5, scene6):
    fn()

# =====================================================================
# ROOT
# =====================================================================
hosts, audios, t = [], [], 0.0
for cid, dur, key, off in SC:
    dur, off = round(dur / SPEED, 2), off / SPEED
    hosts.append(f'''      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html"
        data-start="{t:.2f}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics"
        data-width="1080" data-height="1920"></div>''')
    audios.append(f'      <audio id="vo-{key}" class="clip" src="assets/vo/{key}f.mp3" data-start="{t+off:.2f}" data-duration="{VO_DUR[key]/SPEED-0.06:.2f}" data-track-index="3" data-volume="1"></audio>')
    t += dur
total = round(t, 2)

open(f"{OUT}/compositions/handle.html", "w").write('''<template>
  <style>
    #root { position: absolute; inset: 0; pointer-events: none; }
    #h-pos { position: absolute; left: 0; top: 344px; width: 1080px; display: flex; justify-content: center; }
    #h-handle { display: flex; align-items: center; gap: 10px;
      padding: 8px 18px 9px 10px; border-radius: 999px; background: rgba(10, 12, 18, 0.5);
      border: 2px solid rgba(255, 255, 255, 0.28);
      font-family: "Poppins"; font-weight: 600; font-size: 28px; color: #fff; }
    #h-dot { width: 30px; height: 30px; border-radius: 50%; background: radial-gradient(circle at 35% 35%, #ffd27a, #f08a5d 60%, #b5452f); }
  </style>
  <div id="root" data-composition-id="handle" data-width="1080" data-height="1920">
    <div id="h-pos"><div id="h-handle"><span id="h-dot"></span><span id="h-name" data-var-text="handle">@arsyatalk</span></div></div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#h-pos", { opacity: 0 }, { opacity: 1, duration: 0.6 }, 0.2);
    window.__timelines["handle"] = tl;
  </script>
</template>
''')

nl = "\n"
open(f"{OUT}/index.html", "w").write(f'''<!doctype html>
<html lang="id" data-composition-variables='[{{"id":"handle","type":"string","label":"Handle","default":"@arsyatalk"}}]'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0b0d14; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
{nl.join(hosts)}
      <div id="handle" data-composition-id="handle" data-composition-src="compositions/handle.html"
        data-start="0" data-duration="{total}" data-track-index="2" data-track-kind="graphics"
        data-width="1080" data-height="1920" style="z-index:10"></div>
{nl.join(audios)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
''')
print("ok", total, [(c, round(d / SPEED, 2)) for c, d, _, _ in SC])
