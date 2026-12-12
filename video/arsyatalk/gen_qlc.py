#!/usr/bin/env python3
"""Generator HyperFrames 'Quarter Life Crisis Umur 20' (naskah: Muse, suara: ARSYACASSANO, animasi: Liz).
Pemakaian: python3 gen_qlc.py <folder-proyek>"""
import json, math, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hfkit import *  # noqa
from cast import ARSYA, CEWEK, place2

OUT = sys.argv[1]
os.makedirs(f"{OUT}/compositions", exist_ok=True)
json.dump({"id": "qlc-umur-20", "name": "qlc-umur-20", "createdAt": "2026-12-09T17:00:00.000Z"},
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
RAW = json.load(open(f"{HERE}/qlc/words.json"))
GOLDW = {"c1": {"jadi", "apa"}, "c2": {"proses.”"}, "c3": {"hubungi", "dihubungi."}, "c4": {"“doain"}, "c5": {"gagal"}, "c6": {"jalanmu"}}
VO = {k: [(w, s, e, "hl" if w in GOLDW[k] else "") for w, s, e in v] for k, v in RAW.items()}
LAYOUT = {
 "c1": [[5, 3], [4], [4, 4], [5]],
 "c2": [[4, 4], [1], [4, 3], [4, 2], [2]],
 "c3": [[3, 3], [3], [3, 3], [4]],
 "c4": [[2], [4, 2], [2, 3], [4, 3]],
 "c5": [[3, 3], [4], [4], [4]],
 "c6": [[3], [5], [3], [6, 7], [3], [3, 3]],
}
VO_DUR = {"c1": 10.37, "c2": 11.73, "c3": 8.28, "c4": 9.95, "c5": 8.52, "c6": 14.37}
CREW = pal(ARSYA, skin="#e8b896", skin_d="#cf9d7c", hair="#2a1c1a", hair_hi="#3e2a26", iris="#4a3426", top="#8c6a5d", dark="#74574c", rim="#74574c", pants="#2d3242", plain=True, style="short")

# ---------------------------------------------------------------------
# alat bantu
# ---------------------------------------------------------------------
def camg(sel, a, b, dur, at, ease="sine.inOut"):
    return FT(sel, a, f'{b}, duration: {dur}, ease: "{ease}"', at)

def phone_shell(sc, PX, PY, PW, PH, inner, cid="scr"):
    return (f'<defs><clipPath id="{sc}-{cid}"><rect x="{PX+18}" y="{PY+18}" width="{PW-36}" height="{PH-36}" rx="46" /></clipPath></defs>'
            f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="72" fill="#15171f" />'
            f'<g clip-path="url(#{sc}-{cid})">{inner}</g>')

def thumb(id_, x, y):
    return (f'<g id="{id_}"><path d="M{x+42},{y+350} Q{x-68},{y+150} {x-28},{y} Q{x+2},{y-40} {x+32},{y} Q{x+92},{y+150} {x+122},{y+350}Z" fill="{SK}" />'
            f'<ellipse cx="{x}" cy="{y}" rx="18" ry="12" fill="#f6dccb" /></g>')

def clock2(id_, x, y, r, h, m, face_c="#fbf2e2", rim="#3a2a25"):
    ah, am = math.radians((h % 12) * 30 + m * 0.5), math.radians(m * 6)
    return (f'<g><circle cx="{x}" cy="{y}" r="{r}" fill="{face_c}" stroke="{rim}" stroke-width="6" />'
            f'<line x1="{x}" y1="{y}" x2="{x + r*0.5*math.sin(ah):.0f}" y2="{y - r*0.5*math.cos(ah):.0f}" stroke="{rim}" stroke-width="6" stroke-linecap="round" />'
            f'<line x1="{x}" y1="{y}" x2="{x + r*0.76*math.sin(am):.0f}" y2="{y - r*0.76*math.cos(am):.0f}" stroke="{rim}" stroke-width="4.5" stroke-linecap="round" />'
            f'<line id="{id_}-sec" x1="{x}" y1="{y+6}" x2="{x}" y2="{y - r*0.82:.0f}" stroke="#b5452f" stroke-width="2.5" stroke-linecap="round" />'
            f'<circle cx="{x}" cy="{y}" r="4.5" fill="#b5452f" /></g>')

def twinkle(cls, D, lo=0.25):
    return f'gsap.utils.toArray("#root .{cls}").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0.9 }}, {{ opacity: {lo}, duration: 0.5 + (i % 5) * 0.22, ease: "sine.inOut", yoyo: true, repeat: {int(D)} }}, (i % 7) * 0.13); }});'

def drift(cls, D, dx=30, dy=-40):
    return f'gsap.utils.toArray("#root .{cls}").forEach((el, i) => {{ tl.fromTo(el, {{ x: 0, y: 0 }}, {{ x: (i % 2 ? {dx} : -{dx}), y: {dy}, duration: 1.4 + (i % 3) * 0.4, ease: "sine.inOut", yoyo: true, repeat: {int(D/1.4)} }}, (i % 5) * 0.2); }});'

def dots(cls, n, x0, x1, y0, y1, seed, r=(1.5, 3.2), fill="#fff6dc", op=0.7):
    rr = random.Random(seed)
    return "".join(f'<circle class="{cls}" cx="{rr.uniform(x0, x1):.0f}" cy="{rr.uniform(y0, y1):.0f}" r="{rr.uniform(*r):.1f}" fill="{fill}" opacity="{op}" />' for _ in range(n))

def face_close(sc, p, x=540, y=1900, s=1.25, phone=True):
    ph = ('<g><rect x="-34" y="-330" width="68" height="112" rx="10" fill="#15171f" /><rect x="-28" y="-322" width="56" height="94" rx="6" fill="#bfe0ff" /></g>' if phone else "")
    return place2(p, ARSYA, x, y, s, extra=ph)

PHONE_HAND = ('<g id="{p}-hph"><rect x="-34" y="-330" width="68" height="112" rx="10" fill="#15171f" />'
              '<rect x="-28" y="-322" width="56" height="94" rx="6" fill="#bfe0ff" /></g>')

def pocket(p, col="#232329"):
    return (f'<g id="{p}-pkt" opacity="0"><rect x="74" y="-300" width="50" height="74" rx="6" fill="{col}" />'
            f'<path d="M74,-298 L124,-298" stroke="#0e0e12" stroke-width="4" /></g>')

def bubble(id_, x, y, txt, fill="#fff", col="#1d1a1f", fs=26, right=False, tm=""):
    w = int(len(txt) * fs * 0.56) + 56 + (int(len(tm) * 12) + 14 if tm else 0)
    x0 = x - w if right else x
    t = (f'<text x="{x0 + w - 18}" y="{y + 58}" text-anchor="end" font-family="Poppins" font-size="17" font-weight="500" fill="#7a8090">{tm}</text>' if tm else "")
    return (f'<g id="{id_}" opacity="0"><rect x="{x0}" y="{y}" width="{w}" height="76" rx="24" fill="{fill}" />'
            f'<text x="{x0 + 28}" y="{y + 48}" font-family="Poppins" font-size="{fs}" font-weight="500" fill="{col}">{txt}</text>{t}</g>')

def pop(sel, at, ox, oy):
    return FT(sel, f'opacity: 0, scale: 0.6, svgOrigin: "{ox} {oy}"', f'opacity: 1, scale: 1, svgOrigin: "{ox} {oy}", duration: 0.28, ease: "back.out(2)"', at)


# ---------------------------------------------------------------------
# alat bantu khusus QLC
# ---------------------------------------------------------------------
MONO = "JetBrains Mono, DejaVu Sans Mono, monospace"
PH2 = ('<g id="{p}-hph"><rect x="-34" y="-330" width="68" height="112" rx="10" fill="#15171f" />'
       '<rect id="{p}-phs" x="-28" y="-322" width="56" height="94" rx="6" fill="#bfe0ff" /></g>')

def head_top(s, extra):
    i = s.rfind("\n      </g>")
    return s[:i] + extra + s[i:]

def cap(p):
    return (f'<g id="{p}-cap"><rect x="-46" y="-650" width="92" height="30" rx="4" fill="#15131a" />'
            f'<path d="M-96,-654 L0,-682 L96,-654 L0,-628Z" fill="#1f1c26" />'
            f'<path d="M0,-656 L70,-652 L74,-612" fill="none" stroke="#f2c14e" stroke-width="4" /><rect x="68" y="-616" width="12" height="20" rx="3" fill="#f2c14e" /></g>')

STOLE = '<path d="M-30,-470 L-40,-252 M30,-470 L40,-252" stroke="#f2c14e" stroke-width="18" stroke-linecap="round" />'

def gown(base):
    return pal(base, top="#24212c", dark="#1a1820", rim="#1a1820", pants="#24212c")

def sweat(p):
    return f'<path id="{p}-sweat" d="M78,-640 q-12,20 0,28 q12,-8 0,-28Z" fill="#bfe3ff" opacity="0" />'

def blue_glow(sc, x, y, rx=170, ry=200, op=0.22, gid="bg"):
    return (f'<defs><radialGradient id="{sc}-{gid}"><stop offset="0" stop-color="#9fc0ff" stop-opacity="0.9" /><stop offset="1" stop-color="#9fc0ff" stop-opacity="0" /></radialGradient></defs>'
            f'<ellipse id="{sc}-blue" cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{sc}-{gid})" opacity="{op}" />')

def hold_phone(a):
    return [SET(f"#{a}-armR", f'rotation: 32, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{a}-armL", f'rotation: -26, svgOrigin: "{PV["armL"]}"', 0)]

def seq_texts(cls, items, x, y, fs, fill, weight=600, anchor="middle", family="Poppins"):
    return "".join(f'<text id="{cls}{i}" x="{x}" y="{y}" text-anchor="{anchor}" font-family="{family}" font-size="{fs}" font-weight="{weight}" fill="{fill}" opacity="0">{t}</text>' for i, t in enumerate(items))

def show_seq(cls, times, end):
    js = []
    for i, t in enumerate(times):
        js.append(SET(f"#{cls}{i}", "opacity: 1", t))
        nxt = times[i + 1] if i + 1 < len(times) else end
        if nxt < end or i + 1 < len(times):
            js.append(SET(f"#{cls}{i}", "opacity: 0", nxt))
    return js

def spin(sel, origin, dur, at, turns=1):
    return FT(sel, f'rotation: 0, svgOrigin: "{origin}"', f'rotation: {360*turns}, svgOrigin: "{origin}", duration: {dur}, ease: "none"', at)

def blink_cursor(sel, D, at=0):
    return f'tl.fromTo("{sel}", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.45, ease: "steps(1)", yoyo: true, repeat: {int((D-at)/0.45)}, immediateRender: false }}, {at:.2f});'

# =====================================================================
# ADEGAN 1 — kamar kos 02.00: layar HP biru, kabar teman, laptop Skripsi_BAB 2
# =====================================================================
def scene1():
    sc, D, O = "s1", 12.1, 0.35
    a = "s1a"
    w = mkwords(O, VO["c1"])
    P1, P2 = 3.9, 7.7
    ax, ay = 700, 1800
    lap = f'''<g>
    <rect x="140" y="1296" width="330" height="230" rx="12" fill="#22252e" />
    <rect x="152" y="1308" width="306" height="204" rx="4" fill="#eef1f6" />
    <rect x="152" y="1308" width="306" height="30" fill="#2b579a" />
    <text x="166" y="1330" font-family="Poppins" font-size="17" font-weight="600" fill="#fff">Skripsi_BAB 2.docx</text>
    <rect x="190" y="1352" width="230" height="150" fill="#fff" />
    <text x="305" y="1380" text-anchor="middle" font-family="Poppins" font-size="18" font-weight="800" fill="#1d1a1f">BAB 2</text>
    <text x="305" y="1400" text-anchor="middle" font-family="Poppins" font-size="12" font-weight="700" fill="#3a3a44">TINJAUAN PUSTAKA</text>
    {"".join(f'<rect x="204" y="{1414 + i*12}" width="{[200, 190, 202, 120][i % 4]}" height="5" rx="2" fill="#b9bec9" />' for i in range(5))}
    <rect id="{sc}-cur" x="330" y="1461" width="3" height="10" fill="#1d1a1f" />
    <path d="M120,1526 L490,1526 L510,1562 L100,1562Z" fill="#30333d" />
    <ellipse cx="305" cy="1420" rx="220" ry="150" fill="#d8e6ff" opacity="0.07" />
    </g>'''
    fan = f'''<g><ellipse cx="930" cy="1556" rx="60" ry="12" fill="#2a2f45" /><rect x="922" y="1470" width="16" height="88" fill="#3a405c" />
    <circle cx="930" cy="1416" r="76" fill="#262b40" />
    <g id="{sc}-fan">{"".join(f'<ellipse cx="930" cy="1372" rx="20" ry="42" fill="#8a93b8" transform="rotate({k*120} 930 1416)" />' for k in range(3))}</g>
    <circle cx="930" cy="1416" r="76" fill="none" stroke="#545b80" stroke-width="5" />
    {"".join(f'<line x1="930" y1="1416" x2="{930 + 76*math.cos(math.radians(k*30)):.0f}" y2="{1416 + 76*math.sin(math.radians(k*30)):.0f}" stroke="#545b80" stroke-width="2" />' for k in range(12))}
    <circle cx="930" cy="1416" r="12" fill="#545b80" /></g>'''
    notes = "".join(f'<g transform="rotate({r} {x+60} {y+40})"><rect x="{x}" y="{y}" width="120" height="84" fill="{c}" opacity="0.9" /><text x="{x+60}" y="{y+50}" text-anchor="middle" font-family="Poppins" font-size="20" font-weight="700" fill="#3a2a25">{t}</text></g>'
                    for x, y, c, t, r in [(300, 1040, "#f2d27a", "BAB 2!!", -4), (440, 1070, "#f3a7a0", "revisi", 3), (330, 1150, "#a8d8b9", "semangat", 2)])
    world = f'''<g id="{sc}-room">
  <rect x="-400" y="-400" width="1880" height="2720" fill="#1b2140" />
  <rect x="760" y="930" width="290" height="280" fill="#0b1022" />{dots(sc + "-st", 16, 770, 1040, 940, 1100, 4, r=(1.5, 2.8))}
  <circle cx="990" cy="990" r="28" fill="#fff3cf" /><circle cx="1002" cy="982" r="26" fill="#0b1022" />
  {"".join(f'<rect x="{770 + i*36}" y="{1150 - (i % 3)*22}" width="30" height="{60 + (i % 3)*22}" fill="#141a33" />' for i in range(8))}
  {dots(sc + "-wl", 10, 775, 1040, 1110, 1200, 6, r=(2, 3), fill="#ffd27a", op=0.7)}
  <rect x="760" y="930" width="290" height="280" fill="none" stroke="#2c3354" stroke-width="12" />
  <path id="{sc}-crt" d="M740,912 L800,912 Q790,1060 812,1230 L740,1230Z" fill="#3a4470" />
  {clock2(sc + "-ck", 190, 1010, 54, 2, 0, face_c="#d6daea", rim="#2a2f45")}
  {notes}
  <rect x="-400" y="1560" width="1880" height="900" fill="#141829" />
  {add_to_head(place2(a, ARSYA, ax, ay, extra=PH2.format(p=a)), a, wet_eyes(a))}
  {blue_glow(sc, ax, 1280, 180, 220, 0.3)}
  <rect x="60" y="1556" width="1000" height="24" rx="6" fill="#4a3a32" /><rect x="80" y="1580" width="960" height="400" fill="#3a2e28" />
  {lap}{fan}
  {cup(800, 1558, fill="#e8d9c4", tea="#3a2418")}<ellipse cx="800" cy="1518" rx="14" ry="3" fill="#5a3a28" opacity="0.6" />
  <g>{"".join(f'<rect x="{560 + i*6}" y="{1520 - i*14}" width="110" height="14" rx="3" fill="{c}" />' for i, c in enumerate(["#7a4a3a", "#3f5a7a", "#c9a44a"]))}</g>
  </g>'''
    PX, PY, PW, PH = 170, 930, 740, 1300
    posts = [("Rina", "#7da35a", "Akhirnya wisuda juga!", "grad"), ("Dimas", "#d9a441", "Hari pertama di kantor baru", "office"),
             ("Bayu", "#5b7fb8", "Dia bilang iya.", "ring"), ("Sari", "#c25b3f", "Rumah pertama kami", "house")]
    cards = ""
    for k, (nm, col, cap_t, kind) in enumerate(posts):
        y0 = PY + 150 + k * 590
        ix, iy, iw, ih = PX + 40, y0 + 96, PW - 80, 400
        if kind == "grad":
            img = (f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="#f6c7a4" /><circle cx="{ix+iw-120}" cy="{iy+100}" r="60" fill="#fff1c4" />'
                   f'<path d="M{ix+180},{iy+170} L{ix+330},{iy+120} L{ix+480},{iy+170} L{ix+330},{iy+220}Z" fill="#24212c" /><rect x="{ix+270}" y="{iy+190}" width="120" height="50" fill="#24212c" />'
                   f'<path d="M{ix+330},{iy+170} L{ix+440},{iy+175} L{ix+446},{iy+250}" fill="none" stroke="#f2c14e" stroke-width="6" />'
                   f'<rect x="{ix+200}" y="{iy+290}" width="260" height="56" rx="28" fill="#fff6e6" /><rect x="{ix+316}" y="{iy+282}" width="28" height="72" fill="#c25b3f" />')
        elif kind == "office":
            img = (f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="#bfe3f2" /><rect x="{ix+200}" y="{iy+60}" width="240" height="340" fill="#5b7fb8" />'
                   + "".join(f'<rect x="{ix+222 + c*54}" y="{iy+86 + r*56}" width="36" height="34" fill="#dff1fb" />' for c in range(4) for r in range(5))
                   + f'<rect x="{ix+60}" y="{iy+230}" width="110" height="150" rx="10" fill="#fff" /><circle cx="{ix+115}" cy="{iy+285}" r="26" fill="#d9a441" /><rect x="{ix+80}" y="{iy+330}" width="70" height="10" rx="5" fill="#9aa0ad" />')
        elif kind == "ring":
            img = (f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="#f3c6cf" /><circle cx="{ix+iw/2:.0f}" cy="{iy+220}" r="80" fill="none" stroke="#f2c14e" stroke-width="22" />'
                   f'<path d="M{ix+iw/2-34:.0f},{iy+130} L{ix+iw/2:.0f},{iy+90} L{ix+iw/2+34:.0f},{iy+130} L{ix+iw/2:.0f},{iy+160}Z" fill="#dff6ff" stroke="#9fc8e8" stroke-width="5" />'
                   + "".join(f'<path d="M{x},{y-16} L{x+5},{y-5} L{x+16},{y} L{x+5},{y+5} L{x},{y+16} L{x-5},{y+5} L{x-16},{y} L{x-5},{y-5}Z" fill="#fff" />' for x, y in [(ix+180, iy+120), (ix+500, iy+90), (ix+520, iy+300)]))
        else:
            img = (f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="#cfe6c4" /><rect x="{ix}" y="{iy+300}" width="{iw}" height="100" fill="#8fbf6a" />'
                   f'<rect x="{ix+190}" y="{iy+170}" width="280" height="190" fill="#f3e6d0" /><path d="M{ix+160},{iy+180} L{ix+330},{iy+60} L{ix+500},{iy+180}Z" fill="#c25b3f" />'
                   f'<rect x="{ix+300}" y="{iy+250}" width="60" height="110" fill="#8a5a3a" /><rect x="{ix+220}" y="{iy+210}" width="60" height="50" fill="#9fc8e8" /><rect x="{ix+380}" y="{iy+210}" width="60" height="50" fill="#9fc8e8" />')
        cards += (f'<g><circle cx="{PX+80}" cy="{y0+44}" r="30" fill="{col}" /><text x="{PX+80}" y="{y0+56}" text-anchor="middle" font-family="Poppins" font-size="28" font-weight="700" fill="#fff">{nm[0]}</text>'
                  f'<text x="{PX+126}" y="{y0+40}" font-family="Poppins" font-size="26" font-weight="700" fill="#1d1a1f">{nm}</text>'
                  f'<text x="{PX+126}" y="{y0+72}" font-family="Poppins" font-size="21" font-weight="500" fill="#5a5f6c">{cap_t}</text>{img}'
                  f'<path d="M{PX+66},{y0+530} c-14,-16 -40,-2 -26,18 l26,24 l26,-24 c14,-20 -12,-34 -26,-18Z" fill="#e5483f" />'
                  f'<text x="{PX+112}" y="{y0+548}" font-family="Poppins" font-size="22" font-weight="600" fill="#3a3a44">{[312, 128, 541, 207][k]} suka</text></g>')
    inner = f'''<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#fbfaf7" />
      <g id="{sc}-feed">{cards}</g>
      <rect x="{PX}" y="{PY}" width="{PW}" height="130" fill="#fbfaf7" /><rect x="{PX}" y="{PY+128}" width="{PW}" height="2" fill="#e2ded6" />
      <text x="{PX+60}" y="{PY+96}" font-family="Poppins" font-size="38" font-weight="800" fill="#1d1a1f">Beranda</text>
      <text x="{PX+PW-60}" y="{PY+92}" text-anchor="end" font-family="Poppins" font-size="22" font-weight="600" fill="#8a8f9c">02.04</text>'''
    ui = f'''<g id="{sc}-ui" opacity="0"><rect x="-400" y="-400" width="1880" height="2720" fill="#0d101a" />{phone_shell(sc, PX, PY, PW, PH, inner)}{thumb(sc + "-thumb", 600, PY + 900)}</g>'''
    fh, fj = frame_common(sc, D, "KAMAR KOS · 02.00")
    body = svg_open(sc) + world + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c1"])
    swipe = lambda t, y0, y1: [FT(f"#{sc}-thumb", "x: 0, y: 0", 'keyframes: [{ x: -10, y: -150, duration: 0.32, ease: "power2.out" }, { x: 0, y: 0, duration: 0.3 }]', t),
                               FT(f"#{sc}-feed", f"y: {y0}", f'y: {y1}, duration: 0.5, ease: "power2.out"', t + 0.08)]
    js = rig(a) + hold_phone(a) + [
        f'faceSet(tl, "{a}", 0, "open", "flat", false);', SET(f"#{a}-eyeballs", "y: 6", 0), SET(f"#{a}-head", f'rotation: -4, svgOrigin: "{PV["head"]}"', 0),
        CAM(sc, cam(600, 1350, 1.0, 540, 1340), cam(650, 1330, 1.12, 540, 1340), P1, 0, "sine.inOut"),
        spin(f"#{sc}-fan", "930 1416", D, 0, int(D * 3)),
        FT(f"#{sc}-crt", 'skewX: 0, svgOrigin: "770 912"', 'skewX: -5, svgOrigin: "770 912", duration: 0.9, yoyo: true, repeat: 12, ease: "sine.inOut"', 0),
        tick_js(f"#{sc}-ck-sec", "190 1010", D), blink_cursor(f"#{sc}-cur", D), twinkle(sc + "-st", D), twinkle(sc + "-wl", D, 0.35),
        FT(f"#{sc}-blue", "opacity: 0.3", 'opacity: 0.42, duration: 0.7, yoyo: true, repeat: 15, ease: "sine.inOut"', 0),
        f'blink(tl, "{a}", 1.6);', R(a, "head", -4, 2, 1.4, 1.9, "sine.inOut"),
        # layar: feed teman-teman
        SET(f"#{sc}-ui", "opacity: 1", P1), SET(f"#{sc}-room", "opacity: 0", P1),
        CAM(sc, cam(540, 1500, 1.05, 540, 1500), cam(540, 1500, 1.0, 540, 1500), P2 - P1, P1, "sine.out"),
    ] + swipe(4.6, 0, -590) + swipe(5.7, -590, -1180) + swipe(6.8, -1180, -1770) + [
        # kembali: wajah biru, satu pertanyaan
        SET(f"#{sc}-ui", "opacity: 0", P2), SET(f"#{sc}-room", "opacity: 1", P2),
        CAM(sc, cam(ax, 1290, 1.55, 540, 1270), cam(ax, 1260, 1.8, 540, 1250), D - P2, P2, "sine.inOut"),
        FT(f"#{a}-eyeballs", "y: 6", 'x: 0, y: -7, duration: 0.6', 8.4), R(a, "head", 2, 0, 0.6, 8.4),
        f'faceSet(tl, "{a}", 8.6, "open", "flat", true);',
        R(a, "armR", 32, 14, 0.8, 8.8), R(a, "armL", -26, -12, 0.8, 8.8),
        FT(f"#{sc}-blue", "opacity: 0.42", "opacity: 0.2, duration: 0.8", 8.8),
        f'blink(tl, "{a}", 9.5);',
        FT(f"#{a}-eyeballs", "x: 0, y: -7", 'x: -5, y: 3, duration: 0.6', 10.1), R(a, "head", 0, -7, 0.9, 10.1, "sine.inOut"),
        FT(f"#{a}-wet", "opacity: 0", "opacity: 0.55, duration: 0.6", 10.4),
        f'blink(tl, "{a}", 11.2);',
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c1"], D)
    write("k1", body, js)
    SC.append(("k1", D, "c1", O))

# =====================================================================
# ADEGAN 2 — lapangan wisuda 10.00: lewat kamera HP -> berdiri sendiri -> isi tas -> "lagi proses"
# =====================================================================
def scene2():
    sc, D, O = "s2", 13.5, 0.35
    a, r1, d1, b1, m1 = "s2a", "s2r", "s2d", "s2b", "s2m"
    w = mkwords(O, VO["c2"])
    A1, B1, C1 = 4.4, 5.9, 8.9
    ax, ay, asz = 870, 1900, 1.05
    bag = ('<g><path d="M60,-462 L-118,-300" stroke="#8a6a4a" stroke-width="10" />'
           '<path d="M-176,-306 L-96,-306 L-88,-150 L-184,-150Z" fill="#d9c7a3" stroke="#b8a37f" stroke-width="3" />'
           '<rect x="-170" y="-330" width="56" height="34" rx="3" fill="#5b7fb8" transform="rotate(-8 -142 -313)" /></g>')
    flowers = ('<g><path d="M-20,-300 L20,-300 L6,-226 L-6,-226Z" fill="#f3ece0" />'
               '<circle cx="-12" cy="-310" r="14" fill="#e5483f" /><circle cx="12" cy="-314" r="14" fill="#f2c14e" /><circle cx="0" cy="-330" r="14" fill="#f3a7a0" /></g>')
    grads = ""
    for p, base, x, y, s in [(r1, F_RINA, 250, 1700, 0.8), (d1, F_DIMAS, 410, 1694, 0.82), (b1, F_BAYU, 570, 1700, 0.8)]:
        grads += head_top(place2(p, gown(base), x, y, s, extra=STOLE), cap(p))
    balloons = "".join(f'<g id="{sc}-bl{i}"><path d="M{x},{y+60} Q{x+10},{y+140} {x-4},1460" fill="none" stroke="#fff" stroke-width="2" /><ellipse cx="{x}" cy="{y}" rx="34" ry="42" fill="{c}" /></g>'
                       for i, (x, y, c) in enumerate([(-40, 1080, "#e5483f"), (10, 1040, "#f2c14e"), (60, 1090, "#5b7fb8")]))
    rr = random.Random(9)
    confetti = "".join(f'<rect class="{sc}-cf" x="{rr.uniform(120, 720):.0f}" y="{rr.uniform(900, 1100):.0f}" width="12" height="18" fill="{rr.choice(["#e5483f", "#f2c14e", "#5b7fb8", "#7da35a", "#fff"])}" opacity="0" />' for _ in range(34))
    world = f'''<g id="{sc}-world">
  <defs><linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fcdf0" /><stop offset="1" stop-color="#e8f4f8" /></linearGradient></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sky)" />
  <g id="{sc}-cl"><ellipse cx="160" cy="900" rx="120" ry="30" fill="#fff" opacity="0.9" /><ellipse cx="820" cy="960" rx="140" ry="32" fill="#fff" opacity="0.85" /></g>
  <rect x="80" y="1110" width="760" height="330" fill="#efe3cc" /><path d="M40,1110 L460,990 L880,1110Z" fill="#c25b3f" />
  {"".join(f'<rect x="{x}" y="1150" width="34" height="290" fill="#f8f1e4" />' for x in range(130, 820, 90))}
  <rect x="380" y="1050" width="160" height="40" rx="6" fill="#f8f1e4" /><text x="460" y="1078" text-anchor="middle" font-family="Poppins" font-size="20" font-weight="800" fill="#c25b3f">AULA</text>
  {tree(sc + "-t1", -80, 1180, 150)}{tree(sc + "-t2", 1040, 1160, 160)}
  <rect x="-400" y="1430" width="1880" height="1000" fill="#8fbf6a" />
  {"".join(f'<path d="M{x},1470 q6,-18 12,0" fill="none" stroke="#6f9a5a" stroke-width="4" />' for x in range(-380, 1460, 70))}
  <g id="{sc}-ban"><rect x="140" y="1290" width="10" height="200" fill="#5c3c2b" /><rect x="770" y="1290" width="10" height="200" fill="#5c3c2b" />
    <path d="M150,1300 L770,1300 L770,1360 Q460,1380 150,1360Z" fill="#2f6f58" />
    <text x="460" y="1342" text-anchor="middle" font-family="Poppins" font-size="27" font-weight="800" fill="#fff6e0" letter-spacing="2">SELAMAT &amp; SUKSES WISUDA</text></g>
  {balloons}
  {place2(m1, CREW, 90, 1704, 0.78, extra=flowers)}
  {grads}
  {confetti}
  <rect x="-400" y="1760" width="1880" height="660" fill="#7fae5c" />
  <g id="{sc}-me" opacity="0">{add_to_head(head_top(place2(a, ARSYA, ax, ay, asz, extra=PH2.format(p=a) + pocket(a) + bag), sweat(a)), a, wet_eyes(a))}</g>
  {bubble(sc + "-q", 420, 1050, "kamu kapan nyusul?", fill="#fff", fs=30)}
  </g>'''
    vf = f'''<svg class="art" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg" data-layout-ignore><g id="{sc}-vf">
    <rect x="0" y="0" width="1080" height="300" fill="#000" opacity="0.55" /><rect x="0" y="1640" width="1080" height="280" fill="#000" opacity="0.55" />
    {"".join(f'<line x1="{x}" y1="300" x2="{x}" y2="1640" stroke="#fff" stroke-width="2" opacity="0.35" />' for x in (360, 720))}
    <line x1="0" y1="747" x2="1080" y2="747" stroke="#fff" stroke-width="2" opacity="0.2" /><line x1="0" y1="1193" x2="1080" y2="1193" stroke="#fff" stroke-width="2" opacity="0.35" />
    <g id="{sc}-foc" opacity="0"><path d="M300,1020 l0,-36 l36,0 M520,984 l36,0 l0,36 M556,1250 l0,36 l-36,0 M336,1286 l-36,0 l0,-36" fill="none" stroke="#f2c14e" stroke-width="5" /></g>
    <rect x="460" y="1580" width="160" height="44" rx="22" fill="#000" opacity="0.4" /><text x="540" y="1610" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="700" fill="#f2c14e">FOTO</text>
    <circle id="{sc}-shut" cx="540" cy="1770" r="62" fill="#fff" /><circle cx="540" cy="1770" r="74" fill="none" stroke="#fff" stroke-width="6" />
    <rect id="{sc}-shot" x="130" y="1726" width="90" height="90" rx="14" fill="#2f6f58" stroke="#fff" stroke-width="4" opacity="0" />
    <rect id="{sc}-wf" x="0" y="0" width="1080" height="1920" fill="#fff" opacity="0" /></g></svg>'''
    items = f'''<g id="{sc}-bag" opacity="0">
  <rect x="-400" y="-400" width="1880" height="2720" fill="#7fae5c" />
  {"".join(f'<path d="M{x},{y} q6,-18 12,0" fill="none" stroke="#6f9a5a" stroke-width="4" />' for x in range(-380, 1460, 90) for y in (1000, 1240, 1480, 1720, 1960))}
  <path d="M120,1180 L960,1180 L1010,2000 L70,2000Z" fill="#d9c7a3" stroke="#b8a37f" stroke-width="6" />
  <path d="M260,1180 Q540,940 820,1180" fill="none" stroke="#8a6a4a" stroke-width="22" />
  <ellipse cx="540" cy="1190" rx="420" ry="46" fill="#3a3226" />
  <g id="{sc}-cv" transform="rotate(8 700 1100)"><rect x="600" y="880" width="260" height="340" rx="6" fill="#fff" />
    <text x="730" y="940" text-anchor="middle" font-family="Poppins" font-size="44" font-weight="800" fill="#1d1a1f">CV</text>
    {"".join(f'<rect x="630" y="{970 + i*26}" width="{[200, 160, 190, 120, 180][i % 5]}" height="9" rx="4" fill="#c4c8d0" />' for i in range(8))}</g>
  <g id="{sc}-fd" transform="rotate(-10 400 1080)"><path d="M210,900 L560,880 L548,960 L572,1040 L556,1130 L574,1230 L230,1250 L246,1160 L214,1080 L238,990Z" fill="#5b7fb8" stroke="#3f5f94" stroke-width="5" />
    <path d="M250,960 L330,1010 M400,920 L460,1000 M280,1150 L380,1100" stroke="#3f5f94" stroke-width="4" />
    <text x="390" y="1040" text-anchor="middle" font-family="Poppins" font-size="44" font-weight="800" fill="#fff">SKRIPSI</text>
    <text x="390" y="1100" text-anchor="middle" font-family="Poppins" font-size="36" font-weight="700" fill="#e8f0ff">BAB 2</text>
    <g id="{sc}-rev" opacity="0"><rect x="300" y="1130" width="190" height="62" rx="8" fill="none" stroke="#e5483f" stroke-width="6" transform="rotate(-8 395 1161)" />
    <text x="395" y="1174" text-anchor="middle" font-family="Poppins" font-size="34" font-weight="800" fill="#e5483f" transform="rotate(-8 395 1161)">REVISI</text></g></g>
  <g id="{sc}-tag" opacity="0"><path d="M820,1000 L870,1240" stroke="#e5483f" stroke-width="10" /><rect x="770" y="1220" width="220" height="140" rx="14" fill="#fff6e0" stroke="#c9a44a" stroke-width="5" />
    <text x="880" y="1280" text-anchor="middle" font-family="Poppins" font-size="26" font-weight="800" fill="#3a2a25">KRU HARIAN</text>
    <text x="880" y="1322" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="600" fill="#8a6a4a">shift malam</text></g>
  <path d="M130,1260 L960,1260 L1000,2000 L80,2000Z" fill="#d9c7a3" />
  <path d="M130,1260 L960,1260" stroke="#b8a37f" stroke-width="6" />
  </g>'''
    fh, fj = frame_common(sc, D, "LAPANGAN WISUDA · 10.00")
    body = svg_open(sc) + world + items + SVG_CLOSE + vf + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c2"])
    js = rig(a, r1, d1, b1, m1) + hold_phone(a) + [
        
        f'faceSet(tl, "{m1}", 0, "happy", "smile", false);', SET(f"#{m1}-armR", f'rotation: 30, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{m1}-armL", f'rotation: -26, svgOrigin: "{PV["armL"]}"', 0),
        f'faceSet(tl, "{r1}", 0, "open", "smile", false);', f'faceSet(tl, "{d1}", 0, "open", "smile", false);', f'faceSet(tl, "{b1}", 0, "open", "smile", false);',
        CAM(sc, cam(400, 1380, 1.25, 540, 1350), cam(410, 1370, 1.32, 540, 1350), A1, 0, "sine.inOut"),
        FT(f"#{sc}-foc", 'opacity: 0, scale: 1.3, svgOrigin: "428 1135"', 'opacity: 1, scale: 1, svgOrigin: "428 1135", duration: 0.3, ease: "power2.out"', 0.5),
        FT(f"#{sc}-cl", "x: 0", f'x: 80, duration: {D}, ease: "none"', 0),
        sway(sc + "-t1", -80, 1420, 2, 2.0, 6), sway(sc + "-t2", 1040, 1420, 2, 2.4, 5, 0.3),
    ] + [FT(f"#{sc}-bl{i}", f'rotation: -4, svgOrigin: "{x} 1460"', f'rotation: 4, svgOrigin: "{x} 1460", duration: {1.3 + i*0.3:.1f}, yoyo: true, repeat: 9, ease: "sine.inOut"', i * 0.2) for i, x in enumerate((-40, 10, 60))] + [
        # toga dilempar saat "wisuda"
        *[R(p, "armR", 0, -150, 0.3, 1.3 + k*0.05, "power2.out") for k, p in enumerate((r1, d1, b1))],
        *[R(p, "armL", 0, 150, 0.3, 1.3 + k*0.05, "power2.out") for k, p in enumerate((r1, d1, b1))],
        *[FT(f"#{p}-cap", 'y: 0, rotation: 0, svgOrigin: "0 -654"', f'keyframes: [{{ y: -1100, rotation: {200 + k*60}, duration: 0.9, ease: "power2.out" }}, {{ y: -260, rotation: {320 + k*60}, duration: 1.8, ease: "power1.in" }}], svgOrigin: "0 -654"', 1.4 + k*0.06) for k, p in enumerate((r1, d1, b1))],
        f'gsap.utils.toArray("#root .{sc}-cf").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0, y: 0, rotation: 0 }}, {{ keyframes: [{{ opacity: 1, duration: 0.1 }}, {{ y: 420 + (i % 5) * 60, rotation: 180 + (i % 4) * 90, duration: 2.6, ease: "power1.in" }}], immediateRender: false }}, 1.5 + (i % 7) * 0.05); }});',
        *[R(p, "armR", -150, -20, 0.5, 2.6) for p in (r1, d1, b1)], *[R(p, "armL", 150, 20, 0.5, 2.6) for p in (r1, d1, b1)],
        R(d1, "head", 0, 6, 0.4, 2.8), R(b1, "head", 0, -6, 0.4, 2.8),
        FT(f"#{sc}-shut", 'scale: 1, svgOrigin: "540 1770"', 'scale: 0.85, svgOrigin: "540 1770", duration: 0.1, yoyo: true, repeat: 1', 3.4),
        FT(f"#{sc}-wf", "opacity: 0", 'keyframes: [{ opacity: 0.7, duration: 0.06 }, { opacity: 0, duration: 0.35 }]', 3.45),
        FT(f"#{sc}-shot", 'opacity: 0, scale: 0.5, svgOrigin: "175 1771"', 'opacity: 1, scale: 1, svgOrigin: "175 1771", duration: 0.3, ease: "back.out(2)"', 3.6),
        # "Kamu?" — pandangan lebar: kamu di pinggir lapangan
        SET(f"#{sc}-vf", "opacity: 0", A1), SET(f"#{sc}-me", "opacity: 1", A1),
        *[SET(f"#{p}-cap", "opacity: 0", A1) for p in (r1, d1, b1)],
        CAM(sc, cam(600, 1420, 0.9, 540, 1400), cam(720, 1400, 1.0, 540, 1400), B1 - A1, A1, "sine.inOut"),
        f'faceSet(tl, "{a}", {A1}, "open", "soft", false);', SET(f"#{a}-eyeballs", "x: -7, y: 0", A1), SET(f"#{a}-head", f'rotation: -4, svgOrigin: "{PV["head"]}"', A1),
        FT(f"#{d1}-pos", "x: 0", 'x: -60, duration: 1.4, ease: "sine.inOut"', A1), R(r1, "armR", -20, -100, 0.4, A1 + 0.2), R(r1, "armR", -100, -20, 0.4, A1 + 1.0),
        FT(f"#{a}-eyeballs", "x: -7, y: 0", 'x: 0, y: 6, duration: 0.4', 5.3), f'faceSet(tl, "{a}", 5.4, "open", "flat", false);',
        # isi tas
        SET(f"#{sc}-bag", "opacity: 1", B1), SET(f"#{sc}-world", "opacity: 0", B1),
        CAM(sc, cam(540, 1200, 1.0, 540, 1280), cam(520, 1150, 1.1, 540, 1280), C1 - B1, B1, "sine.inOut"),
        FT(f"#{sc}-fd", "y: 0", 'y: -14, duration: 1.1, yoyo: true, repeat: 2, ease: "sine.inOut"', B1),
        FT(f"#{sc}-rev", 'opacity: 0, scale: 1.8, svgOrigin: "395 1161"', 'opacity: 1, scale: 1, svgOrigin: "395 1161", duration: 0.25, ease: "power3.in"', 6.55),
        FT(f"#{sc}-tag", "opacity: 0, y: 120", 'opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.6)"', 7.4),
        # "lagi proses"
        SET(f"#{sc}-bag", "opacity: 0", C1), SET(f"#{sc}-world", "opacity: 1", C1),
        CAM(sc, cam(800, 1320, 1.3, 540, 1330), cam(820, 1300, 1.42, 540, 1330), D - C1, C1, "sine.inOut"),
        SET(f"#{a}-hph", "opacity: 0", C1), SET(f"#{a}-pkt", "opacity: 1", C1), SET(f"#{a}-armR", f'rotation: 6, svgOrigin: "{PV["armR"]}"', C1), SET(f"#{a}-armL", f'rotation: 0, svgOrigin: "{PV["armL"]}"', C1),
        SET(f"#{a}-eyeballs", "x: -7, y: 0", C1), f'faceSet(tl, "{a}", {C1}, "open", "soft", false);',
        pop(f"#{sc}-q", 9.15, 440, 1088),
        R(a, "armL", 0, 158, 0.45, 10.0, "power2.out"),
        FT(f"#{a}-armL", f'rotation: 158, svgOrigin: "{PV["armL"]}"', f'rotation: 150, svgOrigin: "{PV["armL"]}", duration: 0.14, yoyo: true, repeat: 7, ease: "sine.inOut"', 10.45),
        f'faceSet(tl, "{a}", 10.0, "happy", "smile", false);',
        FT(f"#{a}-sweat", "opacity: 0, y: 0", 'keyframes: [{ opacity: 1, duration: 0.2 }, { y: 24, duration: 0.9, ease: "sine.in" }, { opacity: 0, duration: 0.3 }]', 10.6),
        FT(f"#{sc}-q", "opacity: 1", "opacity: 0, duration: 0.3", 11.9),
        R(a, "armL", 158, 0, 0.5, 12.0),
        f'faceSet(tl, "{a}", 12.2, "open", "flat", false);', FT(f"#{a}-eyeballs", "x: -7, y: 0", 'x: 0, y: 6, duration: 0.5', 12.2), R(a, "head", -4, 3, 0.5, 12.2),
    ] + walk_js(d1, A1, 1.4, step=0.6, amp=10, bob=3) + laughs(r1, [0.4, 1.0, 1.6, 2.2, 2.8]) + laughs(d1, [0.6, 1.3, 2.0, 2.7]) + laughs(b1, [0.5, 1.2, 1.9, 2.6, 3.3]) \
      + laughs(m1, [1.6, 2.4]) + laughs(r1, [A1 + 0.2, A1 + 0.8]) + talk(a, [10.0, 10.2, 10.4, 10.6, 10.8, 11.0, 11.2, 11.4], rest="smile", eyes="happy") \
      + fj + sub_js(sc + "-sub", w, LAYOUT["c2"], D)
    write("k2", body, js)
    SC.append(("k2", D, "c2", O))

# =====================================================================
# ADEGAN 3 — warung kopi 16.00: CV terkirim, kotak masuk "terima kasih", laptop ditutup
# =====================================================================
def scene3():
    sc, D, O = "s3", 10.0, 0.35
    a, ow, w1, w2 = "s3a", "s3o", "s3w", "s3x"
    w = mkwords(O, VO["c3"])
    A1, B1 = 2.95, 6.95
    ax, ay = 430, 1830
    W1 = pal(ARSYA, skin="#e8b896", skin_d="#cf9d7c", hair="#2a1c1a", hair_hi="#3e2a26", iris="#4a3426", top="#eef1f4", dark="#c9cfd8", rim="#c9cfd8", pants="#2d3242", plain=True, style="short")
    W2 = pal(CEWEK, skin="#c98f6c", skin_d="#b07a58", hair="#1f1a1c", hair_hi="#3a3034", top="#2f6f58", dark="#25594a", rim="#25594a", pants="#2d3242")
    lany = '<g><path d="M-30,-470 L0,-380 L30,-470" fill="none" stroke="#c25b3f" stroke-width="5" /><rect x="-18" y="-384" width="36" height="48" rx="4" fill="#fff" stroke="#c25b3f" stroke-width="3" /></g>'
    rr = random.Random(5)
    sachets = "".join(f'<g class="{sc}-sach">' + "".join(f'<rect x="{x}" y="{930 + k*46}" width="40" height="42" rx="3" fill="{rr.choice(["#c25b3f", "#e9c46a", "#7da35a", "#5b7fb8", "#8a5a3a"])}" />' for k in range(6)) + '</g>' for x in (40, 96, 152, 208))
    planes = "".join(f'<path class="{sc}-pp" d="M{ax},1460 l40,-14 l-14,40 l-6,-18Z" fill="#fff" opacity="0" />' for _ in range(4))
    world = f'''<g id="{sc}-world">
  <defs><linearGradient id="{sc}-out" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6b26b" /><stop offset="1" stop-color="#f7d9a8" /></linearGradient></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#b9814f" />
  {"".join(f'<rect x="-400" y="{y}" width="1880" height="4" fill="#a06d40" />' for y in range(-380, 1600, 64))}
  <rect x="620" y="930" width="440" height="560" fill="url(#{sc}-out)" />
  <circle cx="960" cy="1040" r="54" fill="#fff1c4" opacity="0.9" />
  <rect x="620" y="1260" width="440" height="230" fill="#8d8a96" /><rect x="620" y="1250" width="440" height="14" fill="#6e6b78" />
  {"".join(f'<rect x="{x}" y="{1080 - h}" width="70" height="{h + 180}" fill="#d98b5b" opacity="0.55" />' for x, h in [(640, 40), (720, 90), (800, 20), (880, 70), (980, 50)])}
  <defs><clipPath id="{sc}-wc"><rect x="620" y="930" width="440" height="560" /></clipPath></defs><g clip-path="url(#{sc}-wc)">
  <g id="{sc}-wk1">{place2(w1, W1, 560, 1470, 0.55, extra=lany)}</g>
  <g id="{sc}-wk2">{place2(w2, W2, 1140, 1474, 0.55)}</g></g>
  <rect x="600" y="910" width="480" height="30" fill="#7a5236" /><rect x="600" y="930" width="22" height="570" fill="#7a5236" />
  <path d="M620,940 L1080,940 L1080,980 Q850,1010 620,980Z" fill="#c25b3f" /><path d="M620,980 Q850,1010 1080,980" fill="none" stroke="#fff6e0" stroke-width="6" stroke-dasharray="30 30" />
  {sachets}
  <rect x="-60" y="1200" width="320" height="16" fill="#7a5236" />
  {"".join(f'<g><rect x="{x}" y="1130" width="50" height="70" rx="10" fill="#e8f0f2" opacity="0.75" /><rect x="{x+6}" y="{1160}" width="38" height="36" rx="6" fill="{c}" /></g>' for x, c in [(-40, "#c9a44a"), (20, "#8a5a3a"), (80, "#e5483f"), (140, "#7da35a")])}
  <rect x="300" y="1000" width="230" height="150" rx="8" fill="#2a2420" /><text x="415" y="1046" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="800" fill="#fff6e0" letter-spacing="2">MENU</text>
  <text x="320" y="1086" font-family="Poppins" font-size="18" font-weight="600" fill="#f2d27a">kopi hitam .. 5rb</text><text x="320" y="1118" font-family="Poppins" font-size="18" font-weight="600" fill="#f2d27a">es teh ...... 4rb</text>
  {place2(ow, CREW, 60, 1700, 0.86)}
  <rect x="-400" y="1520" width="400" height="500" fill="#8a5a3a" /><rect x="-400" y="1510" width="420" height="20" fill="#6b4a32" />
  <rect x="-400" y="1600" width="1880" height="800" fill="#7a5a44" />
  {add_to_head(place2(a, ARSYA, ax, ay), a, wet_eyes(a))}
  <rect x="200" y="1580" width="900" height="22" rx="4" fill="#5c3c2b" /><rect x="220" y="1602" width="860" height="360" fill="#4a3022" />
  <g id="{sc}-lid"><rect x="320" y="1430" width="220" height="152" rx="10" fill="#9aa0ad" /><circle cx="430" cy="1500" r="16" fill="#c4c8d0" /></g>
  <rect x="310" y="1574" width="240" height="10" rx="3" fill="#6a6f7a" />
  {planes}
  <g><path d="M640,1500 L700,1500 L694,1580 L646,1580Z" fill="#f4e9d6" opacity="0.8" /><path d="M644,1520 L696,1520 L692,1578 L648,1578Z" fill="#c9762a" />
    <rect x="652" y="1530" width="14" height="14" fill="#fff" opacity="0.7" /><rect x="674" y="1548" width="12" height="12" fill="#fff" opacity="0.7" /><line x1="684" y1="1480" x2="676" y2="1560" stroke="#e5483f" stroke-width="5" /></g>
  </g>'''
    LX, LY, LW, LH = 60, 950, 960, 640
    rows = [("HRD PT Maju Jaya", "Terima kasih, kami akan menghubungi Anda"), ("Rekrutmen Sinar Abadi", "Terima kasih atas lamaran Anda"),
            ("HR Nusantara Grup", "Terima kasih, kami akan menghubungi Anda"), ("Talenta Bumi Persada", "Terima kasih telah melamar"),
            ("HRD Karya Mandiri", "Terima kasih, kami akan menghubungi Anda")]
    mail = ""
    for i, (frm, sub) in enumerate(rows):
        y = LY + 150 + i * 88
        mail += (f'<g id="{sc}-m{i}" opacity="0"><rect x="{LX+30}" y="{y}" width="{LW-60}" height="80" rx="8" fill="#fff" />'
                 f'<circle cx="{LX+74}" cy="{y+40}" r="22" fill="{["#5b7fb8", "#c25b3f", "#7da35a", "#d9a441", "#8c6a5d"][i]}" />'
                 f'<text x="{LX+112}" y="{y+34}" font-family="Poppins" font-size="23" font-weight="700" fill="#1d1a1f">{frm}</text>'
                 f'<text x="{LX+112}" y="{y+64}" font-family="Poppins" font-size="21" font-weight="500" fill="#5a5f6c">{sub}</text></g>')
    ui = f'''<g id="{sc}-ui" opacity="0">
  <rect x="-400" y="-400" width="1880" height="2720" fill="#5c3c2b" />
  <rect x="{LX-24}" y="{LY-24}" width="{LW+48}" height="{LH+48}" rx="24" fill="#22252e" />
  <rect x="{LX}" y="{LY}" width="{LW}" height="{LH}" fill="#eef1f6" />
  <rect x="{LX}" y="{LY}" width="{LW}" height="120" fill="#fff" /><rect x="{LX}" y="{LY+118}" width="{LW}" height="2" fill="#dde1e8" />
  <text x="{LX+40}" y="{LY+76}" font-family="Poppins" font-size="36" font-weight="800" fill="#1d1a1f">Kotak Masuk</text>
  <g id="{sc}-ref"><circle cx="{LX+LW-70}" cy="{LY+62}" r="22" fill="none" stroke="#2b579a" stroke-width="6" stroke-dasharray="110 30" /><path d="M{LX+LW-52},{LY+36} l10,14 l-16,4Z" fill="#2b579a" /></g>
  {mail}
  <g id="{sc}-toast" opacity="0"><rect x="{LX+250}" y="{LY+LH-90}" width="460" height="64" rx="32" fill="#1d1a1f" />
    <text x="{LX+480}" y="{LY+LH-48}" text-anchor="middle" font-family="Poppins" font-size="24" font-weight="600" fill="#fff">Tidak ada email baru</text></g>
  <g id="{sc}-ptr"><path d="M700,1400 l0,46 l12,-12 l10,22 l10,-4 l-10,-22 l18,0Z" fill="#fff" stroke="#1d1a1f" stroke-width="3" /></g>
  <path d="M{LX-80},{LY+LH+24} L{LX+LW+80},{LY+LH+24} L{LX+LW+130},{LY+LH+96} L{LX-130},{LY+LH+96}Z" fill="#30333d" />
  </g>'''
    fh, fj = frame_common(sc, D, "WARUNG KOPI · 16.00")
    body = svg_open(sc) + world + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c3"])
    js = rig(a, ow, w1, w2) + [
        SET(f"#{a}-armR", f'rotation: 18, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{a}-armL", f'rotation: -18, svgOrigin: "{PV["armL"]}"', 0),
        f'faceSet(tl, "{a}", 0, "open", "soft", false);', SET(f"#{a}-eyeballs", "y: 6", 0),
        f'faceSet(tl, "{ow}", 0, "open", "smile", false);', SET(f"#{w2}-flip", f'scaleX: -1, svgOrigin: "{PV["flip"]}"', 0),
        CAM(sc, cam(520, 1380, 1.05, 540, 1360), cam(470, 1380, 1.18, 540, 1360), A1, 0, "sine.inOut"),
        FT(f"#{a}-armR", f'rotation: 18, svgOrigin: "{PV["armR"]}"', f'rotation: 12, svgOrigin: "{PV["armR"]}", duration: 0.12, yoyo: true, repeat: 15, ease: "sine.inOut"', 0.3),
        FT(f"#{a}-armL", f'rotation: -18, svgOrigin: "{PV["armL"]}"', f'rotation: -12, svgOrigin: "{PV["armL"]}", duration: 0.15, yoyo: true, repeat: 13, ease: "sine.inOut"', 0.4),
        f'gsap.utils.toArray("#root .{sc}-pp").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0, x: 0, y: 0, rotation: 0 }}, {{ keyframes: [{{ opacity: 1, duration: 0.1 }}, {{ x: 420 + i * 40, y: -380 - i * 30, rotation: 20, duration: 1.0, ease: "sine.inOut" }}, {{ opacity: 0, duration: 0.15 }}], svgOrigin: "{ax} 1460", immediateRender: false }}, 1.0 + i * 0.4); }});',
        f'gsap.utils.toArray("#root .{sc}-sach").forEach((el, i) => {{ tl.fromTo(el, {{ rotation: -2, svgOrigin: "{60 + 0}" + " 930" }}, {{ rotation: 2, duration: 1.4 + i * 0.2, ease: "sine.inOut", yoyo: true, repeat: 6 }}, i * 0.15); }});',
        R(ow, "head", 0, 5, 0.8, 0.6, "sine.inOut"), R(ow, "armR", 0, -30, 0.5, 1.2), R(ow, "armR", -30, 0, 0.5, 2.0),
        # kotak masuk
        SET(f"#{sc}-ui", "opacity: 1", A1), SET(f"#{sc}-world", "opacity: 0", A1),
        CAM(sc, cam(540, 1270, 1.0, 540, 1270), cam(540, 1260, 1.06, 540, 1270), B1 - A1, A1, "sine.out"),
        *[FT(f"#{sc}-m{i}", "opacity: 0, x: -40", 'opacity: 1, x: 0, duration: 0.3, ease: "power2.out"', 3.15 + i * 0.28) for i in range(5)],
        FT(f"#{sc}-ptr", "x: 0, y: 0", 'x: 240, y: -380, duration: 0.6, ease: "power2.inOut"', 5.0),
        FT(f"#{sc}-ref", f'scale: 1, svgOrigin: "{LX+LW-70} {LY+62}"', f'scale: 0.8, svgOrigin: "{LX+LW-70} {LY+62}", duration: 0.08, yoyo: true, repeat: 1', 5.65),
        spin(f"#{sc}-ref", f"{LX+LW-70} {LY+62}", 0.9, 5.75, 2),
        FT(f"#{sc}-ptr", "x: 240, y: -380", 'x: 240, y: -380, duration: 0.1', 5.6),
        FT(f"#{sc}-toast", "opacity: 0, y: 30", 'opacity: 1, y: 0, duration: 0.3, ease: "power2.out"', 6.3),
        # laptop ditutup, pekerja berseragam lewat
        SET(f"#{sc}-ui", "opacity: 0", B1), SET(f"#{sc}-world", "opacity: 1", B1),
        CAM(sc, cam(470, 1360, 1.3, 540, 1330), cam(600, 1320, 1.12, 540, 1330), D - B1, B1, "sine.inOut"),
        f'faceSet(tl, "{a}", {B1}, "open", "flat", false);', SET(f"#{a}-eyeballs", "x: 0, y: 6", B1),
        FT(f"#{sc}-lid", 'scaleY: 1, svgOrigin: "430 1582"', 'scaleY: 0.06, svgOrigin: "430 1582", duration: 0.35, ease: "power2.in"', 7.25),
        R(a, "armR", 18, 4, 0.4, 7.3), R(a, "armL", -18, -4, 0.4, 7.3),
        FT(f"#{sc}-wk1", "x: 0", 'x: 640, duration: 2.8, ease: "none"', B1), FT(f"#{sc}-wk2", "x: 0", 'x: -560, duration: 2.6, ease: "none"', 7.3),
        FT(f"#{a}-eyeballs", "x: 0, y: 6", 'x: 7, y: -1, duration: 0.5', 7.8), R(a, "head", 0, 7, 0.6, 7.8),
        breathe(a, 0.8, 1, 8.4, 1.03),
        f'faceSet(tl, "{a}", 8.9, "open", "flat", true);', FT(f"#{a}-eyeballs", "x: 7, y: -1", 'x: 0, y: 7, duration: 0.6', 9.0), R(a, "head", 7, -3, 0.6, 9.0),
        FT(f"#{a}-wet", "opacity: 0", "opacity: 0.5, duration: 0.5", 9.1),
    ] + walk_js(w1, B1, 2.8, step=0.5, amp=13, bob=3) + walk_js(w2, 7.3, 2.6, step=0.5, amp=13, bob=3) \
      + talk(ow, [0.5, 0.7, 0.9, 1.1]) + fj + sub_js(sc + "-sub", w, LAYOUT["c3"], D)
    write("k3", body, js)
    SC.append(("k3", D, "c3", O))

# =====================================================================
# ADEGAN 4 — kos 20.00 hujan: telepon Ibu, kalender "wisuda Rina", duduk di lantai
# =====================================================================
def scene4():
    sc, D, O = "s4", 11.7, 0.35
    a = "s4a"
    w = mkwords(O, VO["c4"])
    A1, B1 = 4.3, 7.6
    ax, ay = 540, 1900
    PX, PY, PW, PH = 170, 930, 740, 1300
    mom = (f'<circle cx="540" cy="{PY+330}" r="112" fill="#f3d9c4" />'
           f'<path d="M540,{PY+238} Q450,{PY+240} 448,{PY+330} Q446,{PY+420} 540,{PY+440} Q634,{PY+420} 632,{PY+330} Q630,{PY+240} 540,{PY+238}Z" fill="#7a4a5a" />'
           f'<ellipse cx="540" cy="{PY+340}" rx="52" ry="62" fill="#ecc0a0" />'
           f'<path d="M520,{PY+330} q6,-6 12,0 M548,{PY+330} q6,-6 12,0" stroke="#3a2a25" stroke-width="4" fill="none" /><path d="M526,{PY+364} q14,10 28,0" stroke="#b5452f" stroke-width="4" fill="none" />')
    timer = seq_texts(f"{sc}-tm", [f"00:{i:02d}" for i in range(1, 5)], 540, PY + 610, 34, "#cfd6e6", 600)
    inner = f'''<defs><linearGradient id="{sc}-cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a4a66" /><stop offset="1" stop-color="#161c2a" /></linearGradient></defs>
      <rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="url(#{sc}-cg)" />
      {"".join(f'<circle class="{sc}-ring" cx="540" cy="{PY+330}" r="120" fill="none" stroke="#9fc0ff" stroke-width="4" opacity="0" />' for _ in range(3))}
      {mom}
      <text x="540" y="{PY+550}" text-anchor="middle" font-family="Poppins" font-size="60" font-weight="700" fill="#fff">Ibu</text>
      <text id="{sc}-inc" x="540" y="{PY+610}" text-anchor="middle" font-family="Poppins" font-size="30" font-weight="500" fill="#cfd6e6">panggilan masuk…</text>
      {timer}
      <g id="{sc}-incb"><circle cx="330" cy="{PY+830}" r="62" fill="#e5483f" /><path d="M300,{PY+836} q30,-22 60,0 l-6,12 q-24,-10 -48,0Z" fill="#fff" />
        <g id="{sc}-acc"><circle cx="750" cy="{PY+830}" r="62" fill="#3bb273" /><path d="M722,{PY+820} q8,-16 18,-8 l-6,14 q10,16 24,24 l14,-6 q8,10 -8,18 q-40,-6 -42,-42Z" fill="#fff" /></g></g>
      <g id="{sc}-onb" opacity="0">
        <circle cx="330" cy="{PY+700}" r="48" fill="#fff" opacity="0.15" /><circle cx="540" cy="{PY+700}" r="48" fill="#fff" opacity="0.15" /><circle cx="750" cy="{PY+700}" r="48" fill="#fff" opacity="0.15" />
        <text x="330" y="{PY+784}" text-anchor="middle" font-family="Poppins" font-size="20" fill="#cfd6e6">bisu</text><text x="540" y="{PY+784}" text-anchor="middle" font-family="Poppins" font-size="20" fill="#cfd6e6">speaker</text><text x="750" y="{PY+784}" text-anchor="middle" font-family="Poppins" font-size="20" fill="#cfd6e6">video</text>
        <circle cx="540" cy="{PY+880}" r="58" fill="#e5483f" /><path d="M512,{PY+886} q28,-22 56,0 l-6,12 q-22,-10 -44,0Z" fill="#fff" /></g>'''
    ui = f'<g id="{sc}-ui"><rect x="-400" y="-400" width="1880" height="2720" fill="#0d101a" />{phone_shell(sc, PX, PY, PW, PH, inner)}{thumb(sc + "-thumb", 760, PY + 840)}</g>'
    cal = (f'<g><rect x="690" y="960" width="250" height="270" rx="8" fill="#fbf7ee" /><rect x="690" y="960" width="250" height="52" rx="8" fill="#c25b3f" />'
           f'<text x="815" y="996" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="800" fill="#fff" letter-spacing="2">DESEMBER</text>'
           + "".join(f'<text x="{712 + c*34}" y="{1040 + r*30}" font-family="Poppins" font-size="15" font-weight="600" fill="#8a8f9c">{r*7 + c + 1}</text>' for r in range(4) for c in range(7) if r*7 + c + 1 <= 28)
           + f'<text x="815" y="1204" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="700" fill="#c25b3f">14 · wisuda Rina</text>'
           f'<path id="{sc}-ring2" d="M712,1196 C712,1160 918,1160 918,1194 C918,1226 708,1228 716,1190" fill="none" stroke="#e5483f" stroke-width="5" stroke-linecap="round" stroke-dasharray="560" stroke-dashoffset="560" /></g>')
    photo = ('<g transform="rotate(-3 330 1080)"><rect x="240" y="1010" width="180" height="140" fill="#f3e6d0" stroke="#8a5a3a" stroke-width="8" /><rect x="252" y="1022" width="156" height="116" fill="#bfe3c8" />'
             + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" /><rect x="{x-r}" y="{y+r}" width="{2*r}" height="{2.4*r:.0f}" rx="{r/2:.0f}" fill="{c2}" />' for x, y, r, c, c2 in [(280, 1070, 13, "#ecc0a0", "#5b7fb8"), (318, 1062, 15, "#e8b896", "#7a4a5a"), (356, 1064, 14, "#c98f6c", "#2f6f58"), (390, 1076, 11, "#f3cdb4", "#e9c46a")])
             + '</g>')
    world = f'''<g id="{sc}-room" opacity="0">
  <defs><radialGradient id="{sc}-lamp" cx="900" cy="1540" r="700" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffcf7a" stop-opacity="0.45" /><stop offset="1" stop-color="#ffcf7a" stop-opacity="0" /></radialGradient>
    <clipPath id="{sc}-win"><rect x="20" y="930" width="190" height="300" /></clipPath></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#3a3550" />
  <rect x="20" y="930" width="190" height="300" fill="#141a33" />
  <g clip-path="url(#{sc}-win)">{rain(sc, -60, 280, 900, 1260, 40, seed=4)}</g>
  <rect x="20" y="930" width="190" height="300" fill="none" stroke="#2a2540" stroke-width="12" /><line x1="115" y1="930" x2="115" y2="1230" stroke="#2a2540" stroke-width="8" />
  {photo}{cal}
  <rect x="-400" y="1640" width="1880" height="900" fill="#2c2838" />
  {add_to_head(place2(a, ARSYA, ax, ay, extra=PH2.format(p=a)), a, wet_eyes(a))}
  {blue_glow(sc, ax, 1360, 160, 190, 0.18)}
  <path d="M-400,1690 Q540,1660 1480,1700 L1480,2400 L-400,2400Z" fill="#6b5a7a" /><path d="M-400,1690 Q540,1660 1480,1700" fill="none" stroke="#8a7a9c" stroke-width="10" />
  <rect x="820" y="1430" width="160" height="230" fill="#4a3f5c" /><rect x="884" y="1360" width="12" height="80" fill="#2a2430" /><path id="{sc}-shade" d="M846,1370 L934,1370 L916,1310 L864,1310Z" fill="#f3d79a" />
  <g><path d="M140,1700 L220,1700 L210,1780 L150,1780Z" fill="#f3ece0" /><ellipse cx="180" cy="1700" rx="40" ry="8" fill="#e9c46a" /></g>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-lamp)" />
  </g>'''
    fh, fj = frame_common(sc, D, "KAMAR KOS · 20.00")
    body = svg_open(sc) + world + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c4"])
    js = rig(a) + hold_phone(a) + [
        CAM(sc, cam(540, 1500, 1.05, 540, 1500), cam(540, 1490, 1.1, 540, 1500), A1, 0, "sine.inOut"),
        f'gsap.utils.toArray("#root .{sc}-ring").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0.8, scale: 1, svgOrigin: "540 {PY+330}" }}, {{ opacity: 0, scale: 1.6, svgOrigin: "540 {PY+330}", duration: 0.9, ease: "power1.out", repeat: 0 }}, i * 0.3); }});',
        FT(f"#{sc}-acc", f'scale: 1, svgOrigin: "750 {PY+830}"', f'scale: 1.1, svgOrigin: "750 {PY+830}", duration: 0.2, yoyo: true, repeat: 3, ease: "sine.inOut"', 0),
        SET(f"#{sc}-thumb", "y: 260", 0),
        FT(f"#{sc}-thumb", "x: 0, y: 260", 'keyframes: [{ x: 0, y: 0, duration: 0.3, ease: "power2.out" }, { y: 14, duration: 0.08 }, { y: 0, duration: 0.08 }, { y: 300, duration: 0.3, ease: "power2.in" }]', 0.5),
        SET(f"#{sc}-incb", "opacity: 0", 1.0), SET(f"#{sc}-inc", "opacity: 0", 1.0), SET(f"#{sc}-onb", "opacity: 1", 1.0),
    ] + show_seq(f"{sc}-tm", [1.0, 2.2, 3.4, 4.0], A1) + [
        # kamar: kalender dulu, lalu kamu
        SET(f"#{sc}-ui", "opacity: 0", A1), SET(f"#{sc}-room", "opacity: 1", A1),
        CAM(sc, cam(815, 1110, 1.9, 540, 1250), cam(800, 1120, 2.0, 540, 1250), 0.9, A1, "sine.out"),
        FT(f"#{sc}-ring2", "strokeDashoffset: 560", 'strokeDashoffset: 0, duration: 0.7, ease: "power2.inOut"', A1 + 0.2),
        CAM(sc, cam(800, 1120, 2.0, 540, 1250), cam(560, 1430, 1.08, 540, 1380), 1.3, A1 + 0.95, "power2.inOut"),
        rain_js(sc, D, 360, 700),
        f'faceSet(tl, "{a}", {A1}, "open", "soft", true);', SET(f"#{a}-eyeballs", "y: 6", A1),
        *talk(a, [5.55, 5.75, 5.95, 6.15, 6.35, 6.55], rest="smile", eyes="open"),
        f'faceSet(tl, "{a}", 5.5, "open", "smile", false);',
        f'faceSet(tl, "{a}", 7.1, "open", "flat", true);',
        R(a, "head", 0, 4, 0.5, 5.5), R(a, "head", 4, -6, 0.6, 7.1),
        # dekat: jawabannya pun tak tahu
        CAM(sc, cam(560, 1430, 1.08, 540, 1380), cam(ax, 1350, 1.7, 540, 1270), 1.2, B1, "power2.inOut"),
        CAM(sc, cam(ax, 1350, 1.7, 540, 1270), cam(ax, 1340, 1.82, 540, 1270), D - B1 - 1.2, B1 + 1.2, "sine.inOut"),
        FT(f"#{a}-wet", "opacity: 0", "opacity: 0.9, duration: 0.6", 8.2),
        FT(f"#{a}-eyeballs", "y: 6", 'x: -5, y: 3, duration: 0.6', 8.6),
        f'blink(tl, "{a}", 9.4);',
        FT(f"#{a}-tear", "opacity: 0, y: 0", 'keyframes: [{ opacity: 1, duration: 0.3 }, { y: 30, duration: 1.2, ease: "sine.in" }, { opacity: 0, duration: 0.4 }]', 9.6),
        breathe(a, 1.1, 2, 8.3, 1.02),
        FT(f"#{sc}-blue", "opacity: 0.18", 'opacity: 0.3, duration: 0.6, yoyo: true, repeat: 8, ease: "sine.inOut"', A1),
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c4"], D)
    write("k4", body, js)
    SC.append(("k4", D, "c4", O))

# =====================================================================
# ADEGAN 5 — atap kos 23.30 (bisik): notes "kayaknya aku gagal deh" diketik lalu dihapus
# =====================================================================
def scene5():
    sc, D, O = "s5", 10.3, 0.4
    a = "s5a"
    w = mkwords(O, VO["c5"])
    A1, B1 = 2.5, 7.4
    ax, ay = 540, 1900
    JAKET = pal(ARSYA, top="#3b4b63", dark="#2e3b4f", rim="#2e3b4f")
    cty, lts = city(sc, -400, 1500, 1580, 80, 330, 13, prob=0.3, color="#111733")
    shirts = "".join(f'<g id="{sc}-sh{i}"><path d="M{x-40},1222 L{x+40},1222 L{x+56},1250 L{x+40},1258 L{x+36},1330 L{x-36},1330 L{x-40},1258 L{x-56},1250Z" fill="{c}" /></g>' for i, (x, c) in enumerate([(800, "#c25b3f"), (900, "#e9c46a"), (1000, "#7da35a")]))
    world = f'''<g id="{sc}-roof">
  <defs><linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050818" /><stop offset="0.75" stop-color="#18204a" /><stop offset="1" stop-color="#3a3466" /></linearGradient></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sky)" />
  {dots(sc + "-st", 80, -300, 1400, 600, 1450, 17, r=(1.4, 3.4))}
  <circle cx="230" cy="1000" r="40" fill="#fff3cf" /><circle cx="246" cy="990" r="38" fill="#0a0f26" />
  <path id="{sc}-ss" d="M120,930 L260,980" stroke="#fff6dc" stroke-width="4" stroke-linecap="round" opacity="0" />
  {cty}
  <rect x="-400" y="1560" width="1880" height="90" fill="#2a2a3a" /><rect x="-400" y="1552" width="1880" height="14" fill="#3a3a4e" />
  <g><rect x="60" y="1180" width="190" height="250" rx="30" fill="#3d5a80" /><rect x="60" y="1230" width="190" height="10" fill="#2e4766" /><rect x="60" y="1340" width="190" height="10" fill="#2e4766" />
    <rect x="80" y="1430" width="14" height="140" fill="#22263a" /><rect x="216" y="1430" width="14" height="140" fill="#22263a" /><rect x="70" y="1430" width="170" height="14" fill="#22263a" /></g>
  <rect x="740" y="1160" width="10" height="420" fill="#22263a" /><rect x="1060" y="1160" width="10" height="420" fill="#22263a" />
  <path d="M745,1220 Q905,1250 1065,1220" fill="none" stroke="#c9ccd8" stroke-width="3" />
  {shirts}
  <rect x="-400" y="1640" width="1880" height="900" fill="#34354a" />
  {add_to_head(place2(a, JAKET, ax, ay, extra=PH2.format(p=a)), a, wet_eyes(a))}
  {blue_glow(sc, ax, 1360, 170, 200, 0.32)}
  <rect x="400" y="1650" width="280" height="270" rx="10" fill="#8a5a3a" />{"".join(f'<rect x="400" y="{y}" width="280" height="10" fill="#6b4a32" />' for y in (1720, 1800, 1880))}
  <g id="{sc}-lap" opacity="0"><rect x="560" y="1640" width="96" height="18" rx="5" fill="#15171f" /></g>
  </g>'''
    PX, PY, PW, PH = 170, 930, 740, 1300
    TXT, FS = "kayaknya aku gagal deh", 40
    adv = FS * 0.6
    tx0, ty0 = PX + 60, PY + 330
    chars = "".join(f'<text id="{sc}-c{i}" x="{tx0 + i*adv:.1f}" y="{ty0}" font-family="{MONO}" font-size="{FS}" font-weight="500" fill="#2a2420" opacity="0">{ch if ch != " " else "&#160;"}</text>' for i, ch in enumerate(TXT))
    keys = ""
    for r, n in enumerate((10, 9, 7)):
        kx0 = PX + 40 + (PW - 80 - n * 64) / 2
        keys += "".join(f'<rect x="{kx0 + k*64:.0f}" y="{PY + 660 + r*82}" width="56" height="70" rx="10" fill="#fff" />' for k in range(n))
    inner = f'''<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#fbf7ec" />
      <text x="{PX+50}" y="{PY+96}" font-family="Poppins" font-size="32" font-weight="600" fill="#d9a21b">‹ Catatan</text>
      <text x="{PX+PW-50}" y="{PY+96}" text-anchor="end" font-family="Poppins" font-size="30" font-weight="700" fill="#d9a21b">Selesai</text>
      <text x="540" y="{PY+190}" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="500" fill="#a09a8e">Hari ini · 23.31</text>
      <text id="{sc}-ph" x="{tx0}" y="{ty0}" font-family="{MONO}" font-size="{FS}" font-weight="500" fill="#c9c2b4">Tulis sesuatu…</text>
      {chars}
      <rect id="{sc}-cur" x="{tx0 - 2}" y="{ty0 - 38}" width="4" height="48" fill="#d9a21b" />
      <rect x="{PX}" y="{PY+620}" width="{PW}" height="680" fill="#d5d7de" />{keys}
      <rect id="{sc}-bk" x="{PX+PW-150}" y="{PY+824}" width="96" height="70" rx="10" fill="#aeb3bf" />
      <path d="M{PX+PW-82},{PY+844} l-30,0 l-14,15 l14,15 l30,0Z" fill="none" stroke="#1d1a1f" stroke-width="4" />'''
    ui = f'<g id="{sc}-ui" opacity="0"><rect x="-400" y="-400" width="1880" height="2720" fill="#070a18" />{phone_shell(sc, PX, PY, PW, PH, inner)}</g>'
    fh, fj = frame_common(sc, D, "ATAP KOS · 23.30")
    body = svg_open(sc) + world + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c5"])
    T0, T1 = 3.72, 4.95
    n = len(TXT)
    tin = [T0 + i * (T1 - T0) / n for i in range(n)]
    tdel = [5.95 + j * 0.042 for j in range(n)]
    js = rig(a) + hold_phone(a) + [
        f'faceSet(tl, "{a}", 0, "open", "flat", false);', SET(f"#{a}-eyeballs", "y: 6", 0), SET(f"#{a}-head", f'rotation: -5, svgOrigin: "{PV["head"]}"', 0),
        CAM(sc, cam(540, 1360, 0.98, 540, 1380), cam(540, 1360, 1.08, 540, 1380), A1, 0, "sine.inOut"),
        twinkle(sc + "-st", D, 0.2),
        *[FT(f"#{sc}-sh{i}", f'rotation: -4, svgOrigin: "{x} 1222"', f'rotation: 4, svgOrigin: "{x} 1222", duration: {1.6 + i*0.3:.1f}, yoyo: true, repeat: 6, ease: "sine.inOut"', i * 0.3) for i, x in enumerate((800, 900, 1000))],
        f'blink(tl, "{a}", 1.5);',
        # notes
        SET(f"#{sc}-ui", "opacity: 1", A1), SET(f"#{sc}-roof", "opacity: 0", A1),
        CAM(sc, cam(540, 1500, 1.05, 540, 1500), cam(540, 1480, 1.12, 540, 1500), B1 - A1, A1, "sine.out"),
        blink_cursor(f"#{sc}-cur", 3.6, A1), SET(f"#{sc}-ph", "opacity: 0", T0),
    ]
    for i in range(n):
        js.append(SET(f"#{sc}-c{i}", "opacity: 1", tin[i]))
        js.append(SET(f"#{sc}-cur", f'opacity: 1, attr: {{ x: {tx0 + (i+1)*adv - 2:.1f} }}', tin[i]))
    for j in range(n):
        i = n - 1 - j
        js.append(SET(f"#{sc}-c{i}", "opacity: 0", tdel[j]))
        js.append(SET(f"#{sc}-cur", f'opacity: 1, attr: {{ x: {tx0 + i*adv - 2:.1f} }}', tdel[j]))
    js += [
        FT(f"#{sc}-bk", "fill: '#aeb3bf'", "fill: '#7d8394', duration: 0.1", tdel[0] - 0.05),
        FT(f"#{sc}-bk", "fill: '#7d8394'", "fill: '#aeb3bf', duration: 0.1", tdel[-1] + 0.05),
        blink_cursor(f"#{sc}-cur", B1, tdel[-1] + 0.1), SET(f"#{sc}-ph", "opacity: 1", tdel[-1] + 0.25),
        # kembali ke atap: HP diturunkan, menatap langit
        SET(f"#{sc}-ui", "opacity: 0", B1), SET(f"#{sc}-roof", "opacity: 1", B1),
        CAM(sc, cam(ax, 1320, 1.6, 540, 1290), cam(ax, 1310, 1.7, 540, 1290), 1.5, B1, "sine.inOut"),
        SET(f"#{a}-hph", "opacity: 0", B1), SET(f"#{sc}-lap", "opacity: 1", B1), SET(f"#{sc}-blue", "opacity: 0.05", B1),
        SET(f"#{a}-armR", f'rotation: 4, svgOrigin: "{PV["armR"]}"', B1), SET(f"#{a}-armL", f'rotation: -4, svgOrigin: "{PV["armL"]}"', B1),
        f'faceSet(tl, "{a}", {B1}, "open", "flat", true);', SET(f"#{a}-eyeballs", "x: 0, y: 7", B1), SET(f"#{a}-wet", "opacity: 0.8", B1),
        f'blink(tl, "{a}", 8.2);',
        CAM(sc, cam(ax, 1310, 1.7, 540, 1290), cam(500, 1180, 1.2, 540, 1330), D - 8.9, 8.9, "sine.inOut"),
        FT(f"#{a}-eyeballs", "x: 0, y: 7", 'x: -5, y: -7, duration: 0.6', 8.9), R(a, "head", -5, -9, 0.8, 8.9, "sine.inOut"),
        f'faceSet(tl, "{a}", 9.3, "open", "soft", true);',
        FT(f"#{sc}-ss", "opacity: 0, x: 0, y: 0", 'keyframes: [{ opacity: 1, duration: 0.1 }, { x: 380, y: 140, duration: 0.6, ease: "power1.in" }, { opacity: 0, duration: 0.15 }]', 9.2),
    ] + city_js(sc, lts, D) + fj + sub_js(sc + "-sub", w, LAYOUT["c5"], D)
    write("k5", body, js)
    SC.append(("k5", D, "c5", O))

# =====================================================================
# ADEGAN 6 — taman 06.00 matahari terbit: HP dimatikan, pelari cepat & pejalan pelan, jalan ke arah matahari
# =====================================================================
def scene6():
    sc, D, O = "s6", 17.9, 0.35
    a, f1, f2, b = "s6a", "s6f", "s6g", "s6b"
    w = mkwords(O, VO["c6"])
    C1 = 10.8
    ax, ay = 330, 1790
    RUN = pal(F_DIMAS, top="#e5483f", dark="#c23a32", rim="#c23a32", pants="#2d3242")
    OLD = pal(ARSYA, skin="#e0b394", skin_d="#c99a7c", hair="#d8d4cc", hair_hi="#eeeae2", iris="#4a3426", top="#7da35a", dark="#668a48", rim="#668a48", pants="#5a5f6c", plain=True, style="short")
    sky = f'''<defs><linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6f8fc8" /><stop offset="0.55" stop-color="#f3b48a" /><stop offset="1" stop-color="#ffd98a" /></linearGradient>
    <radialGradient id="{sc}-sun"><stop offset="0" stop-color="#fff6d8" stop-opacity="1" /><stop offset="0.25" stop-color="#ffe3a0" stop-opacity="0.8" /><stop offset="1" stop-color="#ffd98a" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-warm" cx="540" cy="1300" r="1000" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.5" /><stop offset="1" stop-color="#ffd98a" stop-opacity="0" /></radialGradient></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sky)" />'''
    bench = f'''<g id="{sc}-bench">
  <g id="{sc}-sunA"><circle cx="860" cy="1260" r="260" fill="url(#{sc}-sun)" /><circle cx="860" cy="1260" r="70" fill="#fff1c4" /></g>
  {bird(sc + "-b1", 520, 1040)}{bird(sc + "-b2", 580, 1010, 0.8)}
  <path d="M-400,1330 Q100,1270 540,1320 Q900,1360 1480,1300 L1480,1500 L-400,1500Z" fill="#9fb98a" />
  {tree(sc + "-t1", -40, 1180, 150, "#6f9a5a", "#5d8a4c")}{tree(sc + "-t2", 1060, 1150, 170, "#6f9a5a", "#5d8a4c")}
  <rect x="-400" y="1420" width="1880" height="1000" fill="#8fbf6a" />
  <rect x="-400" y="1450" width="1880" height="80" fill="#d9b98a" /><rect x="-400" y="1450" width="1880" height="6" fill="#c9a77a" />
  <g id="{sc}-rn">{place2(f1, RUN, 0, 1512, 0.72)}</g>
  <g id="{sc}-ol">{place2(f2, OLD, 0, 1512, 0.72)}</g>
  <rect x="140" y="1430" width="560" height="22" rx="6" fill="#7a5236" /><rect x="140" y="1470" width="560" height="22" rx="6" fill="#7a5236" />
  <rect x="170" y="1430" width="16" height="130" fill="#5c3c2b" /><rect x="654" y="1430" width="16" height="130" fill="#5c3c2b" />
  {add_to_head(place2(a, ARSYA, ax, ay, extra=PH2.format(p=a) + pocket(a)), a, wet_eyes(a))}
  <rect x="120" y="1546" width="600" height="30" rx="8" fill="#94673f" /><rect x="136" y="1576" width="568" height="70" fill="#7a5236" />
  <rect x="160" y="1646" width="22" height="80" fill="#4a3022" /><rect x="658" y="1646" width="22" height="80" fill="#4a3022" />
  {"".join(f'<circle cx="{x}" cy="{1730 + (i % 2) * 30}" r="{90 + (i % 3) * 14}" fill="{["#6f9a5a", "#7da35a", "#5d8a4c"][i % 3]}" />' for i, x in enumerate(range(-120, 1260, 110)))}
  </g>'''
    path = f'''<g id="{sc}-path" opacity="0">
  <g id="{sc}-sunB"><circle cx="540" cy="1300" r="380" fill="url(#{sc}-sun)" /><circle cx="540" cy="1300" r="90" fill="#fff1c4" /></g>
  <path d="M-400,1330 Q540,1290 1480,1330 L1480,2400 L-400,2400Z" fill="#8fbf6a" />
  {"".join(f'<circle cx="{x}" cy="{1330 - (i % 2)*10}" r="{40 + (i % 3)*14}" fill="#7da35a" />' for i, x in enumerate(list(range(-200, 400, 70)) + list(range(700, 1300, 70))))}
  <path d="M500,1320 L580,1320 L980,2000 L100,2000Z" fill="#d9b98a" />
  <path d="M540,1330 L540,2000" stroke="#e8cfa4" stroke-width="6" stroke-dasharray="40 40" />
  {tree(sc + "-t3", 160, 1120, 170, "#6f9a5a", "#5d8a4c")}{tree(sc + "-t4", 930, 1100, 180, "#6f9a5a", "#5d8a4c")}
  {bird(sc + "-b3", 380, 1100)}{bird(sc + "-b4", 440, 1070, 0.8)}{bird(sc + "-b5", 700, 1120, 0.9)}
  {place2(b, ARSYA, 540, 1880, 1.0, view="back")}
  </g>'''
    world = sky + bench + path + f'{dots(sc + "-sp", 20, 100, 1000, 1200, 1800, 41, r=(4, 8), fill="#fff1c4", op=0)}<rect id="{sc}-wm" x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-warm)" opacity="0.25" />'
    fh, fj = frame_common(sc, D, "TAMAN · 06.00", hold=True)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c6"], big_last=True)
    RN0, RN1, OL0 = 5.7, 8.0, 7.0
    js = rig(a, f1, f2, b) + hold_phone(a) + [
        f'faceSet(tl, "{a}", 0, "open", "soft", false);', SET(f"#{a}-eyeballs", "y: 6", 0),
        SET(f"#{sc}-rn", "x: -300", 0), SET(f"#{sc}-ol", "x: -140", 0),
        f'faceSet(tl, "{f1}", 0, "open", "smile", false);', f'faceSet(tl, "{f2}", 0, "happy", "smile", false);',
        CAM(sc, cam(420, 1400, 1.25, 540, 1360), cam(400, 1390, 1.35, 540, 1360), 4.0, 0, "sine.inOut"),
        FT(f"#{sc}-sunA", "y: 0", f'y: -70, duration: {C1}, ease: "sine.out"', 0),
        fly(sc + "-b1", 600, D, 0, -120), fly(sc + "-b2", 560, D, 0.2, -100),
        sway(sc + "-t1", -40, 1420, 2, 2.0, 5), sway(sc + "-t2", 1060, 1420, 2, 2.4, 4, 0.3),
        # HP dimatikan, masuk saku
        FT(f"#{a}-phs", "fill: '#bfe0ff'", "fill: '#0b0c10', duration: 0.12", 1.1),
        f'blink(tl, "{a}", 1.5);',
        SET(f"#{a}-hph", "opacity: 0", 2.2), R(a, "armR", 32, 6, 0.4, 2.2), R(a, "armL", -26, 0, 0.4, 2.2),
        FT(f"#{a}-pkt", "opacity: 0", "opacity: 1, duration: 0.2", 2.5),
        FT(f"#{a}-eyeballs", "y: 6", 'x: 5, y: -4, duration: 0.6', 2.8), R(a, "head", 0, 5, 0.7, 2.8),
        f'faceSet(tl, "{a}", 3.2, "open", "soft", false);',
        breathe(a, 1.0, 1, 3.4, 1.03),
        # para pejalan
        CAM(sc, cam(400, 1390, 1.35, 540, 1360), cam(540, 1400, 1.0, 540, 1380), 1.6, 4.0, "power2.inOut"),
        FT(f"#{sc}-rn", "x: -300", f'x: 1400, duration: {RN1 - RN0}, ease: "none"', RN0),
        FT(f"#{sc}-ol", "x: -140", f'x: 460, duration: {C1 - OL0}, ease: "none"', OL0),
        FT(f"#{a}-eyeballs", "x: 5, y: -4", f'x: 7, y: -4, duration: {RN1 - RN0}, ease: "none"', RN0),
        R(a, "head", 5, -4, 0.5, RN0), R(a, "head", -4, 6, 1.8, RN0 + 0.5, "none"),
        CAM(sc, cam(540, 1400, 1.0, 540, 1380), cam(420, 1390, 1.15, 540, 1370), C1 - 8.4, 8.4, "sine.inOut"),
        FT(f"#{a}-eyeballs", "x: 7, y: -4", 'x: -6, y: -3, duration: 0.6', 8.4), R(a, "head", 6, -5, 0.6, 8.4),
        f'faceSet(tl, "{a}", 9.0, "open", "smile", false);',
        f'blink(tl, "{a}", 9.8);',
        # berjalan pelan ke arah matahari
        SET(f"#{sc}-bench", "opacity: 0", C1), SET(f"#{sc}-path", "opacity: 1", C1),
        CAM(sc, cam(540, 1560, 1.25, 540, 1420), cam(540, 1420, 1.0, 540, 1400), D - C1, C1, "sine.inOut"),
        FT(f"#{b}-pos", 'x: 0, y: 0, scale: 1, svgOrigin: "540 1880"', f'x: 0, y: -420, scale: 0.42, svgOrigin: "540 1880", duration: {D - C1}, ease: "sine.inOut"', C1),
        FT(f"#{sc}-sunB", 'scale: 1, svgOrigin: "540 1300"', f'scale: 1.18, svgOrigin: "540 1300", duration: {D - C1}, ease: "sine.inOut"', C1),
        FT(f"#{sc}-wm", "opacity: 0.25", f'opacity: 0.85, duration: {D - C1}, ease: "sine.inOut"', C1),
        fly(sc + "-b3", -500, D - C1, C1, -80), fly(sc + "-b4", -460, D - C1, C1 + 0.2, -60), fly(sc + "-b5", 400, D - C1, C1, -90),
        f'gsap.utils.toArray("#root .{sc}-sp").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0, y: 0 }}, {{ keyframes: [{{ opacity: 0.85, y: -60, duration: 1.2, ease: "sine.out" }}, {{ opacity: 0, y: -160, duration: 1.4, ease: "sine.in" }}], immediateRender: false }}, {C1 + 0.6} + (i % 9) * 0.55); }});',
    ] + walk_js(f1, RN0, RN1 - RN0, step=0.32, amp=26, bob=10) + walk_js(f2, OL0, C1 - OL0, step=0.95, amp=9, bob=2) \
      + walk_js(b, C1, D - C1 - 0.3, step=0.75, amp=12, bob=4) + fj + sub_js(sc + "-sub", w, LAYOUT["c6"], D, hold_last=True, gap=0.06)
    css = "\n    #s6-scrim { background: radial-gradient(closest-side, rgba(30, 26, 34, 0.8), rgba(30, 26, 34, 0)); }"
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
