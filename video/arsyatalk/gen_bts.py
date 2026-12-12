#!/usr/bin/env python3
"""Generator HyperFrames 'Bukan Karena Tidak Sayang' (naskah: Muse, suara: ARSYACASSANO, animasi: Liz).
Pemakaian: python3 gen_bts.py <folder-proyek>"""
import json, math, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hfkit import *  # noqa

OUT = sys.argv[1]
os.makedirs(f"{OUT}/compositions", exist_ok=True)
json.dump({"id": "bukan-karena-tidak-sayang", "name": "bukan-karena-tidak-sayang", "createdAt": "2026-12-07T18:00:00.000Z"},
          open(f"{OUT}/meta.json", "w"), indent=2)

COWOK, CEWEK = TOKOH, FRIEND
SPEED = 1.2  # suara & animasi dipercepat (atempo, pitch tetap)
SC = []

def write(cid, body, js, css=""):
    html = scene(cid, body, js, css)
    html = html.replace(f'window.__timelines["{cid}"] = tl;',
        f'tl.paused(false); tl.timeScale({SPEED});\n    const outer = gsap.timeline({{ paused: true }}); outer.add(tl, 0);\n    window.__timelines["{cid}"] = outer;')
    open(f"{OUT}/compositions/{cid}.html", "w").write(html)

def add_to_head(s, p, extra):
    """sisipkan elemen ke dalam grup kepala (setelah mulut terakhir)."""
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

PHONE_R = ('<g><rect x="80" y="-300" width="34" height="58" rx="6" fill="#15171f" />'
           '<rect x="84" y="-295" width="26" height="46" rx="3" fill="#9fc0ff" /></g>')

# =====================================================================
# DATA SUARA (waktu kata ElevenLabs, tag arahan dibuang)
# =====================================================================
VO = {
 "c1": [("Kadang",.069,.48,""),("yang",.72,.88,""),("bikin",.92,1.12,""),("hubungan",1.2,1.52,""),("berakhir",1.6,1.92,""),("itu",2.0,2.32,""),
        ("bukan",2.4,2.64,""),("pertengkaran",2.72,3.12,""),("besar.",3.2,4.0,""),
        ("Tapi",4.24,4.48,""),("hal-hal",4.56,4.8,""),("kecil,",4.88,5.6,"hl"),("yang",5.76,5.92,""),("pelan-pelan",6.0,6.64,""),
        ("berhenti",6.72,7.2,""),("dilakukan.",7.24,8.16,"")],
 "c2": [("Dulu,",.144,.8,""),("dia",1.36,1.52,""),("selalu",1.6,1.84,""),("tanya,",1.92,2.56,"hl"),("sudah",2.8,3.04,""),("makan",3.12,3.28,""),("belum?",3.44,3.88,""),
        ("Sekarang,",4.16,4.84,""),("kalian",5.44,5.76,""),("makan",5.8,6.08,""),("di",6.12,6.16,""),("meja",6.24,6.48,""),("yang",6.56,6.64,""),("sama,",6.72,7.28,""),
        ("tapi",7.44,7.84,""),("tidak",8.0,8.16,""),("saling",8.24,8.48,""),("tanya",8.56,8.72,"hl"),("lagi.",8.88,9.52,"")],
 "c3": [("Dulu,",.144,.84,""),("dia",1.787,1.84,""),("nungguin",1.92,2.24,""),("kamu",2.32,2.48,""),("pulang",2.64,2.96,"hl"),("sampai",3.08,3.28,""),("larut.",3.36,4.2,""),
        ("Sekarang,",4.48,5.08,""),("dia",5.68,5.84,""),("tidur",5.92,6.16,""),("duluan,",6.24,6.88,""),("membelakangi,",7.04,7.96,""),
        ("dengan",8.16,8.4,""),("HP",8.6,8.8,""),("di",8.84,8.88,""),("antara",8.96,9.2,""),("kalian.",9.24,10.08,"")],
 "c4": [("Bukan",.293,.4,""),("karena",.44,.72,""),("tidak",.8,1.04,""),("sayang.",1.24,2.08,""),
        ("Tapi",2.32,2.56,""),("karena",2.6,2.8,""),("dua-duanya",2.88,3.36,""),("lelah,",3.48,4.16,""),
        ("dan",4.4,4.48,""),("dua-duanya",4.56,5.2,""),("menunggu",5.28,5.6,""),("yang",5.68,5.84,""),("lain",6.0,6.16,""),("mulai",6.24,6.4,""),("duluan.",6.48,7.28,"hl")],
 "c5": [("Semalam,",.24,1.12,""),("dia",1.36,1.52,""),("hampir",1.56,1.84,""),("bilang,",1.92,2.56,""),
        ("“aku",2.8,3.04,""),("kangen",3.147,3.36,"hl"),("kita",3.44,3.6,""),("yang",3.68,3.76,""),("dulu.”",3.84,4.2,""),
        ("Lalu",5.04,5.2,""),("dia",5.28,5.44,""),("batal.",5.48,6.16,""),("Takut",6.4,6.6,""),("dibilang",6.64,6.96,""),("lebay.",7.08,7.76,"")],
 "c6": [("Kalau",.08,.24,""),("masih",.32,.56,""),("sayang,",.64,1.4,""),("jangan",1.6,1.84,""),("tunggu",1.92,2.24,""),("sampai",2.36,2.56,""),
        ("dingin",2.68,2.88,""),("jadi",2.96,3.12,""),("biasa.",3.2,4.04,""),
        ("Mulai",4.32,4.56,""),("lagi",4.68,4.88,"hl"),("dari",4.933,5.04,""),("hal",5.12,5.2,""),("kecil.",5.28,5.88,""),
        ("Tanya",6.08,6.32,""),("lagi,",6.44,6.84,"hl"),("sudah",7.04,7.28,""),("makan",7.36,7.52,""),("belum?",7.6,7.88,""),
        ("Bukan",8.947,9.2,""),("tidak",9.28,9.52,""),("sayang.",9.6,10.56,""),("Hanya",10.72,10.96,""),("lupa",11.0,11.2,""),("menjaga.",11.32,12.24,"hl")],
}
LAYOUT = {
 "c1": [[3, 3, 3], [3, 2, 2]],
 "c2": [[1], [3, 3], [3, 4], [3, 2]],
 "c3": [[1], [4, 2], [3, 2], [2, 3]],
 "c4": [[2, 2], [2, 2], [3, 4]],
 "c5": [[2, 2], [2, 3], [3, 3]],
 "c6": [[3, 3, 3], [5, 2, 3], [3, 3]],
}
VO_DUR = {"c1": 8.12, "c2": 9.48, "c3": 10.03, "c4": 7.24, "c5": 7.71, "c6": 12.2}

# =====================================================================
# SET RUANG TAMU (dipakai adegan 1 & 4)
# =====================================================================
SY = 1470          # garis dudukan sofa
PY = SY + 236      # kaki orang duduk

