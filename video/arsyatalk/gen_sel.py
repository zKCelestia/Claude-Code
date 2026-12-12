#!/usr/bin/env python3
"""Generator HyperFrames 'Yang Paling Sakit Bukan Selingkuhnya' (naskah: Muse, suara: ARSYACASSANO, animasi: Liz).
Pemakaian: python3 gen_sel.py <folder-proyek>"""
import json, math, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hfkit import *  # noqa
from cast import ARSYA, CEWEK, place2

OUT = sys.argv[1]
os.makedirs(f"{OUT}/compositions", exist_ok=True)
json.dump({"id": "yang-paling-sakit", "name": "yang-paling-sakit", "createdAt": "2026-12-08T13:00:00.000Z"},
          open(f"{OUT}/meta.json", "w"), indent=2)

COWOK = ARSYA
SPEED = 1.2
SC = []
CSS_X = "\n    .sub .three .ln { font-size: 46px; }"

def write(cid, body, js, css=""):
    js = [j.rstrip(",") for j in js]
    html = scene(cid, body, js, CSS_X + css)
    html = html.replace(f'window.__timelines["{cid}"] = tl;',
        f'tl.paused(false); tl.timeScale({SPEED});\n    const outer = gsap.timeline({{ paused: true }}); outer.add(tl, 0);\n    window.__timelines["{cid}"] = outer;')
    open(f"{OUT}/compositions/{cid}.html", "w").write(html)

def mtx(s, ex, ey):
    return f'attr: {{ transform: "matrix({s} 0 0 {s} {ex:.1f} {ey:.1f})" }}'

def cam(tx, ty, s, sx=540, sy=1300):
    """bingkai: titik dunia (tx,ty) tampil di layar (sx,sy) dengan skala s (matriks, tanpa svgOrigin)."""
    return mtx(s, sx - s * tx, sy - s * ty)

def camo(s, ox, oy, x=0, y=0):
    """setara 'scale: s, x, y, svgOrigin: ox oy'."""
    return mtx(s, ox * (1 - s) + x, oy * (1 - s) + y)

def CAM(sc, a, b, dur, at, ease="power2.inOut"):
    return FT(f"#{sc}-cam", a, f'{b}, duration: {dur}, ease: "{ease}"', at)

def add_to_head(s, p, extra):
    return re.sub(rf'(<path id="{p}-mouth-laugh"[^>]*/>)', lambda m: m.group(1) + extra, s, count=1)

def wet_eyes(p):
    return (f'<g id="{p}-wet" opacity="0"><circle cx="-20" cy="-556" r="4" fill="#fff" /><circle cx="24" cy="-556" r="4" fill="#fff" />'
            f'<path d="M-34,-546 q12,6 24,0 M10,-546 q12,6 24,0" fill="none" stroke="#a9d4ff" stroke-width="3" stroke-linecap="round" /></g>'
            f'<ellipse id="{p}-tear" cx="-30" cy="-538" rx="5" ry="7" fill="#bfe3ff" opacity="0" />')

def talk(p, times, rest="smile", eyes="open"):
    out = []
    for i, t in enumerate(times):
        out.append(f'faceSet(tl, "{p}", {t:.2f}, "{eyes}", "{"talk" if i % 2 == 0 else rest}", false);')
    out.append(f'faceSet(tl, "{p}", {times[-1] + 0.18:.2f}, "{eyes}", "{rest}", false);')
    return out

def cup(x, y, fill="#e8d9c4", tea="#a8642c", id_=""):
    i = f' id="{id_}"' if id_ else ""
    return (f'<g{i}><path d="M{x-20},{y-40} L{x+20},{y-40} L{x+16},{y} L{x-16},{y}Z" fill="{fill}" />'
            f'<ellipse cx="{x}" cy="{y-40}" rx="20" ry="5" fill="{tea}" />'
            f'<path d="M{x+19},{y-32} q16,3 11,18 q-4,7 -14,5" fill="none" stroke="{fill}" stroke-width="5" /></g>')

def breathe(p, d, rep, at, amt=1.012, ax="scaleY"):
    return f'tl.fromTo("#{p}-torso", {{ {ax}: 1, svgOrigin: "{PV["torso"]}" }}, {{ {ax}: {amt}, duration: {d}, ease: "sine.inOut", yoyo: true, repeat: {rep}, svgOrigin: "{PV["torso"]}", immediateRender: false }}, {at});'

# =====================================================================
# DATA SUARA
# =====================================================================
RAW = json.load(open(f"{HERE}/sel/words.json"))
GOLDW = {"c1": "berubah.", "c2": "tengkurap,", "c3": "parfum", "c4": "Lembur,", "c5": "takut", "c6": "dirimu"}
VO = {k: [(w, s, e, "hl" if w == GOLDW[k] else "") for w, s, e in v] for k, v in RAW.items()}
LAYOUT = {
 "c1": [[3, 3], [3, 4]],
 "c2": [[3, 1], [3, 1], [2, 2], [2], [3, 3]],
 "c3": [[3, 2], [3, 3, 3], [3, 3]],
 "c4": [[3], [3, 3], [3, 4], [3, 2]],
 "c5": [[2, 2], [4, 3], [3, 2], [3, 2]],
 "c6": [[3, 3], [5, 2, 2], [3, 2], [3, 2, 2]],
}
VO_DUR = {"c1": 6.92, "c2": 10.92, "c3": 9.40, "c4": 11.23, "c5": 10.19, "c6": 11.96}

# =====================================================================
# RUANG TAMU (adegan 1)
# =====================================================================
SY = 1470
PY = SY + 236

def living_back(sc, lamp=True):
    stripes = "".join(f'<rect x="{x}" y="-400" width="26" height="2040" fill="#fff" opacity="0.035" />' for x in range(-380, 1480, 72))
    cty, lts = city(sc, 180, 480, 1180, 90, 240, 4, prob=0.4)
    svg = f'''
  <defs>
    <linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1122" /><stop offset="1" stop-color="#25335c" /></linearGradient>
    <radialGradient id="{sc}-lampg" cx="985" cy="1040" r="760" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffcf7a" stop-opacity="0.5" /><stop offset="1" stop-color="#ffcf7a" stop-opacity="0" /></radialGradient>
    <clipPath id="{sc}-win"><rect x="180" y="890" width="300" height="290" /></clipPath>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2040" fill="#4a3632" />
  {stripes}
  <rect x="-400" y="1636" width="1880" height="900" fill="#2b201d" />
  <rect x="-400" y="1626" width="1880" height="14" fill="#3a2a25" />
  <g clip-path="url(#{sc}-win)">
    <rect x="180" y="890" width="300" height="290" fill="url(#{sc}-sky)" />
    {cty}
    {rain(sc, 180, 480, 820, 1200, 34, seed=9)}
  </g>
  <rect x="172" y="882" width="316" height="306" fill="none" stroke="#1c1512" stroke-width="16" />
  <line x1="330" y1="882" x2="330" y2="1188" stroke="#1c1512" stroke-width="10" />
  <rect x="160" y="1186" width="340" height="16" fill="#3a2a25" />
  {clock(sc, 800, 960, 44)}
  <g><rect x="580" y="920" width="118" height="96" fill="#d9c49a" /><rect x="588" y="928" width="102" height="80" fill="#e9b97a" />
    <circle cx="620" cy="958" r="12" fill="{ARSYA["skin"]}" /><path d="M606,1008 Q620,972 634,1008Z" fill="{ARSYA["top"]}" />
    <circle cx="656" cy="958" r="12" fill="{CEWEK["skin"]}" /><path d="M642,1008 Q656,972 670,1008Z" fill="{CEWEK["top"]}" />
    <path d="M608,950 l4,-10 l4,8 l4,-10 l4,8 l4,-8 l2,10Z" fill="{ARSYA["hair"]}" /><path d="M644,952 q12,-16 24,0Z" fill="{CEWEK["hair"]}" />
    <path d="M612,962 q8,6 16,0 M648,962 q8,6 16,0" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round" /></g>
  <g id="{sc}-flamp"><line x1="990" y1="1060" x2="990" y2="1630" stroke="#1d1714" stroke-width="10" />
    <ellipse cx="990" cy="1634" rx="56" ry="12" fill="#1d1714" />
    <path d="M936,1062 L1044,1062 L1022,986 L958,986Z" fill="{"#f3d79a" if lamp else "#6b5a45"}" /></g>
  <rect x="130" y="1226" width="820" height="260" rx="44" fill="#56707a" />
  <rect x="160" y="1250" width="370" height="210" rx="30" fill="#5f7b85" /><rect x="550" y="1250" width="370" height="210" rx="30" fill="#5f7b85" />'''
    return svg, lts

