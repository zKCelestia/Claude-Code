#!/usr/bin/env python3
"""Generator HyperFrames 'LDR — Rindu Itu Tidak Berat Saat Video Call' (naskah: Muse, suara: ARSYACASSANO, animasi: Liz).
Latar: taman malam, warung pagi / kos dia dini hari (layar terbelah), halte sore hujan, balkon tengah malam, stasiun pagi, bandara siang.
Pemakaian: python3 gen_ldr.py <folder-proyek>"""
import json, math, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hfkit import *  # noqa
from cast import ARSYA, CEWEK, place2

OUT = sys.argv[1]
os.makedirs(f"{OUT}/compositions", exist_ok=True)
json.dump({"id": "ldr-rindu", "name": "ldr-rindu", "createdAt": "2026-12-09T17:00:00.000Z"},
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
RAW = json.load(open(f"{HERE}/ldr/words.json"))
GOLDW = {"c1": {"dimatikan."}, "c2": {"berbeda."}, "c3": {"kosong."}, "c4": {"sepi."}, "c5": {"tiket."}, "c6": {"menunggu.", "menunggu"}}
VO = {k: [(w, s, e, "hl" if w in GOLDW[k] else "") for w, s, e in v] for k, v in RAW.items()}
LAYOUT = {
 "c1": [[4, 3], [2, 2]],
 "c2": [[2, 3], [3, 3], [3], [3, 3]],
 "c3": [[3, 3], [2], [4, 2], [2], [3]],
 "c4": [[3], [2], [4], [2, 2], [3, 2]],
 "c5": [[3, 3], [3], [3], [4, 3]],
 "c6": [[4, 4, 2], [4, 2], [3, 3], [2, 2], [3], [2, 3, 3]],
}
VO_DUR = {"c1": 5.64, "c2": 9.48, "c3": 8.99, "c4": 10.19, "c5": 8.67, "c6": 18.29}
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

# =====================================================================
# ADEGAN 1 — taman kota 21.00: tawa di video call -> layar gelap -> bangku sepi
# =====================================================================
def scene1():
    sc, D, O = "s1", 8.2, 0.35
    a, v, pv = "s1a", "s1v", "s1p"
    w = mkwords(O, VO["c1"])
    P1, P2 = 2.0, 4.95
    cty, lts = city(sc, -300, 1400, 1360, 80, 250, 21, prob=0.3, color="#151b33")
    park = f'''<g id="{sc}-park">
  <defs>
    <linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1022" /><stop offset="1" stop-color="#2c3866" /></linearGradient>
    <radialGradient id="{sc}-lamp" cx="190" cy="1050" r="560" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.5" /><stop offset="1" stop-color="#ffd98a" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-bg"><stop offset="0" stop-color="#9fc0ff" stop-opacity="0.9" /><stop offset="1" stop-color="#9fc0ff" stop-opacity="0" /></radialGradient>
  </defs>
  <rect x="-400" y="-400" width="1880" height="1800" fill="url(#{sc}-sky)" />
  {dots(sc + "-st", 46, -300, 1400, 880, 1240, 3)}
  <circle cx="860" cy="1010" r="44" fill="#fff3cf" /><circle cx="860" cy="1010" r="90" fill="#fff3cf" opacity="0.08" />
  {cty}
  <rect x="-400" y="1340" width="1880" height="1300" fill="#22332a" />
  <path d="M-400,1720 Q540,1650 1480,1720 L1480,1800 Q540,1730 -400,1800Z" fill="#46433f" opacity="0.55" />
  {tree(sc + "-t1", 1000, 1120, 150, "#2f4a34", "#253d2b")}{tree(sc + "-t2", -60, 1150, 120, "#2f4a34", "#253d2b")}
  <rect x="184" y="1040" width="14" height="640" fill="#1d2230" /><path d="M150,1040 L232,1040 L214,996 L168,996Z" fill="#1d2230" />
  <ellipse cx="191" cy="1046" rx="30" ry="11" fill="#ffe7a8" />
  <rect x="300" y="1430" width="560" height="22" rx="6" fill="#7a5236" /><rect x="300" y="1470" width="560" height="22" rx="6" fill="#7a5236" />
  <rect x="330" y="1430" width="16" height="130" fill="#5c3c2b" /><rect x="814" y="1430" width="16" height="130" fill="#5c3c2b" />
  {add_to_head(place2(a, ARSYA, 470, 1790, extra=PHONE_HAND.format(p=a)), a, wet_eyes(a))}
  <ellipse id="{sc}-blue" cx="470" cy="1290" rx="170" ry="200" fill="url(#{sc}-bg)" opacity="0.22" />
  <rect x="280" y="1546" width="600" height="30" rx="8" fill="#94673f" /><rect x="296" y="1576" width="568" height="70" fill="#7a5236" />
  <rect x="320" y="1646" width="22" height="80" fill="#4a3022" /><rect x="818" y="1646" width="22" height="80" fill="#4a3022" />
  {"".join(f'<circle cx="{x}" cy="{1700 + (i % 2) * 30}" r="{90 + (i % 3) * 14}" fill="{["#1f3326", "#25402e", "#1b2d22"][i % 3]}" />' for i, x in enumerate(range(-120, 1260, 110)))}
  {cup(760, 1548, fill="#e8d9c4", tea="#6b4a32")}
  <g id="{sc}-bph" opacity="0"><rect x="610" y="1530" width="74" height="16" rx="5" fill="#15171f" /></g>
  {dots(sc + "-ff", 12, 0, 1080, 1360, 1760, 9, r=(4, 6), fill="#ffe9a0", op=0.85)}
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-lamp)" />
  </g>'''
    PX, PY, PW, PH = 170, 930, 740, 1300
    feed = f'''<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#e7c29a" />
      <rect x="{PX+60}" y="{PY+200}" width="250" height="300" fill="#2c3866" /><rect x="{PX+60}" y="{PY+200}" width="250" height="300" fill="none" stroke="#c99a6a" stroke-width="14" />
      <circle cx="{PX+560}" cy="{PY+260}" r="110" fill="#ffd98a" opacity="0.35" /><path d="M{PX+520},{PY+330} L{PX+600},{PY+330} L{PX+585},{PY+260} L{PX+535},{PY+260}Z" fill="#f3d79a" />
      {place2(v, CEWEK, 540, PY + 1480, 1.7)}
      <rect x="{PX+PW-250}" y="{PY+150}" width="200" height="270" rx="26" fill="#2c3442" stroke="#fff" stroke-width="4" />
      <g clip-path="url(#{sc}-pip)">{place2(pv, ARSYA, PX+PW-150, PY+150+380, 0.5)}</g>
      <rect x="{PX}" y="{PY}" width="{PW}" height="130" fill="#000" opacity="0.25" />
      <text x="{PX+60}" y="{PY+92}" font-family="Poppins" font-size="34" font-weight="700" fill="#fff">Nayla</text>
      <text x="{PX+60}" y="{PY+124}" font-family="Poppins" font-size="22" font-weight="500" fill="#e6ecf5">47:12</text>
      <circle cx="{PX+170}" cy="{PY+1130}" r="44" fill="#ffffff" opacity="0.3" /><circle cx="{PX+PW-170}" cy="{PY+1130}" r="44" fill="#ffffff" opacity="0.3" />
      <g id="{sc}-red"><circle cx="540" cy="{PY+1130}" r="54" fill="#e5483f" />
        <path d="M512,{PY+1136} q28,-22 56,0 l-6,12 q-22,-10 -44,0Z" fill="#fff" /></g>
      <g id="{sc}-end" opacity="0"><rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#05060a" />
        <text x="540" y="{PY+520}" text-anchor="middle" font-family="Poppins" font-size="36" font-weight="600" fill="#e6ecf5">Panggilan berakhir</text>
        <text x="540" y="{PY+570}" text-anchor="middle" font-family="Poppins" font-size="26" font-weight="500" fill="#8a92a6">47:12</text></g>'''
    ui = f'''<g id="{sc}-ui" opacity="0">
    <defs><clipPath id="{sc}-pip"><rect x="{PX+PW-250}" y="{PY+150}" width="200" height="270" rx="26" /></clipPath></defs>
    <rect x="-400" y="-400" width="1880" height="2720" fill="#0d101a" />
    {phone_shell(sc, PX, PY, PW, PH, feed)}
    {thumb(sc + "-thumb", 540, PY + 1140)}
    </g>'''
    fh, fj = frame_common(sc, D, "TAMAN KOTA · 21.00")
    body = svg_open(sc) + park + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c1"])
    js = rig(a, v, pv) + [
        SET(f"#{a}-armR", f'rotation: 32, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{a}-armL", f'rotation: -26, svgOrigin: "{PV["armL"]}"', 0),
        SET(f"#{sc}-thumb", "y: 300", 0),
        CAM(sc, cam(480, 1330, 1.3, 540, 1330), cam(470, 1300, 1.42, 540, 1330), P1, 0, "sine.inOut"),
        FT(f"#{a}-body", "y: 0", 'y: -7, duration: 0.17, yoyo: true, repeat: 7, ease: "sine.inOut"', 0.2),
        R(a, "head", 0, 5, 0.3, 0.3),
        drift(sc + "-ff", D), twinkle(sc + "-st", D), sway(sc + "-t1", 1000, 1420, 2, 2.0, 4), sway(sc + "-t2", -60, 1420, 2, 2.3, 3, 0.4),
        # layar: dua wajah tertawa
        SET(f"#{sc}-ui", "opacity: 1", P1), SET(f"#{sc}-park", "opacity: 0", P1),
        CAM(sc, cam(540, 1500, 1.06, 540, 1500), cam(540, 1500, 1.0, 540, 1500), P2 - P1, P1, "sine.out"),
        R(v, "head", 0, -6, 0.3, P1 + 0.1), R(v, "head", -6, 4, 0.5, P1 + 1.1),
        R(v, "armR", 0, -150, 0.3, 3.55), R(v, "armR", -150, -128, 0.14, 3.85), R(v, "armR", -128, -150, 0.14, 3.99), R(v, "armR", -150, -128, 0.14, 4.13),
        FT(f"#{sc}-thumb", "y: 300", 'y: 0, duration: 0.35, ease: "power2.out"', 3.9),
        FT(f"#{sc}-red", f'scale: 1, svgOrigin: "540 {PY+1130}"', f'scale: 0.86, svgOrigin: "540 {PY+1130}", duration: 0.1, yoyo: true, repeat: 1', 4.3),
        SET(f"#{sc}-end", "opacity: 1", 4.45),
        FT(f"#{sc}-thumb", "y: 0", 'y: 320, duration: 0.3, ease: "power2.in"', 4.55),
    ] + laughs(a, [0.25, 0.8, 1.35, 1.8]) + laughs(v, [P1, P1 + 0.45, P1 + 0.9, P1 + 1.35]) + talk(v, [3.45, 3.6, 3.75, 3.9], rest="smile", eyes="happy") \
      + laughs(pv, [P1 + 0.2, P1 + 0.7, P1 + 1.2]) + [f'faceSet(tl, "{pv}", 3.6, "happy", "smile", false);'] + [
        # bangku sepi
        SET(f"#{sc}-ui", "opacity: 0", P2), SET(f"#{sc}-park", "opacity: 1", P2),
        CAM(sc, cam(560, 1380, 0.96, 540, 1360), cam(500, 1330, 1.16, 540, 1340), D - P2, P2, "sine.inOut"),
        f'faceSet(tl, "{a}", {P2}, "open", "soft", false);', SET(f"#{a}-eyeballs", "y: 6", P2), SET(f"#{a}-head", f'rotation: 0, svgOrigin: "{PV["head"]}"', P2),
        f'faceSet(tl, "{a}", {P2+0.45:.2f}, "open", "flat", true);',
        SET(f"#{a}-hph", "opacity: 0", 5.75),
        FT(f"#{sc}-bph", "opacity: 1, x: -150, y: -30", 'opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out"', 5.75),
        R(a, "armR", 32, 6, 0.45, 5.75), R(a, "armL", -26, 0, 0.45, 5.75),
        FT(f"#{sc}-blue", "opacity: 0.22", "opacity: 0, duration: 0.4", 5.75),
        FT(f"#{a}-eyeballs", "y: 6", 'x: 7, y: 2, duration: 0.5', 6.5), R(a, "head", 0, 6, 0.6, 6.5),
        FT(f"#{a}-wet", "opacity: 0", "opacity: 0.8, duration: 0.6", 6.9),
        f'blink(tl, "{a}", 7.5);',
    ] + city_js(sc, lts, D) + fj + sub_js(sc + "-sub", w, LAYOUT["c1"], D)
    write("k1", body, js)
    SC.append(("k1", D, "c1", O))

# =====================================================================
# ADEGAN 2 — layar terbelah: warung 07.00 (kiri) | kos dia 02.00 (kanan) -> chat -> terbelah lagi
# =====================================================================
def scene2():
    sc, D, O = "s2", 11.2, 0.35
    a, b, m = "s2a", "s2b", "s2m"
    w = mkwords(O, VO["c2"])
    B1, B2 = 5.6, 8.8
    bowl = (f'<path d="M80,1548 Q140,1612 200,1548Z" fill="#f3ece0" /><ellipse cx="140" cy="1548" rx="60" ry="12" fill="#f6eedc" />'
            f'<ellipse cx="140" cy="1546" rx="50" ry="8" fill="#f2e2b0" /><circle cx="126" cy="1544" r="5" fill="#7da35a" /><circle cx="150" cy="1546" r="4" fill="#c25b3f" />')
    left = f'''<g id="{sc}-L">
  <rect x="-300" y="-400" width="1000" height="2720" fill="#f6dcae" />
  <rect x="-300" y="1500" width="1000" height="900" fill="#d9b98a" />
  <rect x="20" y="900" width="500" height="64" rx="8" fill="#c25b3f" /><text x="270" y="944" text-anchor="middle" font-family="Poppins" font-size="32" font-weight="800" fill="#fff4e0" letter-spacing="3">BUBUR AYAM</text>
  <rect x="30" y="1010" width="280" height="250" fill="#bfe3f2" /><circle id="{sc}-sun" cx="250" cy="1070" r="34" fill="#fff4c8" />
  <rect x="30" y="1180" width="280" height="80" fill="#e8d9b8" /><rect x="60" y="1120" width="60" height="70" fill="#d7b48a" /><rect x="190" y="1100" width="80" height="90" fill="#cfa27a" />
  <rect x="30" y="1010" width="280" height="250" fill="none" stroke="#8a5a3a" stroke-width="12" />
  {clock2(sc + "-ck", 440, 1080, 46, 7, 0)}
  <rect x="350" y="1180" width="190" height="14" fill="#8a5a3a" /><rect x="370" y="1140" width="34" height="40" rx="6" fill="#e9c46a" /><rect x="414" y="1146" width="30" height="34" rx="6" fill="#7da35a" /><rect x="454" y="1136" width="36" height="44" rx="6" fill="#c25b3f" />
  {place2(m, CREW, 520, 1840, 0.9)}
  {place2(a, ARSYA, 250, 1830, 0.95, extra=PHONE_HAND.format(p=a))}
  <rect x="-60" y="1560" width="640" height="30" rx="6" fill="#a8764c" /><rect x="-40" y="1590" width="600" height="400" fill="#b5835a" />
  {bowl}{steam(sc, "bb", 140, 1530, 2)}
  <g><rect x="380" y="1490" width="44" height="66" rx="6" fill="#f4e9d6" opacity="0.85" /><rect x="384" y="1508" width="36" height="44" rx="4" fill="#c27a3a" /></g>
  {steam(sc, "tt", 402, 1484, 1)}
  </g>'''
    right = f'''<g id="{sc}-R">
  <defs>
    <radialGradient id="{sc}-rl" cx="1010" cy="1430" r="420" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffcf7a" stop-opacity="0.55" /><stop offset="1" stop-color="#ffcf7a" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-bg"><stop offset="0" stop-color="#9fc0ff" stop-opacity="0.9" /><stop offset="1" stop-color="#9fc0ff" stop-opacity="0" /></radialGradient>
  </defs>
  <rect x="380" y="-400" width="1100" height="2720" fill="#1b2140" />
  <rect x="760" y="990" width="260" height="250" fill="#0c1230" />{dots(sc + "-st", 14, 770, 1010, 1000, 1230, 4, r=(1.5, 2.6))}
  <circle cx="950" cy="1050" r="26" fill="#fff3cf" /><circle cx="962" cy="1042" r="24" fill="#0c1230" />
  <rect x="760" y="990" width="260" height="250" fill="none" stroke="#2c3442" stroke-width="12" />
  <rect x="580" y="1150" width="130" height="56" rx="8" fill="#0c0d12" /><text x="645" y="1190" text-anchor="middle" font-family="Poppins" font-size="30" font-weight="600" fill="#ff9f6b">02<tspan id="{sc}-colon">.</tspan>00</text>
  <rect x="560" y="1360" width="560" height="160" rx="20" fill="#3a2f48" />
  {place2(b, CEWEK, 800, 1830, 0.95, extra=PHONE_HAND.format(p=b))}
  <ellipse id="{sc}-rb" cx="800" cy="1290" rx="170" ry="210" fill="url(#{sc}-bg)" opacity="0.4" />
  <path d="M560,1600 Q700,1560 840,1590 Q980,1620 1100,1580 L1100,2000 L560,2000Z" fill="#5c4f7a" /><path d="M560,1600 Q700,1560 840,1590 Q980,1620 1100,1580" fill="none" stroke="#7a6a9c" stroke-width="10" />
  <rect x="980" y="1470" width="110" height="200" fill="#2a2236" />
  <g><rect x="1012" y="1400" width="10" height="70" fill="#1a141a" /><path id="{sc}-shade" d="M986,1400 L1048,1400 L1036,1350 L998,1350Z" fill="#f3d79a" /></g>
  <rect id="{sc}-rlg" x="380" y="-400" width="1100" height="2720" fill="url(#{sc}-rl)" />
  <rect id="{sc}-dark" x="380" y="-400" width="1100" height="2720" fill="#03040a" opacity="0" />
  </g>'''
    split = f'''<g id="{sc}-split">
  <defs><clipPath id="{sc}-cl"><rect x="0" y="0" width="537" height="1920" /></clipPath><clipPath id="{sc}-cr"><rect x="543" y="0" width="537" height="1920" /></clipPath></defs>
  <g clip-path="url(#{sc}-cl)"><g id="{sc}-Lc">{left}</g></g>
  <g clip-path="url(#{sc}-cr)"><g id="{sc}-Rc">{right}</g></g>
  <rect x="537" y="0" width="6" height="1920" fill="#fff6e8" />
  <g><rect x="150" y="975" width="240" height="46" rx="23" fill="#1d1a1f" opacity="0.55" /><text x="270" y="1007" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="600" fill="#fff6e8" letter-spacing="2">07.00 · DI SINI</text></g>
  <g><rect x="690" y="975" width="240" height="46" rx="23" fill="#000" opacity="0.5" /><text x="810" y="1007" text-anchor="middle" font-family="Poppins" font-size="22" font-weight="600" fill="#fff6e8" letter-spacing="2">02.00 · DI SANA</text></g>
  </g>'''
    PX, PY, PW, PH = 170, 930, 740, 1300
    inner = f'''<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#efe9df" />
      <rect x="{PX}" y="{PY}" width="{PW}" height="168" fill="#2f6f58" />
      <circle cx="{PX+100}" cy="{PY+100}" r="40" fill="#c25b3f" /><text x="{PX+100}" y="{PY+114}" text-anchor="middle" font-family="Poppins" font-size="36" font-weight="700" fill="#fff">N</text>
      <text x="{PX+160}" y="{PY+96}" font-family="Poppins" font-size="34" font-weight="700" fill="#fff">Nayla</text>
      <text x="{PX+160}" y="{PY+132}" font-family="Poppins" font-size="22" font-weight="500" fill="#cfe9dd">terakhir dilihat 02.01</text>
      <rect x="{PX+40}" y="{PY+200}" width="310" height="150" rx="26" fill="#fff3d6" /><circle cx="{PX+100}" cy="{PY+275}" r="30" fill="#f2b84e" />
      <text x="{PX+150}" y="{PY+282}" font-family="Poppins" font-size="54" font-weight="800" fill="#3a2a25">07.00</text>
      <text x="{PX+150}" y="{PY+322}" font-family="Poppins" font-size="21" font-weight="600" fill="#8a6a4a">kamu · pagi</text>
      <rect x="{PX+390}" y="{PY+200}" width="310" height="150" rx="26" fill="#1f2547" /><circle cx="{PX+450}" cy="{PY+275}" r="26" fill="#fff3cf" /><circle cx="{PX+462}" cy="{PY+266}" r="24" fill="#1f2547" />
      <text x="{PX+500}" y="{PY+282}" font-family="Poppins" font-size="54" font-weight="800" fill="#fff">02.00</text>
      <text x="{PX+500}" y="{PY+322}" font-family="Poppins" font-size="21" font-weight="600" fill="#aab3d6">dia · dini hari</text>
      {bubble(sc + "-m1", PX + PW - 40, PY + 420, "selamat tidur ya", fill="#d6f5c9", right=True, tm="07.01")}
      <g id="{sc}-typ" opacity="0"><rect x="{PX+40}" y="{PY+530}" width="120" height="70" rx="24" fill="#fff" />
        <circle class="{sc}-td" cx="{PX+74}" cy="{PY+565}" r="8" fill="#9aa0ad" /><circle class="{sc}-td" cx="{PX+100}" cy="{PY+565}" r="8" fill="#9aa0ad" /><circle class="{sc}-td" cx="{PX+126}" cy="{PY+565}" r="8" fill="#9aa0ad" /></g>
      {bubble(sc + "-m2", PX + 40, PY + 530, "selamat pagi", tm="02.01")}'''
    ui = f'''<g id="{sc}-ui" opacity="0"><rect x="-400" y="-400" width="1880" height="2720" fill="#11141d" />{phone_shell(sc, PX, PY, PW, PH, inner)}</g>'''
    fh, fj = frame_common(sc, D, "WARUNG 07.00 · KOS DIA 02.00")
    body = svg_open(sc) + split + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c2"])
    js = rig(a, b, m) + [
        SET(f"#{a}-armR", f'rotation: 32, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{a}-armL", f'rotation: -26, svgOrigin: "{PV["armL"]}"', 0),
        SET(f"#{b}-armR", f'rotation: 32, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{b}-armL", f'rotation: -26, svgOrigin: "{PV["armL"]}"', 0),
        SET(f"#{m}-flip", f'scaleX: -1, svgOrigin: "{PV["flip"]}"', 0),
        f'faceSet(tl, "{a}", 0, "open", "soft", false);', SET(f"#{a}-eyeballs", "x: 7, y: -5", 0), SET(f"#{a}-head", f'rotation: 6, svgOrigin: "{PV["head"]}"', 0),
        f'faceSet(tl, "{b}", 0, "open", "soft", false);', SET(f"#{b}-eyeballs", "y: 6", 0),
        camg(f"#{sc}-Lc", cam(270, 1400, 1.0, 270, 1400), cam(260, 1380, 1.06, 270, 1400), B1, 0),
        camg(f"#{sc}-Rc", cam(810, 1400, 1.0, 810, 1400), cam(810, 1380, 1.06, 810, 1400), B1, 0),
        steam_js(sc, "bb", D, 0.55), steam_js(sc, "tt", D, 0.45), twinkle(sc + "-st", D),
        tick_js(f"#{sc}-ck-sec", "440 1080", D),
        f'tl.fromTo("#{sc}-colon", {{ opacity: 1 }}, {{ opacity: 0.15, duration: 0.5, ease: "steps(1)", yoyo: true, repeat: {int(D/0.5)} }}, 0);',
        FT(f"#{sc}-sun", 'scale: 1, svgOrigin: "250 1070"', 'scale: 1.08, svgOrigin: "250 1070", duration: 1.4, yoyo: true, repeat: 7, ease: "sine.inOut"', 0),
        # dari jam warung ke HP
        FT(f"#{a}-eyeballs", "x: 7, y: -5", 'x: 0, y: 6, duration: 0.4', 1.5), R(a, "head", 6, -3, 0.5, 1.5),
        f'faceSet(tl, "{a}", 1.9, "open", "smile", false);',
        # dia mengantuk
        f'faceSet(tl, "{b}", 1.6, "closed", "talk", false);', f'faceSet(tl, "{b}", 2.3, "open", "soft", false);',
        f'blink(tl, "{b}", 3.4);', f'faceSet(tl, "{b}", 4.2, "closed", "soft", false);', f'faceSet(tl, "{b}", 4.7, "open", "smile", false);',
        R(b, "head", 0, -7, 0.8, 2.2), R(m, "head", 0, 5, 0.3, 0.8), R(m, "head", 5, -3, 0.4, 2.6),
        # chat
        SET(f"#{sc}-ui", "opacity: 1", B1), SET(f"#{sc}-split", "opacity: 0", B1),
        CAM(sc, cam(540, 1500, 1.05, 540, 1500), cam(540, 1500, 1.0, 540, 1500), B2 - B1, B1, "sine.out"),
        pop(f"#{sc}-m1", 6.0, PX + PW - 40, PY + 458),
        FT(f"#{sc}-typ", "opacity: 0", "opacity: 1, duration: 0.2", 6.6),
        f'gsap.utils.toArray("#root .{sc}-td").forEach((el, i) => {{ tl.fromTo(el, {{ y: 0 }}, {{ y: -8, duration: 0.2, yoyo: true, repeat: 3, ease: "sine.inOut" }}, 6.65 + i * 0.1); }});',
        SET(f"#{sc}-typ", "opacity: 0", 7.45),
        pop(f"#{sc}-m2", 7.45, PX + 40, PY + 568),
        # kembali terbelah: lampu dia padam, kamu tersenyum tipis
        SET(f"#{sc}-ui", "opacity: 0", B2), SET(f"#{sc}-split", "opacity: 1", B2),
        camg(f"#{sc}-Lc", cam(260, 1380, 1.12, 270, 1400), cam(250, 1340, 1.2, 270, 1400), D - B2, B2),
        camg(f"#{sc}-Rc", cam(810, 1380, 1.12, 810, 1400), cam(810, 1340, 1.2, 810, 1400), D - B2, B2),
        f'faceSet(tl, "{b}", {B2}, "closed", "smile", false);', R(b, "head", -7, -12, 0.6, B2),
        SET(f"#{b}-hph", "opacity: 0", 9.3),
        FT(f"#{sc}-rb", "opacity: 0.4", "opacity: 0, duration: 0.3", 9.3),
        FT(f"#{sc}-rlg", "opacity: 1", "opacity: 0.12, duration: 0.25", 9.6), FT(f"#{sc}-shade", "opacity: 1", "opacity: 0.25, duration: 0.25", 9.6),
        FT(f"#{sc}-dark", "opacity: 0", "opacity: 0.35, duration: 0.5", 9.6),
        f'faceSet(tl, "{a}", {B2}, "open", "soft", false);', f'faceSet(tl, "{a}", 9.9, "open", "smile", false);', f'blink(tl, "{a}", 10.3);',
    ] + talk(m, [0.6, 0.8, 1.0, 1.2, 2.8, 3.0, 3.2], rest="smile") + fj + sub_js(sc + "-sub", w, LAYOUT["c2"], D)
    write("k2", body, js)
    SC.append(("k2", D, "c2", O))

# =====================================================================
# ADEGAN 3 — halte sore hujan: pasangan sepayung lewat, tanganmu kosong -> saku -> foto dia
# =====================================================================
def umbrella(x, y, r, col):
    return (f'<path d="M{x-r},{y} Q{x-r},{y-r*0.9} {x},{y-r*0.95} Q{x+r},{y-r*0.9} {x+r},{y} Q{x+r*0.66},{y-18} {x+r*0.33},{y} Q{x},{y-18} {x-r*0.33},{y} Q{x-r*0.66},{y-18} {x-r},{y}Z" fill="{col}" />'
            f'<line x1="{x}" y1="{y-r*0.95:.0f}" x2="{x}" y2="{y-r*0.95-16:.0f}" stroke="#2a2a30" stroke-width="5" />')

def scene3():
    sc, D, O = "s3", 10.6, 0.35
    a, g1, g2, u1, u2 = "s3a", "s3g", "s3h", "s3u", "s3v"
    w = mkwords(O, VO["c3"])
    Z1, Z2 = 7.7, 8.9
    cty, lts = city(sc, -400, 1500, 1260, 120, 330, 7, prob=0.22, color="#6a6688", lit="#ffd27a")
    G1 = pal(CEWEK, skin="#e8b896", skin_d="#cf9d7c", hair="#2a1c1a", hair_hi="#3e2a26", top="#e9c46a", dark="#c9a44a", rim="#c9a44a", pants="#3a3346")
    G2 = pal(ARSYA, skin="#c98f6c", skin_d="#b07a58", hair="#1f1a1c", hair_hi="#3a3034", iris="#4a3426", top="#5b7fb8", dark="#4a6a9c", rim="#4a6a9c", pants="#2d3242", plain=True, style="short")
    cpl = (f'<g id="{sc}-cpl"><g transform="translate(-320 0)">'
           f'{umbrella(1440 - 1440 + 112, 1162, 150, "#c25b3f")}'
           f'{place2(g2, G2, 60, 1600, 0.74)}{place2(g1, G1, 160, 1604, 0.72)}'
           f'<line x1="112" y1="1162" x2="104" y2="1370" stroke="#2a2a30" stroke-width="5" /></g></g>')
    bus = (f'<g id="{sc}-bus"><rect x="0" y="1100" width="900" height="300" rx="26" fill="#2f6f58" /><rect x="0" y="1310" width="900" height="30" fill="#25594a" />'
           + "".join(f'<rect x="{40 + i*140}" y="1140" width="110" height="110" rx="10" fill="#cfe6f0" opacity="0.85" />' for i in range(6))
           + '<circle cx="170" cy="1400" r="42" fill="#1d1a1f" /><circle cx="730" cy="1400" r="42" fill="#1d1a1f" /><rect x="860" y="1300" width="40" height="30" fill="#ffd27a" /></g>')
    world = f'''<g id="{sc}-world">
  <defs><linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e5a173" /><stop offset="1" stop-color="#8d8bb0" /></linearGradient></defs>
  <rect x="-500" y="-400" width="2100" height="1800" fill="url(#{sc}-sky)" />
  {cty}
  <rect x="-500" y="1250" width="2100" height="190" fill="#4a4d5c" />
  {"".join(f'<rect x="{x}" y="1338" width="70" height="8" fill="#e6e1d6" opacity="0.7" />' for x in range(-460, 1600, 160))}
  <g transform="translate(1500 0)">{bus}</g>
  <rect x="-500" y="1430" width="2100" height="1000" fill="#8d8a96" /><rect x="-500" y="1430" width="2100" height="14" fill="#6e6b78" />
  {"".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="10" fill="#b3b9d2" opacity="0.5" />' for x, y, rx in [(120, 1760, 80), (760, 1700, 60), (1100, 1880, 90), (-200, 1660, 70)])}
  {dots(sc + "-sp", 10, 200, 900, 1410, 1440, 6, r=(4, 7), fill="#c9d4ee", op=0)}
  <rect x="160" y="1060" width="800" height="560" fill="#3a3e4e" opacity="0.35" />
  <rect x="190" y="1560" width="330" height="20" rx="6" fill="#6b4a32" /><rect x="205" y="1580" width="14" height="70" fill="#4f3624" /><rect x="490" y="1580" width="14" height="70" fill="#4f3624" />
  {cpl}
  <rect x="140" y="1020" width="22" height="820" fill="#2f3542" /><rect x="938" y="1020" width="22" height="820" fill="#2f3542" />
  <rect x="100" y="996" width="900" height="44" rx="6" fill="#2f3542" /><rect x="120" y="1040" width="860" height="8" fill="#ffd27a" opacity="0.85" />
  <rect x="800" y="1150" width="130" height="330" rx="8" fill="#f3e6d0" /><rect x="814" y="1166" width="102" height="200" fill="#c25b3f" /><circle cx="865" cy="1240" r="34" fill="#f2c14e" />
  {place2(u1, F_BAYU, -40, 1820, 0.92)}<g>{umbrella(-40, 1150, 140, "#5b7fb8")}<line x1="-40" y1="1150" x2="-40" y2="1300" stroke="#2a2a30" stroke-width="5" /></g>
  {place2(u2, F_SARI, 1120, 1820, 0.92)}<g>{umbrella(1120, 1150, 140, "#7da35a")}<line x1="1120" y1="1150" x2="1120" y2="1300" stroke="#2a2a30" stroke-width="5" /></g>
  {add_to_head(place2(a, ARSYA, 330, 1800, extra=pocket(a)), a, wet_eyes(a))}
  {rain(sc, -500, 1600, 860, 1900, 90, seed=12)}
  </g>'''
    PX, PY, PW, PH = 290, 960, 500, 1000
    scr = f'''<defs><linearGradient id="{sc}-ph" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6c7b4" /><stop offset="1" stop-color="#e79c8a" /></linearGradient></defs>
      <rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="url(#{sc}-ph)" />
      {place2("s3n", CEWEK, 540, PY + 480 + 896, 1.6)}
      <text x="540" y="{PY+170}" text-anchor="middle" font-family="Poppins" font-size="96" font-weight="700" fill="#fff">17.30</text>
      {dots(sc + "-dr", 16, PX + 30, PX + PW - 30, PY + 40, PY + 640, 13, r=(5, 9), fill="#ffffff", op=0.45)}'''
    lock = f'''<g id="{sc}-lock" opacity="0">
  <rect x="-400" y="-400" width="1880" height="2720" fill="#2b2d38" />
  {"".join(f'<path d="M-400,{y} L1480,{y + 40}" stroke="#33364a" stroke-width="10" />' for y in range(900, 2000, 60))}
  <g transform="rotate(-5 540 1400)">{phone_shell(sc, PX, PY, PW, PH, scr)}</g>
  <path d="M-400,1640 Q540,1690 1480,1640 L1480,2400 L-400,2400Z" fill="#343747" />
  <path d="M-400,1660 Q540,1710 1480,1660" fill="none" stroke="#c9a44a" stroke-width="4" stroke-dasharray="14 10" />
  </g>'''
    fh, fj = frame_common(sc, D, "HALTE BUS · 17.30")
    body = svg_open(sc) + world + lock + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c3"])
    js = rig(a, g1, g2, u1, u2, "s3n") + [
        f'faceSet(tl, "{a}", 0, "open", "soft", false);', SET(f"#{a}-eyeballs", "x: -6, y: 0", 0),
        f'faceSet(tl, "{u1}", 0, "open", "flat", false);', f'faceSet(tl, "{u2}", 0, "open", "soft", false);', SET(f"#{u2}-flip", f'scaleX: -1, svgOrigin: "{PV["flip"]}"', 0),
        SET(f"#{u1}-armR", f'rotation: -20, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{u2}-armR", f'rotation: -20, svgOrigin: "{PV["armR"]}"', 0),
        SET(f"#{g2}-armR", f'rotation: -22, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{g1}-armL", f'rotation: 22, svgOrigin: "{PV["armL"]}"', 0),
        f'faceSet(tl, "s3n", 0, "happy", "laugh", false);', SET("#s3n-head", f'rotation: -6, svgOrigin: "{PV["head"]}"', 0),
        rain_js(sc, D, 1040, 1100),
        CAM(sc, cam(380, 1400, 0.95, 540, 1360), cam(640, 1400, 1.02, 540, 1360), Z1, 0, "sine.inOut"),
        # pasangan sepayung lewat
        FT(f"#{sc}-cpl", "x: 0", f'x: 1700, duration: {Z1 - 3.6:.2f}, ease: "none"', 3.6),
        FT(f"#{a}-eyeballs", "x: -6, y: 0", 'x: 7, y: 0, duration: 2.8, ease: "sine.inOut"', 4.0), R(a, "head", 0, 6, 2.8, 4.0, "sine.inOut"),
        f'faceSet(tl, "{a}", 4.4, "open", "smile", false);', f'faceSet(tl, "{a}", 6.4, "open", "flat", true);',
        # bus lewat, cipratan
        FT(f"#{sc}-bus", "x: 0", 'x: -3400, duration: 2.1, ease: "none"', 5.6),
    ] + walk_js(g1, 3.6, Z1 - 3.6, step=0.6, amp=12, bob=3, arms=False) + walk_js(g2, 3.6, Z1 - 3.6, step=0.6, amp=12, bob=3, arms=False) + laughs(g1, [4.0, 4.9, 5.8, 6.7]) + laughs(g2, [4.3, 5.3, 6.3]) + [
        f'gsap.utils.toArray("#root .{sc}-sp").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0, y: 0 }}, {{ keyframes: [{{ opacity: 0.8, y: -40 - (i % 3) * 14, duration: 0.25, ease: "power2.out" }}, {{ opacity: 0, y: 0, duration: 0.3, ease: "power2.in" }}] }}, 6.3 + (i % 4) * 0.05); }});',
        # menunduk, tangan masuk saku
        FT(f"#{a}-eyeballs", "x: 7, y: 0", 'x: 0, y: 6, duration: 0.4', 7.1), R(a, "head", 6, -4, 0.5, 7.1),
        FT(f"#{a}-wet", "opacity: 0", "opacity: 0.85, duration: 0.5", 7.3),
        CAM(sc, cam(640, 1400, 1.02, 540, 1360), cam(430, 1500, 1.9, 540, 1300), Z2 - Z1, Z1, "power2.inOut"),
        R(a, "armR", 0, 7, 0.35, 8.05), FT(f"#{a}-pkt", "opacity: 0", "opacity: 1, duration: 0.2", 8.3),
        # foto dia di layar HP
        SET(f"#{sc}-lock", "opacity: 1", Z2), SET(f"#{sc}-world", "opacity: 0", Z2),
        CAM(sc, cam(540, 1360, 1.0, 540, 1360), cam(540, 1340, 1.07, 540, 1360), D - Z2, Z2, "sine.out"),
        f'gsap.utils.toArray("#root .{sc}-dr").forEach((el, i) => {{ tl.fromTo(el, {{ y: 0 }}, {{ y: 120 + (i % 4) * 30, duration: 1.6, ease: "power1.in" }}, {Z2} + (i % 5) * 0.06); }});',
    ] + city_js(sc, lts, D) + fj + sub_js(sc + "-sub", w, LAYOUT["c3"], D)
    write("k3", body, js)
    SC.append(("k3", D, "c3", O))

# =====================================================================
# ADEGAN 4 — balkon tengah malam: sinyal putus, HP diangkat ke langit, suaranya kembali
# =====================================================================
def scene4():
    sc, D, O = "s4", 11.8, 0.4
    a, f, c = "s4a", "s4f", "s4c"
    w = mkwords(O, VO["c4"])
    B1, B2 = 2.7, 7.2
    PX, PY, PW, PH = 170, 930, 740, 1300
    rr = random.Random(21)
    px = "".join(f'<rect class="{sc}-px" x="{rr.randrange(PX+60, PX+PW-140, 20)}" y="{rr.randrange(PY+260, PY+1000, 20)}" width="{rr.choice([40, 60, 80])}" height="{rr.choice([20, 40])}" fill="{rr.choice(["#c99a6a", "#e7c29a", "#4a2822", "#2c3866", "#f3cdb4"])}" opacity="0" />' for _ in range(26))
    feed = f'''<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#2a2440" />
      <rect x="{PX+430}" y="{PY+200}" width="230" height="280" fill="#0c1230" /><circle cx="{PX+600}" cy="{PY+260}" r="22" fill="#fff3cf" />
      {place2(f, CEWEK, 540, PY + 1480, 1.7)}
      {px}
      <rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#000" opacity="0.35" />
      <text x="{PX+60}" y="{PY+92}" font-family="Poppins" font-size="34" font-weight="700" fill="#fff">Nayla</text>
      <g transform="translate({PX+PW-140} {PY+96})"><rect x="0" y="-12" width="12" height="12" fill="#e5483f" /><rect x="18" y="-22" width="12" height="22" fill="#fff" opacity="0.3" /><rect x="36" y="-32" width="12" height="32" fill="#fff" opacity="0.3" /><rect x="54" y="-42" width="12" height="42" fill="#fff" opacity="0.3" /></g>
      <g><rect x="{PX+150}" y="{PY+560}" width="440" height="84" rx="42" fill="#000" opacity="0.55" />
        <path id="{sc}-spin" d="M{PX+215},{PY+584} a18,18 0 1,1 -18,18" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" />
        <text x="{PX+250}" y="{PY+612}" font-family="Poppins" font-size="27" font-weight="600" fill="#fff">menyambungkan ulang…</text></g>'''
    ui = f'<g id="{sc}-ui"><rect x="-400" y="-400" width="1880" height="2720" fill="#0d101a" />{phone_shell(sc, PX, PY, PW, PH, feed)}</g>'
    raise_ph = ('<g><rect x="74" y="-252" width="46" height="84" rx="8" fill="#15171f" /><rect id="{p}-scr" x="79" y="-246" width="36" height="70" rx="5" fill="#bfe0ff" /></g>')
    sky = f'''<defs><linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070b1f" /><stop offset="0.7" stop-color="#1c2452" /><stop offset="1" stop-color="#3a3466" /></linearGradient>
      <radialGradient id="{sc}-bg"><stop offset="0" stop-color="#9fc0ff" stop-opacity="0.9" /><stop offset="1" stop-color="#9fc0ff" stop-opacity="0" /></radialGradient></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sky)" />'''
    cl, cll = city(sc + "l", -400, 160, 1700, 300, 760, 5, prob=0.35, color="#0d1126")
    cr, crl = city(sc + "r", 900, 1500, 1700, 300, 760, 6, prob=0.35, color="#0d1126")
    bal = f'''<g id="{sc}-bal">
  {sky}
  {dots(sc + "-st", 70, -300, 1400, 700, 1500, 8, r=(1.6, 3.6))}
  <path d="M-200,1100 Q300,980 900,1120 Q1200,1180 1400,1100" fill="none" stroke="#c7d3ff" stroke-width="60" opacity="0.06" />
  {cl}{cr}
  <rect x="-400" y="1560" width="1880" height="900" fill="#262033" />
  {add_to_head(place2(a, ARSYA, 540, 1960, 1.15, hand_r=raise_ph.format(p=a)), a, wet_eyes(a))}
  <rect x="-400" y="1660" width="1880" height="26" rx="6" fill="#4a4258" />
  {"".join(f'<rect x="{x}" y="1686" width="14" height="300" fill="#4a4258" />' for x in range(-380, 1480, 60))}
  <g id="{sc}-sig" opacity="0"><rect x="700" y="990" width="140" height="80" rx="20" fill="#000" opacity="0.5" />
    {"".join(f'<rect id="{sc}-bar{i}" x="{724 + i*24}" y="{1052 - 10 - i*10}" width="16" height="{10 + i*10}" fill="#fff" opacity="0.25" />' for i in range(4))}</g>
  {dots(sc + "-lf", 8, -100, 1100, 1000, 1600, 17, r=(4, 6), fill="#c7d3ff", op=0.45)}
  </g>'''
    close = f'''<g id="{sc}-close" opacity="0">
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sky)" />
  {dots(sc + "-st2", 40, -300, 1400, 700, 1300, 15, r=(1.6, 3.4))}
  {add_to_head(face_close(sc, c), c, wet_eyes(c))}
  <ellipse id="{sc}-blue" cx="540" cy="1330" rx="260" ry="320" fill="url(#{sc}-bg)" opacity="0.25" />
  {bubble(sc + "-v1", 215, 1000, "ha… lo?", fill="#fff", fs=28)}
  {bubble(sc + "-v2", 870, 1080, "…kamu dengar?", fill="#fff", fs=28, right=True)}
  {bubble(sc + "-v3", 205, 1170, "…kangen.", fill="#ffe7b0", fs=28)}
  </g>'''
    fh, fj = frame_common(sc, D, "BALKON KOS · 23.30")
    body = svg_open(sc) + bal + close + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c4"])
    js = rig(f, a, c) + [
        f'faceSet(tl, "{f}", 0, "open", "talk", false);',
        CAM(sc, cam(540, 1500, 1.0, 540, 1500), cam(540, 1520, 1.05, 540, 1500), B1, 0, "sine.inOut"),
        f'tl.fromTo("#{sc}-spin", {{ rotation: 0, svgOrigin: "{PX+215} {PY+602}" }}, {{ rotation: 720, svgOrigin: "{PX+215} {PY+602}", duration: {B1}, ease: "none" }}, 0);',
        f'gsap.utils.toArray("#root .{sc}-px").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0 }}, {{ opacity: 0.95, duration: 0.05, ease: "steps(1)", yoyo: true, repeat: 3, repeatDelay: 0.12 }}, 0.3 + (i % 9) * 0.2); }});',
        # balkon
        SET(f"#{sc}-ui", "opacity: 0", B1),
        CAM(sc, cam(540, 1360, 1.0, 540, 1400), cam(580, 1180, 1.04, 540, 1340), B2 - B1, B1, "sine.inOut"),
        f'faceSet(tl, "{a}", {B1}, "open", "flat", true);', SET(f"#{a}-eyeballs", "x: 4, y: -6", B1), SET(f"#{a}-head", f'rotation: -5, svgOrigin: "{PV["head"]}"', B1),
        R(a, "armR", 0, -150, 0.8, 3.1, "power2.out"), R(a, "armR", -150, -168, 0.5, 4.0, "sine.inOut"),
        FT(f"#{sc}-sig", "opacity: 0", "opacity: 1, duration: 0.3", 3.9),
        FT(f"#{sc}-bar0", "opacity: 0.25", "opacity: 1, fill: '#ffd27a', duration: 0.15", 4.85),
        FT(f"#{sc}-bar1", "opacity: 0.25", "opacity: 1, fill: '#ffd27a', duration: 0.15", 5.6),
        FT(f"#{sc}-sig", 'scale: 1, svgOrigin: "770 1030"', 'scale: 1.12, svgOrigin: "770 1030", duration: 0.15, yoyo: true, repeat: 1', 4.85),
        f'faceSet(tl, "{a}", 5.0, "open", "soft", false);', f'faceSet(tl, "{a}", 5.8, "open", "smile", false);',
        FT(f"#{a}-wet", "opacity: 0", "opacity: 0.9, duration: 0.5", 6.0),
        twinkle(sc + "-st", D, 0.2), drift(sc + "-lf", D, 60, -30),
        # wajah dekat: suaranya kembali
        SET(f"#{sc}-bal", "opacity: 0", B2), SET(f"#{sc}-close", "opacity: 1", B2),
        SET(f"#{c}-armR", f'rotation: 32, svgOrigin: "{PV["armR"]}"', B2), SET(f"#{c}-armL", f'rotation: -26, svgOrigin: "{PV["armL"]}"', B2),
        CAM(sc, cam(540, 1250, 1.25, 540, 1300), cam(540, 1240, 1.42, 540, 1300), D - B2, B2, "sine.inOut"),
        f'faceSet(tl, "{c}", {B2}, "open", "smile", false);', SET(f"#{c}-eyeballs", "y: 5", B2), SET(f"#{c}-wet", "opacity: 1", B2),
        pop(f"#{sc}-v1", 7.5, 255, 1038), FT(f"#{sc}-v1", "opacity: 1", "opacity: 0, duration: 0.3", 8.9),
        pop(f"#{sc}-v2", 8.3, 820, 1118), FT(f"#{sc}-v2", "opacity: 1", "opacity: 0, duration: 0.3", 9.8),
        pop(f"#{sc}-v3", 9.3, 245, 1208),
        f'faceSet(tl, "{c}", 9.4, "happy", "smile", false);',
        FT(f"#{c}-tear", "opacity: 0, y: 0", 'keyframes: [{ opacity: 1, duration: 0.3 }, { y: 26, duration: 1.2, ease: "sine.in" }, { opacity: 0, duration: 0.4 }]', 9.7),
        FT(f"#{sc}-blue", "opacity: 0.25", 'opacity: 0.36, duration: 0.5, yoyo: true, repeat: 3, ease: "sine.inOut"', B2),
        breathe(c, 1.2, 2, 8.0, 1.02),
        twinkle(sc + "-st2", D, 0.2),
    ] + city_js(sc + "l", cll, D) + city_js(sc + "r", crl, D, seed=4) + fj + sub_js(sc + "-sub", w, LAYOUT["c4"], D)
    write("k4", body, js)
    SC.append(("k4", D, "c4", O))

# =====================================================================
# ADEGAN 5 — stasiun pagi: papan jadwal, koper + kopi, tiket dengan tanggal dilingkari
# =====================================================================
def scene5():
    sc, D, O = "s5", 10.4, 0.35
    a, wk = "s5a", "s5w"
    w = mkwords(O, VO["c5"])
    B1, B2 = 3.1, 6.7
    rows = [("06.15", "YOGYAKARTA", "2"), ("06.40", "SURABAYA", "4"), ("07.05", "BANDUNG", "1")]
    board = ('<rect x="110" y="900" width="760" height="300" rx="14" fill="#15161c" /><rect x="110" y="900" width="760" height="64" rx="14" fill="#23242c" />'
             '<text x="140" y="944" font-family="Poppins" font-size="28" font-weight="700" fill="#ffb347" letter-spacing="4">BERANGKAT</text>'
             '<text x="840" y="944" text-anchor="end" font-family="Poppins" font-size="24" font-weight="600" fill="#ffb347" letter-spacing="3">JALUR</text>')
    for i, (t, dst, j) in enumerate(rows):
        y = 1010 + i * 64
        board += (f'<g id="{sc}-r{i}"><rect x="130" y="{y-36}" width="720" height="52" rx="6" fill="#1d1e26" />'
                  f'<text x="150" y="{y}" font-family="Poppins" font-size="30" font-weight="600" fill="#ffd27a">{t}</text>'
                  f'<text x="300" y="{y}" font-family="Poppins" font-size="30" font-weight="600" fill="#ffd27a" letter-spacing="2">{dst}</text>'
                  f'<text x="830" y="{y}" text-anchor="end" font-family="Poppins" font-size="30" font-weight="700" fill="#ffd27a">{j}</text></g>')
    rays = "".join(f'<path class="{sc}-ray" d="M{x0},880 L{x0+110},880 L{x0-240},1900 L{x0-420},1900Z" fill="#fff6d8" opacity="0.08" />' for x0 in (420, 640, 900, 1140))
    case = ('<g><rect x="520" y="1660" width="130" height="180" rx="18" fill="#c25b3f" /><rect x="520" y="1720" width="130" height="12" fill="#a24a33" />'
            '<rect x="560" y="1620" width="50" height="14" rx="6" fill="#2a2a30" /><rect x="566" y="1630" width="8" height="32" fill="#2a2a30" /><rect x="596" y="1630" width="8" height="32" fill="#2a2a30" />'
            '<circle cx="540" cy="1846" r="9" fill="#2a2a30" /><circle cx="630" cy="1846" r="9" fill="#2a2a30" /></g>')
    world = f'''<g id="{sc}-world">
  <rect x="-400" y="-400" width="1880" height="2720" fill="#efe3cc" />
  <rect x="-400" y="860" width="1880" height="180" fill="#cfe6f0" />
  {"".join(f'<path d="M{x},860 L{x+120},1040" stroke="#7a8696" stroke-width="8" /><path d="M{x+120},860 L{x},1040" stroke="#7a8696" stroke-width="5" opacity="0.6" />' for x in range(-400, 1500, 240))}
  <rect x="-400" y="1030" width="1880" height="16" fill="#6a7686" />
  {board}
  <line x1="990" y1="1040" x2="990" y2="1090" stroke="#3a3a44" stroke-width="6" />
  {clock2(sc + "-ck", 990, 1150, 56, 6, 0, face_c="#fbf7ee", rim="#2a2a30")}
  <g><rect x="700" y="1380" width="900" height="280" rx="30" fill="#e7e3da" /><rect x="700" y="1530" width="900" height="26" fill="#c25b3f" />
    {"".join(f'<rect x="{x}" y="1420" width="110" height="80" rx="10" fill="#9fc8e8" />' for x in (760, 900, 1180, 1320))}
    <rect x="1040" y="1400" width="100" height="250" rx="8" fill="#3a3e4e" /></g>
  <rect x="-400" y="1650" width="1880" height="900" fill="#cfc6b6" /><rect x="-400" y="1660" width="1880" height="14" fill="#f2c14e" />
  <g id="{sc}-wkg">{place2(wk, F_RINA, -120, 1640, 0.62)}</g>
  {place2(a, ARSYA, 380, 1860, 0.92, extra=PHONE_HAND.format(p=a))}
  {case}{cup(585, 1620, fill="#f3ece0", tea="#6b4a32")}{steam(sc, "cf", 585, 1580, 2)}
  {rays}
  </g>'''
    PX, PY, PW, PH = 170, 930, 740, 1300
    inner = f'''<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#f2eee6" />
      <text x="{PX+60}" y="{PY+110}" font-family="Poppins" font-size="38" font-weight="800" fill="#1d1a1f">Tiket Saya</text>
      <rect x="{PX+40}" y="{PY+160}" width="{PW-80}" height="760" rx="30" fill="#fff" />
      <rect x="{PX+40}" y="{PY+160}" width="{PW-80}" height="110" rx="30" fill="#2f6f58" /><rect x="{PX+40}" y="{PY+230}" width="{PW-80}" height="40" fill="#2f6f58" />
      <text x="{PX+80}" y="{PY+230}" font-family="Poppins" font-size="30" font-weight="700" fill="#fff" letter-spacing="3">E-TIKET · KERETA</text>
      <text x="{PX+80}" y="{PY+340}" font-family="Poppins" font-size="22" font-weight="600" fill="#8a8f9c">TUJUAN</text>
      <text x="{PX+80}" y="{PY+390}" font-family="Poppins" font-size="40" font-weight="800" fill="#1d1a1f">Kota Dia</text>
      <text x="{PX+80}" y="{PY+480}" font-family="Poppins" font-size="22" font-weight="600" fill="#8a8f9c">TANGGAL KETEMU</text>
      <text x="{PX+110}" y="{PY+590}" font-family="Poppins" font-size="84" font-weight="800" fill="#1d1a1f">14 DES</text>
      <path id="{sc}-ring" d="M{PX+90},{PY+560} C{PX+90},{PY+470} {PX+470},{PY+470} {PX+470},{PY+555} C{PX+470},{PY+640} {PX+80},{PY+640} {PX+96},{PY+548}" fill="none" stroke="#f2b84e" stroke-width="9" stroke-linecap="round" stroke-dasharray="1100" stroke-dashoffset="1100" />
      <text x="{PX+80}" y="{PY+700}" font-family="Poppins" font-size="26" font-weight="600" fill="#5a5f6c">06.15 · Kursi 7A · 1 penumpang</text>
      <path d="M{PX+40},{PY+750} L{PX+PW-40},{PY+750}" stroke="#d6d2c8" stroke-width="3" stroke-dasharray="12 10" />
      {"".join(f'<rect x="{PX + 80 + k*14}" y="{PY+790}" width="{[4, 8, 3, 6][k % 4]}" height="90" fill="#1d1a1f" />' for k in range(40))}'''
    ui = f'<g id="{sc}-ui" opacity="0"><rect x="-400" y="-400" width="1880" height="2720" fill="#e6dccb" />{phone_shell(sc, PX, PY, PW, PH, inner)}</g>'
    fh, fj = frame_common(sc, D, "STASIUN · 06.00")
    body = svg_open(sc) + world + ui + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c5"])
    flip = lambda i, t: FT(f"#{sc}-r{i}", f'scaleY: 1, svgOrigin: "490 {1000 + i*64}"', f'keyframes: [{{ scaleY: 0.05, duration: 0.09 }}, {{ scaleY: 1, duration: 0.12 }}], svgOrigin: "490 {1000 + i*64}"', t)
    js = rig(a, wk) + [
        SET(f"#{a}-armR", f'rotation: 32, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{a}-armL", f'rotation: -26, svgOrigin: "{PV["armL"]}"', 0),
        f'faceSet(tl, "{a}", 0, "open", "soft", false);', SET(f"#{a}-eyeballs", "x: 4, y: -6", 0), SET(f"#{a}-head", f'rotation: -3, svgOrigin: "{PV["head"]}"', 0),
        f'faceSet(tl, "{wk}", 0, "open", "smile", false);',
        CAM(sc, cam(540, 1080, 1.0, 540, 1250), cam(470, 1440, 1.08, 540, 1350), B1, 0, "sine.inOut"),
        tick_js(f"#{sc}-ck-sec", "990 1150", D), steam_js(sc, "cf", D, 0.5),
        f'gsap.utils.toArray("#root .{sc}-ray").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0.08 }}, {{ opacity: 0.17, duration: 1.8 + i * 0.3, ease: "sine.inOut", yoyo: true, repeat: 4 }}, i * 0.25); }});',
        flip(0, 0.6), flip(1, 0.75), flip(2, 0.9),
        FT(f"#{sc}-wkg", "x: 0", f'x: 1400, duration: {D}, ease: "none"', 0),
        FT(f"#{a}-eyeballs", "x: 4, y: -6", 'x: 0, y: 6, duration: 0.4', 2.4), R(a, "head", -3, 0, 0.4, 2.4),
        # tiket
        SET(f"#{sc}-ui", "opacity: 1", B1), SET(f"#{sc}-world", "opacity: 0", B1),
        CAM(sc, cam(540, 1500, 1.06, 540, 1500), cam(540, 1480, 1.12, 540, 1500), B2 - B1, B1, "sine.out"),
        FT(f"#{sc}-ring", "strokeDashoffset: 1100", 'strokeDashoffset: 0, duration: 0.8, ease: "power2.inOut"', 4.75),
        # senyum lebar pertama
        SET(f"#{sc}-ui", "opacity: 0", B2), SET(f"#{sc}-world", "opacity: 1", B2),
        CAM(sc, cam(460, 1400, 1.0, 540, 1400), cam(430, 1300, 1.3, 540, 1400), D - B2, B2, "sine.inOut"),
        f'faceSet(tl, "{a}", {B2}, "open", "smile", false);', SET(f"#{a}-eyeballs", "x: 0, y: 6", B2),
        f'faceSet(tl, "{a}", {B2+0.5:.2f}, "happy", "laugh", false);',
        FT(f"#{a}-eyeballs", "x: 0, y: 6", 'x: 3, y: -4, duration: 0.4', B2 + 0.4), R(a, "head", 0, 5, 0.5, B2 + 0.4),
        FT(f"#{a}-body", "y: 0", 'y: -8, duration: 0.18, yoyo: true, repeat: 3, ease: "sine.inOut"', B2 + 0.6),
        flip(0, 7.6), flip(1, 7.75), flip(2, 7.9),
        f'faceSet(tl, "{a}", 8.9, "happy", "smile", false);',
    ] + walk_js(wk, 0, D, step=0.6, amp=12, bob=3) + fj + sub_js(sc + "-sub", w, LAYOUT["c5"], D)
    write("k5", body, js)
    SC.append(("k5", D, "c5", O))

# =====================================================================
# ADEGAN 6 — bandara siang: pintu kedatangan terbuka, berlari, pelukan panjang
# =====================================================================
def scene6():
    sc, D, O = "s6", 20.2, 0.35
    a, b, d = "s6a", "s6b", "s6d"
    w = mkwords(O, VO["c6"])
    case_h = ('<g id="{p}-case"><path d="M98,-262 L112,-212" stroke="#2a2a30" stroke-width="6" />'
              '<rect x="86" y="-214" width="104" height="190" rx="16" fill="#5b7fb8" /><rect x="86" y="-150" width="104" height="10" fill="#4a6a9c" />'
              '<circle cx="102" cy="-16" r="9" fill="#2a2a30" /><circle cx="174" cy="-16" r="9" fill="#2a2a30" /></g>')
    sign = ('<g><rect x="-110" y="-400" width="220" height="120" rx="8" fill="#fff" stroke="#c25b3f" stroke-width="6" />'
            '<text x="0" y="-350" text-anchor="middle" font-family="Poppins" font-size="26" font-weight="800" fill="#c25b3f">SELAMAT</text>'
            '<text x="0" y="-312" text-anchor="middle" font-family="Poppins" font-size="26" font-weight="800" fill="#c25b3f">DATANG</text></g>')
    fx, fy, fs = 620, 1830, 0.95
    world = f'''
  <defs>
    <linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fcdf0" /><stop offset="1" stop-color="#d8eef8" /></linearGradient>
    <radialGradient id="{sc}-warm" cx="560" cy="1380" r="900" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.45" /><stop offset="1" stop-color="#ffd98a" stop-opacity="0" /></radialGradient>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#e4ebef" />
  <rect x="-400" y="880" width="1880" height="430" fill="url(#{sc}-sky)" />
  <g id="{sc}-cl1"><ellipse cx="200" cy="980" rx="110" ry="30" fill="#fff" opacity="0.85" /><ellipse cx="260" cy="960" rx="70" ry="30" fill="#fff" opacity="0.85" /></g>
  <g id="{sc}-cl2"><ellipse cx="900" cy="1040" rx="130" ry="32" fill="#fff" opacity="0.8" /></g>
  <g id="{sc}-pl"><path d="M-40,1010 L60,1000 L84,986 L96,990 L84,1004 L120,1002 L128,1010 L84,1016 L62,1030 L50,1028 L60,1016 L-40,1018Z" fill="#fff" /></g>
  <rect x="-400" y="1230" width="1880" height="80" fill="#a9c7d6" /><path d="M1000,1230 L1060,1120 L1100,1120 L1080,1230Z" fill="#e9eef2" /><path d="M1040,1150 L1080,1150 L1070,1180 L1030,1180Z" fill="#c25b3f" />
  {"".join(f'<rect x="{x}" y="880" width="20" height="430" fill="#b8c4cc" />' for x in range(-380, 1480, 220))}
  <rect x="-400" y="1300" width="1880" height="300" fill="#dde4e8" />
  <rect x="310" y="1320" width="460" height="62" rx="10" fill="#2f6f58" /><text x="540" y="1362" text-anchor="middle" font-family="Poppins" font-size="30" font-weight="800" fill="#fff" letter-spacing="4">KEDATANGAN</text>
  <rect x="350" y="1400" width="380" height="250" fill="#8fa3ae" />
  <rect x="366" y="1410" width="348" height="240" fill="#f4f1ea" opacity="0.9" />
  <rect x="-400" y="1600" width="1880" height="1000" fill="#ece6da" />
  {"".join(f'<path d="M-400,{y} L1480,{y}" stroke="#ddd5c6" stroke-width="3" />' for y in range(1680, 2000, 70))}
  <g id="{sc}-dl"><rect x="366" y="1410" width="174" height="240" fill="#d3e3ea" opacity="0.95" /><rect x="530" y="1410" width="10" height="240" fill="#8fa3ae" /></g>
  <g id="{sc}-dr"><rect x="540" y="1410" width="174" height="240" fill="#d3e3ea" opacity="0.95" /><rect x="540" y="1410" width="10" height="240" fill="#8fa3ae" /></g>
  {add_to_head(place2(b, CEWEK, fx, fy, fs, hand_r=case_h.format(p=b), extra_attr='opacity="0"'), b, wet_eyes(b))}
  <g id="{sc}-fcase" opacity="0"><g transform="translate({fx} {fy}) scale({fs})"><rect x="86" y="-214" width="104" height="190" rx="16" fill="#5b7fb8" /><rect x="86" y="-150" width="104" height="10" fill="#4a6a9c" /></g></g>
  {place2(d, F_DIMAS, 960, 1840, 0.9, extra=sign)}
  {add_to_head(place2(a, ARSYA, 300, 1850, extra=PHONE_HAND.format(p=a) + pocket(a)), a, wet_eyes(a))}
  {dots(sc + "-sp", 18, 200, 900, 1300, 1800, 31, r=(4, 8), fill="#fff1c4", op=0)}
  <rect id="{sc}-wm" x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-warm)" opacity="0.4" />'''
    fh, fj = frame_common(sc, D, "BANDARA · 13.00", hold=True)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c6"], big_last=True)
    DOOR, SHOW, RUN, HUG = 5.0, 5.45, 7.9, 9.6
    sx = 540 - fx; sy = 1600 - fy; s0 = 0.74 / fs
    js = rig(a, b, d) + [
        SET(f"#{a}-armR", f'rotation: 32, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{a}-armL", f'rotation: -26, svgOrigin: "{PV["armL"]}"', 0),
        f'faceSet(tl, "{a}", 0, "open", "soft", false);', SET(f"#{a}-eyeballs", "y: 6", 0),
        f'faceSet(tl, "{d}", 0, "open", "smile", false);', SET(f"#{d}-armR", f'rotation: 30, svgOrigin: "{PV["armR"]}"', 0), SET(f"#{d}-armL", f'rotation: -30, svgOrigin: "{PV["armL"]}"', 0),
        SET(f"#{b}-pos", f'x: {sx}, y: {sy}, scale: {s0:.3f}, svgOrigin: "{fx} {fy}"', 0),
        CAM(sc, cam(330, 1420, 1.3, 540, 1340), cam(340, 1400, 1.38, 540, 1340), 4.6, 0, "sine.inOut"),
        FT(f"#{sc}-pl", "x: 0, y: 0", f'x: 1300, y: -60, duration: {D}, ease: "none"', 0),
        FT(f"#{sc}-cl1", "x: 0", f'x: 160, duration: {D}, ease: "none"', 0), FT(f"#{sc}-cl2", "x: 0", f'x: -140, duration: {D}, ease: "none"', 0),
        FT(f"#{d}-body", "y: 0", 'y: -5, duration: 0.6, yoyo: true, repeat: 9, ease: "sine.inOut"', 0.5),
        f'blink(tl, "{a}", 1.4);',
        # HP disimpan, menatap pintu
        SET(f"#{a}-hph", "opacity: 0", 3.4), R(a, "armR", 32, 6, 0.4, 3.4), R(a, "armL", -26, 0, 0.4, 3.4),
        FT(f"#{a}-pkt", "opacity: 0", "opacity: 1, duration: 0.2", 3.75),
        FT(f"#{a}-eyeballs", "y: 6", 'x: 6, y: -2, duration: 0.4', 3.8), R(a, "head", 0, 4, 0.5, 3.8),
        f'faceSet(tl, "{a}", 4.0, "open", "flat", false);',
        # pintu terbuka, dia keluar
        CAM(sc, cam(340, 1400, 1.38, 540, 1340), cam(500, 1430, 0.95, 540, 1360), 2.4, 4.6),
        FT(f"#{sc}-dl", "x: 0", 'x: -170, duration: 0.6, ease: "power2.inOut"', DOOR), FT(f"#{sc}-dr", "x: 0", 'x: 170, duration: 0.6, ease: "power2.inOut"', DOOR),
        FT(f"#{b}-pos", "opacity: 0", "opacity: 1, duration: 0.35", SHOW),
        f'faceSet(tl, "{b}", {SHOW}, "open", "soft", false);', SET(f"#{b}-eyeballs", "x: -5", SHOW),
        FT(f"#{b}-pos", f'x: {sx}, y: {sy}, scale: {s0:.3f}, svgOrigin: "{fx} {fy}"', f'x: 0, y: 0, scale: 1, svgOrigin: "{fx} {fy}", duration: {HUG - 0.2 - SHOW:.2f}, ease: "power1.inOut"', SHOW),
        f'faceSet(tl, "{a}", 6.0, "open", "smile", true);', FT(f"#{a}-wet", "opacity: 0", "opacity: 1, duration: 0.5", 6.6),
        f'faceSet(tl, "{b}", 6.4, "happy", "laugh", false);', FT(f"#{b}-wet", "opacity: 0", "opacity: 1, duration: 0.5", 7.0),
        # berlari
        CAM(sc, cam(500, 1430, 0.95, 540, 1360), cam(560, 1400, 1.05, 540, 1340), HUG - RUN, RUN),
        FT(f"#{a}-pos", "x: 0", f'x: 210, duration: {HUG - 0.2 - RUN:.2f}, ease: "power1.in"', RUN),
        f'faceSet(tl, "{a}", {RUN}, "happy", "laugh", false);',
        SET(f"#{b}-case", "opacity: 0", 9.1), FT(f"#{sc}-fcase", f'opacity: 1, rotation: 0, svgOrigin: "{fx + 190*fs:.0f} {fy - 10}"', f'opacity: 1, rotation: 84, svgOrigin: "{fx + 190*fs:.0f} {fy - 10}", duration: 0.45, ease: "bounce.out"', 9.1),
    ] + walk_js(a, RUN, HUG - 0.2 - RUN, step=0.34, amp=24, bob=10) + walk_js(b, SHOW, HUG - 0.2 - SHOW, step=0.55, amp=12, bob=4, arms=False) + [
        # pelukan panjang
        R(a, "armR", 0, -92, 0.4, HUG + 0.1), R(a, "armL", 0, 12, 0.4, HUG + 0.1), R(b, "armL", 0, 80, 0.4, HUG + 0.1), R(b, "armR", 0, -14, 0.4, HUG + 0.1),
        R(a, "head", 4, 12, 0.4, HUG + 0.1), R(b, "head", 0, -12, 0.4, HUG + 0.1),
        FT(f"#{a}-body", "y: 0", 'keyframes: [{ y: -14, duration: 0.15 }, { y: 0, duration: 0.25 }]', HUG),
        f'faceSet(tl, "{a}", {HUG + 0.2:.2f}, "closed", "smile", false);', f'faceSet(tl, "{b}", {HUG + 0.2:.2f}, "closed", "smile", false);',
        CAM(sc, cam(560, 1400, 1.05, 540, 1340), cam(556, 1330, 1.42, 540, 1300), 2.6, HUG + 0.2),
        breathe(a, 1.3, 7, HUG + 0.8, 1.015), breathe(b, 1.3, 7, HUG + 0.8, 1.015),
        FT(f"#{a}-glow", f'opacity: 0, scale: 0.5, svgOrigin: "{PV["glow"]}"', f'opacity: 0.95, scale: 1.35, svgOrigin: "{PV["glow"]}", duration: 3.0, ease: "power2.out"', 11.2),
        FT(f"#{b}-glow", f'opacity: 0, scale: 0.5, svgOrigin: "{PV["glow"]}"', f'opacity: 0.95, scale: 1.35, svgOrigin: "{PV["glow"]}", duration: 3.0, ease: "power2.out"', 11.4),
        f'faceSet(tl, "{d}", 10.0, "happy", "laugh", false);', f'faceSet(tl, "{d}", 11.5, "happy", "smile", false);',
        # penutup: kamera mundur, cahaya hangat
        CAM(sc, cam(556, 1330, 1.42, 540, 1300), cam(560, 1380, 1.04, 540, 1350), 4.4, 13.2),
        FT(f"#{sc}-wm", "opacity: 0.4", 'opacity: 0.8, duration: 4, ease: "sine.inOut"', 13.2),
        f'gsap.utils.toArray("#root .{sc}-sp").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0, y: 0 }}, {{ keyframes: [{{ opacity: 0.85, y: -60, duration: 1.2, ease: "sine.out" }}, {{ opacity: 0, y: -160, duration: 1.4, ease: "sine.in" }}] }}, 12.4 + (i % 9) * 0.6); }});',
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c6"], D, hold_last=True, gap=0.06)
    css = ("\n    #s6-scrim { background: radial-gradient(closest-side, rgba(24, 30, 40, 0.84), rgba(24, 30, 40, 0)); }"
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
