#!/usr/bin/env python3
"""Generator HyperFrames 'Akhir Tahun, Resolusi Gagal' (naskah: Muse, suara: ARSYACASSANO).
Turunan gen_qlc.py. Pemakaian: python3 gen_resolusi.py <folder-proyek>
Folder proyek perlu: assets/vo/c1f..c6f.mp3 (atempo 1.2), assets/gsap.min.js (npm gsap@3.15.0),
assets/fonts/poppins-latin-{500,600,700,800}-normal.woff2 (npm @fontsource/poppins).
GSAP & font dipasang lokal karena CDN jsdelivr diblokir proxy di container cloud."""
import json, math, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hfkit import *  # noqa
from cast import ARSYA, CEWEK, place2

OUT = sys.argv[1]
os.makedirs(f"{OUT}/compositions", exist_ok=True)
json.dump({"id": "resolusi-gagal", "name": "resolusi-gagal", "createdAt": "2026-12-13T10:00:00.000Z"},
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
# DATA SUARA (Resolusi Gagal)
# =====================================================================
RAW = json.load(open(f"{HERE}/resolusi/words.json"))
GOLDW = {"c1": {"berubah."}, "c2": {"hilang."}, "c3": {"nanti"}, "c4": set(), "c5": {"tercapai."}, "c6": {"bertahan"}}
VO = {k: [(w, s, e, "hl" if w in GOLDW[k] else "") for w, s, e in v] for k, v in RAW.items()}
VO["c4"][-1] = VO["c4"][-1][:3] + ("hl",)          # hanya "sama." yang terakhir
LAYOUT = {
 "c1": [[2, 3], [4, 4], [4, 4]],
 "c2": [[1, 3], [4, 4], [4, 4]],
 "c3": [[2, 3], [3], [5, 2], [3, 3]],
 "c4": [[2, 3], [3, 3], [5], [1], [5, 4]],
 "c5": [[3, 6], [3, 4], [5]],
 "c6": [[3], [3, 4], [3, 3], [2, 3], [3]],
}
VO_DUR = {"c1": 9.72, "c2": 9.09, "c3": 10.92, "c4": 11.47, "c5": 9.87, "c6": 11.47}
JAKET = pal(ARSYA, top="#46506a", dark="#39415a", rim="#39415a")
ITEMS = ["Rajin gym tiap minggu", "Nabung tiap bulan", "Wisuda tahun ini", "Dapat kerja tetap", "Bahagiain orang tua"]
PX, PY, PW, PH = 170, 930, 740, 1300


# ---------------------------------------------------------------------
# alat bantu khusus Resolusi
# ---------------------------------------------------------------------
def notes_inner(sc, items, sub="Tahun ini harus berubah!", tm="07.12", typed=True, extra=""):
    """Aplikasi catatan. Tiap baris dibungkus clip rect {sc}-nc{i} supaya bisa 'diketik'."""
    rows = ""
    for i, t in enumerate(items):
        y = PY + 360 + i * 108
        rows += (f'<g id="{sc}-nr{i}"><circle cx="{PX+86}" cy="{y}" r="21" fill="none" stroke="#c9b98a" stroke-width="4" />'
                 f'<defs><clipPath id="{sc}-ncp{i}"><rect id="{sc}-nc{i}" x="{PX+120}" y="{y-40}" width="{0 if typed else 600}" height="70" /></clipPath></defs>'
                 f'<text clip-path="url(#{sc}-ncp{i})" x="{PX+128}" y="{y+12}" font-family="Poppins" font-size="34" font-weight="600" fill="#2a2420">{t}</text></g>')
    return f'''<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#fffaf0" />
      <text x="{PX+60}" y="{PY+96}" font-family="Poppins" font-size="30" font-weight="600" fill="#d9a441">&lt; Catatan</text>
      <text x="{PX+PW-60}" y="{PY+94}" text-anchor="end" font-family="Poppins" font-size="22" font-weight="600" fill="#8a8f9c">{tm}</text>
      <text x="{PX+60}" y="{PY+200}" font-family="Poppins" font-size="50" font-weight="800" fill="#1d1a1f">Resolusi 2026</text>
      <defs><clipPath id="{sc}-nsc"><rect id="{sc}-ns" x="{PX+56}" y="{PY+220}" width="{0 if typed else 640}" height="60" /></clipPath></defs>
      <text clip-path="url(#{sc}-nsc)" x="{PX+60}" y="{PY+262}" font-family="Poppins" font-size="30" font-weight="600" fill="#a07a3a">{sub}</text>
      <rect x="{PX+60}" y="{PY+292}" width="{PW-120}" height="3" fill="#eadfc6" />
      {rows}{extra}'''

def type_js(sel, at, dur, w, n=None):
    n = n or max(4, int(dur * 22))
    return FT(sel, "attr: { width: 0 }", f'attr: {{ width: {w} }}, duration: {dur:.2f}, ease: "steps({n})"', at)

def wall_cal(id_, x, y, month, col="#c25b3f", w=200, h=230, paper="#fffaf0", marks=()):
    cw, ch = (w - 24) / 7, (h - 92) / 5
    cells = ""
    for r in range(5):
        for c in range(7):
            k = r * 7 + c
            cx, cy = x + 12 + c * cw, y + 76 + r * ch
            cells += f'<rect x="{cx+2:.0f}" y="{cy+2:.0f}" width="{cw-4:.0f}" height="{ch-4:.0f}" rx="2" fill="{"#f3d9a6" if k in marks else "#efe6d4"}" />'
    return (f'<g id="{id_}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{paper}" stroke="#d8ccb4" stroke-width="3" />'
            f'<rect x="{x}" y="{y}" width="{w}" height="58" rx="8" fill="{col}" /><rect x="{x}" y="{y+40}" width="{w}" height="18" fill="{col}" />'
            f'<text x="{x+w/2:.0f}" y="{y+40}" text-anchor="middle" font-family="Poppins" font-size="26" font-weight="800" fill="#fff" letter-spacing="2">{month}</text>'
            f'{cells}<circle cx="{x+w/2:.0f}" cy="{y-10}" r="6" fill="#5a4a3a" /></g>')

def firework(id_, x, y, r, col):
    rays = "".join(f'<line x1="{x + r*0.35*math.cos(a):.0f}" y1="{y + r*0.35*math.sin(a):.0f}" x2="{x + r*math.cos(a):.0f}" y2="{y + r*math.sin(a):.0f}" stroke="{col}" stroke-width="5" stroke-linecap="round" />'
                   for a in [k * math.pi / 7 for k in range(14)])
    dots_ = "".join(f'<circle cx="{x + r*1.08*math.cos(a):.0f}" cy="{y + r*1.08*math.sin(a):.0f}" r="4" fill="#fff6dc" />' for a in [k * math.pi / 7 + 0.2 for k in range(14)])
    return f'<g id="{id_}" opacity="0">{rays}{dots_}</g>'

def fw_js(id_, x, y, at):
    return FT(f"#{id_}", f'opacity: 0, scale: 0.15, svgOrigin: "{x} {y}"',
              f'keyframes: [{{ opacity: 1, scale: 1, duration: 0.5, ease: "power2.out" }}, {{ opacity: 0, scale: 1.12, duration: 0.7, ease: "power1.in" }}], svgOrigin: "{x} {y}"', at)

def arms(a, l, r, d, at, ease="power2.inOut", l0=None, r0=None):
    return [R(a, "armL", l0 if l0 is not None else -26, l, d, at, ease), R(a, "armR", r0 if r0 is not None else 32, r, d, at, ease)]

def room(sc, night=False, rainy=False, month="JANUARI", bed=False):
    """Kamar kos yang sama dipakai di adegan 1, 2, dan 4."""
    wall, floor, base = ("#2a3050", "#1d2236", "#232a44") if night else (("#d9cdbb", "#a88a6c", "#c9bba5") if rainy else ("#f6e3c8", "#c9a27a", "#efd6b4"))
    if night:
        win = (f'<rect x="760" y="930" width="290" height="280" fill="#0b1022" />{dots(sc + "-st", 14, 770, 1040, 940, 1100, 8, r=(1.5, 2.8))}'
               f'<circle cx="990" cy="990" r="28" fill="#fff3cf" /><circle cx="1002" cy="982" r="26" fill="#0b1022" />')
    elif rainy:
        win = f'<rect x="760" y="930" width="290" height="280" fill="#9aa6b8" /><g clip-path="url(#{sc}-wc)">{rain(sc, 760, 1060, 900, 1220, 26, seed=3)}</g>'
    else:
        win = (f'<rect x="760" y="930" width="290" height="280" fill="#bfe3f2" /><circle id="{sc}-sun" cx="960" cy="1010" r="48" fill="#fff1c4" />'
               f'<circle cx="960" cy="1010" r="90" fill="#fff1c4" opacity="0.35" />')
    poster = ('<g><rect x="430" y="950" width="150" height="200" fill="#e9c46a" /><circle cx="505" cy="1030" r="40" fill="#f4a261" />'
              '<path d="M440,1140 L505,1070 L570,1140Z" fill="#2a9d8f" /></g>')
    bedsvg = ('<rect x="-120" y="1540" width="900" height="70" rx="20" fill="#e8e1d6" /><rect x="-120" y="1600" width="900" height="300" fill="#7b8fb0" />'
              '<rect x="-120" y="1596" width="900" height="16" fill="#6a7ea0" />') if bed else ""
    return f'''<defs><clipPath id="{sc}-wc"><rect x="760" y="930" width="290" height="280" /></clipPath></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="{wall}" />
  {win}
  <rect x="760" y="930" width="290" height="280" fill="none" stroke="{"#2c3354" if night else "#8a6a4e"}" stroke-width="12" />
  <rect x="895" y="930" width="10" height="280" fill="{"#2c3354" if night else "#8a6a4e"}" />
  <path d="M740,912 L800,912 Q790,1060 812,1230 L740,1230Z" fill="{"#3a4470" if night else "#e9b872"}" />
  {wall_cal(sc + "-cal", 150, 960, month, w=200, h=230)}
  <g opacity="{0.45 if night else 1}">{poster}</g>
  <rect x="-400" y="1560" width="1880" height="900" fill="{floor}" />
  <rect x="-400" y="1548" width="1880" height="14" fill="{base}" />'''


def story_img(kind, x, y, w, h):
    cx = x + w / 2
    if kind == "grad":
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f6c7a4" /><circle cx="{x+w-140}" cy="{y+180}" r="80" fill="#fff1c4" />'
                f'<path d="M{cx-180},{y+420} L{cx},{y+340} L{cx+180},{y+420} L{cx},{y+500}Z" fill="#24212c" /><rect x="{cx-100}" y="{y+450}" width="200" height="90" fill="#24212c" />'
                f'<path d="M{cx},{y+420} L{cx+150},{y+428} L{cx+158},{y+560}" fill="none" stroke="#f2c14e" stroke-width="9" />'
                f'<rect x="{cx-220}" y="{y+660}" width="440" height="90" rx="45" fill="#fff6e6" /><rect x="{cx-24}" y="{y+648}" width="48" height="114" fill="#c25b3f" />'
                + "".join(f'<rect x="{x + 60 + i*97}" y="{y + 120 + (i*53) % 160}" width="18" height="30" rx="3" fill="{c}" transform="rotate({i*31} {x+69+i*97} {y+135+(i*53)%160})" />' for i, c in enumerate(["#e5483f", "#5b7fb8", "#7da35a", "#d9a441", "#c25b3f", "#8c6a5d"])))
    if kind == "ring":
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f3c6cf" /><circle cx="{cx}" cy="{y+470}" r="130" fill="none" stroke="#f2c14e" stroke-width="34" />'
                f'<path d="M{cx-56},{y+320} L{cx},{y+256} L{cx+56},{y+320} L{cx},{y+370}Z" fill="#dff6ff" stroke="#9fc8e8" stroke-width="7" />'
                + "".join(f'<path d="M{px},{py-22} L{px+7},{py-7} L{px+22},{py} L{px+7},{py+7} L{px},{py+22} L{px-7},{py+7} L{px-22},{py} L{px-7},{py-7}Z" fill="#fff" />'
                          for px, py in [(x+150, y+230), (x+w-140, y+200), (x+w-120, y+620), (x+130, y+700)]))
    # motor baru
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#bfe3f2" /><rect x="{x}" y="{y+620}" width="{w}" height="{h-620}" fill="#9aa0ad" />'
            f'<circle cx="{cx-170}" cy="{y+600}" r="82" fill="#22252e" /><circle cx="{cx-170}" cy="{y+600}" r="34" fill="#c9cdd6" />'
            f'<circle cx="{cx+170}" cy="{y+600}" r="82" fill="#22252e" /><circle cx="{cx+170}" cy="{y+600}" r="34" fill="#c9cdd6" />'
            f'<path d="M{cx-250},{y+560} Q{cx-200},{y+430} {cx-40},{y+450} L{cx+90},{y+450} Q{cx+180},{y+420} {cx+250},{y+560} L{cx+120},{y+580} L{cx-120},{y+580}Z" fill="#e5483f" />'
            f'<rect x="{cx-110}" y="{y+410}" width="190" height="44" rx="20" fill="#2a2420" />'
            f'<path d="M{cx+150},{y+440} L{cx+120},{y+320} L{cx+190},{y+300}" fill="none" stroke="#2a2420" stroke-width="16" stroke-linecap="round" />'
            f'<path d="M{cx-60},{y+250} q14,-30 28,0 q14,-30 28,0 q0,30 -28,52 q-28,-22 -28,-52Z" fill="#fff" opacity="0.9" />')