def pillow(x, y=1340):
    return (f'<g><rect x="{x-62}" y="{y}" width="124" height="122" rx="26" fill="#d9a441" />'
            f'<circle cx="{x}" cy="{y+60}" r="6" fill="#b8862e" /><path d="M{x-50},{y+12} L{x+50},{y+110}" stroke="#c99637" stroke-width="3" opacity="0.5" /></g>')

def living_front():
    return '''
  <rect x="130" y="1452" width="820" height="190" rx="20" fill="#4a626b" />
  <rect x="130" y="1452" width="820" height="16" rx="8" fill="#6a8892" />
  <rect x="96" y="1336" width="96" height="306" rx="34" fill="#4f6a73" /><rect x="888" y="1336" width="96" height="306" rx="34" fill="#4f6a73" />
  <rect x="150" y="1640" width="18" height="26" fill="#1d1714" /><rect x="912" y="1640" width="18" height="26" fill="#1d1714" />'''

# =====================================================================
# ADEGAN 1 — sofa, jarak satu bantal, HP tengkurap di meja (22.00)
# =====================================================================
def scene1():
    sc, D, O = "s1", 8.2, 0.35
    m, f = "s1m", "s1f"
    w = mkwords(O, VO["c1"])
    back, lts = living_back(sc)
    world = back + pillow(540) + place2(m, ARSYA, 300, PY) + place2(f, CEWEK, 780, PY) + living_front() + f'''
  <rect x="320" y="1728" width="440" height="24" rx="6" fill="#6b5640" /><rect x="344" y="1752" width="18" height="140" fill="#4f3f2e" /><rect x="718" y="1752" width="18" height="140" fill="#4f3f2e" />
  {cup(410, 1728, tea="#7a4a26")}{cup(670, 1728, tea="#7a4a26")}
  <ellipse id="{sc}-leak" cx="540" cy="1727" rx="62" ry="7" fill="#9fc0ff" opacity="0" />
  <g id="{sc}-ph"><rect x="504" y="1710" width="72" height="16" rx="6" fill="#15171f" /><rect x="512" y="1706" width="22" height="6" rx="3" fill="#2a2d38" />
    <circle cx="518" cy="1709" r="2.4" fill="#59607a" /><circle cx="527" cy="1709" r="2.4" fill="#59607a" /></g>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-lampg)" />
  <rect x="-400" y="-400" width="1880" height="2720" fill="#0b1020" opacity="0.16" />'''
    fh, fj = frame_common(sc, D, "RUANG TAMU · 22.00 WIB")
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c1"])
    js = base_js(m) + base_face(m) + base_js(f) + base_face(f) + [
        f'faceSet(tl, "{m}", 0, "open", "flat", false);', f'faceSet(tl, "{f}", 0, "open", "flat", false);',
        f'tl.set("#{m}-eyeballs", {{ x: -4, y: 2 }}, 0);', f'tl.set("#{f}-eyeballs", {{ x: 3, y: 2 }}, 0);',
        CAM(sc, cam(540, 1716, 1.45, 540, 1250), cam(540, 960, 1.0, 540, 960), 4.0, 0),
        rain_js(sc, D, 380, 700), tick_js(f"#{sc}-sec", "800 960", D),
        breathe(m, 1.2, 5, 0.1), breathe(f, 1.3, 5, 0.5),
        R(m, "head", 0, -4, 1.2, 0.4, "sine.inOut"), R(f, "head", 0, 4, 1.2, 0.6, "sine.inOut"),
        f'blink(tl, "{m}", 1.3);', f'blink(tl, "{f}", 2.0);',
        # HP tengkurap bergetar, cahaya bocor di bawahnya
        FT(f"#{sc}-leak", "opacity: 0", 'keyframes: [{ opacity: 0.85, duration: 0.12 }, { opacity: 0.5, duration: 0.3 }, { opacity: 0.85, duration: 0.2 }, { opacity: 0, duration: 0.6 }]', 3.9),
        FT(f"#{sc}-ph", "x: 0", 'keyframes: [{ x: -3, duration: 0.05 }, { x: 3, duration: 0.05 }, { x: -3, duration: 0.05 }, { x: 3, duration: 0.05 }, { x: 0, duration: 0.05 }, { x: 0, duration: 0.25 }, { x: -3, duration: 0.05 }, { x: 3, duration: 0.05 }, { x: 0, duration: 0.05 }]', 3.9),
        # dia cepat melirik HP, lalu pura-pura tidak
        FT(f"#{m}-eyeballs", "x: -4, y: 2", 'x: 5, y: 6, duration: 0.15, ease: "power3.out"', 4.0), R(m, "head", -4, 5, 0.2, 4.0, "power3.out"),
        FT(f"#{m}-eyeballs", "x: 5, y: 6", 'x: -6, y: 0, duration: 0.25', 4.9), R(m, "head", 5, -5, 0.4, 4.9),
        f'faceSet(tl, "{m}", 5.0, "open", "soft", false);',
        # kamu melihat HP itu, lalu melihat dia (saat "berubah")
        FT(f"#{f}-eyeballs", "x: 3, y: 2", 'x: -5, y: 6, duration: 0.3', 4.5), R(f, "head", 4, -3, 0.4, 4.5),
        FT(f"#{f}-eyeballs", "x: -5, y: 6", 'x: -6, y: 0, duration: 0.3', 6.4), R(f, "head", -3, -6, 0.4, 6.4),
        f'faceSet(tl, "{f}", 6.6, "open", "flat", true);',
        f'blink(tl, "{m}", 6.3);', f'blink(tl, "{f}", 7.4);',
        FT(f"#{sc}-flamp", "opacity: 1", 'keyframes: [{ opacity: 0.85, duration: 0.08 }, { opacity: 1, duration: 0.12 }]', 6.6),
    ] + city_js(sc, lts, D) + fj + sub_js(sc + "-sub", w, LAYOUT["c1"], D)
    write("k1", body, js)
    SC.append(("k1", D, "c1", O))

# =====================================================================
# ADEGAN 2 — meja makan, HP terbuka -> HP tengkurap, kaget saat kamu mendekat
# =====================================================================
def chair_back(x):
    return f'<rect x="{x-78}" y="1310" width="156" height="210" rx="22" fill="#4a3022" /><rect x="{x-62}" y="1326" width="124" height="20" rx="8" fill="#5c3c2b" />'

def plate(x, y=1494, food="#c96a3a"):
    return (f'<ellipse cx="{x}" cy="{y}" rx="66" ry="14" fill="#efe6d6" /><path d="M{x-40},{y-2} Q{x},{y-34} {x+40},{y-2}Z" fill="#fbf7ee" />'
            f'<path d="M{x+2},{y-6} q20,-14 34,-2" fill="{food}" />')