def living_back(sc, lamp=True):
    rnd = random.Random(7)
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
    <circle cx="620" cy="958" r="12" fill="{SKIN}" /><path d="M606,1008 Q620,972 634,1008Z" fill="{COWOK["top"]}" />
    <circle cx="656" cy="958" r="12" fill="{SKIN}" /><path d="M642,1008 Q656,972 670,1008Z" fill="{CEWEK["top"]}" />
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
# ADEGAN 1 — sofa yang sama, jarak satu bantal (22.00)
# =====================================================================
def scene1():
    sc, D, O = "s1", 9.6, 0.35
    m, f = "s1m", "s1f"
    w = mkwords(O, VO["c1"])
    back, lts = living_back(sc)
    world = back + pillow(540) + place(m, COWOK, 300, PY) + place(f, CEWEK, 780, PY) + living_front() + f'''
  <rect x="320" y="1728" width="440" height="24" rx="6" fill="#6b5640" /><rect x="344" y="1752" width="18" height="140" fill="#4f3f2e" /><rect x="718" y="1752" width="18" height="140" fill="#4f3f2e" />
  {cup(470, 1728)}{cup(610, 1728)}
  <path id="{sc}-wisp" d="M610,1680 q-9,-16 0,-32 q9,-16 0,-32" fill="none" stroke="#fff3e0" stroke-width="4" stroke-linecap="round" opacity="0" />
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-lampg)" />'''
    fh, fj = frame_common(sc, D, "RUANG TAMU · 22.00 WIB")
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c1"])
    js = base_js(m) + base_face(m) + base_js(f) + base_face(f) + [
        f'faceSet(tl, "{m}", 0, "open", "soft", false);', f'faceSet(tl, "{f}", 0, "open", "soft", false);',
        f'tl.set("#{m}-eyeballs", {{ x: -4 }}, 0);', f'tl.set("#{f}-eyeballs", {{ x: 4 }}, 0);',
        FT(f"#{sc}-cam", 'scale: 1.32, y: -330, svgOrigin: "540 1700"', f'scale: 1, y: 0, svgOrigin: "540 1700", duration: 4.2, ease: "power2.inOut"', 0),
        FT(f"#{sc}-wisp", "opacity: 0.4, y: 0", 'opacity: 0, y: -40, duration: 2.2, ease: "sine.out"', 0.3),
        rain_js(sc, D, 380, 700), tick_js(f"#{sc}-sec", "800 960", D),
        FT(f"#{sc}-flamp", "opacity: 1", 'keyframes: [{ opacity: 0.85, duration: 0.08 }, { opacity: 1, duration: 0.12 }]', 6.3),
        f'tl.fromTo("#{m}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ scaleY: 1.012, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: 7, svgOrigin: "{PV["torso"]}", immediateRender: false }}, 0.1);',
        f'tl.fromTo("#{f}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ scaleY: 1.012, duration: 1.3, ease: "sine.inOut", yoyo: true, repeat: 6, svgOrigin: "{PV["torso"]}", immediateRender: false }}, 0.5),',
        # senyum tipis yang dipaksa, saling tidak bertemu pandang
        R(m, "head", 0, -4, 1.2, 0.4, "sine.inOut"), R(f, "head", 0, 4, 1.2, 0.6, "sine.inOut"),
        f'blink(tl, "{m}", 1.5);', f'blink(tl, "{f}", 2.1);',
        FT(f"#{m}-eyeballs", "x: -4", 'x: 5, duration: 0.3, ease: "power2.out"', 2.6),
        R(m, "head", -4, 3, 0.4, 2.6),
        f'faceSet(tl, "{m}", 2.75, "open", "flat", false);',
        FT(f"#{m}-eyeballs", "x: 5", 'x: -4, duration: 0.3', 3.5), R(m, "head", 3, -3, 0.5, 3.5),
        f'faceSet(tl, "{m}", 3.7, "open", "soft", false);',
        FT(f"#{f}-eyeballs", "x: 4", 'x: -5, duration: 0.3, ease: "power2.out"', 5.2),
        R(f, "head", 4, -3, 0.4, 5.2),
        f'faceSet(tl, "{f}", 5.35, "open", "flat", false);',
        FT(f"#{f}-eyeballs", "x: -5", 'x: 4, duration: 0.3', 6.1), R(f, "head", -3, 3, 0.5, 6.1),
        f'faceSet(tl, "{f}", 6.3, "open", "soft", true);', f'faceSet(tl, "{m}", 6.6, "open", "soft", true);',
        f'blink(tl, "{m}", 6.9);', f'blink(tl, "{f}", 7.8);',
        FT(f"#{m}-eyeballs", "y: 0", "y: 4, duration: 0.4", 7.2), FT(f"#{f}-eyeballs", "y: 0", "y: 4, duration: 0.4", 7.5),
    ] + city_js(sc, lts, D) + fj + sub_js(sc + "-sub", w, LAYOUT["c1"], D)
    js = [j.rstrip(",") for j in js]
    write("k1", body, js, "\n    .sub .three .ln { font-size: 46px; }")
    SC.append(("k1", D, "c1", O))

# =====================================================================
# ADEGAN 2 — meja makan, DULU berdekatan -> SEKARANG berjauhan
# =====================================================================
def plate(x, y=1494, food="#c96a3a"):
    return (f'<ellipse cx="{x}" cy="{y}" rx="66" ry="14" fill="#efe6d6" /><path d="M{x-40},{y-2} Q{x},{y-34} {x+40},{y-2}Z" fill="#fbf7ee" />'
            f'<path d="M{x+2},{y-6} q20,-14 34,-2" fill="{food}" />')

def flat_phone(x, y, id_):
    return (f'<g><rect x="{x-26}" y="{y-9}" width="52" height="16" rx="5" fill="#15171f" />'
            f'<rect id="{id_}" x="{x-21}" y="{y-6}" width="42" height="9" rx="3" fill="#9fc0ff" opacity="0.25" /></g>')

def chair_back(x):
    return f'<rect x="{x-78}" y="1310" width="156" height="210" rx="22" fill="#4a3022" /><rect x="{x-62}" y="1326" width="124" height="20" rx="8" fill="#5c3c2b" />'