# =====================================================================
# ADEGAN 1 — JANUARI · KAMAR KOS: semangat, nulis resolusi di notes
# =====================================================================
def scene1():
    sc, D, O = "s1", 10.6, 0.35
    a = "s1a"
    w = mkwords(O, VO["c1"])
    P1, P2 = 3.1, 6.35
    ax, ay = 560, 1810
    shoes = '<g><ellipse cx="200" cy="1760" rx="52" ry="22" fill="#f4f1ea" /><ellipse cx="290" cy="1770" rx="52" ry="22" fill="#f4f1ea" /><path d="M160,1752 L240,1752 M250,1762 L330,1762" stroke="#e5483f" stroke-width="6" /></g>'
    desk = f'''<g><rect x="640" y="1560" width="460" height="24" rx="6" fill="#b07a4a" /><rect x="660" y="1584" width="420" height="380" fill="#94653c" />
    {cup(760, 1558, fill="#ffffff", tea="#6b3f24")}{steam(sc, "stm", 752, 1505)}
    <g><rect x="840" y="1470" width="190" height="88" rx="6" fill="#2a9d8f" /><rect x="830" y="1462" width="210" height="104" rx="10" fill="#ffffff" opacity="0.22" stroke="#ffffff" stroke-opacity="0.6" stroke-width="3" />
      <text x="935" y="1522" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="800" fill="#fff">MULAI HARI INI</text>
      <circle cx="1020" cy="1470" r="24" fill="#f2c14e" /><text x="1020" y="1477" text-anchor="middle" font-family="Poppins" font-size="15" font-weight="800" fill="#7a4a1a">BARU</text></g></g>'''
    world = f'''<g id="{sc}-room">{room(sc)}
  {dots(sc + "-sp", 14, 200, 1000, 1000, 1500, 21, r=(3, 6), fill="#fff1c4", op=0.8)}
  {shoes}
  <g><rect x="90" y="1640" width="170" height="110" rx="26" fill="#2d3242" /><path d="M130,1640 q45,-60 90,0" fill="none" stroke="#2d3242" stroke-width="12" /><text x="175" y="1706" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="800" fill="#f2c14e">GYM</text></g>
  {add_to_head(place2(a, ARSYA, ax, ay, extra=PH2.format(p=a)), a, "")}
  {desk}
  </g>'''
    inner = notes_inner(sc, ITEMS)
    ui = f'''<g id="{sc}-ui" opacity="0"><rect x="-400" y="-400" width="1880" height="2720" fill="#f3e3c6" />{phone_shell(sc, PX, PY, PW, PH, inner)}
      <rect id="{sc}-cur" x="{PX+62}" y="{PY+232}" width="4" height="40" fill="#d9a441" /></g>'''
    fh, fj = frame_common(sc, D, "JANUARI · KAMAR KOS")
    body = svg_open(sc) + world + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c1"])
    js = rig(a) + [
        f'faceSet(tl, "{a}", 0, "happy", "laugh", false);', SET(f"#{a}-hph", "opacity: 0", 0),
        SET(f"#{a}-armL", f'rotation: 150, svgOrigin: "{PV["armL"]}"', 0), SET(f"#{a}-armR", f'rotation: -150, svgOrigin: "{PV["armR"]}"', 0),
        CAM(sc, cam(560, 1380, 1.0, 540, 1380), cam(560, 1350, 1.12, 540, 1360), P1, 0, "sine.inOut"),
        breathe(a, 0.5, 3, 0, 1.04), R(a, "head", -6, 6, 0.6, 0.2, "sine.inOut"),
        steam_js(sc, "stm", D), twinkle(sc + "-sp", D, 0.2),
        FT(f"#{sc}-sun", 'scale: 1, svgOrigin: "960 1010"', 'scale: 1.1, svgOrigin: "960 1010", duration: 1.2, yoyo: true, repeat: 8, ease: "sine.inOut"', 0),
        R(a, "head", 6, 0, 0.4, 1.3), f'faceSet(tl, "{a}", 1.4, "open", "smile", false);', f'blink(tl, "{a}", 1.8);',
        # turun, ambil HP
        R(a, "armL", 150, -26, 0.6, 2.2), R(a, "armR", -150, 32, 0.6, 2.2), SET(f"#{a}-hph", "opacity: 1", 2.6),
        FT(f"#{a}-eyeballs", "x: 0, y: 0", "x: 0, y: 7, duration: 0.3", 2.6),
        # layar notes: diketik
        SET(f"#{sc}-ui", "opacity: 1", P1), SET(f"#{sc}-room", "opacity: 0", P1),
        CAM(sc, cam(540, 1400, 1.0, 540, 1400), cam(540, 1430, 1.06, 540, 1400), P2 - P1, P1, "sine.out"),
        type_js(f"#{sc}-ns", 3.35, 1.0, 640),
        FT(f"#{sc}-cur", "x: 0", "x: 590, duration: 1.0, ease: \"steps(22)\"", 3.35),
    ]
    for i in range(5):
        t0 = 4.4 + i * 0.36
        js += [type_js(f"#{sc}-nc{i}", t0, 0.32, 600), FT(f"#{sc}-cur", f"x: {590 if i == 0 else 66}, y: {0 if i == 0 else 108*(i-1) + 128}", f"x: 66, y: {108*i + 128}, duration: 0.01", t0 - 0.02), FT(f"#{sc}-cur", "x: 66", f'x: {66 + int(len(ITEMS[i])*18.5)}, duration: 0.32, ease: "steps(12)"', t0)]
    js += [
        FT(f"#{sc}-cur", "opacity: 1", 'opacity: 0, duration: 0.3, yoyo: true, repeat: 3, ease: "steps(1)"', 6.0),
        # kembali ke kamar: semangat, kepal tangan
        SET(f"#{sc}-ui", "opacity: 0", P2), SET(f"#{sc}-room", "opacity: 1", P2),
        CAM(sc, cam(ax, 1330, 1.35, 540, 1320), cam(ax, 1300, 1.55, 540, 1310), D - P2, P2, "sine.inOut"),
        SET(f"#{a}-eyeballs", "x: 0, y: 0", P2), f'faceSet(tl, "{a}", {P2}, "open", "smile", false);',
        R(a, "armL", -26, 12, 0.3, P2), R(a, "armR", 32, -150, 0.35, 6.55, "back.out(2)"), R(a, "head", 0, 5, 0.25, 6.55),
        f'faceSet(tl, "{a}", 6.6, "happy", "laugh", false);',
        R(a, "armR", -150, -110, 0.25, 7.2), R(a, "armR", -110, -155, 0.3, 7.85, "back.out(2)"), R(a, "head", 5, -5, 0.3, 7.85),
        R(a, "armR", -155, -110, 0.25, 8.5), R(a, "armR", -110, -160, 0.3, 8.95, "back.out(2)"), R(a, "head", -5, 0, 0.3, 8.95),
        breathe(a, 0.4, 5, 6.5, 1.03), f'faceSet(tl, "{a}", 9.6, "open", "smile", false);', f'blink(tl, "{a}", 9.9);',
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c1"], D + 0.25)
    write("k1", body, js)
    SC.append(("k1", D, "c1", O))


# =====================================================================
# ADEGAN 2 — FEBRUARI · KAMAR KOS: kalender dibalik, kartu gym 2 kali, buku masih plastik
# =====================================================================
def scene2():
    sc, D, O = "s2", 9.95, 0.35
    a = "s2a"
    w = mkwords(O, VO["c2"])
    P1, P2 = 3.3, 6.2
    ax, ay = 640, 1830
    world = f'''<g id="{sc}-room">{room(sc, rainy=True, month="FEBRUARI", bed=False)}
  <g id="{sc}-jan">{wall_cal(sc + "-cj", 150, 960, "JANUARI")}</g>
  <g><rect x="760" y="1640" width="170" height="110" rx="26" fill="#2d3242" /><path d="M800,1640 q45,-60 90,0" fill="none" stroke="#2d3242" stroke-width="12" /><text x="845" y="1706" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="800" fill="#f2c14e">GYM</text></g>
  {add_to_head(place2(a, ARSYA, ax, ay), a, wet_eyes(a))}
  <rect x="-120" y="1560" width="900" height="70" rx="20" fill="#e8e1d6" /><rect x="-120" y="1620" width="900" height="300" fill="#7b8fb0" /><rect x="-120" y="1616" width="900" height="16" fill="#6a7ea0" />
  </g>'''
    boxes = ""
    for i in range(12):
        bx, by = 236 + (i % 6) * 104, 1290 + (i // 6) * 110
        boxes += f'<rect x="{bx}" y="{by}" width="88" height="92" rx="10" fill="#3b4c70" stroke="#5a6d94" stroke-width="3" />'
        if i < 2:
            boxes += (f'<g id="{sc}-stp{i}" opacity="0"><circle cx="{bx+44}" cy="{by+46}" r="34" fill="none" stroke="#e5483f" stroke-width="6" />'
                      f'<path d="M{bx+26},{by+48} l12,14 l24,-30" fill="none" stroke="#e5483f" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" /></g>')
    card = f'''<g id="{sc}-card" opacity="0">
  <rect x="-400" y="-400" width="1880" height="2720" fill="#8a5a3a" />{"".join(f'<rect x="-400" y="{y}" width="1880" height="5" fill="#7a4e32" />' for y in range(900, 2000, 70))}
  <g id="{sc}-cd"><rect x="200" y="1030" width="680" height="430" rx="34" fill="#2f3e5c" />
  <text x="240" y="1110" font-family="Poppins" font-size="52" font-weight="800" fill="#f2c14e" letter-spacing="3">FITCLUB</text>
  <text x="240" y="1156" font-family="Poppins" font-size="24" font-weight="600" fill="#c9d3e6">KARTU MEMBER · ARSYA</text>
  <text x="840" y="1110" text-anchor="end" font-family="Poppins" font-size="24" font-weight="700" fill="#c9d3e6">Paket 12x</text>
  <text x="240" y="1262" font-family="Poppins" font-size="22" font-weight="600" fill="#8fa0c2">Kehadiran</text>
  {boxes}</g>
  {dots(sc + "-du", 34, 220, 880, 1040, 1460, 17, r=(2, 5), fill="#e8dccb", op=0.55)}
  </g>'''
    book = f'''<g id="{sc}-shelf" opacity="0">
  <rect x="-400" y="-400" width="1880" height="2720" fill="#cbbfac" /><rect x="-400" y="1600" width="1880" height="900" fill="#94653c" /><rect x="-400" y="1590" width="1880" height="20" fill="#b07a4a" />
  <defs><clipPath id="{sc}-bc"><rect x="360" y="1150" width="360" height="450" rx="8" /></clipPath></defs>
  <rect x="380" y="1170" width="320" height="420" rx="6" fill="#c25b3f" /><rect x="380" y="1170" width="26" height="420" fill="#a24a33" />
  <text x="560" y="1290" text-anchor="middle" font-family="Poppins" font-size="40" font-weight="800" fill="#fff6e0">BERUBAH</text>
  <text x="560" y="1340" text-anchor="middle" font-family="Poppins" font-size="30" font-weight="700" fill="#fff6e0">DALAM</text>
  <text x="560" y="1400" text-anchor="middle" font-family="Poppins" font-size="56" font-weight="800" fill="#f2c14e">30 HARI</text>
  <rect x="360" y="1150" width="360" height="450" rx="8" fill="#ffffff" opacity="0.16" stroke="#ffffff" stroke-opacity="0.7" stroke-width="4" />
  <path d="M370,1170 L430,1160 M680,1590 L710,1560" stroke="#fff" stroke-width="5" opacity="0.6" stroke-linecap="round" />
  <g clip-path="url(#{sc}-bc)"><rect id="{sc}-sheen" x="200" y="1100" width="70" height="560" fill="#ffffff" opacity="0.45" transform="skewX(-18)" /></g>
  <circle cx="700" cy="1170" r="40" fill="#f2c14e" /><text x="700" y="1180" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="800" fill="#7a4a1a">BARU</text>
  {cup(860, 1590, fill="#e8d9c4", tea="#3a2418")}
  <g opacity="0.85"><rect x="120" y="1430" width="160" height="160" rx="6" fill="#5b7fb8" /><rect x="140" y="1360" width="120" height="70" rx="6" fill="#7da35a" /></g>
  {dots(sc + "-du2", 18, 360, 720, 1150, 1600, 23, r=(2, 4), fill="#fff6e0", op=0.5)}
  </g>'''
    fh, fj = frame_common(sc, D, "FEBRUARI · KAMAR KOS")
    body = svg_open(sc) + world + card + book + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c2"])
    js = rig(a) + [
        f'faceSet(tl, "{a}", 0, "open", "flat", false);', SET(f"#{a}-eyeballs", "y: 5", 0),
        rain_js(sc, D, 320, 700),
        CAM(sc, cam(250, 1075, 2.1, 540, 1250), cam(250, 1075, 2.1, 540, 1250), 0.9, 0, "none"),
        FT(f"#{sc}-jan", 'scaleY: 1, opacity: 1, svgOrigin: "250 960"', 'scaleY: 0, opacity: 0.3, svgOrigin: "250 960", duration: 0.45, ease: "power2.in"', 0.5),
        CAM(sc, cam(250, 1075, 2.1, 540, 1250), cam(ax, 1360, 1.1, 540, 1360), 1.2, 1.0, "power2.inOut"),
        R(a, "head", 0, 10, 0.8, 1.6, "sine.inOut"), R(a, "armL", 0, 8, 0.8, 1.6), R(a, "armR", 0, -8, 0.8, 1.6),
        f'faceSet(tl, "{a}", 2.3, "open", "sad", true);', FT(f"#{a}-eyeballs", "y: 5", 'x: -4, y: 9, duration: 0.5', 2.3),
        breathe(a, 1.0, 1, 2.2, 1.02, "scaleY"), FT(f"#{a}-wet", "opacity: 0", "opacity: 0.35, duration: 0.6", 2.6),
        CAM(sc, cam(ax, 1360, 1.1, 540, 1360), cam(ax, 1320, 1.3, 540, 1330), 1.0, 2.2, "sine.inOut"),
        # kartu gym
        SET(f"#{sc}-room", "opacity: 0", P1), SET(f"#{sc}-card", "opacity: 1", P1),
        CAM(sc, cam(540, 1250, 1.0, 540, 1300), cam(540, 1250, 1.12, 540, 1300), P2 - P1, P1, "sine.out"),
        FT(f"#{sc}-cd", 'rotation: -4, svgOrigin: "540 1250"', 'rotation: -1, svgOrigin: "540 1250", duration: 2.9, ease: "sine.inOut"', P1),
        pop(f"#{sc}-stp0", 5.3, 280, 1336), pop(f"#{sc}-stp1", 5.6, 384, 1336), drift(sc + "-du", D, 14, -26),
        # buku masih plastik
        SET(f"#{sc}-card", "opacity: 0", P2), SET(f"#{sc}-shelf", "opacity: 1", P2),
        CAM(sc, cam(560, 1380, 1.0, 540, 1360), cam(560, 1380, 1.15, 540, 1360), D - P2, P2, "sine.inOut"),
        FT(f"#{sc}-sheen", "x: 0", 'x: 600, duration: 0.9, ease: "power1.inOut"', 7.5),
        drift(sc + "-du2", D, 10, -20),
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c2"], D + 0.25)
    write("k2", body, js)
    SC.append(("k2", D, "c2", O))


# =====================================================================
# ADEGAN 3 — JULI · KANTOR 17.00: kerja, kuliah, capek; pengingat resolusi di-swipe
# =====================================================================
def scene3():
    sc, D, O = "s3", 11.8, 0.35
    a = "s3a"
    w = mkwords(O, VO["c3"])
    P1 = 6.25
    ax, ay = 540, 1850
    cx, cy = 880, 1020
    clockface = (f'<g><circle cx="{cx}" cy="{cy}" r="70" fill="#fbf2e2" stroke="#3a2a25" stroke-width="7" />'
                 + "".join(f'<rect x="{cx-2}" y="{cy-64}" width="4" height="12" fill="#3a2a25" transform="rotate({k*30} {cx} {cy})" />' for k in range(12))
                 + f'<line id="{sc}-hh" x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy-36}" stroke="#3a2a25" stroke-width="7" stroke-linecap="round" />'
                 + f'<line id="{sc}-mh" x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy-54}" stroke="#3a2a25" stroke-width="5" stroke-linecap="round" />'
                 + f'<circle cx="{cx}" cy="{cy}" r="6" fill="#b5452f" /></g>')
    papers = "".join(f'<rect class="{sc}-pp" x="{120 + (i%2)*8}" y="{1530 - i*16}" width="190" height="14" rx="2" fill="{["#ffffff", "#f3efe6"][i % 2]}" stroke="#d8d2c6" stroke-width="2" />' for i in range(9))
    cups = "".join(cup(x, 1558, fill="#e8d9c4", tea="#3a2418") for x in (760, 830, 900))
    world = f'''<g id="{sc}-office">
  <defs><linearGradient id="{sc}-win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6a86b" /><stop offset="1" stop-color="#f7d4a0" /></linearGradient></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#dfe3e8" />
  <rect x="60" y="930" width="560" height="380" fill="url(#{sc}-win)" />
  {"".join(f'<rect x="{x}" y="{1310 - h}" width="64" height="{h}" fill="#c9805a" opacity="0.55" />' for x, h in [(80, 150), (160, 230), (250, 120), (330, 270), (420, 180), (510, 210)])}
  <rect x="60" y="930" width="560" height="380" fill="none" stroke="#9aa3b0" stroke-width="12" /><rect x="335" y="930" width="10" height="380" fill="#9aa3b0" />
  {clockface}
  {wall_cal(sc + "-cal", 790, 1130, "JULI", col="#5b7fb8", w=180, h=200)}
  <rect x="-400" y="1300" width="1880" height="40" fill="#c6ccd5" />
  {add_to_head(place2(a, ARSYA, ax, ay), a, sweat(a))}
  <g><rect x="380" y="1430" width="320" height="140" rx="10" fill="#9aa0ad" transform="skewX(-2)" /><circle cx="540" cy="1500" r="18" fill="#c4c8d0" /></g>
  <rect x="40" y="1560" width="1000" height="26" rx="6" fill="#8a6a4e" /><rect x="60" y="1586" width="960" height="400" fill="#6e5440" />
  {papers}{cups}{steam(sc, "stm", 892, 1505)}
  <g id="{sc}-ph0"><rect x="600" y="1540" width="110" height="20" rx="6" fill="#15171f" /></g>
  {bubble(sc + "-b1", 560, 1110, "Email baru (12)", fill="#ffffff", fs=30)}
  {bubble(sc + "-b2", 150, 1210, "Tugas kuliah: deadline besok", fill="#fff4d6", fs=28)}
  </g>'''
    inner = f'''<defs><linearGradient id="{sc}-wp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b4a6b" /><stop offset="1" stop-color="#c27a5a" /></linearGradient></defs>
      <rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="url(#{sc}-wp)" />
      <text x="{PX+PW/2:.0f}" y="{PY+250}" text-anchor="middle" font-family="Poppins" font-size="150" font-weight="600" fill="#fff">17.32</text>
      <text x="{PX+PW/2:.0f}" y="{PY+310}" text-anchor="middle" font-family="Poppins" font-size="30" font-weight="500" fill="#e9eef8">Rabu, 15 Juli</text>
      <g id="{sc}-nt" opacity="0"><rect x="{PX+40}" y="{PY+380}" width="{PW-80}" height="250" rx="34" fill="#ffffff" opacity="0.93" />
        <rect x="{PX+74}" y="{PY+414}" width="48" height="48" rx="12" fill="#f2c14e" /><path d="M{PX+86},{PY+430} h24 M{PX+86},{PY+440} h24 M{PX+86},{PY+450} h16" stroke="#7a4a1a" stroke-width="4" />
        <text x="{PX+140}" y="{PY+448}" font-family="Poppins" font-size="24" font-weight="600" fill="#6a6f7a">CATATAN · pengingat</text>
        <text x="{PX+74}" y="{PY+516}" font-family="Poppins" font-size="34" font-weight="800" fill="#1d1a1f">Resolusi 2026</text>
        <text x="{PX+74}" y="{PY+566}" font-family="Poppins" font-size="26" font-weight="500" fill="#3a3a44">1. Rajin gym  2. Nabung  3. Wisuda ...</text>
        <text x="{PX+74}" y="{PY+606}" font-family="Poppins" font-size="24" font-weight="600" fill="#2b579a">Buka catatan</text></g>
      <rect id="{sc}-off" x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#07080c" opacity="0" />'''
    ui = f'''<g id="{sc}-ui" opacity="0"><rect x="-400" y="-400" width="1880" height="2720" fill="#6e5440" />{phone_shell(sc, PX, PY, PW, PH, inner)}{thumb(sc + "-thumb", 640, PY + 860)}</g>'''
    fh, fj = frame_common(sc, D, "JULI · KANTOR · 17.00")
    body = svg_open(sc) + world + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c3"])
    typing = [FT(f"#{a}-armR", f'rotation: 30, svgOrigin: "{PV["armR"]}"', f'rotation: 40, svgOrigin: "{PV["armR"]}", duration: 0.13, yoyo: true, repeat: 23, ease: "sine.inOut"', 0),
              FT(f"#{a}-armL", f'rotation: -30, svgOrigin: "{PV["armL"]}"', f'rotation: -40, svgOrigin: "{PV["armL"]}", duration: 0.15, yoyo: true, repeat: 19, ease: "sine.inOut"', 0.07)]
    js = rig(a) + typing + [
        f'faceSet(tl, "{a}", 0, "open", "flat", false);', SET(f"#{a}-eyeballs", "y: 8", 0),
        CAM(sc, cam(560, 1300, 1.0, 540, 1330), cam(600, 1280, 1.1, 540, 1320), 3.3, 0, "sine.inOut"),
        spin(f"#{sc}-mh", f"{cx} {cy}", 5.6, 0, 8), spin(f"#{sc}-hh", f"{cx} {cy}", 5.6, 0, 0.7),
        steam_js(sc, "stm", D, 0.4),
        f'gsap.utils.toArray("#root .{sc}-pp").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0, y: -40 }}, {{ opacity: 1, y: 0, duration: 0.2, ease: "power2.out", immediateRender: false }}, 0.3 + i * 0.3); }});',
        f'blink(tl, "{a}", 1.4);', R(a, "head", 0, -4, 0.6, 2.0),
        # kerja, kuliah
        pop(f"#{sc}-b1", 3.45, 700, 1150), pop(f"#{sc}-b2", 4.25, 380, 1250),
        f'faceSet(tl, "{a}", 4.3, "open", "flat", true);', FT(f"#{a}-sweat", "opacity: 0, y: 0", "opacity: 0.9, y: 30, duration: 0.8", 4.4),
        CAM(sc, cam(600, 1280, 1.1, 540, 1320), cam(ax, 1290, 1.45, 540, 1290), 1.0, 4.4, "power2.inOut"),
        # capek: menguap
        FT(f"#{sc}-b1", "opacity: 1", "opacity: 0, duration: 0.25", 5.0), FT(f"#{sc}-b2", "opacity: 1", "opacity: 0, duration: 0.25", 5.0),
        R(a, "armL", -30, 150, 0.45, 5.15), R(a, "armR", 30, -150, 0.45, 5.15), R(a, "head", -4, -8, 0.4, 5.15),
        f'faceSet(tl, "{a}", 5.2, "closed", "laugh", false);', breathe(a, 0.4, 1, 5.2, 1.05),
        R(a, "armL", 150, 0, 0.4, 5.85), R(a, "armR", -150, 0, 0.4, 5.85), f'faceSet(tl, "{a}", 5.95, "open", "flat", true);', R(a, "head", -8, 6, 0.4, 5.9),
        # HP: pengingat resolusi
        SET(f"#{sc}-office", "opacity: 0", P1), SET(f"#{sc}-ui", "opacity: 1", P1),
        CAM(sc, cam(540, 1400, 1.0, 540, 1400), cam(540, 1400, 1.05, 540, 1400), D - P1, P1, "sine.out"),
        FT(f"#{sc}-nt", "opacity: 0, y: -60", 'opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.6)"', 6.5),
        FT(f"#{sc}-thumb", "x: 0, y: 0", 'keyframes: [{ x: -60, y: -380, duration: 0.35, ease: "power2.out" }, { x: 260, y: -380, duration: 0.3, ease: "power2.in" }, { x: 0, y: 0, duration: 0.35 }]', 8.8),
        FT(f"#{sc}-nt", "x: 0, opacity: 1", 'x: 760, opacity: 0, duration: 0.32, ease: "power2.in"', 9.2),
        FT(f"#{sc}-off", "opacity: 0", "opacity: 0.92, duration: 0.25", 10.6),
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c3"], D + 0.25)
    write("k3", body, js)
    SC.append(("k3", D, "c3", O))


# =====================================================================
# ADEGAN 4 — DESEMBER · WARUNG KOPI 20.00 → KAMAR KOS: story teman, "Kamu?"
# =====================================================================
def scene4():
    sc, D, O = "s4", 12.4, 0.35
    a, b = "s4a", "s4b"
    w = mkwords(O, VO["c4"])
    P1, P2 = 2.95, 7.75
    ax, ay = 540, 1840
    cty, lts = city(sc, -400, 1500, 1260, 80, 260, 9, prob=0.32, color="#151b36")
    world = f'''<g id="{sc}-warung">
  <rect x="-400" y="-400" width="1880" height="2720" fill="#1d2340" />
  {dots(sc + "-st", 18, 0, 1080, 920, 1100, 5, r=(1.5, 2.6))}
  {cty}
  <rect x="-400" y="1260" width="1880" height="80" fill="#2b2f46" />
  {string_lights(sc, -40, 1120, 960, 13)}
  <rect x="-40" y="980" width="40" height="620" fill="#4a3022" /><rect x="1080" y="980" width="40" height="620" fill="#4a3022" />
  {add_to_head(place2(a, ARSYA, ax, ay, extra=PH2.format(p=a)), a, wet_eyes(a))}
  {blue_glow(sc, ax, 1270, 170, 210, 0.3)}
  <rect x="80" y="1556" width="920" height="26" rx="6" fill="#7a5236" /><rect x="100" y="1582" width="880" height="400" fill="#5c3c2b" />
  {cup(800, 1556, fill="#e8d9c4", tea="#3a2418")}<ellipse cx="800" cy="1516" rx="16" ry="4" fill="#2a1a12" />
  <g><ellipse cx="300" cy="1550" rx="90" ry="16" fill="#e8e1d6" /><ellipse cx="300" cy="1544" rx="60" ry="8" fill="#d8cfbf" /></g>
  <g><rect x="140" y="1360" width="90" height="196" rx="10" fill="#6b4a32" opacity="0.8" /><rect x="860" y="1360" width="90" height="196" rx="10" fill="#6b4a32" opacity="0.8" /></g>
  </g>'''
    SX, SY, SW, SH = PX + 18, PY + 18, PW - 36, PH - 36
    seg = (SW - 80) / 3
    bars = "".join(f'<rect x="{SX+30+i*(seg+10):.0f}" y="{SY+36}" width="{seg:.0f}" height="8" rx="4" fill="#ffffff" opacity="0.4" />'
                   f'<rect id="{sc}-pb{i}" x="{SX+30+i*(seg+10):.0f}" y="{SY+36}" width="0" height="8" rx="4" fill="#ffffff" />' for i in range(3))
    stories = [("Rina", "#7da35a", "grad", "Akhirnya wisuda!", "2 jam"), ("Bayu", "#5b7fb8", "ring", "Dia bilang iya", "5 jam"), ("Dimas", "#d9a441", "motor", "Motor baru, alhamdulillah", "1 jam")]
    st = ""
    for i, (nm, col, kind, cap_t, ago) in enumerate(stories):
        st += (f'<g id="{sc}-st{i}" opacity="0">{story_img(kind, SX, SY, SW, SH)}'
               f'<rect x="{SX}" y="{SY}" width="{SW}" height="170" fill="#000" opacity="0.18" />'
               f'<circle cx="{SX+70}" cy="{SY+100}" r="30" fill="{col}" stroke="#fff" stroke-width="4" /><text x="{SX+70}" y="{SY+111}" text-anchor="middle" font-family="Poppins" font-size="28" font-weight="700" fill="#fff">{nm[0]}</text>'
               f'<text x="{SX+116}" y="{SY+110}" font-family="Poppins" font-size="28" font-weight="700" fill="#fff">{nm}</text><text x="{SX+116 + len(nm)*19 + 20}" y="{SY+110}" font-family="Poppins" font-size="24" font-weight="500" fill="#fff" opacity="0.8">{ago}</text>'
               f'<rect x="{SX + SW/2 - (len(cap_t)*20 + 60)/2:.0f}" y="{SY+800}" width="{len(cap_t)*20 + 60}" height="80" rx="20" fill="#ffffff" />'
               f'<text x="{SX + SW/2:.0f}" y="{SY+853}" text-anchor="middle" font-family="Poppins" font-size="36" font-weight="800" fill="#1d1a1f">{cap_t}</text></g>')
    inner = f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#000" />{st}{bars}'
    ui = f'''<g id="{sc}-ui" opacity="0"><rect x="-400" y="-400" width="1880" height="2720" fill="#0d101a" />{phone_shell(sc, PX, PY, PW, PH, inner)}{thumb(sc + "-thumb", 860, PY + 820)}</g>'''
    kos = f'''<g id="{sc}-kos" opacity="0">{room(sc + "k", night=True, month="JANUARI")}
  {add_to_head(place2(b, ARSYA, 520, 1840), b, wet_eyes(b))}
  <rect x="-120" y="1560" width="900" height="70" rx="20" fill="#a9b0c4" /><rect x="-120" y="1620" width="900" height="300" fill="#4a5578" /><rect x="-120" y="1616" width="900" height="16" fill="#3e4868" />
  <rect x="660" y="1548" width="70" height="20" rx="6" fill="#15171f" />
  <rect x="-400" y="-400" width="1880" height="2720" fill="#0b1022" opacity="0.18" />
  </g>'''
    fh, fj = frame_common(sc, D, "DESEMBER · WARUNG KOPI", "DESEMBER · KAMAR KOS", P2)
    body = svg_open(sc) + world + ui + kos + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c4"])
    js = rig(a, b) + hold_phone(a) + [
        f'faceSet(tl, "{a}", 0, "open", "flat", false);', SET(f"#{a}-eyeballs", "y: 7", 0),
        CAM(sc, cam(540, 1340, 1.0, 540, 1350), cam(ax, 1310, 1.2, 540, 1330), P1, 0, "sine.inOut"),
        bulbs_js(sc, D), twinkle(sc + "-st", D),
        FT(f"#{sc}-blue", "opacity: 0.3", 'opacity: 0.45, duration: 0.7, yoyo: true, repeat: 6, ease: "sine.inOut"', 0),
        f'blink(tl, "{a}", 1.3);', R(a, "head", 0, -4, 1.0, 1.0, "sine.inOut"),
        FT(f"#{a}-armR", f'rotation: 32, svgOrigin: "{PV["armR"]}"', f'rotation: 36, svgOrigin: "{PV["armR"]}", duration: 0.25, yoyo: true, repeat: 5, ease: "sine.inOut"', 0.4),
        # story teman-teman
        SET(f"#{sc}-warung", "opacity: 0", P1), SET(f"#{sc}-ui", "opacity: 1", P1),
        CAM(sc, cam(540, 1500, 1.04, 540, 1500), cam(540, 1500, 1.0, 540, 1500), P2 - P1, P1, "sine.out"),
    ]
    starts = [3.05, 4.5, 5.95, P2]
    for i in range(3):
        js += [SET(f"#{sc}-st{i}", "opacity: 1", starts[i]),
               FT(f"#{sc}-pb{i}", "attr: { width: 0 }", f'attr: {{ width: {seg:.0f} }}, duration: {starts[i+1]-starts[i]:.2f}, ease: "none"', starts[i])]
        if i < 2:
            js += [SET(f"#{sc}-st{i}", "opacity: 0", starts[i + 1]),
                   FT(f"#{sc}-thumb", "x: 0, y: 0", 'keyframes: [{ x: -20, y: -60, duration: 0.15 }, { x: 0, y: 0, duration: 0.2 }]', starts[i + 1] - 0.18)]
        js.append(FT(f"#{sc}-st{i}", 'scale: 1, svgOrigin: "540 1500"', f'scale: 1.06, svgOrigin: "540 1500", duration: {starts[i+1]-starts[i]:.2f}, ease: "none"', starts[i]))
    js += [
        # "Kamu?" — kamar kos yang sama, kalender masih Januari
        SET(f"#{sc}-ui", "opacity: 0", P2), SET(f"#{sc}-kos", "opacity: 1", P2),
        f'faceSet(tl, "{b}", {P2}, "open", "flat", true);', SET(f"#{b}-eyeballs", "x: 0, y: 6", P2), R(b, "head", 0, 4, 0.1, P2),
        CAM(sc, cam(500, 1320, 1.15, 540, 1320), cam(520, 1290, 1.4, 540, 1300), 1.2, P2, "sine.out"),
        FT(f"#{b}-eyeballs", "x: 0, y: 6", 'x: -8, y: -4, duration: 0.5', 8.7), R(b, "head", 4, -6, 0.6, 8.7),
        CAM(sc, cam(520, 1290, 1.4, 540, 1300), cam(250, 1075, 1.5, 540, 1270), 1.1, 9.0, "power2.inOut"),
        CAM(sc, cam(250, 1075, 1.5, 540, 1270), cam(520, 1270, 1.75, 540, 1260), 1.4, 10.3, "power2.inOut"),
        FT(f"#{b}-eyeballs", "x: -8, y: -4", 'x: 0, y: 7, duration: 0.6', 10.4), R(b, "head", -6, 2, 0.6, 10.4),
        f'blink(tl, "{b}", 11.0);', FT(f"#{b}-wet", "opacity: 0", "opacity: 0.5, duration: 0.6", 11.0),
        twinkle(sc + "k-st", D),
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c4"], D + 0.25)
    write("k4", body, js)
    SC.append(("k4", D, "c4", O))


# =====================================================================
# ADEGAN 5 — 31 DESEMBER · BALKON KOS 23.30: notes lama dibaca, senyum hambar (berbisik)
# =====================================================================
def scene5():
    sc, D, O = "s5", 10.75, 0.35
    a = "s5a"
    w = mkwords(O, VO["c5"])
    P1, P2 = 4.4, 6.75
    ax, ay = 560, 1830
    cty, lts = city(sc, -400, 1500, 1500, 120, 380, 13, prob=0.3, color="#111733")
    fws = [("f1", 230, 1010, 110, "#f2c14e", 0.7), ("f2", 880, 960, 130, "#e5737a", 1.9), ("f3", 640, 1080, 80, "#9fd3ff", 3.1),
           ("f4", 170, 1080, 90, "#a8e6a1", 4.0), ("f5", 900, 1030, 120, "#f2c14e", 7.0), ("f6", 200, 980, 100, "#e5737a", 8.6), ("f7", 840, 1090, 90, "#9fd3ff", 9.7)]
    fwsvg = "".join(firework(f"{sc}-{k}", x, y, r, c) for k, x, y, r, c, _ in fws)
    world = f'''<g id="{sc}-bal">
  <defs><linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1030" /><stop offset="1" stop-color="#2a2350" /></linearGradient>
  <radialGradient id="{sc}-wg"><stop offset="0" stop-color="#ffb36b" stop-opacity="0.9" /><stop offset="1" stop-color="#ffb36b" stop-opacity="0" /></radialGradient></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sky)" />
  {dots(sc + "-st", 26, -100, 1180, 900, 1300, 11, r=(1.5, 2.8))}
  {fwsvg}
  {cty}
  {add_to_head(place2(a, JAKET, ax, ay, extra=PH2.format(p=a)), a, wet_eyes(a))}
  {blue_glow(sc, ax, 1280, 160, 200, 0.32)}
  <ellipse id="{sc}-warm" cx="{ax}" cy="1240" rx="150" ry="170" fill="url(#{sc}-wg)" opacity="0" />
  <rect x="-400" y="1540" width="1880" height="20" rx="6" fill="#5a6070" />
  {"".join(f'<rect x="{x}" y="1560" width="14" height="300" fill="#4a5060" />' for x in range(-380, 1480, 70))}
  <rect x="-400" y="1840" width="1880" height="600" fill="#2a2f3c" />
  </g>'''
    marker = f'<rect id="{sc}-hl" x="{PX+50}" y="{PY+322}" width="{PW-100}" height="76" rx="14" fill="#f2c14e" opacity="0" />'
    inner = notes_inner(sc, ITEMS, tm="23.41", typed=False, extra="")
    inner = inner.replace(f'<rect x="{PX+60}" y="{PY+292}"', marker + f'<rect x="{PX+60}" y="{PY+292}"', 1)
    ui = f'''<g id="{sc}-ui" opacity="0"><rect x="-400" y="-400" width="1880" height="2720" fill="#0d101a" />{phone_shell(sc, PX, PY, PW, PH, inner)}
      <rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="72" fill="#0b1030" opacity="0.22" /></g>'''
    fh, fj = frame_common(sc, D, "31 DESEMBER · BALKON · 23.30")
    body = svg_open(sc) + world + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c5"])
    js = rig(a) + hold_phone(a) + [
        f'faceSet(tl, "{a}", 0, "open", "flat", false);', SET(f"#{a}-eyeballs", "y: -6", 0), R(a, "head", 0, -6, 0.1, 0),
        CAM(sc, cam(540, 1280, 1.0, 540, 1330), cam(ax, 1300, 1.2, 540, 1320), P1, 0, "sine.inOut"),
        twinkle(sc + "-st", D),
    ] + city_js(sc, lts, D) + [fw_js(f"{sc}-{k}", x, y, t) for k, x, y, r, c, t in fws] + [
        FT(f"#{sc}-warm", "opacity: 0", 'keyframes: [{ opacity: 0.35, duration: 0.3 }, { opacity: 0, duration: 0.9 }]', 1.95),
        f'blink(tl, "{a}", 1.2);',
        FT(f"#{a}-eyeballs", "y: -6", 'x: 0, y: 7, duration: 0.6', 2.2), R(a, "head", -6, 4, 0.7, 2.2),
        FT(f"#{sc}-blue", "opacity: 0.32", 'opacity: 0.46, duration: 0.6', 2.6),
        # notes lama: dibaca satu-satu
        SET(f"#{sc}-bal", "opacity: 0", P1), SET(f"#{sc}-ui", "opacity: 1", P1),
        CAM(sc, cam(540, 1460, 1.0, 540, 1430), cam(540, 1480, 1.07, 540, 1430), P2 - P1, P1, "sine.inOut"),
        SET(f"#{sc}-hl", "opacity: 0.35", 4.65),
    ] + [FT(f"#{sc}-hl", f"y: {108*i}", f'y: {108*(i+1)}, duration: 0.18, ease: "power2.inOut"', 5.05 + i * 0.36) for i in range(4)] + [
        FT(f"#{sc}-hl", "opacity: 0.35", "opacity: 0, duration: 0.3", 6.5),
        # kembali ke wajah: senyum hambar
        SET(f"#{sc}-ui", "opacity: 0", P2), SET(f"#{sc}-bal", "opacity: 1", P2),
        CAM(sc, cam(ax, 1290, 1.6, 540, 1270), cam(ax, 1270, 1.85, 540, 1260), D - P2, P2, "sine.inOut"),
        SET(f"#{a}-eyeballs", "x: 0, y: 7", P2), f'faceSet(tl, "{a}", 6.95, "open", "soft", false);',
        f'faceSet(tl, "{a}", 7.6, "open", "flat", true);', f'blink(tl, "{a}", 8.0);',
        FT(f"#{a}-wet", "opacity: 0", "opacity: 0.8, duration: 0.8", 8.3),
        FT(f"#{a}-eyeballs", "x: 0, y: 7", 'x: -6, y: -5, duration: 0.6', 8.9), R(a, "head", 4, -5, 0.8, 8.9, "sine.inOut"),
        FT(f"#{sc}-warm", "opacity: 0", 'keyframes: [{ opacity: 0.4, duration: 0.3 }, { opacity: 0, duration: 1.0 }]', 7.05),
        FT(f"#{sc}-warm", "opacity: 0", 'keyframes: [{ opacity: 0.3, duration: 0.3 }, { opacity: 0, duration: 1.0 }]', 9.75),
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c5"], D + 0.25)
    write("k5", body, js)
    SC.append(("k5", D, "c5", O))


# =====================================================================
# ADEGAN 6 — 1 JANUARI · TAMAN 06.00: "masih bertahan" ditulis, jalan ke arah matahari
# =====================================================================
def scene6():
    sc, D, O = "s6", 14.1, 0.35
    a, b = "s6a", "s6b"
    w = mkwords(O, VO["c6"])
    P1, P2 = 4.55, 7.3
    ax, ay = 400, 1790
    sky = f'''<defs><linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6f8fc8" /><stop offset="0.55" stop-color="#f3b48a" /><stop offset="1" stop-color="#ffd98a" /></linearGradient>
    <radialGradient id="{sc}-sun"><stop offset="0" stop-color="#fff6d8" stop-opacity="1" /><stop offset="0.25" stop-color="#ffe3a0" stop-opacity="0.8" /><stop offset="1" stop-color="#ffd98a" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-warm" cx="540" cy="1300" r="1000" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.5" /><stop offset="1" stop-color="#ffd98a" stop-opacity="0" /></radialGradient></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sky)" />'''
    bench = f'''<g id="{sc}-bench">
  <g id="{sc}-sunA"><circle cx="860" cy="1260" r="260" fill="url(#{sc}-sun)" /><circle cx="860" cy="1260" r="70" fill="#fff1c4" /></g>
  {bird(sc + "-b1", 520, 1040)}{bird(sc + "-b2", 580, 1010, 0.8)}
  <path d="M-400,1330 Q100,1270 540,1320 Q900,1360 1480,1300 L1480,1500 L-400,1500Z" fill="#9fb98a" />
  {tree(sc + "-t1", -40, 1180, 150)}{tree(sc + "-t2", 1060, 1150, 170)}
  <rect x="-400" y="1420" width="1880" height="1000" fill="#8fbf6a" />
  <rect x="-400" y="1450" width="1880" height="80" fill="#d9b98a" /><rect x="-400" y="1450" width="1880" height="6" fill="#c9a77a" />
  <rect x="140" y="1430" width="560" height="22" rx="6" fill="#7a5236" /><rect x="140" y="1470" width="560" height="22" rx="6" fill="#7a5236" />
  <rect x="170" y="1430" width="16" height="130" fill="#5c3c2b" /><rect x="654" y="1430" width="16" height="130" fill="#5c3c2b" />
  {add_to_head(place2(a, JAKET, ax, ay, extra=PH2.format(p=a) + pocket(a, "#39415a")), a, wet_eyes(a))}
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
  {tree(sc + "-t3", 160, 1120, 170)}{tree(sc + "-t4", 930, 1100, 180)}
  {bird(sc + "-b3", 380, 1100)}{bird(sc + "-b4", 440, 1070, 0.8)}{bird(sc + "-b5", 700, 1120, 0.9)}
  {place2(b, JAKET, 540, 1880, 1.0, view="back")}
  </g>'''
    y6 = PY + 360 + 5 * 108 + 20
    newline = (f'<g id="{sc}-new"><rect x="{PX+50}" y="{y6-50}" width="{PW-100}" height="90" rx="16" fill="#fff1c4" opacity="0.9" />'
               f'<circle cx="{PX+86}" cy="{y6}" r="23" fill="none" stroke="#d9a441" stroke-width="5" />'
               f'<path id="{sc}-chk" d="M{PX+74},{y6+2} l10,11 l20,-24" fill="none" stroke="#d9a441" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="60" stroke-dashoffset="60" />'
               f'<defs><clipPath id="{sc}-ncpx"><rect id="{sc}-ncx" x="{PX+120}" y="{y6-40}" width="0" height="70" /></clipPath></defs>'
               f'<text clip-path="url(#{sc}-ncpx)" x="{PX+128}" y="{y6+13}" font-family="Poppins" font-size="38" font-weight="800" fill="#a0701a">Masih bertahan.</text></g>')
    inner = notes_inner(sc, ITEMS, tm="06.04", typed=False, extra=newline)
    inner = inner.replace('fill="#2a2420">', 'fill="#2a2420" opacity="0.45">')
    ui = f'''<g id="{sc}-ui" opacity="0"><rect x="-400" y="-400" width="1880" height="2720" fill="#f3c99a" />{phone_shell(sc, PX, PY, PW, PH, inner)}
      <rect id="{sc}-cur" x="{PX+130}" y="{y6-24}" width="4" height="44" fill="#d9a441" opacity="0" /></g>'''
    world = sky + bench + path + ui + f'{dots(sc + "-sp", 20, 100, 1000, 1200, 1800, 41, r=(4, 8), fill="#fff1c4", op=0)}<rect id="{sc}-wm" x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-warm)" opacity="0.25" />'
    fh, fj = frame_common(sc, D, "1 JANUARI · TAMAN · 06.00", hold=True)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c6"], big_last=True)
    js = rig(a, b) + hold_phone(a) + [
        f'faceSet(tl, "{a}", 0, "open", "soft", false);', SET(f"#{a}-eyeballs", "y: 6", 0),
        CAM(sc, cam(440, 1400, 1.2, 540, 1360), cam(420, 1390, 1.32, 540, 1360), P1, 0, "sine.inOut"),
        FT(f"#{sc}-sunA", "y: 0", f'y: -60, duration: {P1}, ease: "sine.out"', 0),
        fly(sc + "-b1", 600, D, 0, -120), fly(sc + "-b2", 560, D, 0.2, -100),
        sway(sc + "-t1", -40, 1420, 2, 2.0, 3), sway(sc + "-t2", 1060, 1420, 2, 2.4, 3, 0.3),
        f'blink(tl, "{a}", 1.2);', FT(f"#{a}-eyeballs", "y: 6", 'x: 6, y: -3, duration: 0.6', 2.0), R(a, "head", 0, 5, 0.7, 2.0),
        f'faceSet(tl, "{a}", 2.9, "open", "smile", false);', breathe(a, 0.9, 1, 2.6, 1.03),
        FT(f"#{a}-eyeballs", "x: 6, y: -3", 'x: 0, y: 7, duration: 0.5', 3.9), R(a, "head", 5, -2, 0.5, 3.9),
        # tulis baris baru
        SET(f"#{sc}-bench", "opacity: 0", P1), SET(f"#{sc}-ui", "opacity: 1", P1),
        CAM(sc, cam(540, 1520, 1.0, 540, 1480), cam(540, 1520, 1.03, 540, 1480), P2 - P1, P1, "sine.inOut"),
        SET(f"#{sc}-cur", "opacity: 1", 4.9),
        FT(f"#{sc}-new", "opacity: 0, y: 20", 'opacity: 1, y: 0, duration: 0.3, ease: "power2.out"', 4.85),
        type_js(f"#{sc}-ncx", 5.2, 1.0, 600, 15), FT(f"#{sc}-cur", "x: 0", 'x: 300, duration: 1.0, ease: "steps(15)"', 5.2),
        SET(f"#{sc}-cur", "opacity: 0", 6.25),
        FT(f"#{sc}-chk", "strokeDashoffset: 60", 'strokeDashoffset: 0, duration: 0.35, ease: "power2.out"', 6.3),
        pop(f"#{sc}-new", 6.3, PX + 86, y6),
        # berjalan pelan ke arah matahari
        SET(f"#{sc}-ui", "opacity: 0", P2), SET(f"#{sc}-path", "opacity: 1", P2),
        CAM(sc, cam(540, 1560, 1.25, 540, 1420), cam(540, 1420, 1.0, 540, 1400), D - P2, P2, "sine.inOut"),
        FT(f"#{b}-pos", 'x: 0, y: 0, scale: 1, svgOrigin: "540 1880"', f'x: 0, y: -420, scale: 0.42, svgOrigin: "540 1880", duration: {D - P2}, ease: "sine.inOut"', P2),
        FT(f"#{sc}-sunB", 'scale: 1, svgOrigin: "540 1300"', f'scale: 1.18, svgOrigin: "540 1300", duration: {D - P2}, ease: "sine.inOut"', P2),
        FT(f"#{sc}-wm", "opacity: 0.25", f'opacity: 0.85, duration: {D - P2}, ease: "sine.inOut"', P2),
        fly(sc + "-b3", -500, D - P2, P2, -80), fly(sc + "-b4", -460, D - P2, P2 + 0.2, -60), fly(sc + "-b5", 400, D - P2, P2, -90),
        f'gsap.utils.toArray("#root .{sc}-sp").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0, y: 0 }}, {{ keyframes: [{{ opacity: 0.85, y: -60, duration: 1.2, ease: "sine.out" }}, {{ opacity: 0, y: -160, duration: 1.4, ease: "sine.in" }}], immediateRender: false }}, {P2 + 0.6} + (i % 9) * 0.55); }});',
    ] + walk_js(b, P2, D - P2 - 0.3, step=0.75, amp=12, bob=4) + fj + sub_js(sc + "-sub", w, LAYOUT["c6"], D, hold_last=True, gap=0.06)
    css = "\n    #s6-scrim { background: radial-gradient(closest-side, rgba(30, 26, 34, 0.8), rgba(30, 26, 34, 0)); }"
    write("k6", body, js, css)
    SC.append(("k6", D, "c6", O))


for fn in (scene1, scene2, scene3, scene4, scene5, scene6):
    fn()
# cek: suara selesai sebelum adegan menutup
for cid, D, key, O in SC:
    last = RAW[key][-1][2] + O
    print(cid, "D", D, "akhir kata", round(last, 2), "sisa", round(D - last, 2))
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
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Poppins"; font-weight: 500; src: url("assets/fonts/poppins-latin-500-normal.woff2") format("woff2"); }}
      @font-face {{ font-family: "Poppins"; font-weight: 600; src: url("assets/fonts/poppins-latin-600-normal.woff2") format("woff2"); }}
      @font-face {{ font-family: "Poppins"; font-weight: 700; src: url("assets/fonts/poppins-latin-700-normal.woff2") format("woff2"); }}
      @font-face {{ font-family: "Poppins"; font-weight: 800; src: url("assets/fonts/poppins-latin-800-normal.woff2") format("woff2"); }}
    </style>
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