def scene2():
    sc, D, O = "s2", 12.0, 0.35
    SW = 5.0
    ma, fa, mb, fb = "s2ma", "s2fa", "s2mb", "s2fb"
    w = mkwords(O, VO["c2"])
    MPY = 1796
    table = '''
  <rect x="130" y="1478" width="820" height="30" rx="8" fill="#8a5a3a" />
  <path d="M136,1506 L944,1506 L930,1722 L150,1722Z" fill="#d9c6a5" />
  <path d="M150,1700 L930,1700" stroke="#b7a07c" stroke-width="8" /><path d="M146,1540 L934,1540" stroke="#c9b48f" stroke-width="5" />'''
    jars = "".join(f'<rect x="{x}" y="{y}" width="44" height="58" rx="8" fill="{c}" opacity="0.85" />' for x, y, c in
                   [(110, 1032, "#d9a441"), (166, 1032, "#c25b3f"), (222, 1032, "#e4c77a"), (850, 1032, "#7da35a"), (906, 1032, "#d9a441")])
    phone_up = f'''<g id="{sc}-pu"><rect x="508" y="1480" width="64" height="14" rx="5" fill="#15171f" /><rect x="512" y="1478" width="56" height="6" rx="3" fill="#bfe0ff" />
    <ellipse cx="540" cy="1470" rx="46" ry="16" fill="#bfe0ff" opacity="0.35" /></g>'''
    phone_dn = f'''<g id="{sc}-pd"><rect x="526" y="1482" width="66" height="14" rx="5" fill="#15171f" /><rect x="532" y="1478" width="20" height="6" rx="3" fill="#2a2d38" /></g>'''
    lock = f'''<g id="{sc}-lock" opacity="0"><rect x="590" y="1300" width="150" height="96" rx="20" fill="#f4f6fb" /><path d="M612,1396 L600,1414 L628,1396Z" fill="#f4f6fb" />
    <rect x="610" y="1336" width="34" height="28" rx="5" fill="#3a4258" /><path d="M616,1336 v-8 a11,11 0 0 1 22,0 v8" fill="none" stroke="#3a4258" stroke-width="5" />
    {"".join(f'<circle id="{sc}-dot{i}" cx="{662 + i*18}" cy="1350" r="6" fill="#3a4258" opacity="0" />' for i in range(4))}</g>'''
    world = f'''
  <defs>
    <radialGradient id="{sc}-lamp" cx="540" cy="1120" r="720" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd27a" stop-opacity="0.55" /><stop offset="1" stop-color="#ffd27a" stop-opacity="0" /></radialGradient>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#5b4032" />
  <rect x="-400" y="1720" width="1880" height="800" fill="#33241d" />
  <rect x="90" y="1090" width="200" height="12" fill="#3a271d" /><rect x="830" y="1090" width="160" height="12" fill="#3a271d" />
  {jars}
  {clock(sc, 900, 960, 40)}
  <g id="{sc}-pend"><line x1="540" y1="880" x2="540" y2="1010" stroke="#1e1612" stroke-width="4" />
    <path d="M478,1060 L602,1060 L572,1008 L508,1008Z" fill="#c9773a" /><ellipse cx="540" cy="1062" rx="22" ry="9" fill="#fff1c4" /></g>
  <g id="{sc}-A">
    {chair_back(430)}{chair_back(650)}
    {place2(ma, ARSYA, 430, MPY)}{place2(fa, CEWEK, 650, MPY)}
    {table}
    {plate(400)}{plate(680, food="#5f8a4a")}
    {phone_up}
  </g>
  <g id="{sc}-B" opacity="0">
    {chair_back(330)}{chair_back(790)}
    {place2(fb, CEWEK, 1250, 1722)}
    {place2(mb, ARSYA, 330, MPY)}
    {table}
    {plate(330)}{plate(790, food="#5f8a4a")}
    {phone_dn}
    {lock}
  </g>
  <rect id="{sc}-glow" x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-lamp)" />
  <rect id="{sc}-cold" x="-400" y="-400" width="1880" height="2720" fill="#1a2540" opacity="0" />'''
    fh, fj = frame_common(sc, D, "DULU · MEJA MAKAN", "SEKARANG · MEJA MAKAN", SW)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c2"])
    js = []
    for p in (ma, fa, mb, fb):
        js += base_js(p) + base_face(p)
    js += [
        f'faceSet(tl, "{ma}", 0, "happy", "smile", false);', f'faceSet(tl, "{fa}", 0, "open", "smile", false);',
        f'tl.set("#{fa}-eyeballs", {{ x: -4, y: 5 }}, 0);', f'tl.set("#{ma}-eyeballs", {{ x: 4, y: 5 }}, 0);',
        f'tl.set("#{sc}-art", {{ filter: "sepia(0.35) saturate(0.9) brightness(1.03)" }}, 0);',
        CAM(sc, cam(540, 1400, 1.0, 540, 1400), cam(540, 1440, 1.1, 540, 1400), SW, 0, "sine.inOut"),
        f'tl.fromTo("#{sc}-pend", {{ rotation: -2, svgOrigin: "540 880" }}, {{ rotation: 2, svgOrigin: "540 880", duration: 1.8, ease: "sine.inOut", yoyo: true, repeat: 5 }}, 0);',
        tick_js(f"#{sc}-sec", "900 960", D),
        # DULU: HP menyala di tengah meja, digeser ke dia, tertawa bareng
        FT(f"#{sc}-pu", "x: 0", 'x: 36, duration: 0.5, ease: "power2.out"', 1.2),
        R(ma, "armR", 0, -40, 0.35, 1.0), R(ma, "armR", -40, 0, 0.4, 1.75),
        R(fa, "head", 0, -6, 0.4, 1.6), R(ma, "head", 0, 6, 0.4, 1.7),
        f'faceSet(tl, "{fa}", 2.2, "happy", "laugh", false);', f'faceSet(tl, "{ma}", 2.3, "happy", "laugh", false);',
        f'faceSet(tl, "{fa}", 3.0, "happy", "smile", false);', f'faceSet(tl, "{ma}", 3.2, "happy", "smile", false);',
        FT(f"#{fa}-eyeballs", "x: -4, y: 5", "x: -6, y: 0, duration: 0.25", 3.6), FT(f"#{ma}-eyeballs", "x: 4, y: 5", "x: 6, y: 0, duration: 0.25", 3.7),
        f'faceSet(tl, "{fa}", 3.9, "open", "smile", false);', f'faceSet(tl, "{ma}", 4.0, "open", "smile", false);',
        # SEKARANG
        f'tl.set("#{sc}-A", {{ opacity: 0 }}, {SW});', f'tl.set("#{sc}-B", {{ opacity: 1 }}, {SW});',
        FT(f"#{sc}-art", 'filter: "sepia(0.35) saturate(0.9) brightness(1.03)"', 'filter: "sepia(0) saturate(0.78) brightness(0.9)", duration: 0.6, ease: "power2.out"', SW),
        FT(f"#{sc}-glow", "opacity: 1", "opacity: 0.55, duration: 0.6", SW), FT(f"#{sc}-cold", "opacity: 0", "opacity: 0.2, duration: 0.6", SW),
        CAM(sc, cam(560, 1488, 1.55, 540, 1330), cam(560, 1488, 1.7, 540, 1330), 1.9, SW, "sine.out"),
        CAM(sc, cam(560, 1488, 1.7, 540, 1330), cam(640, 1400, 1.12, 540, 1400), 1.0, 7.6),
        f'faceSet(tl, "{mb}", {SW}, "open", "flat", false);',
        f'tl.set("#{mb}-eyeballs", {{ y: 5, x: 5 }}, {SW});', f'tl.set("#{mb}-head", {{ rotation: 6, svgOrigin: "{PV["head"]}" }}, {SW});',
        f'faceSet(tl, "{fb}", {SW}, "open", "soft", false);',
        f'blink(tl, "{mb}", 6.0);',
        # password-nya berubah: tangannya ke HP, gembok muncul
        R(mb, "armR", 0, -48, 0.3, 7.55),
        FT(f"#{sc}-lock", 'opacity: 0, scale: 0.6, svgOrigin: "610 1410"', 'opacity: 1, scale: 1, svgOrigin: "610 1410", duration: 0.3, ease: "back.out(2)"', 7.75),
    ] + [FT(f"#{sc}-dot{i}", "opacity: 0", "opacity: 1, duration: 0.05", 7.95 + i * 0.12) for i in range(4)] + [
        FT(f"#{sc}-lock", "x: 0", 'keyframes: [{ x: -8, duration: 0.05 }, { x: 8, duration: 0.05 }, { x: -6, duration: 0.05 }, { x: 0, duration: 0.05 }]', 8.5),
        FT(f"#{sc}-lock", "opacity: 1", "opacity: 0, duration: 0.25", 8.85),
        R(mb, "armR", -48, -10, 0.35, 8.8),
        # kamu datang dari kanan membawa gelas
        FT(f"#{fb}-pos", "x: 0", 'x: -380, duration: 1.4, ease: "power1.out"', 8.6),
    ] + walk_js(fb, 8.6, 1.4, step=0.5, amp=14, bob=6) + [
        # dia kaget: tangan menutup HP
        R(mb, "armR", -10, -50, 0.14, 9.6, "power3.out"),
        FT(f"#{mb}-body", "y: 0", 'keyframes: [{ y: -14, duration: 0.08 }, { y: 0, duration: 0.2, ease: "power2.out" }]', 9.6),
        FT(f"#{mb}-eyeballs", "x: 5, y: 5", 'x: 7, y: -2, scaleY: 1.25, duration: 0.1', 9.62),
        R(mb, "head", 6, -6, 0.2, 9.62, "power3.out"),
        f'faceSet(tl, "{mb}", 9.62, "open", "talk", false);',
        f'faceSet(tl, "{mb}", 10.1, "open", "soft", false);',
        FT(f"#{mb}-eyeballs", "scaleY: 1.25", 'scaleY: 1, duration: 0.3', 10.1),
        f'faceSet(tl, "{fb}", 10.0, "open", "flat", false);',
        FT(f"#{fb}-eyeballs", "x: 0, y: 0", 'x: -6, y: 5, duration: 0.2', 10.0),
        FT(f"#{fb}-eyeballs", "x: -6, y: 5", 'x: -6, y: 0, duration: 0.3', 10.8),
        f'faceSet(tl, "{fb}", 10.8, "open", "flat", true);',
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c2"], D, gap=0.06)
    write("k2", body, js)
    SC.append(("k2", D, "c2", O))

# =====================================================================
# ADEGAN 3 — pintu depan: DULU bawa cerita -> SEKARANG bau parfum
# =====================================================================
def scene3():
    sc, D, O = "s3", 10.6, 0.35
    SW = 3.1
    f, m, mb, fb = "s3f", "s3m", "s3mb", "s3fb"
    w = mkwords(O, VO["c3"])
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="2" fill="#fff" opacity="0.6" />' for x, y in [(450, 1000), (520, 1060), (640, 990), (600, 1120), (470, 1180)])
    bag = ('<path d="M-52,-466 L-118,-300" stroke="#3b2a20" stroke-width="9" stroke-linecap="round" />'
           '<rect x="-158" y="-318" width="96" height="74" rx="10" fill="#6b4a32" /><rect x="-158" y="-318" width="96" height="22" rx="10" fill="#5a3d29" />'
           '<rect x="-116" y="-300" width="12" height="8" rx="2" fill="#d9b25a" />')
    shirt = ('<path d="M-32,-474 L-10,-438 L0,-466Z M32,-474 L10,-438 L0,-466Z" fill="#eef0f4" />'
             '<path d="M0,-466 L0,-250" stroke="#4a4a56" stroke-width="3" /><circle cx="0" cy="-420" r="3.5" fill="#cfd3dc" /><circle cx="0" cy="-370" r="3.5" fill="#cfd3dc" /><circle cx="0" cy="-320" r="3.5" fill="#cfd3dc" />')
    pf = "".join(f'<path class="{sc}-pf" d="M{x},{y} q-12,-18 0,-36 q12,-18 0,-36 q-12,-18 0,-34" fill="none" stroke="#c49bff" stroke-width="5" stroke-linecap="round" opacity="0" />'
                 for x, y in [(598, 1290), (622, 1300), (546, 1296)])
    world = f'''
  <defs>
    <radialGradient id="{sc}-wl" cx="790" cy="1060" r="520" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd27a" stop-opacity="0.6" /><stop offset="1" stop-color="#ffd27a" stop-opacity="0" /></radialGradient>
    <clipPath id="{sc}-dw"><rect x="420" y="960" width="280" height="740" /></clipPath>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#4e3a33" />
  <rect x="-400" y="1700" width="1880" height="800" fill="#2e221d" />
  {clock(sc, 900, 930, 46)}
  <rect x="400" y="940" width="320" height="772" fill="#2a1c16" />
  <g clip-path="url(#{sc}-dw)">
    <rect x="420" y="960" width="280" height="740" fill="#141c33" />{stars}
    <rect x="420" y="1600" width="280" height="100" fill="#20283f" />
    <g id="{sc}-mA">{place2(m, ARSYA, 560, 1700, 0.95)}</g>
    <g id="{sc}-mB" opacity="0">{place2(mb, ARSYA, 560, 1700, 0.95, extra=shirt + bag)}</g>
    <g id="{sc}-door"><rect x="420" y="960" width="280" height="740" fill="#8a5a3a" />
      <rect x="450" y="1000" width="220" height="280" rx="8" fill="#7a4e32" /><rect x="450" y="1320" width="220" height="330" rx="8" fill="#7a4e32" />
      <circle cx="676" cy="1320" r="11" fill="#e2c27a" /></g>
  </g>
  <g id="{sc}-wlamp"><rect x="776" y="1080" width="28" height="44" rx="6" fill="#2a1c16" /><circle cx="790" cy="1060" r="22" fill="#fff1c4" /></g>
  <rect x="460" y="1700" width="200" height="28" rx="6" fill="#7a4b3a" />
  <g id="{sc}-fA">{place2(f, CEWEK, 240, 1720)}</g>
  <g id="{sc}-fB" opacity="0">{add_to_head(place2(fb, CEWEK, 240, 1720), fb, wet_eyes(fb))}</g>
  {pf}
  <rect id="{sc}-wlg" x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-wl)" />
  <rect id="{sc}-cold" x="-400" y="-400" width="1880" height="2720" fill="#0d1428" opacity="0" />'''
    fh, fj = frame_common(sc, D, "DULU · PINTU DEPAN", "SEKARANG · LARUT MALAM", SW)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c3"])
    js = []
    for p in (f, m, mb, fb):
        js += base_js(p) + base_face(p)
    js += [
        f'tl.set("#{sc}-art", {{ filter: "sepia(0.35) saturate(0.9) brightness(1.03)" }}, 0);',
        f'tl.set("#{sc}-door", {{ scaleX: 0.12, svgOrigin: "420 1330" }}, 0);',
        f'faceSet(tl, "{f}", 0, "happy", "smile", false);', f'faceSet(tl, "{m}", 0, "happy", "smile", false);',
        f'tl.set("#{m}-eyeballs", {{ x: -5 }}, 0);', f'tl.set("#{f}-eyeballs", {{ x: 5 }}, 0);',
        CAM(sc, cam(480, 1400, 1.0, 480, 1400), cam(480, 1400, 1.06, 480, 1400), SW, 0, "sine.inOut"),
        tick_js(f"#{sc}-sec", "900 930", D),
        # DULU: pulang sambil bercerita, tangan bergerak
        R(m, "armL", 0, 28, 0.3, 0.5), R(m, "armL", 28, 6, 0.3, 0.9), R(m, "armL", 6, 30, 0.3, 1.3), R(m, "armL", 30, 0, 0.4, 2.2),
    ] + talk(m, [0.5, 0.66, 0.84, 1.0, 1.2, 1.4, 1.6, 1.8], rest="smile", eyes="happy") + [
        f'faceSet(tl, "{m}", 2.3, "happy", "laugh", false);', f'faceSet(tl, "{f}", 2.3, "happy", "laugh", false);',
        f'faceSet(tl, "{f}", 2.9, "happy", "smile", false);',
        R(f, "head", 0, 5, 0.4, 2.3), R(m, "head", 0, -5, 0.4, 2.3),
        # SEKARANG
        f'tl.set(["#{sc}-mA", "#{sc}-fA"], {{ opacity: 0 }}, {SW});', f'tl.set(["#{sc}-mB", "#{sc}-fB"], {{ opacity: 1 }}, {SW});',
        f'tl.set("#{sc}-door", {{ scaleX: 1, svgOrigin: "420 1330" }}, {SW});',
        FT(f"#{sc}-art", 'filter: "sepia(0.35) saturate(0.9) brightness(1.03)"', 'filter: "sepia(0) saturate(0.8) brightness(0.86)", duration: 0.6, ease: "power2.out"', SW),
        FT(f"#{sc}-cold", "opacity: 0", "opacity: 0.25, duration: 0.6", SW), FT(f"#{sc}-wlg", "opacity: 1", "opacity: 0.45, duration: 0.6", SW),
        f'faceSet(tl, "{fb}", {SW}, "open", "flat", false);', f'tl.set("#{fb}-eyeballs", {{ x: 5 }}, {SW});',
        f'faceSet(tl, "{mb}", {SW}, "open", "flat", false);',
        f'blink(tl, "{fb}", {SW + 0.6:.2f});',
        FT(f"#{sc}-door", 'scaleX: 1, svgOrigin: "420 1330"', 'scaleX: 0.12, svgOrigin: "420 1330", duration: 0.55, ease: "power2.inOut"', 4.15),
        f'faceSet(tl, "{fb}", 4.6, "open", "soft", false);',
        f'faceSet(tl, "{mb}", 4.65, "open", "soft", false);', f'tl.set("#{mb}-eyeballs", {{ x: -3 }}, 4.65);',
        # kamera ke kerah: asap parfum tipis
        CAM(sc, cam(480, 1400, 1.0, 480, 1400), cam(585, 1230, 2.1, 540, 1250), 0.8, 4.85),
        f'''gsap.utils.toArray("#root .{sc}-pf").forEach((el, i) => {{
      const s = gsap.timeline({{ repeat: 2 }});
      s.fromTo(el, {{ y: 14, opacity: 0 }}, {{ y: -6, opacity: 0.75, duration: 0.7, ease: "sine.out" }})
       .to(el, {{ y: -40, opacity: 0, duration: 0.8, ease: "sine.in" }});
      tl.add(s, 5.2 + i * 0.45);
    }});''',
        FT(f"#{mb}-eyeballs", "x: -3", 'x: -7, y: 3, duration: 0.25', 6.1), R(mb, "head", 0, -5, 0.4, 6.1),
        f'blink(tl, "{mb}", 6.6);',
        CAM(sc, cam(585, 1230, 2.1, 540, 1250), cam(420, 1400, 1.12, 480, 1400), 0.9, 7.1),
        # kamu menunduk
        f'faceSet(tl, "{fb}", 5.6, "open", "flat", true);',
        FT(f"#{fb}-eyeballs", "x: 5, y: 0", 'x: 2, y: 7, duration: 0.35', 7.4), R(fb, "head", 0, -6, 0.5, 7.4),
        FT(f"#{fb}-wet", "opacity: 0", "opacity: 1, duration: 0.8", 8.2),
        f'faceSet(tl, "{mb}", 8.0, "open", "flat", false);',
        breathe(fb, 1.1, 1, 7.6, 1.03),
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c3"], D)
    write("k3", body, js)
    SC.append(("k3", D, "c3", O))

# =====================================================================
# ADEGAN 4 — minggu demi minggu: kalender dicoret, jam makin larut
# =====================================================================
def scene4():
    sc, D, O = "s4", 12.4, 0.35
    f = "s4f"
    w = mkwords(O, VO["c4"])
    stripes = "".join(f'<rect x="{x}" y="-400" width="26" height="2040" fill="#fff" opacity="0.035" />' for x in range(-380, 1480, 72))
    cells, xs = "", ""
    crossed = [(0, 1), (0, 3), (1, 0), (1, 2), (1, 4), (2, 1), (2, 2), (2, 4), (3, 0), (3, 3)]
    for r in range(4):
        for c in range(7):
            cx, cy = 128 + c * 30 + 14, 930 + r * 44 + 18
            cells += f'<text x="{cx}" y="{cy+6}" text-anchor="middle" font-family="Poppins" font-size="16" font-weight="500" fill="#5a4a3a">{r*7+c+1}</text>'
    for i, (r, c) in enumerate(crossed):
        cx, cy = 128 + c * 30 + 14, 930 + r * 44 + 18
        xs += f'<path id="{sc}-x{i}" d="M{cx-11},{cy-13} L{cx+11},{cy+11} M{cx+11},{cy-13} L{cx-11},{cy+11}" stroke="#c0392b" stroke-width="4.5" stroke-linecap="round" opacity="0" />'
    CX, CY, CR = 610, 990, 62
    ticks = "".join(f'<line x1="{CX + (CR-8)*math.sin(math.radians(a)):.1f}" y1="{CY - (CR-8)*math.cos(math.radians(a)):.1f}" x2="{CX + (CR-16)*math.sin(math.radians(a)):.1f}" y2="{CY - (CR-16)*math.cos(math.radians(a)):.1f}" stroke="#1a1410" stroke-width="4" />' for a in range(0, 360, 30))
    labels = "".join(f'<text id="{sc}-d{i}" x="{CX}" y="{CY+CR+42}" text-anchor="middle" font-family="Poppins" font-size="30" font-weight="600" fill="#ffcf8a" opacity="{1 if i == 0 else 0}">{t}</text>'
                     for i, t in enumerate(["21.00", "23.00", "00.00", "01.30"]))
    flick = ", ".join(f'{{ opacity: {o}, duration: {d} }}' for o, d in
                      [(0.7, 0.4), (1, 0.3), (0.55, 0.5), (0.9, 0.35), (0.65, 0.6), (1, 0.4), (0.6, 0.45), (0.85, 0.5), (0.7, 0.4), (1, 0.6), (0.6, 0.5), (0.9, 0.4),
                       (0.75, 0.5), (1, 0.4), (0.65, 0.5), (0.9, 0.6), (0.7, 0.5), (1, 0.4), (0.6, 0.5), (0.9, 0.5), (0.7, 0.6), (1, 0.4), (0.65, 0.5), (0.85, 0.5)])
    world = f'''
  <defs><radialGradient id="{sc}-tv" cx="540" cy="1900" r="1100" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8fb4ff" stop-opacity="0.55" /><stop offset="1" stop-color="#8fb4ff" stop-opacity="0" /></radialGradient></defs>
  <rect x="-400" y="-400" width="1880" height="2040" fill="#4a3632" />
  {stripes}
  <rect x="-400" y="1636" width="1880" height="900" fill="#2b201d" />
  <rect x="-400" y="1626" width="1880" height="14" fill="#3a2a25" />
  <g id="{sc}-cal"><rect x="114" y="866" width="226" height="246" rx="8" fill="#efe6d6" />
    <rect x="114" y="866" width="226" height="52" rx="8" fill="#b5452f" /><rect x="114" y="900" width="226" height="18" fill="#b5452f" />
    <text x="227" y="900" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="700" fill="#fff" letter-spacing="3">NOVEMBER</text>
    <circle cx="160" cy="866" r="6" fill="#2a1c16" /><circle cx="294" cy="866" r="6" fill="#2a1c16" />
    {cells}{xs}</g>
  <g><circle cx="{CX}" cy="{CY}" r="{CR}" fill="#efe4d1" stroke="#1a1410" stroke-width="8" />{ticks}
    <line id="{sc}-hh" x1="{CX}" y1="{CY}" x2="{CX}" y2="{CY-32}" stroke="#1a1410" stroke-width="8" stroke-linecap="round" />
    <line id="{sc}-mh" x1="{CX}" y1="{CY}" x2="{CX}" y2="{CY-50}" stroke="#1a1410" stroke-width="5" stroke-linecap="round" />
    <circle cx="{CX}" cy="{CY}" r="6" fill="#b5452f" /></g>
  <rect x="{CX-62}" y="{CY+CR+12}" width="124" height="42" rx="8" fill="#14100e" opacity="0.7" />
  {labels}
  <g><rect x="822" y="990" width="176" height="646" fill="#2a1c16" /><rect x="834" y="1002" width="152" height="634" fill="#7a4e32" />
    <rect x="852" y="1030" width="116" height="250" rx="6" fill="#6b4329" /><rect x="852" y="1310" width="116" height="290" rx="6" fill="#6b4329" />
    <circle cx="850" cy="1320" r="9" fill="#e2c27a" /></g>
  <circle cx="770" cy="1190" r="6" fill="#1d1714" />
  <g id="{sc}-bag" opacity="0"><path d="M770,1190 L742,1262 M770,1190 L798,1262" stroke="#3b2a20" stroke-width="6" />
    <rect x="722" y="1258" width="96" height="74" rx="10" fill="#6b4a32" /><rect x="722" y="1258" width="96" height="22" rx="10" fill="#5a3d29" />
    <rect x="764" y="1276" width="12" height="8" rx="2" fill="#d9b25a" /></g>
  <rect x="150" y="1226" width="640" height="260" rx="44" fill="#56707a" />
  <rect x="176" y="1250" width="290" height="210" rx="30" fill="#5f7b85" /><rect x="476" y="1250" width="290" height="210" rx="30" fill="#5f7b85" />
  {pillow(640)}
  {place2(f, CEWEK, 400, PY)}
  <rect x="150" y="1452" width="640" height="190" rx="20" fill="#4a626b" /><rect x="150" y="1452" width="640" height="16" rx="8" fill="#6a8892" />
  <rect x="116" y="1336" width="96" height="306" rx="34" fill="#4f6a73" /><rect x="728" y="1336" width="96" height="306" rx="34" fill="#4f6a73" />
  <rect x="-400" y="-400" width="1880" height="2720" fill="#070914" opacity="0.34" />
  <rect id="{sc}-tvl" x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-tv)" />
  <rect x="240" y="1820" width="600" height="200" rx="10" fill="#0a0b10" /><rect x="240" y="1820" width="600" height="8" fill="#8fb4ff" opacity="0.5" />'''
    fh, fj = frame_common(sc, D, "RUANG TAMU · TIAP MINGGU")
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c4"])
    H = f'svgOrigin: "{CX} {CY}"'
    js = base_js(f) + base_face(f) + [
        f'faceSet(tl, "{f}", 0, "open", "flat", false);',
        f'tl.set("#{f}-eyeballs", {{ x: 4, y: -4 }}, 0);', f'tl.set("#{f}-head", {{ rotation: 4, svgOrigin: "{PV["head"]}" }}, 0);',
        f'tl.set("#{sc}-hh", {{ rotation: -90, {H} }}, 0);', f'tl.set("#{sc}-mh", {{ rotation: 0, {H} }}, 0);',
        f'tl.fromTo("#{sc}-tvl", {{ opacity: 0.8 }}, {{ keyframes: [{flick}], ease: "none" }}, 0);',
        breathe(f, 1.3, 7, 0.3),
        # kamera: jam & pintu -> kalender -> lebar
        CAM(sc, cam(720, 1170, 1.3, 540, 1250), cam(720, 1170, 1.38, 540, 1250), 2.7, 0, "sine.inOut"),
        CAM(sc, cam(720, 1170, 1.38, 540, 1250), cam(227, 990, 1.75, 540, 1120), 0.7, 2.75),
        CAM(sc, cam(227, 990, 1.75, 540, 1120), cam(540, 1250, 1.02, 540, 1250), 0.8, 6.25),
        CAM(sc, cam(540, 1250, 1.02, 540, 1250), cam(480, 1250, 1.1, 540, 1250), D - 7.1, 7.05, "sine.inOut"),
        # Lembur / meeting / macet: tas yang sama jatuh di gantungan yang sama, jam melompat
        FT(f"#{sc}-bag", "opacity: 0, y: -40", 'opacity: 1, y: 0, duration: 0.3, ease: "bounce.out"', 0.55),
        FT(f"#{sc}-bag", "opacity: 1", "opacity: 0, duration: 0.15", 1.2),
        FT(f"#{sc}-bag", "opacity: 0, y: -40", 'opacity: 1, y: 0, duration: 0.3, ease: "bounce.out"', 1.38),
        FT(f"#{sc}-bag", "opacity: 1", "opacity: 0, duration: 0.15", 2.05),
        FT(f"#{sc}-bag", "opacity: 0, y: -40", 'opacity: 1, y: 0, duration: 0.3, ease: "bounce.out"', 2.25),
        FT(f"#{sc}-hh", f"rotation: -90, {H}", f'rotation: -30, {H}, duration: 0.5, ease: "power2.inOut"', 1.3),
        FT(f"#{sc}-mh", f"rotation: 0, {H}", f'rotation: 720, {H}, duration: 0.5, ease: "power2.inOut"', 1.3),
        f'tl.set("#{sc}-d0", {{ opacity: 0 }}, 1.55);', f'tl.set("#{sc}-d1", {{ opacity: 1 }}, 1.55);',
        FT(f"#{sc}-hh", f"rotation: -30, {H}", f'rotation: 0, {H}, duration: 0.45, ease: "power2.inOut"', 2.2),
        FT(f"#{sc}-mh", f"rotation: 720, {H}", f'rotation: 1080, {H}, duration: 0.45, ease: "power2.inOut"', 2.2),
        f'tl.set("#{sc}-d1", {{ opacity: 0 }}, 2.42);', f'tl.set("#{sc}-d2", {{ opacity: 1 }}, 2.42);',
        FT(f"#{f}-eyeballs", "x: 4, y: -4", "x: 6, y: 0, duration: 0.2", 0.6), FT(f"#{f}-eyeballs", "x: 6, y: 0", "x: 4, y: -4, duration: 0.2", 1.3),
        FT(f"#{f}-eyeballs", "x: 4, y: -4", "x: 6, y: 0, duration: 0.2", 2.3),
        f'blink(tl, "{f}", 1.9);',
    ] + [FT(f"#{sc}-x{i}", 'opacity: 0, scale: 1.6, svgOrigin: "{0} {1}"'.format(128 + c * 30 + 14, 930 + r * 44 + 18),
            'opacity: 1, scale: 1, svgOrigin: "{0} {1}", duration: 0.22, ease: "power3.out"'.format(128 + c * 30 + 14, 930 + r * 44 + 18), 3.1 + i * 0.32)
         for i, (r, c) in enumerate(crossed)] + [
        # jam dinding: makin larut
        FT(f"#{f}-eyeballs", "x: 6, y: 0", "x: 4, y: -5, duration: 0.3", 6.6), R(f, "head", 4, 6, 0.4, 6.6),
        FT(f"#{sc}-hh", f"rotation: 0, {H}", f'rotation: 45, {H}, duration: 2.2, ease: "power1.inOut"', 6.75),
        FT(f"#{sc}-mh", f"rotation: 1080, {H}", f'rotation: 1620, {H}, duration: 2.2, ease: "power1.inOut"', 6.75),
        f'tl.set("#{sc}-d2", {{ opacity: 0 }}, 8.95);', f'tl.set("#{sc}-d3", {{ opacity: 1 }}, 8.95);',
        FT(f"#{f}-eyeballs", "x: 4, y: -5", "x: 6, y: 0, duration: 0.3", 8.0), R(f, "head", 6, 9, 0.4, 8.0),
        f'blink(tl, "{f}", 8.6);',
        # berhenti bertanya: menunduk, senyum datar
        FT(f"#{f}-eyeballs", "x: 6, y: 0", "x: 0, y: 6, duration: 0.4", 9.3), R(f, "head", 9, -4, 0.6, 9.3),
        f'faceSet(tl, "{f}", 9.9, "open", "soft", true);',
        f'blink(tl, "{f}", 11.0);',
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c4"], D)
    write("k4", body, js)
    SC.append(("k4", D, "c4", O))

# =====================================================================
# KAMAR (dari atas) — adegan 5
# =====================================================================
BED_PY, BED_S = 1586, 0.85

def bedroom(sc, mp, fp, dark=False, clock_txt="23.47"):
    sheet = "#6f7891" if dark else "#9aa3ba"
    pil = "#8790a8" if dark else "#c3cadb"
    blanket = "#3f4f78" if dark else "#5a6d9c"
    floor = "#141522" if dark else "#231f2c"
    rr = random.Random(21)
    rain_patch = "".join(
        f'<line class="{sc}-rain" x1="{x:.0f}" y1="{y:.0f}" x2="{x-6:.0f}" y2="{y+36:.0f}" stroke="#0d1220" stroke-width="5" opacity="0.35" />'
        for x, y in [(rr.uniform(560, 1000), rr.uniform(700, 1900)) for _ in range(40)])
    return f'''
  <defs>
    <clipPath id="{sc}-moon"><path d="M560,840 L1000,840 L1000,1900 L700,1900Z" /></clipPath>
    <radialGradient id="{sc}-ns" cx="985" cy="1050" r="420" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffc874" stop-opacity="{0.08 if dark else 0.42}" /><stop offset="1" stop-color="#ffc874" stop-opacity="0" /></radialGradient>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="{floor}" />
  <rect x="140" y="930" width="800" height="74" rx="18" fill="#2a2028" />
  <rect x="150" y="990" width="780" height="860" rx="24" fill="#3b2f3a" />
  <rect x="172" y="1000" width="736" height="830" rx="18" fill="{sheet}" />
  <rect x="236" y="1040" width="250" height="118" rx="44" fill="{pil}" /><rect x="594" y="1040" width="250" height="118" rx="44" fill="{pil}" />
  {place2(mp, ARSYA, 360, BED_PY, BED_S)}
  {place2(fp, CEWEK, 720, BED_PY, BED_S)}
  <path d="M172,1212 L908,1212 L908,1812 Q540,1840 172,1812Z" fill="{blanket}" />
  <path d="M172,1212 L908,1212 L908,1250 L172,1250Z" fill="#e2e6f0" opacity="{0.55 if dark else 0.8}" />
  <ellipse cx="360" cy="1480" rx="110" ry="250" fill="#000" opacity="0.08" />
  <path d="M640,1300 Q790,1330 800,1480 Q790,1640 660,1690 Q760,1520 640,1300Z" fill="#000" opacity="0.1" />
  <rect x="936" y="1000" width="128" height="170" rx="12" fill="#2a2028" />
  <rect x="946" y="1060" width="96" height="40" rx="6" fill="#0c0d12" />
  <text x="994" y="1090" text-anchor="middle" font-family="Poppins" font-size="26" font-weight="600" fill="#ff9f6b">{clock_txt[:2]}<tspan id="{sc}-colon">.</tspan>{clock_txt[3:]}</text>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-ns)" />
  <g clip-path="url(#{sc}-moon)"><path d="M560,840 L1000,840 L1000,1900 L700,1900Z" fill="#a9c2ff" opacity="{0.16 if dark else 0.08}" />{rain_patch}</g>'''

def bed_rain_js(sc, D):
    return f'''gsap.utils.toArray("#root .{sc}-rain").forEach((el) => {{
      tl.fromTo(el, {{ y: 0 }}, {{ y: {int(D*260)}, duration: {D}, ease: "none", modifiers: {{ y: wrapY(1200) }} }}, 0);
    }});'''

def colon_js(sc, D):
    return f'tl.fromTo("#{sc}-colon", {{ opacity: 1 }}, {{ opacity: 0.15, duration: 0.5, ease: "steps(1)", yoyo: true, repeat: {int(D/0.5)} }}, 0);'

# =====================================================================
# ADEGAN 5 — lampu mati, hampir bertanya, tangan batal menyentuh
# =====================================================================
def scene5():
    sc, D, O = "s5", 11.6, 0.5
    m, f = "s5m", "s5f"
    w = mkwords(O, VO["c5"])
    bed = add_to_head(bedroom(sc, m, f, dark=True, clock_txt="00.12"), f, wet_eyes(f))
    reach = f'''
  <g id="{sc}-reach">
    <line id="{sc}-arm" x1="668" y1="1290" x2="640" y2="1330" stroke="{CEWEK["skin"]}" stroke-width="26" stroke-linecap="round" />
    <circle id="{sc}-hand" cx="640" cy="1330" r="17" fill="{CEWEK["skin"]}" />
  </g>'''
    world = bed + reach + '<rect x="-400" y="-400" width="1880" height="2720" fill="#050713" opacity="0.28" />'
    fh, fj = frame_common(sc, D, "KAMAR · LAMPU MATI")
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c5"])
    js = base_js(m) + base_face(m) + base_js(f) + base_face(f) + [
        f'tl.set("#{m}-head", {{ rotation: -32, svgOrigin: "{PV["head"]}" }}, 0);',
        f'tl.set("#{f}-head", {{ rotation: -14, svgOrigin: "{PV["head"]}" }}, 0);',
        f'faceSet(tl, "{m}", 0, "open", "flat", true);', f'faceSet(tl, "{f}", 0, "open", "flat", true);',
        f'tl.set("#{f}-eyeballs", {{ x: -5 }}, 0);', f'tl.set("#{m}-eyeballs", {{ x: -4 }}, 0);',
        f'tl.set("#{sc}-hand", {{ x: 0 }}, 0);',
        bed_rain_js(sc, D), colon_js(sc, D),
        breathe(f, 1.4, 3, 0, 1.02, "scaleX"),
        f'blink(tl, "{f}", 1.2);', f'blink(tl, "{m}", 1.9);',
        CAM(sc, camo(1, 540, 1300), camo(1.75, 540, 1300), 1.8, 2.9),
        CAM(sc, camo(1.75, 540, 1300), camo(1.5, 540, 1300, -250, 150), 1.4, 6.7),
        # bibir hampir terbuka ("hampir tanya")
        f'faceSet(tl, "{f}", 2.2, "open", "soft", true);', f'faceSet(tl, "{f}", 2.45, "open", "talk", true);',
        f'tl.fromTo("#{f}-mouth-talk", {{ scaleY: 0.35, svgOrigin: "0 -522" }}, {{ scaleY: 0.35, svgOrigin: "0 -522", duration: 0.01 }}, 2.45);',
        f'faceSet(tl, "{f}", 2.95, "open", "flat", true);',
        FT(f"#{f}-wet", "opacity: 0", "opacity: 1, duration: 0.8", 3.6),
        # tangan mendekat ... berhenti ... kembali ("Lalu kamu batal")
        FT(f"#{sc}-hand", "x: 0", 'x: -150, duration: 1.4, ease: "sine.inOut"', 3.4),
        FT(f"#{sc}-arm", "attr: { x2: 640 }", 'attr: { x2: 490 }, duration: 1.4, ease: "sine.inOut"', 3.4),
        FT(f"#{sc}-hand", "y: 0", 'y: -3, duration: 0.12, yoyo: true, repeat: 5, ease: "sine.inOut"', 4.85),
        FT(f"#{sc}-hand", "x: -150", 'x: 0, duration: 1.1, ease: "power2.inOut"', 5.6),
        FT(f"#{sc}-arm", "attr: { x2: 490 }", 'attr: { x2: 640 }, duration: 1.1, ease: "power2.inOut"', 5.6),
        f'faceSet(tl, "{f}", 5.6, "open", "sad", true);',
        # menarik napas
        f'tl.fromTo("#{f}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ keyframes: [{{ scaleY: 1.05, duration: 0.8, ease: "sine.out" }}, {{ scaleY: 1, duration: 1.0, ease: "sine.inOut" }}], svgOrigin: "{PV["torso"]}", immediateRender: false }}, 7.0);',
        FT(f"#{f}-head", "y: 0", 'keyframes: [{ y: -6, duration: 0.8, ease: "sine.out" }, { y: 0, duration: 1.0, ease: "sine.inOut" }]', 7.0),
        # "takut jawabannya iya": air mata jatuh
        FT(f"#{f}-tear", "opacity: 0, y: 0", 'keyframes: [{ opacity: 1, duration: 0.3 }, { y: 26, duration: 1.4, ease: "sine.in" }, { opacity: 0, duration: 0.4 }]', 9.0),
        f'faceSet(tl, "{f}", 10.6, "closed", "sad", true);', f'tl.set("#{f}-wet", {{ opacity: 0 }}, 10.6);',
        f'blink(tl, "{m}", 6.1);', f'blink(tl, "{m}", 9.4);',
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c5"], D)
    write("k5", body, js)
    SC.append(("k5", D, "c5", O))

# =====================================================================
# ADEGAN 6 — dapur pagi: bayangan di kaca menatap balik, cahaya di dada
# =====================================================================
def scene6():
    sc, D, O = "s6", 14.4, 0.35
    f, r, m = "s6f", "s6r", "s6m"
    w = mkwords(O, VO["c6"])
    glass = cup(0, -282, fill="#f3ece0")
    cty, lts = city(sc, 340, 900, 1330, 60, 200, 6, prob=0.0, color="#b9c7d6")
    world = f'''
  <defs>
    <linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd9a0" /><stop offset="1" stop-color="#cfe2ee" /></linearGradient>
    <radialGradient id="{sc}-sun" cx="620" cy="1000" r="900" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.45" /><stop offset="1" stop-color="#ffd98a" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-rg"><stop offset="0" stop-color="#fff4d0" stop-opacity="1" /><stop offset="0.35" stop-color="#ffd27a" stop-opacity="0.8" /><stop offset="1" stop-color="#ffb347" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-halo"><stop offset="0" stop-color="#ffd27a" stop-opacity="0.75" /><stop offset="1" stop-color="#ffb347" stop-opacity="0" /></radialGradient>
    <clipPath id="{sc}-gl"><rect x="340" y="900" width="550" height="490" /></clipPath>
    <clipPath id="{sc}-dw"><rect x="40" y="980" width="230" height="780" /></clipPath>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#e2c7a2" />
  <rect x="-400" y="1760" width="1880" height="800" fill="#a8835e" />
  <rect x="26" y="966" width="258" height="800" fill="#b08a64" />
  <g clip-path="url(#{sc}-dw)">
    <g id="{sc}-room"><rect x="40" y="980" width="230" height="780" fill="#3a3346" />
    <rect x="40" y="1440" width="260" height="320" fill="#2c2735" />
    <rect x="40" y="1400" width="240" height="90" rx="14" fill="#8790a8" />
    <rect x="44" y="1372" width="80" height="44" rx="18" fill="#c3cadb" />
    <g transform="translate(300 1428) rotate(-90) scale(0.4)">{place2(m, ARSYA, 0, 0, 1.0, glow=False)}</g>
    <path id="{sc}-blk" d="M110,1392 Q200,1360 290,1384 L290,1470 L110,1470Z" fill="#5a6d9c" />
    <rect x="40" y="980" width="230" height="780" fill="#ffd9a0" opacity="0.08" /></g>
    <rect id="{sc}-rcold" x="40" y="980" width="230" height="780" fill="#0d1428" opacity="0" />
  </g>
  <rect x="332" y="892" width="566" height="506" fill="#f5ead8" />
  <g clip-path="url(#{sc}-gl)">
    <rect x="340" y="900" width="550" height="490" fill="url(#{sc}-sky)" />
    <circle id="{sc}-sunc" cx="780" cy="990" r="46" fill="#fff4d0" />
    {cty}
    <g id="{sc}-refl" opacity="0.34">{place2(r, CEWEK, 770, 1600, 0.8, glow=False, extra=glass)}</g>
    <circle id="{sc}-rglow" cx="770" cy="1296" r="74" fill="url(#{sc}-rg)" opacity="0" />
  </g>
  <line x1="615" y1="892" x2="615" y2="1398" stroke="#f5ead8" stroke-width="12" />
  <rect x="320" y="1392" width="590" height="22" rx="6" fill="#f5ead8" />
  {clock(sc, 985, 1010, 40, face_c="#fbf2e2", rim="#5a4030")}
  <rect x="300" y="1440" width="780" height="28" rx="6" fill="#f3e6d0" /><rect x="312" y="1468" width="760" height="300" fill="#b88a5a" />
  <rect x="332" y="1490" width="220" height="260" rx="8" fill="#a87a4c" /><rect x="572" y="1490" width="220" height="260" rx="8" fill="#a87a4c" /><rect x="812" y="1490" width="220" height="260" rx="8" fill="#a87a4c" />
  <ellipse id="{sc}-halo" cx="560" cy="1450" rx="300" ry="380" fill="url(#{sc}-halo)" opacity="0" />
  {place2(f, CEWEK, 560, 1900, 1.1, view="back", glow=False)}
  {steam(sc, "gs", 650, 1380, 2)}
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sun)" />'''
    fh, fj = frame_common(sc, D, "DAPUR · PAGI", hold=True)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c6"], big_last=True)
    js = base_js(f) + base_js(r) + base_face(r) + base_js(m) + base_face(m) + [
        f'faceSet(tl, "{r}", 0, "open", "flat", true);', f'tl.set("#{r}-eyeballs", {{ y: 6 }}, 0);',
        f'tl.set("#{r}-head", {{ rotation: -4, svgOrigin: "{PV["head"]}" }}, 0);',
        f'tl.set("#{r}-armR", {{ rotation: 30, svgOrigin: "{PV["armR"]}" }}, 0);', f'tl.set("#{r}-armL", {{ rotation: -30, svgOrigin: "{PV["armL"]}" }}, 0);',
        f'tl.set("#{f}-armR", {{ rotation: 14, svgOrigin: "{PV["armR"]}" }}, 0);', f'tl.set("#{f}-armL", {{ rotation: -14, svgOrigin: "{PV["armL"]}" }}, 0);',
        f'tl.set("#{f}-head", {{ rotation: 4, svgOrigin: "{PV["head"]}" }}, 0);',
        f'faceSet(tl, "{m}", 0, "closed", "soft", false);',
        tick_js(f"#{sc}-sec", "985 1010", D),
        steam_js(sc, "gs", D, 0.45),
        FT(f"#{sc}-sunc", 'scale: 1, svgOrigin: "780 990"', 'scale: 1.08, svgOrigin: "780 990", duration: 2, yoyo: true, repeat: 6, ease: "sine.inOut"', 0),
        breathe(m, 1.6, 5, 0, 1.03), FT(f"#{sc}-blk", 'scaleY: 1, svgOrigin: "200 1470"', 'scaleY: 1.06, svgOrigin: "200 1470", duration: 1.6, yoyo: true, repeat: 5, ease: "sine.inOut"', 0),
        breathe(f, 1.4, 4, 0.2, 1.012),
        # kamera: dari belakangnya -> dia yang masih tidur -> bayangan di kaca
        CAM(sc, cam(560, 1300, 1.0, 540, 1300), cam(560, 1300, 1.06, 540, 1300), 2.9, 0, "sine.inOut"),
        CAM(sc, cam(560, 1300, 1.06, 540, 1300), cam(170, 1400, 1.8, 540, 1330), 0.9, 2.95),
        FT(f"#{sc}-rcold", "opacity: 0", "opacity: 0.5, duration: 0.9", 5.9),
        FT(f"#{sc}-room", "opacity: 1", "opacity: 0.6, duration: 0.9", 5.9),
        CAM(sc, cam(170, 1400, 1.8, 540, 1330), cam(770, 1180, 1.55, 540, 1260), 1.0, 6.9),
        # bayangan menatap balik
        FT(f"#{r}-eyeballs", "x: 0, y: 6", "x: 0, y: 0, duration: 0.4", 7.6), R(r, "head", -4, 0, 0.5, 7.6),
        f'faceSet(tl, "{r}", 7.8, "open", "flat", false);',
        R(f, "head", 4, 0, 0.6, 7.6),
        f'blink(tl, "{r}", 8.6);',
        FT(f"#{sc}-refl", "opacity: 0.34", "opacity: 0.6, duration: 1.4", 8.0),
        f'faceSet(tl, "{r}", 9.4, "open", "soft", false);',
        FT(f"#{sc}-rglow", 'opacity: 0, scale: 0.5, svgOrigin: "770 1296"', 'opacity: 0.95, scale: 1.25, svgOrigin: "770 1296", duration: 2.4, ease: "power2.out"', 9.6),
        CAM(sc, cam(770, 1180, 1.55, 540, 1260), cam(640, 1300, 1.12, 540, 1300), 1.8, 10.9),
        FT(f"#{sc}-halo", "opacity: 0", "opacity: 0.8, duration: 1.8", 11.2),
        f'faceSet(tl, "{r}", 11.4, "happy", "smile", false);',
        R(f, "head", 0, -3, 0.6, 11.6),
    ] + city_js(sc, lts, D) + fj + sub_js(sc + "-sub", w, LAYOUT["c6"], D, hold_last=True)
    css = ("\n    #s6-tagA { color: rgba(70, 42, 24, 0.9); }"
           "\n    .sub .big.three .ln { font-size: 54px; line-height: 80px; }"
           "\n    .sub .big.three .ln0 { top: -48px; } .sub .big.three .ln1 { top: 32px; } .sub .big.three .ln2 { top: 112px; }")
    css += "\n    #s6-scrim { background: radial-gradient(closest-side, rgba(46, 26, 12, 0.78), rgba(46, 26, 12, 0)); top: 600px; height: 340px; }"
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
print("ok", total, [(c, d) for c, d, _, _ in SC])