def scene2():
    sc, D, O = "s2", 10.9, 0.35
    SW = 4.45
    ma, fa, mb, fb = "s2ma", "s2fa", "s2mb", "s2fb"
    w = mkwords(O, VO["c2"])
    MPY = 1796
    food_r = f'<path id="{ma}-food" d="M88,-272 q14,-12 26,0 q-4,10 -13,10 q-9,0 -13,-10Z" fill="#c96a3a" opacity="0" />'
    table = '''
  <rect x="130" y="1478" width="820" height="30" rx="8" fill="#8a5a3a" />
  <path d="M136,1506 L944,1506 L930,1722 L150,1722Z" fill="#d9c6a5" />
  <path d="M150,1700 L930,1700" stroke="#b7a07c" stroke-width="8" /><path d="M146,1540 L934,1540" stroke="#c9b48f" stroke-width="5" />'''
    jars = "".join(f'<rect x="{x}" y="{y}" width="44" height="58" rx="8" fill="{c}" opacity="0.85" />' for x, y, c in
                   [(110, 1032, "#d9a441"), (166, 1032, "#c25b3f"), (222, 1032, "#e4c77a"), (850, 1032, "#7da35a"), (906, 1032, "#d9a441")])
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
    {place(ma, COWOK, 430, MPY, hand_r=food_r)}{place(fa, CEWEK, 650, MPY)}
    {table}
    {plate(430)}{plate(650, food="#5f8a4a")}
    {cup(522, 1500, fill="#f3ece0")}{cup(560, 1500, fill="#f3ece0")}
    {steam(sc, "ga", 522, 1450, 1)}{steam(sc, "gb", 560, 1450, 1)}{steam(sc, "fa", 430, 1462, 2)}
  </g>
  <g id="{sc}-B" opacity="0">
    {chair_back(250)}{chair_back(830)}
    {place(mb, COWOK, 250, MPY)}{place(fb, CEWEK, 830, MPY)}
    {table}
    {plate(250)}{plate(830, food="#5f8a4a")}
    {flat_phone(360, 1494, sc + "-ph1")}{flat_phone(720, 1494, sc + "-ph2")}
    <path d="M150,1490 L170,1490 L168,1530" fill="none" />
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
        f'tl.set("#{fa}-eyeballs", {{ x: -5 }}, 0);',
        f'tl.set("#{sc}-art", {{ filter: "sepia(0.35) saturate(0.9) brightness(1.03)" }}, 0);',
        FT(f"#{sc}-cam", 'scale: 1.0, svgOrigin: "540 1420"', f'scale: 1.07, svgOrigin: "540 1420", duration: {D}, ease: "sine.inOut"', 0),
        f'tl.fromTo("#{sc}-pend", {{ rotation: -2, svgOrigin: "540 880" }}, {{ rotation: 2, svgOrigin: "540 880", duration: 1.8, ease: "sine.inOut", yoyo: true, repeat: 5 }}, 0);',
        tick_js(f"#{sc}-sec", "900 960", D),
        steam_js(sc, "ga", D, 0.45), steam_js(sc, "gb", D, 0.45), steam_js(sc, "fa", D, 0.35),
        # DULU: saling mengambilkan lauk
        R(fa, "armL", 0, 50, 0.45, 0.55), R(fa, "armL", 50, 0, 0.45, 1.25),
        f'faceSet(tl, "{ma}", 0.9, "happy", "laugh", false);', f'faceSet(tl, "{ma}", 1.5, "happy", "smile", false);',
        f'tl.set("#{ma}-food", {{ opacity: 1 }}, 1.7);',
        R(ma, "armR", 0, -50, 0.45, 1.75), R(ma, "armR", -50, 0, 0.45, 2.45),
        f'tl.set("#{ma}-food", {{ opacity: 0 }}, 2.25);',
        FT(f"#{ma}-eyeballs", "x: 0", "x: 5, duration: 0.25", 1.7),
        R(fa, "head", 0, -5, 0.4, 2.3), R(ma, "head", 0, 4, 0.4, 2.3),
    ] + talk(fa, [3.15, 3.32, 3.48, 3.62, 3.8, 3.98], rest="smile") + [
        f'faceSet(tl, "{fa}", 4.25, "happy", "smile", false);', f'faceSet(tl, "{ma}", 3.6, "happy", "laugh", false);',
        f'faceSet(tl, "{ma}", 4.2, "happy", "smile", false);',
        # SEKARANG
        f'tl.set("#{sc}-A", {{ opacity: 0 }}, {SW});', f'tl.set("#{sc}-B", {{ opacity: 1 }}, {SW});',
        FT(f"#{sc}-art", 'filter: "sepia(0.35) saturate(0.9) brightness(1.03)"', 'filter: "sepia(0) saturate(0.78) brightness(0.9)", duration: 0.6, ease: "power2.out"', SW),
        FT(f"#{sc}-glow", "opacity: 1", "opacity: 0.55, duration: 0.6", SW), FT(f"#{sc}-cold", "opacity: 0", "opacity: 0.22, duration: 0.6", SW),
        f'faceSet(tl, "{mb}", {SW}, "open", "flat", false);', f'faceSet(tl, "{fb}", {SW}, "open", "flat", true);',
        f'tl.set("#{mb}-eyeballs", {{ y: 5, x: 2 }}, {SW});', f'tl.set("#{fb}-eyeballs", {{ y: 5, x: -2 }}, {SW});',
        f'tl.set("#{mb}-head", {{ rotation: 5, svgOrigin: "{PV["head"]}" }}, {SW});', f'tl.set("#{fb}-head", {{ rotation: -5, svgOrigin: "{PV["head"]}" }}, {SW});',
        FT(f"#{mb}-armR", f'rotation: 0, svgOrigin: "{PV["armR"]}"', f'keyframes: [{{ rotation: -16, duration: 0.35 }}, {{ rotation: 0, duration: 0.4 }}, {{ rotation: -16, duration: 0.35 }}, {{ rotation: 0, duration: 0.4 }}], svgOrigin: "{PV["armR"]}", ease: "sine.inOut"', SW + 0.6),
        FT(f"#{fb}-armL", f'rotation: 0, svgOrigin: "{PV["armL"]}"', f'keyframes: [{{ rotation: 16, duration: 0.4 }}, {{ rotation: 0, duration: 0.4 }}, {{ rotation: 16, duration: 0.4 }}, {{ rotation: 0, duration: 0.4 }}], svgOrigin: "{PV["armL"]}", ease: "sine.inOut"', SW + 1.3),
        FT(f"#{sc}-ph1", "opacity: 0.25", 'opacity: 0.95, duration: 0.15', 7.4), FT(f"#{sc}-ph1", "opacity: 0.95", 'opacity: 0.25, duration: 0.6', 9.2),
        FT(f"#{mb}-eyeballs", "x: 2", "x: 6, duration: 0.25", 7.5), FT(f"#{mb}-eyeballs", "x: 6", "x: 2, duration: 0.25", 8.7),
        FT(f"#{sc}-ph2", "opacity: 0.25", 'opacity: 0.95, duration: 0.15', 8.1),
        FT(f"#{fb}-eyeballs", "x: -2", "x: -6, duration: 0.25", 8.2),
        f'blink(tl, "{mb}", 6.2);', f'blink(tl, "{fb}", 6.9);', f'blink(tl, "{fb}", 9.6);',
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c2"], D, gap=0.06)
    write("k2", body, js)
    SC.append(("k2", D, "c2", O))

# =====================================================================
# KAMAR (dilihat dari atas) — dipakai adegan 3B & 5
# =====================================================================
BED_PY = 1586
BED_S = 0.85

def bedroom(sc, mp, fp, dark=False, bolster=True, phone=True, clock_txt="23.47"):
    sheet = "#6f7891" if dark else "#9aa3ba"
    pil = "#8790a8" if dark else "#c3cadb"
    blanket = "#3f4f78" if dark else "#5a6d9c"
    floor = "#141522" if dark else "#231f2c"
    rr = random.Random(21)
    rain_patch = "".join(
        f'<line class="{sc}-rain" x1="{x:.0f}" y1="{y:.0f}" x2="{x-6:.0f}" y2="{y+36:.0f}" stroke="#0d1220" stroke-width="5" opacity="0.35" />'
        for x, y in [(rr.uniform(560, 1000), rr.uniform(700, 1900)) for _ in range(40)])
    svg = f'''
  <defs>
    <clipPath id="{sc}-moon"><path d="M560,840 L1000,840 L1000,1900 L700,1900Z" /></clipPath>
    <radialGradient id="{sc}-ns" cx="985" cy="1050" r="420" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffc874" stop-opacity="{0.08 if dark else 0.42}" /><stop offset="1" stop-color="#ffc874" stop-opacity="0" /></radialGradient>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="{floor}" />
  <rect x="140" y="930" width="800" height="74" rx="18" fill="#2a2028" />
  <rect x="150" y="990" width="780" height="860" rx="24" fill="#3b2f3a" />
  <rect x="172" y="1000" width="736" height="830" rx="18" fill="{sheet}" />
  <rect x="236" y="1040" width="250" height="118" rx="44" fill="{pil}" /><rect x="594" y="1040" width="250" height="118" rx="44" fill="{pil}" />
  {place(mp, COWOK, 360, BED_PY, BED_S)}
  {place(fp, CEWEK, 720, BED_PY, BED_S)}
  <path d="M172,1212 L908,1212 L908,1812 Q540,1840 172,1812Z" fill="{blanket}" />
  <path d="M172,1212 L908,1212 L908,1250 L172,1250Z" fill="#e2e6f0" opacity="{0.55 if dark else 0.8}" />
  <ellipse cx="360" cy="1480" rx="110" ry="250" fill="#000" opacity="0.08" />
  <path d="M640,1300 Q790,1330 800,1480 Q790,1640 660,1690 Q760,1520 640,1300Z" fill="#000" opacity="0.1" />
  {'<rect x="508" y="1236" width="64" height="420" rx="30" fill="' + pil + '" /><path d="M520,1260 L560,1260" stroke="#fff" stroke-width="3" opacity="0.3" />' if bolster else ''}
  {f'<g><rect x="514" y="1150" width="52" height="84" rx="9" fill="#15171f" /><rect id="{sc}-scr" x="519" y="1156" width="42" height="68" rx="5" fill="#9fc0ff" opacity="0.2" /></g>' if phone else ''}
  <rect x="936" y="1000" width="128" height="170" rx="12" fill="#2a2028" />
  <rect x="946" y="1060" width="96" height="40" rx="6" fill="#0c0d12" />
  <text x="994" y="1090" text-anchor="middle" font-family="Poppins" font-size="26" font-weight="600" fill="#ff9f6b">{clock_txt[:2]}<tspan id="{sc}-colon">.</tspan>{clock_txt[3:]}</text>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-ns)" />
  <g clip-path="url(#{sc}-moon)"><path d="M560,840 L1000,840 L1000,1900 L700,1900Z" fill="#a9c2ff" opacity="{0.16 if dark else 0.08}" />{rain_patch}</g>'''
    return svg

def bed_rain_js(sc, D):
    return f'''gsap.utils.toArray("#root .{sc}-rain").forEach((el) => {{
      tl.fromTo(el, {{ y: 0 }}, {{ y: {int(D*260)}, duration: {D}, ease: "none", modifiers: {{ y: wrapY(1200) }} }}, 0);
    }});'''

def colon_js(sc, D):
    return f'tl.fromTo("#{sc}-colon", {{ opacity: 1 }}, {{ opacity: 0.15, duration: 0.5, ease: "steps(1)", yoyo: true, repeat: {int(D/0.5)} }}, 0);'

# =====================================================================
# ADEGAN 3 — DULU menunggu di pintu -> SEKARANG tidur membelakangi
# =====================================================================
def scene3():
    sc, D, O = "s3", 11.4, 0.35
    SW = 4.78
    f, m, mb, fb = "s3f", "s3m", "s3mb", "s3fb"
    w = mkwords(O, VO["c3"])
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="2" fill="#fff" opacity="0.6" />' for x, y in [(450, 1000), (520, 1060), (640, 990), (600, 1120), (470, 1180)])
    door_a = f'''
  <defs>
    <radialGradient id="{sc}-wl" cx="790" cy="1060" r="520" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd27a" stop-opacity="0.6" /><stop offset="1" stop-color="#ffd27a" stop-opacity="0" /></radialGradient>
    <clipPath id="{sc}-dw"><rect x="420" y="960" width="280" height="740" /></clipPath>
  </defs>
  <g id="{sc}-A">
  <rect x="-400" y="-400" width="1880" height="2720" fill="#4e3a33" />
  <rect x="-400" y="1700" width="1880" height="800" fill="#2e221d" />
  {clock(sc, 900, 930, 46)}
  <rect x="400" y="940" width="320" height="772" fill="#2a1c16" />
  <g clip-path="url(#{sc}-dw)">
    <rect x="420" y="960" width="280" height="740" fill="#141c33" />{stars}
    <rect x="420" y="1600" width="280" height="100" fill="#20283f" />
    {place(m, COWOK, 560, 1700, 0.95)}
    <g id="{sc}-door"><rect x="420" y="960" width="280" height="740" fill="#8a5a3a" />
      <rect x="450" y="1000" width="220" height="280" rx="8" fill="#7a4e32" /><rect x="450" y="1320" width="220" height="330" rx="8" fill="#7a4e32" />
      <circle cx="676" cy="1320" r="11" fill="#e2c27a" /></g>
  </g>
  <g id="{sc}-wlamp"><rect x="776" y="1080" width="28" height="44" rx="6" fill="#2a1c16" /><circle cx="790" cy="1060" r="22" fill="#fff1c4" /></g>
  <rect x="460" y="1700" width="200" height="28" rx="6" fill="#7a4b3a" />
  <ellipse cx="530" cy="1712" rx="22" ry="9" fill="#3f6d8c" /><ellipse cx="584" cy="1712" rx="22" ry="9" fill="#3f6d8c" />
  <path d="M516,1708 q14,-8 28,0 M570,1708 q14,-8 28,0" fill="none" stroke="#2c4f66" stroke-width="4" />
  {place(f, CEWEK, 240, 1720)}
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-wl)" />
  </g>'''
    tear = ""
    bed = bedroom(sc, mb, fb, dark=False)
    world = door_a + f'<g id="{sc}-B" opacity="0">{bed}</g>'
    fh, fj = frame_common(sc, D, "DULU · PINTU DEPAN", "SEKARANG · KAMAR", SW)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c3"])
    js = []
    for p in (f, m, mb, fb):
        js += base_js(p) + base_face(p)
    js += [
        f'faceSet(tl, "{f}", 0, "open", "soft", true);', f'faceSet(tl, "{m}", 0, "open", "flat", false);',
        f'tl.set("#{f}-eyeballs", {{ x: 5 }}, 0);',
        f'tl.set("#{sc}-art", {{ filter: "sepia(0.35) saturate(0.9) brightness(1.03)" }}, 0);',
        FT(f"#{sc}-cam", 'scale: 1.0, svgOrigin: "540 1400"', f'scale: 1.06, svgOrigin: "540 1400", duration: {SW}, ease: "sine.inOut"', 0),
        FT(f"#{sc}-wlamp", "opacity: 1", 'keyframes: [{ opacity: 0.8, duration: 0.07 }, { opacity: 1, duration: 0.1 }, { opacity: 0.85, duration: 0.06 }, { opacity: 1, duration: 0.12 }]', 1.2),
        tick_js(f"#{sc}-sec", "900 930", D),
        f'tl.fromTo("#{f}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ scaleY: 1.014, duration: 0.9, ease: "sine.inOut", yoyo: true, repeat: 3, svgOrigin: "{PV["torso"]}", immediateRender: false }}, 0.2);',
        # lirik jam, lalu kembali ke pintu
        FT(f"#{f}-eyeballs", "x: 5, y: 0", "x: -5, y: -4, duration: 0.3", 1.1), R(f, "head", 0, -6, 0.4, 1.1),
        FT(f"#{f}-eyeballs", "x: -5, y: -4", "x: 5, y: 0, duration: 0.3", 2.0), R(f, "head", -6, 3, 0.4, 2.0),
        f'blink(tl, "{f}", 1.7);',
        # pintu terbuka saat "pulang"
        FT(f"#{sc}-door", 'scaleX: 1, svgOrigin: "420 1330"', 'scaleX: 0.12, svgOrigin: "420 1330", duration: 0.6, ease: "power2.inOut"', 2.85),
        f'faceSet(tl, "{f}", 3.15, "happy", "smile", false);',
        R(f, "armL", 0, -14, 0.3, 3.2), R(f, "armL", -14, 0, 0.4, 3.9),
        FT(f"#{f}-pos", "x: 0", 'x: 70, duration: 0.9, ease: "power1.inOut"', 3.3),
    ] + walk_js(f, 3.3, 0.9, step=0.45, amp=12, bob=5, arms=False) + [
        f'faceSet(tl, "{m}", 3.35, "open", "soft", false);', f'faceSet(tl, "{m}", 3.75, "happy", "smile", false);',
        FT(f"#{m}-pos", "x: 0", 'x: -24, duration: 0.8, ease: "power1.out"', 3.3),
        # SEKARANG: kamar, membelakangi
        f'tl.set("#{sc}-A", {{ opacity: 0 }}, {SW});', f'tl.set("#{sc}-B", {{ opacity: 1 }}, {SW});',
        f'tl.set("#{sc}-art", {{ filter: "sepia(0) saturate(0.82) brightness(0.92)" }}, {SW});',
        FT(f"#{sc}-cam", 'scale: 1.0, svgOrigin: "540 1300"', f'scale: 1.1, svgOrigin: "540 1300", duration: {D-SW:.2f}, ease: "sine.inOut"', SW),
        f'tl.set("#{fb}-head", {{ rotation: 30, svgOrigin: "{PV["head"]}" }}, {SW});',
        f'tl.set("#{mb}-head", {{ rotation: 10, svgOrigin: "{PV["head"]}" }}, {SW});',
        f'faceSet(tl, "{fb}", {SW}, "closed", "flat", true);', f'faceSet(tl, "{mb}", {SW}, "open", "flat", true);',
        f'tl.set("#{mb}-eyeballs", {{ x: 5 }}, {SW});',
        f'tl.fromTo("#{fb}-torso", {{ scaleX: 1, svgOrigin: "{PV["torso"]}" }}, {{ scaleX: 1.02, duration: 1.3, ease: "sine.inOut", yoyo: true, repeat: 4, svgOrigin: "{PV["torso"]}", immediateRender: false }}, {SW});',
        f'blink(tl, "{mb}", {SW+1.4:.2f});', f'blink(tl, "{mb}", {SW+4.2:.2f});',
        # mata tertutup tapi belum tidur: sempat terbuka sebentar
        f'faceSet(tl, "{fb}", {SW+2.6:.2f}, "open", "flat", true);', f'tl.set("#{fb}-eyeballs", {{ x: 5 }}, {SW+2.6:.2f});',
        f'faceSet(tl, "{fb}", {SW+3.2:.2f}, "closed", "flat", true);',
        FT(f"#{sc}-scr", "opacity: 0.2", 'opacity: 0.95, duration: 0.15', 8.9), FT(f"#{sc}-scr", "opacity: 0.95", 'opacity: 0.2, duration: 0.8', 10.2),
        FT(f"#{mb}-eyeballs", "x: 5, y: 0", "x: 6, y: -4, duration: 0.3", 9.0),
        bed_rain_js(sc, D), colon_js(sc, D),
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c3"], D)
    write("k3", body, js)
    SC.append(("k3", D, "c3", O))

# =====================================================================
# ADEGAN 4 — ujung sofa yang berbeda, TV menyala, masing-masing HP
# =====================================================================
def scene4():
    sc, D, O = "s4", 8.8, 0.35
    m, f = "s4m", "s4f"
    w = mkwords(O, VO["c4"])
    back, lts = living_back(sc, lamp=False)
    face_glow = lambda x: f'<ellipse class="{sc}-pg" cx="{x}" cy="{PY-556}" rx="56" ry="60" fill="#9fc0ff" opacity="0.16" />'
    world = back + place(m, COWOK, 248, PY, hand_r=PHONE_R) + place(f, CEWEK, 832, PY, hand_r=PHONE_R) + face_glow(248) + face_glow(832) + living_front() + f'''
  <g id="{sc}-remote"><rect x="508" y="1436" width="64" height="22" rx="8" fill="#1c1c22" />
    <circle cx="524" cy="1447" r="4" fill="#c25b3f" /><circle cx="540" cy="1447" r="3" fill="#777" /><circle cx="554" cy="1447" r="3" fill="#777" /></g>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#070914" opacity="0.38" />
  <defs><radialGradient id="{sc}-tv" cx="540" cy="1900" r="1100" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8fb4ff" stop-opacity="0.55" /><stop offset="1" stop-color="#8fb4ff" stop-opacity="0" /></radialGradient></defs>
  <rect id="{sc}-tvl" x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-tv)" />
  <rect x="300" y="1800" width="480" height="200" rx="10" fill="#0a0b10" /><rect x="300" y="1800" width="480" height="8" fill="#8fb4ff" opacity="0.5" />'''
    fh, fj = frame_common(sc, D, "RUANG TAMU · TV MENYALA")
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c4"])
    flick = ", ".join(f'{{ opacity: {o}, duration: {d} }}' for o, d in
                      [(0.7, 0.4), (1, 0.3), (0.55, 0.5), (0.9, 0.35), (0.65, 0.6), (1, 0.4), (0.6, 0.45), (0.85, 0.5), (0.7, 0.4), (1, 0.6), (0.6, 0.5), (0.9, 0.4), (0.75, 0.5), (1, 0.4), (0.65, 0.5), (0.9, 0.6), (0.7, 0.5), (1, 0.4)])
    js = base_js(m) + base_face(m) + base_js(f) + base_face(f) + [
        f'faceSet(tl, "{m}", 0, "open", "flat", false);', f'faceSet(tl, "{f}", 0, "open", "flat", false);',
        f'tl.set("#{m}-armR", {{ rotation: 30, svgOrigin: "{PV["armR"]}" }}, 0);', f'tl.set("#{f}-armR", {{ rotation: 30, svgOrigin: "{PV["armR"]}" }}, 0);',
        f'tl.set("#{m}-eyeballs", {{ y: 5 }}, 0);', f'tl.set("#{f}-eyeballs", {{ y: 5 }}, 0);',
        f'tl.set("#{m}-head", {{ rotation: 4, svgOrigin: "{PV["head"]}" }}, 0);', f'tl.set("#{f}-head", {{ rotation: -4, svgOrigin: "{PV["head"]}" }}, 0);',
        FT(f"#{sc}-cam", 'scale: 1.35, svgOrigin: "540 1447"', 'scale: 1, svgOrigin: "540 1447", duration: 3.2, ease: "power2.inOut"', 0),
        f'tl.fromTo("#{sc}-tvl", {{ opacity: 0.8 }}, {{ keyframes: [{flick}], ease: "none" }}, 0);',
        rain_js(sc, D, 380, 700), tick_js(f"#{sc}-sec", "800 960", D),
        f'tl.fromTo("#{m}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ scaleY: 1.012, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: 6, svgOrigin: "{PV["torso"]}", immediateRender: false }}, 0.1);',
        f'tl.fromTo("#{f}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ scaleY: 1.012, duration: 1.3, ease: "sine.inOut", yoyo: true, repeat: 5, svgOrigin: "{PV["torso"]}", immediateRender: false }}, 0.4);',
        # jempol scroll
        FT(f"#{m}-armR", f'rotation: 30, svgOrigin: "{PV["armR"]}"', f'rotation: 28, svgOrigin: "{PV["armR"]}", duration: 0.25, yoyo: true, repeat: 5, ease: "sine.inOut"', 0.6),
        # saling melirik sebentar, lalu menunduk lagi
        FT(f"#{m}-eyeballs", "x: 0, y: 5", "x: 6, y: 0, duration: 0.25", 2.9), R(m, "head", 4, -2, 0.35, 2.9),
        FT(f"#{f}-eyeballs", "x: 0, y: 5", "x: -6, y: 0, duration: 0.25", 3.1), R(f, "head", -4, 2, 0.35, 3.1),
        f'faceSet(tl, "{m}", 3.2, "open", "soft", true);', f'faceSet(tl, "{f}", 3.3, "open", "soft", true);',
        FT(f"#{m}-eyeballs", "x: 6, y: 0", "x: 0, y: 5, duration: 0.3", 3.85), R(m, "head", -2, 6, 0.4, 3.85),
        FT(f"#{f}-eyeballs", "x: -6, y: 0", "x: 0, y: 5, duration: 0.3", 3.9), R(f, "head", 2, -6, 0.4, 3.9),
        f'faceSet(tl, "{m}", 4.1, "open", "flat", true);', f'faceSet(tl, "{f}", 4.15, "open", "flat", true);',
        f'blink(tl, "{m}", 1.6);', f'blink(tl, "{f}", 2.2);', f'blink(tl, "{m}", 5.6);', f'blink(tl, "{f}", 6.3);',
        # remote di tengah: tak ada yang mengambil (sorot pelan saat "duluan")
        FT(f"#{sc}-remote", 'scale: 1, svgOrigin: "540 1447"', 'scale: 1.12, svgOrigin: "540 1447", duration: 0.5, yoyo: true, repeat: 1, ease: "sine.inOut"', 6.8),
    ] + city_js(sc, lts, D) + fj + sub_js(sc + "-sub", w, LAYOUT["c4"], D)
    write("k4", body, js)
    SC.append(("k4", D, "c4", O))

# =====================================================================
# ADEGAN 5 — lampu mati, tangan yang batal menyentuh punggung
# =====================================================================
def scene5():
    sc, D, O = "s5", 10.2, 0.5
    m, f = "s5m", "s5f"
    w = mkwords(O, VO["c5"])
    bed = bedroom(sc, m, f, dark=True, bolster=True, phone=False, clock_txt="00.12")
    bed = add_to_head(bed, f, wet_eyes(f))
    reach = f'''
  <g id="{sc}-reach">
    <line id="{sc}-arm" x1="668" y1="1290" x2="640" y2="1330" stroke="{CEWEK["top"]}" stroke-width="34" stroke-linecap="round" />
    <circle id="{sc}-hand" cx="640" cy="1330" r="17" fill="{SKIN}" />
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
        f'tl.fromTo("#{f}-torso", {{ scaleX: 1, svgOrigin: "{PV["torso"]}" }}, {{ scaleX: 1.02, duration: 1.4, ease: "sine.inOut", yoyo: true, repeat: 4, svgOrigin: "{PV["torso"]}", immediateRender: false }}, 0);',
        f'blink(tl, "{f}", 1.2);', f'blink(tl, "{m}", 1.9);',
        # kamera: lebar -> close-up tangan -> wajahnya
        FT(f"#{sc}-cam", 'scale: 1, x: 0, y: 0, svgOrigin: "540 1300"', 'scale: 1.75, x: 0, y: 0, svgOrigin: "540 1300", duration: 1.8, ease: "power2.inOut"', 2.7),
        FT(f"#{sc}-cam", 'scale: 1.75, x: 0, y: 0, svgOrigin: "540 1300"', 'scale: 1.5, x: -250, y: 150, svgOrigin: "540 1300", duration: 1.4, ease: "power2.inOut"', 6.3),
        # bibir hampir terbuka, lalu menutup
        f'faceSet(tl, "{f}", 2.35, "open", "soft", true);', f'faceSet(tl, "{f}", 2.55, "open", "talk", true);',
        f'tl.fromTo("#{f}-mouth-talk", {{ scaleY: 0.35, svgOrigin: "0 -522" }}, {{ scaleY: 0.35, svgOrigin: "0 -522", duration: 0.01 }}, 2.55);',
        f'faceSet(tl, "{f}", 2.85, "open", "flat", true);',
        FT(f"#{f}-wet", "opacity: 0", "opacity: 1, duration: 0.8", 3.4),
        # tangan mendekat ke punggung ... berhenti ... kembali
        FT(f"#{sc}-hand", "x: 0", 'x: -150, duration: 1.4, ease: "sine.inOut"', 3.2),
        FT(f"#{sc}-arm", "attr: { x2: 640 }", 'attr: { x2: 490 }, duration: 1.4, ease: "sine.inOut"', 3.2),
        FT(f"#{sc}-hand", "y: 0", 'y: -3, duration: 0.12, yoyo: true, repeat: 5, ease: "sine.inOut"', 4.7),
        FT(f"#{sc}-hand", "x: -150", 'x: 0, duration: 1.1, ease: "power2.inOut"', 5.65),
        FT(f"#{sc}-arm", "attr: { x2: 490 }", 'attr: { x2: 640 }, duration: 1.1, ease: "power2.inOut"', 5.65),
        f'faceSet(tl, "{f}", 5.6, "open", "sad", true);',
        FT(f"#{f}-tear", "opacity: 0, y: 0", 'keyframes: [{ opacity: 1, duration: 0.3 }, { y: 26, duration: 1.4, ease: "sine.in" }, { opacity: 0, duration: 0.4 }]', 6.8),
        # menarik napas, lalu memejamkan mata
        f'tl.fromTo("#{f}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ keyframes: [{{ scaleY: 1.05, duration: 0.8, ease: "sine.out" }}, {{ scaleY: 1, duration: 1.0, ease: "sine.inOut" }}], svgOrigin: "{PV["torso"]}", immediateRender: false }}, 7.2);',
        FT(f"#{f}-head", "y: 0", 'keyframes: [{ y: -6, duration: 0.8, ease: "sine.out" }, { y: 0, duration: 1.0, ease: "sine.inOut" }]', 7.2),
        f'faceSet(tl, "{f}", 8.1, "closed", "sad", true);', f'tl.set("#{f}-wet", {{ opacity: 0 }}, 8.1);',
        f'blink(tl, "{m}", 6.1);', f'blink(tl, "{m}", 9.0);',
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c5"], D)
    write("k5", body, js)
    SC.append(("k5", D, "c5", O))

# =====================================================================
# ADEGAN 6 — dapur pagi, dua gelas teh, mulai lagi
# =====================================================================
def scene6():
    sc, D, O = "s6", 15.0, 0.35
    m, f = "s6m", "s6f"
    w = mkwords(O, VO["c6"])
    carry = f'<g id="{m}-carry" opacity="0">{cup(-30, -300, fill="#f3ece0")}{cup(30, -300, fill="#f3ece0")}</g>'
    rays = "".join(f'<path class="{sc}-ray" d="M{x0},900 L{x0+90},900 L{x0+520},1900 L{x0+300},1900Z" fill="#fff1c4" opacity="0.14" />' for x0 in (130, 260, 360))
    tea_fill = lambda i, x: f'<rect id="{sc}-tf{i}" x="{x-15}" y="1392" width="30" height="34" fill="#b86a2c" />'
    world = f'''
  <defs>
    <linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe2a8" /><stop offset="1" stop-color="#cfe6f0" /></linearGradient>
    <radialGradient id="{sc}-sun" cx="300" cy="1000" r="900" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.5" /><stop offset="1" stop-color="#ffd98a" stop-opacity="0" /></radialGradient>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#d9b88f" />
  <rect x="-400" y="1760" width="1880" height="800" fill="#a8835e" />
  <rect x="110" y="880" width="340" height="340" fill="url(#{sc}-sky)" />
  <circle id="{sc}-sunc" cx="370" cy="960" r="44" fill="#fff4d0" />
  <rect x="102" y="872" width="356" height="356" fill="none" stroke="#f3e6d0" stroke-width="16" /><line x1="280" y1="872" x2="280" y2="1228" stroke="#f3e6d0" stroke-width="10" />
  <path d="M150,1206 q10,-40 30,-50 q8,24 -6,50Z" fill="#6f9a5a" /><rect x="150" y="1206" width="34" height="20" fill="#b5654a" />
  {clock(sc, 800, 1000, 44, face_c="#fbf2e2", rim="#5a4030")}
  <rect x="700" y="1120" width="220" height="12" fill="#8a5a3a" />
  <rect x="716" y="1080" width="38" height="40" rx="6" fill="#d9a441" /><rect x="770" y="1074" width="38" height="46" rx="6" fill="#c25b3f" /><rect x="824" y="1084" width="38" height="36" rx="6" fill="#7da35a" />
  {rays}
  <g fill="#7a4e32"><rect x="842" y="1300" width="16" height="190" rx="6" /><rect x="942" y="1300" width="16" height="190" rx="6" /><rect x="834" y="1290" width="132" height="26" rx="10" fill="#8f5f3f" /><rect x="850" y="1354" width="100" height="12" rx="5" /><rect x="874" y="1316" width="10" height="40" /><rect x="916" y="1316" width="10" height="40" /></g>
  {place(m, COWOK, 250, 1760, extra=carry)}
  {place(f, CEWEK, 900, 1760)}
  <rect x="40" y="1426" width="440" height="26" rx="6" fill="#f3e6d0" /><rect x="52" y="1452" width="416" height="320" fill="#b88a5a" />
  <rect x="72" y="1472" width="180" height="280" rx="8" fill="#a87a4c" /><rect x="268" y="1472" width="180" height="280" rx="8" fill="#a87a4c" />
  <g id="{sc}-ket"><path d="M392,1426 L456,1426 L450,1368 Q424,1350 398,1368Z" fill="#c25b3f" /><path d="M396,1386 L362,1366" stroke="#c25b3f" stroke-width="10" stroke-linecap="round" />
    <path d="M404,1360 q20,-26 40,0" fill="none" stroke="#3a2a25" stroke-width="6" /></g>
  {steam(sc, "kt", 362, 1356, 1)}
  <g id="{sc}-cc">{tea_fill(1, 280)}{tea_fill(2, 326)}{cup(280, 1426, fill="#f3ece0", tea="none")}{cup(326, 1426, fill="#f3ece0", tea="none")}</g>
  <rect x="520" y="1478" width="490" height="26" rx="6" fill="#8a5a3a" /><rect x="530" y="1504" width="470" height="60" fill="#6b4329" />
  <rect x="548" y="1564" width="24" height="210" fill="#4f311f" /><rect x="958" y="1564" width="24" height="210" fill="#4f311f" />
  <g id="{sc}-t1" opacity="0">{cup(610, 1478, fill="#f3ece0")}</g>
  <g id="{sc}-t2" opacity="0">{cup(860, 1478, fill="#f3ece0")}</g>
  {steam(sc, "s1", 610, 1430, 2)}{steam(sc, "s2", 860, 1430, 2)}
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sun)" />'''
    fh, fj = frame_common(sc, D, "DAPUR · PAGI", hold=True)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["c6"], big_last=True)
    WALK_A, WALK_D = 3.5, 1.7
    js = base_js(m) + base_face(m) + base_js(f) + base_face(f) + [
        f'faceSet(tl, "{m}", 0, "open", "soft", false);', f'faceSet(tl, "{f}", 0, "open", "flat", true);',
        f'tl.set("#{f}-pos", {{ x: 340 }}, 0);',
        f'tl.set(["#{sc}-tf1", "#{sc}-tf2"], {{ scaleY: 0, svgOrigin: "0 1426" }}, 0);',
        f'tl.set("#{m}-glow", {{ scale: 0.6, svgOrigin: "{PV["glow"]}" }}, 0);', f'tl.set("#{f}-glow", {{ scale: 0.6, svgOrigin: "{PV["glow"]}" }}, 0);',
        FT(f"#{sc}-cam", 'scale: 1.0, x: 30, svgOrigin: "560 1400"', f'scale: 1.07, x: -30, svgOrigin: "560 1400", duration: {D}, ease: "sine.inOut"', 0),
        f'gsap.utils.toArray("#root .{sc}-ray").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0.14 }}, {{ opacity: 0.26, duration: 2.2 + i * 0.4, ease: "sine.inOut", yoyo: true, repeat: 4 }}, i * 0.3); }});',
        FT(f"#{sc}-sunc", 'scale: 1, svgOrigin: "370 960"', 'scale: 1.08, svgOrigin: "370 960", duration: 2, yoyo: true, repeat: 6, ease: "sine.inOut"', 0),
        tick_js(f"#{sc}-sec", "800 1000", D),
        steam_js(sc, "kt", 3.6, 0.5),
        # menuang dua gelas
        f'blink(tl, "{m}", 0.5);',
        FT(f"#{m}-eyeballs", "x: 0, y: 0", "x: 4, y: 5, duration: 0.3", 0.5),
        R(m, "armR", 0, -28, 0.4, 0.6), R(m, "armR", -28, 0, 0.4, 3.0),
        FT(f"#{sc}-ket", 'rotation: 0, svgOrigin: "450 1426"', 'rotation: -32, svgOrigin: "450 1426", duration: 0.5, ease: "power2.inOut"', 0.9),
        FT(f"#{sc}-ket", 'rotation: -32, svgOrigin: "450 1426"', 'rotation: 0, svgOrigin: "450 1426", duration: 0.5, ease: "power2.inOut"', 2.8),
        FT(f"#{sc}-tf2", 'scaleY: 0, svgOrigin: "0 1426"', 'scaleY: 1, svgOrigin: "0 1426", duration: 0.8, ease: "sine.inOut"', 1.3),
        FT(f"#{sc}-tf1", 'scaleY: 0, svgOrigin: "0 1426"', 'scaleY: 1, svgOrigin: "0 1426", duration: 0.8, ease: "sine.inOut"', 2.1),
        f'faceSet(tl, "{m}", 2.2, "open", "smile", false);',
        # bawa ke meja
        f'tl.set("#{sc}-cc", {{ opacity: 0 }}, {WALK_A - 0.1});', f'tl.set("#{m}-carry", {{ opacity: 1 }}, {WALK_A - 0.1});',
        FT(f"#{m}-eyeballs", "x: 4, y: 5", "x: 5, y: 0, duration: 0.3", WALK_A - 0.1),
        FT(f"#{m}-pos", "x: 0", f'x: 390, duration: {WALK_D}, ease: "power1.inOut"', WALK_A),
    ] + walk_js(m, WALK_A, WALK_D, step=0.5, amp=14, bob=6, arms=False) + [
        f'tl.set("#{m}-carry", {{ opacity: 0 }}, {WALK_A + WALK_D + 0.05});',
        f'tl.set("#{sc}-t1", {{ opacity: 1 }}, {WALK_A + WALK_D + 0.05});', f'tl.set("#{sc}-t2", {{ opacity: 1 }}, {WALK_A + WALK_D + 0.05});',
        steam_js(sc, "s1", D - 5.3, 0.5).replace("tl.add(s, i * 0.55)", f"tl.add(s, {WALK_A + WALK_D + 0.2} + i * 0.55)"),
        steam_js(sc, "s2", D - 5.3, 0.5).replace("tl.add(s, i * 0.55)", f"tl.add(s, {WALK_A + WALK_D + 0.4} + i * 0.55)"),
        # sodorkan gelas kedua ke kursi yang semalam kosong
        R(m, "armR", 0, -32, 0.4, 5.4), R(m, "armR", -32, 0, 0.5, 6.4),
        FT(f"#{sc}-t2", "x: -16", 'x: 0, duration: 0.4, ease: "power2.out"', 5.45),
        # dia datang
        FT(f"#{f}-pos", "x: 340", 'x: 0, duration: 1.5, ease: "power1.out"', 5.6),
    ] + walk_js(f, 5.6, 1.5, step=0.5, amp=14, bob=6) + [
        FT(f"#{f}-eyeballs", "x: 0, y: 0", "x: -2, y: 6, duration: 0.3", 7.15), R(f, "head", 0, -4, 0.4, 7.15),
        f'faceSet(tl, "{f}", 7.4, "open", "soft", true);',
        FT(f"#{m}-eyeballs", "x: 5, y: 0", "x: 6, y: 0, duration: 0.2", 6.6),
    ] + talk(m, [7.39, 7.55, 7.72, 7.9, 8.05], rest="smile") + [
        # senyum ragu -> senyum tulus
        FT(f"#{f}-eyeballs", "x: -2, y: 6", "x: -6, y: 0, duration: 0.3", 8.6), R(f, "head", -4, 3, 0.4, 8.6),
        f'faceSet(tl, "{f}", 8.8, "open", "smile", true);',
        f'faceSet(tl, "{f}", 9.6, "happy", "smile", false);', f'faceSet(tl, "{m}", 9.8, "happy", "smile", false);',
        R(f, "armL", 0, 18, 0.5, 10.4),
        FT(f"#{m}-glow", f'opacity: 0, scale: 0.6, svgOrigin: "{PV["glow"]}"', f'opacity: 0.9, scale: 1.2, svgOrigin: "{PV["glow"]}", duration: 2.2, ease: "power2.out"', 10.2),
        FT(f"#{f}-glow", f'opacity: 0, scale: 0.6, svgOrigin: "{PV["glow"]}"', f'opacity: 0.9, scale: 1.2, svgOrigin: "{PV["glow"]}", duration: 2.2, ease: "power2.out"', 10.4),
        f'blink(tl, "{f}", 12.6);', f'blink(tl, "{m}", 13.3);',
        f'tl.fromTo("#{m}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ scaleY: 1.012, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: 3, svgOrigin: "{PV["torso"]}", immediateRender: false }}, 10.0);',
    ] + fj + sub_js(sc + "-sub", w, LAYOUT["c6"], D, hold_last=True)
    write("k6", body, js, "\n    #s6-tagA { color: rgba(70, 42, 24, 0.9); }")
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
