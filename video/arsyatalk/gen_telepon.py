#!/usr/bin/env python3
"""Generator untuk proyek HyperFrames 'telepon-ibu'.
Menulis index.html + compositions/{kos,ibu,akhir}.html dengan rig karakter yang sama."""
import math, os, random, sys

OUT = sys.argv[1]
os.makedirs(f"{OUT}/compositions", exist_ok=True)

SKIN, SKIN_D = "#d9a07a", "#c08560"
INK = "#1d1a1f"

# ---------- karakter ----------
def face(p, cx, cy):
    """Mata & mulut dengan beberapa state; cx,cy = pusat wajah."""
    lx, rx, ey = cx - 22, cx + 22, cy - 2
    return f'''
    <g id="{p}-eyes-happy" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round">
      <path d="M{lx-12},{ey} q12,-13 24,0" /><path d="M{rx-12},{ey} q12,-13 24,0" />
    </g>
    <g id="{p}-eyes-open" opacity="0">
      <g id="{p}-eyeballs" fill="{INK}">
        <ellipse cx="{lx}" cy="{ey+6}" rx="6.5" ry="8" /><ellipse cx="{rx}" cy="{ey+6}" rx="6.5" ry="8" />
      </g>
      <g fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round">
        <path d="M{lx-12},{ey-14} L{lx+10},{ey-20}" /><path d="M{rx-10},{ey-20} L{rx+12},{ey-14}" />
      </g>
    </g>
    <circle cx="{lx-8}" cy="{cy+28}" r="11" fill="#e07a6a" opacity="0.28" />
    <circle cx="{rx+8}" cy="{cy+28}" r="11" fill="#e07a6a" opacity="0.28" />
    <path id="{p}-mouth-smile" d="M{cx-17},{cy+32} q17,15 34,0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" />
    <ellipse id="{p}-mouth-talk" cx="{cx}" cy="{cy+36}" rx="11" ry="8" fill="#6b2b2b" opacity="0" />
    <path id="{p}-mouth-flat" d="M{cx-12},{cy+38} q12,-4 24,0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="0" />'''

def guy(p):
    hood = "#55688e"
    return f'''
  <g id="{p}-guy">
    <path d="M440,1545 Q520,1380 575,1400 Q640,1420 650,1630" fill="none" stroke="#2b3247" stroke-width="64" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M488,1556 Q575,1412 624,1432 Q690,1452 702,1642" fill="none" stroke="#323a52" stroke-width="64" stroke-linecap="round" stroke-linejoin="round" />
    <ellipse cx="668" cy="1654" rx="48" ry="18" fill="#e8e4dc" /><ellipse cx="722" cy="1664" rx="48" ry="18" fill="#dcd7ce" />
    <g id="{p}-torso">
      <path d="M352,1262 Q430,1236 512,1262 Q542,1400 517,1566 L370,1566 Q330,1400 352,1262Z" fill="{hood}" />
      <path d="M372,1262 Q432,1306 492,1262" fill="none" stroke="#46577a" stroke-width="16" stroke-linecap="round" />
      <line x1="418" y1="1290" x2="414" y2="1350" stroke="#e8e4dc" stroke-width="4" stroke-linecap="round" />
      <line x1="446" y1="1290" x2="450" y2="1350" stroke="#e8e4dc" stroke-width="4" stroke-linecap="round" />
    </g>
    <path d="M505,1292 Q578,1350 592,1410" fill="none" stroke="{hood}" stroke-width="44" stroke-linecap="round" />
    <circle cx="600" cy="1420" r="21" fill="{SKIN}" />
    <rect x="414" y="1222" width="32" height="34" fill="{SKIN_D}" />
    <g id="{p}-head">
      <ellipse cx="368" cy="1178" rx="13" ry="18" fill="{SKIN_D}" />
      <ellipse cx="430" cy="1170" rx="64" ry="72" fill="{SKIN}" />
      <path d="M364,1168 Q352,1086 432,1084 Q512,1084 500,1160 Q486,1118 440,1124 Q400,1120 376,1146 Q368,1156 364,1168Z" fill="{INK}" />
      {face(p, 432, 1172)}
    </g>
    <g id="{p}-arm">
      <path d="M362,1288 L304,1356 L350,1226" fill="none" stroke="{hood}" stroke-width="44" stroke-linecap="round" stroke-linejoin="round" />
      <rect x="331" y="1146" width="34" height="76" rx="8" fill="#15171f" transform="rotate(-10 348 1184)" />
      <circle cx="352" cy="1214" r="21" fill="{SKIN}" />
    </g>
  </g>'''

def mom(p):
    top, hij = "#a0684f", "#6e5a8c"
    return f'''
  <g id="{p}-mom">
    <g id="{p}-body">
      <path d="M466,1292 Q560,1262 654,1292 Q684,1400 674,1470 L446,1470 Q436,1400 466,1292Z" fill="{top}" />
      <path d="M470,1340 q20,-12 40,0 t40,0 t40,0 t40,0 t40,0" fill="none" stroke="#c48a5e" stroke-width="5" opacity="0.7" />
      <path d="M470,1390 q20,-12 40,0 t40,0 t40,0 t40,0 t40,0" fill="none" stroke="#c48a5e" stroke-width="5" opacity="0.7" />
      <path d="M476,1110 Q560,1046 644,1110 L672,1306 Q560,1336 448,1306 Z" fill="{hij}" />
      <path d="M484,1322 Q470,1420 540,1452" fill="none" stroke="{top}" stroke-width="42" stroke-linecap="round" />
      <circle cx="548" cy="1454" r="20" fill="{SKIN}" />
      <g id="{p}-head">
        <ellipse cx="560" cy="1150" rx="84" ry="90" fill="{hij}" />
        <ellipse cx="560" cy="1170" rx="58" ry="64" fill="{SKIN}" />
        <path d="M502,1150 Q560,1096 618,1150 Q600,1118 560,1116 Q520,1118 502,1150Z" fill="#5d4b78" />
        <g stroke="#b07a58" stroke-width="2.5" fill="none" stroke-linecap="round" opacity="0.8">
          <path d="M514,1178 l-8,4" /><path d="M606,1178 l8,4" />
        </g>
        {face(p, 560, 1172)}
      </g>
      <g id="{p}-arm">
        <path d="M648,1312 L700,1384 L634,1220" fill="none" stroke="{top}" stroke-width="42" stroke-linecap="round" stroke-linejoin="round" />
        <rect x="610" y="1140" width="34" height="76" rx="8" fill="#15171f" transform="rotate(10 627 1178)" />
        <circle cx="632" cy="1212" r="20" fill="{SKIN}" />
      </g>
    </g>
  </g>'''

# ---------- dunia ----------
def kos_world(p, seed=3):
    rnd = random.Random(seed)
    lights, rain = [], []
    bld = ""
    x = 170
    for w, h in [(120, 300), (90, 420), (150, 250), (110, 380), (130, 300), (120, 460)]:
        y = 980 - h
        bld += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0d1322" />'
        for row in range(y + 24, 960, 44):
            for col in range(x + 16, x + w - 16, 30):
                if rnd.random() < 0.42:
                    i = len(lights)
                    lights.append(i)
                    bld += f'<rect id="{p}-lt{i}" class="{p}-lt" x="{col}" y="{row}" width="12" height="16" fill="#ffd27a" opacity="0.8" />'
        x += w + 4
    for i in range(46):
        rx, ry = rnd.uniform(170, 910), rnd.uniform(300, 1000)
        rain.append(i)
        bld += f'<line class="{p}-rain" x1="{rx:.0f}" y1="{ry:.0f}" x2="{rx-8:.0f}" y2="{ry+46:.0f}" stroke="#a9bde3" stroke-width="2.5" opacity="{rnd.uniform(.25,.55):.2f}" />'
    drops = "".join(f'<circle cx="{rnd.uniform(180,900):.0f}" cy="{rnd.uniform(440,960):.0f}" r="{rnd.uniform(3,7):.1f}" fill="#c8d6f0" opacity="0.35" />' for _ in range(26))
    return f'''
  <defs>
    <linearGradient id="{p}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1122" /><stop offset="1" stop-color="#1d2c4d" /></linearGradient>
    <radialGradient id="{p}-lamp" cx="930" cy="1330" r="620" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffc874" stop-opacity="0.55" /><stop offset="1" stop-color="#ffc874" stop-opacity="0" /></radialGradient>
    <radialGradient id="{p}-screen" cx="350" cy="1190" r="160" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#9fc0ff" stop-opacity="0.35" /><stop offset="1" stop-color="#9fc0ff" stop-opacity="0" /></radialGradient>
    <clipPath id="{p}-win"><rect x="170" y="430" width="740" height="540" /></clipPath>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#1f2638" />
  <g clip-path="url(#{p}-win)">
    <rect x="170" y="430" width="740" height="540" fill="url(#{p}-sky)" />
    {bld}
    {drops}
  </g>
  <rect x="160" y="420" width="760" height="560" fill="none" stroke="#11151f" stroke-width="22" />
  <line x1="540" y1="420" x2="540" y2="980" stroke="#11151f" stroke-width="14" />
  <rect x="140" y="980" width="800" height="22" fill="#2b3348" />
  <rect x="-400" y="1560" width="1880" height="800" fill="#151a26" />
  <g stroke="#1c2232" stroke-width="3">{"".join(f'<line x1="-400" y1="{y}" x2="1480" y2="{y}" />' for y in (1640, 1740, 1860, 2000))}</g>
  <rect x="-60" y="1330" width="380" height="160" rx="18" fill="#39435e" />
  <rect x="-60" y="1310" width="380" height="50" rx="16" fill="#e2dccf" />
  <path d="M-60,1380 Q140,1350 330,1420 L330,1490 L-60,1490Z" fill="#6c5a8a" />
  <rect x="860" y="1240" width="180" height="22" fill="#5a4a3a" />
  <path d="M900,1240 L920,1160 L980,1160 L1000,1240Z" fill="#ffd796" />
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{p}-lamp)" />
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{p}-screen)" />
  <g id="{p}-floor">
    <g transform="translate(840 1588)">
      <path d="M-42,0 L42,0 L32,86 L-32,86Z" fill="#f1ede4" />
      <rect x="-40" y="22" width="80" height="22" fill="#c9412f" />
      <ellipse cx="0" cy="0" rx="42" ry="10" fill="#e2d6bf" />
      <line x1="10" y1="-6" x2="40" y2="-70" stroke="#d9cba6" stroke-width="6" stroke-linecap="round" />
      <text x="0" y="39" text-anchor="middle" font-family="Poppins" font-size="13" font-weight="700" fill="#fff">MIE</text>
    </g>
    <g transform="translate(560 1720) rotate(-8)">
      <rect x="-120" y="-70" width="240" height="150" rx="4" fill="#ece7dc" />
      <text x="-100" y="-30" font-family="Poppins" font-size="24" font-weight="700" fill="#2b2b2b">TAGIHAN KOS</text>
      <rect x="-100" y="-14" width="170" height="6" fill="#b8b2a6" /><rect x="-100" y="2" width="140" height="6" fill="#b8b2a6" />
      <g transform="rotate(-10 40 46)"><rect x="-20" y="22" width="150" height="44" rx="4" fill="none" stroke="#c9412f" stroke-width="4" />
      <text x="55" y="53" text-anchor="middle" font-family="Poppins" font-size="20" font-weight="700" fill="#c9412f">JATUH TEMPO</text></g>
    </g>
  </g>''', lights, rain


def ibu_world(p):
    return f'''
  <defs>
    <radialGradient id="{p}-glow" cx="560" cy="900" r="1000" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8a5634" stop-opacity="0.9" /><stop offset="1" stop-color="#3a2519" stop-opacity="0" /></radialGradient>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#3a2519" />
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{p}-glow)" />
  <rect x="-400" y="1560" width="1880" height="800" fill="#24160f" />
  <!-- foto anak di dinding -->
  <g transform="translate(250 440) rotate(-3)">
    <rect x="0" y="0" width="190" height="230" fill="#c9a06a" /><rect x="14" y="14" width="162" height="202" fill="#e9dfcc" />
    <path d="M50,216 Q95,150 140,216Z" fill="#55688e" /><circle cx="95" cy="120" r="34" fill="{SKIN}" />
    <path d="M61,116 Q60,82 96,82 Q130,82 129,112 Q112,96 95,98 Q76,98 61,116Z" fill="{INK}" />
    <rect x="62" y="70" width="66" height="10" fill="{INK}" /><path d="M95,60 L140,74 L95,88 L50,74Z" fill="{INK}" />
    <path d="M83,128 q12,9 24,0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" />
  </g>
  <!-- jam dinding -->
  <g>
    <circle cx="820" cy="540" r="70" fill="#efe4d1" stroke="#24160f" stroke-width="8" />
    <line x1="820" y1="540" x2="820" y2="504" stroke="#24160f" stroke-width="7" stroke-linecap="round" />
    <line x1="820" y1="540" x2="786" y2="536" stroke="#24160f" stroke-width="5" stroke-linecap="round" />
    <line id="{p}-sec" x1="820" y1="550" x2="820" y2="482" stroke="#b5452f" stroke-width="3" stroke-linecap="round" />
    <circle cx="820" cy="540" r="6" fill="#b5452f" />
  </g>
  {mom(p)}
  <!-- meja -->
  <rect x="150" y="1460" width="780" height="28" fill="#7a4e32" />
  <rect x="150" y="1488" width="780" height="34" fill="#5e3b27" />
  <rect x="190" y="1522" width="30" height="220" fill="#4a2e1f" /><rect x="860" y="1522" width="30" height="220" fill="#4a2e1f" />
  <g id="{p}-tea">
    <ellipse cx="370" cy="1458" rx="62" ry="12" fill="#e9dcc5" />
    <path d="M330,1388 L410,1388 L400,1452 L340,1452Z" fill="#f3ece0" />
    <ellipse cx="370" cy="1388" rx="40" ry="9" fill="#8a4f24" />
    <path d="M410,1400 q26,4 18,26 q-6,12 -22,10" fill="none" stroke="#f3ece0" stroke-width="7" />
    <path class="{p}-steam" d="M360,1374 q-10,-18 0,-36 q10,-18 0,-36" fill="none" stroke="#fff3e0" stroke-width="5" stroke-linecap="round" opacity="0" />
    <path class="{p}-steam" d="M382,1378 q-10,-18 0,-36 q10,-18 0,-36" fill="none" stroke="#fff3e0" stroke-width="4" stroke-linecap="round" opacity="0" />
  </g>
  <g id="{p}-meds">
    <g transform="translate(700 1430) rotate(-6)">
      <rect x="-50" y="-26" width="100" height="52" rx="6" fill="#cfd5dd" />
      {"".join(f'<circle cx="{-32+c*21}" cy="{-11+r*22}" r="7" fill="#e9edf2" stroke="#aab3bf" stroke-width="2" />' for r in range(2) for c in range(4))}
    </g>
    <g transform="translate(830 1418) rotate(5)">
      <rect x="-70" y="-46" width="140" height="92" rx="3" fill="#f6f2ea" />
      <text x="0" y="-16" text-anchor="middle" font-family="Poppins" font-size="19" font-weight="700" fill="#b5452f">HASIL LAB</text>
      <rect x="-52" y="0" width="104" height="5" fill="#c9c2b6" /><rect x="-52" y="14" width="80" height="5" fill="#c9c2b6" /><rect x="-52" y="28" width="94" height="5" fill="#c9c2b6" />
    </g>
  </g>'''


# ---------- potongan skrip ----------
JS_HELPERS = r'''
    const wrapY = (span) => (v) => ((((parseFloat(v) + span / 2) % span) + span) % span - span / 2) + "px";
    function talk(tl, sel, at, n) {
      tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: 0.01, repeat: n * 2 - 1, yoyo: true, repeatDelay: 0.11, ease: "none" }, at);
    }
    function sadden(tl, p, at, headOrigin) {
      // take: antisipasi kecil, wajah berubah, lalu mengendap
      tl.fromTo(`#${p}-head`, { rotation: 0, scaleY: 1, svgOrigin: headOrigin }, { keyframes: [
        { scaleY: 1.03, rotation: -2, duration: 0.12, ease: "power2.out" },
        { scaleY: 0.97, rotation: 7, duration: 0.2, ease: "power2.in" },
        { scaleY: 1, rotation: 6, duration: 0.35, ease: "power3.out" } ], svgOrigin: headOrigin }, at);
      tl.fromTo(`#${p}-eyes-happy`, { opacity: 1 }, { opacity: 0, duration: 0.08 }, at + 0.2);
      tl.fromTo(`#${p}-eyes-open`, { opacity: 0 }, { opacity: 1, duration: 0.08 }, at + 0.2);
      tl.fromTo(`#${p}-mouth-smile`, { opacity: 1 }, { opacity: 0, duration: 0.1 }, at + 0.24);
      tl.fromTo(`#${p}-mouth-flat`, { opacity: 0 }, { opacity: 1, duration: 0.1 }, at + 0.24);
    }
    // subtitle: satu baris di tengah, kata masuk dengan blur, keluar sebagai satu baris
    function lineIn(tl, sel, at) {
      tl.fromTo(`${sel} .w`, { opacity: 0, filter: "blur(10px)", y: 6 }, { opacity: 1, filter: "blur(0px)", y: 0, duration: 0.22, stagger: 0.08, ease: "power3.out" }, at);
    }
    function lineOut(tl, sel, at) {
      tl.fromTo(sel, { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(10px)", duration: 0.18, ease: "power2.in", immediateRender: false }, at);
    }
    function strike(tl, sel, at) {
      tl.fromTo(`${sel} .strike`, { scaleX: 0, transformOrigin: "0% 50%" }, { scaleX: 1, duration: 0.28, ease: "power2.inOut" }, at);
      tl.fromTo(`${sel} .lie`, { color: "#ffffff" }, { color: "#ffb3ad", duration: 0.25, immediateRender: false }, at + 0.05);
    }
    function blink(tl, p, at, origin) {
      tl.fromTo(`#${p}-eyeballs`, { scaleY: 1, svgOrigin: origin }, { keyframes: [{ scaleY: 0.1, duration: 0.06 }, { scaleY: 1, duration: 0.09 }], svgOrigin: origin }, at);
    }
'''

def city_js(p, lights, rain, dur, seed=11):
    rnd = random.Random(seed)
    js = []
    for i in lights:
        if rnd.random() < 0.3:
            at = rnd.uniform(0.1, dur - 0.3)
            js.append(f'tl.fromTo("#{p}-lt{i}", {{ opacity: 0.8 }}, {{ opacity: 0.12, duration: 0.05, yoyo: true, repeat: 1, repeatDelay: {rnd.uniform(0.15,0.6):.2f} }}, {at:.2f});')
    js.append(f'''gsap.utils.toArray("#root .{p}-rain").forEach((el, i) => {{
      tl.fromTo(el, {{ x: 0, y: 0 }}, {{ x: -{int(dur*170)}, y: {int(dur*1000)}, duration: {dur}, ease: "none", modifiers: {{ y: wrapY(620), x: (v) => (parseFloat(v) % 110) + "px" }} }}, 0);
    }});''')
    return "\n    ".join(js)

def steam_js(p, dur):
    reps = math.ceil(dur / 1.5)
    return f'''gsap.utils.toArray("#root .{p}-steam").forEach((el, i) => {{
      const s = gsap.timeline({{ repeat: {reps} }});
      s.fromTo(el, {{ y: 14, opacity: 0 }}, {{ y: -10, opacity: 0.55, duration: 0.75, ease: "sine.out" }})
       .to(el, {{ y: -44, opacity: 0, duration: 0.75, ease: "sine.in" }});
      tl.add(s, i * 0.5);
    }});'''

CSS = '''
    #root { position: absolute; inset: 0; overflow: hidden; background: #111; }
    .art { position: absolute; inset: 0; width: 1080px; height: 1920px; }
    .tag { position: absolute; top: 292px; left: 0; width: 1080px; text-align: center;
      font-family: "Poppins"; font-weight: 500; font-size: 28px; letter-spacing: 0.28em; color: rgba(255, 246, 232, 0.78); }
    .scrim { position: absolute; left: 140px; top: 690px; width: 800px; height: 230px; border-radius: 50%;
      background: radial-gradient(closest-side, rgba(6, 8, 14, 0.62), rgba(6, 8, 14, 0)); }
    .sub { position: absolute; left: 0; top: 760px; width: 1080px; height: 80px; }
    .sub .ln { position: absolute; left: 0; top: 0; width: 1080px; text-align: center; white-space: nowrap;
      font-family: "Poppins"; font-weight: 600; font-size: 56px; line-height: 80px; letter-spacing: -0.01em; color: #fff;
      text-shadow: 0 2px 3px rgba(0, 0, 0, 0.45), 0 8px 34px rgba(0, 0, 0, 0.55); }
    .sub .w { display: inline-block; position: relative; }
    .sub .strike { position: absolute; left: -4px; right: -4px; top: 52%; height: 5px; border-radius: 3px; background: #ff6b62;
      box-shadow: 0 0 12px rgba(255, 107, 98, 0.6); }
    .sub .lie { }
'''

def scene(cid, body, script, extra_css=""):
    return f'''<template>
  <style>{CSS}{extra_css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{JS_HELPERS}
    {script}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
'''

# ---------- KOS ----------
KD = 3.7
kw, kl, kr = kos_world("k")
kos_body = f'''    <svg class="art" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg" data-layout-ignore>
      <g id="k-whip"><g id="k-cam">
{kw}
{guy("k")}
      </g></g>
    </svg>
    <div id="k-tag" class="tag">ANAK · JAKARTA, 23.10</div>
    <div class="scrim" id="k-scrim"></div>
    <div id="k-sub" class="sub clip" data-start="0" data-duration="3.2" data-track-index="2" data-layout-allow-overlap>
      <div id="k-ln1" class="ln"><span class="w">Aku</span> <span class="w">baik</span> <span class="w">kok,</span> <span class="w">Bu.</span></div>
      <div id="k-ln2" class="ln"><span class="w">Makan</span> <span class="w">juga</span> <span class="w lie">teratur.<i class="strike"></i></span></div>
    </div>'''
kos_js = f'''{city_js("k", kl, kr, KD)}
    // bicara sambil tersenyum
    tl.set("#k-mouth-talk", {{ opacity: 0 }}, 0);
    talk(tl, "#k-mouth-talk", 0.0, 3);
    talk(tl, "#k-mouth-talk", 1.32, 3);
    tl.fromTo("#k-head", {{ rotation: 0, svgOrigin: "430 1240" }}, {{ rotation: -4, duration: 0.6, ease: "sine.inOut", yoyo: true, repeat: 1, svgOrigin: "430 1240" }}, 0.1);
    tl.fromTo("#k-torso", {{ scaleY: 1, svgOrigin: "440 1566" }}, {{ scaleY: 1.015, duration: 0.9, ease: "sine.inOut", yoyo: true, repeat: 3, svgOrigin: "440 1566" }}, 0);
    lineOut(tl, "#k-ln1", 1.2);
    lineIn(tl, "#k-ln2", 1.32);
    strike(tl, "#k-ln2", 2.4);
    lineOut(tl, "#k-ln2", 2.98);
    tl.fromTo("#k-scrim", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.25, immediateRender: false }}, 2.98);
    // senyumnya runtuh setelah kalimat selesai
    sadden(tl, "k", 1.85, "430 1240");
    blink(tl, "k", 2.95, "432 1176");
    // kamera turun: yang tidak diceritakan ke Ibu
    tl.fromTo("#k-cam", {{ x: 0, y: 0, scale: 1, svgOrigin: "760 1640" }}, {{ x: -170, y: -400, scale: 1.3, svgOrigin: "760 1640", duration: 1.0, ease: "power2.inOut" }}, 2.05);
    // whip keluar
    tl.fromTo("#k-whip", {{ y: 0, filter: "blur(0px)" }}, {{ y: -520, filter: "blur(22px)", duration: 0.24, ease: "power3.in" }}, {KD-0.24});
    tl.fromTo("#k-tag", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.2, ease: "power3.in" }}, {KD-0.24});'''
open(f"{OUT}/compositions/kos.html", "w").write(scene("kos", kos_body, kos_js))

# ---------- IBU ----------
ID = 4.0
ibu_body = f'''    <svg class="art" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg" data-layout-ignore>
      <g id="i-whip"><g id="i-cam">
{ibu_world("i")}
      </g></g>
      <rect id="i-dip" x="0" y="0" width="1080" height="1920" fill="#000" opacity="0" />
    </svg>
    <div id="i-tag" class="tag">IBU · RUMAH, 23.10</div>
    <div class="scrim" id="i-scrim"></div>
    <div id="i-sub" class="sub clip" data-start="0.15" data-duration="3.3" data-track-index="2" data-layout-allow-overlap>
      <div id="i-ln1" class="ln"><span class="w">Jangan</span> <span class="w">pikirin</span> <span class="w">Ibu,</span> <span class="w">Nak.</span></div>
      <div id="i-ln2" class="ln"><span class="w">Ibu</span> <span class="w lie">sehat<i class="strike"></i></span> <span class="w">kok.</span></div>
    </div>'''
ibu_js = f'''{steam_js("i", ID)}
    tl.fromTo("#i-sec", {{ rotation: 0, svgOrigin: "820 540" }}, {{ rotation: {6*4}, svgOrigin: "820 540", duration: 4, ease: "steps(4)" }}, 0);
    // whip masuk
    tl.fromTo("#i-whip", {{ y: 520, filter: "blur(22px)" }}, {{ y: 0, filter: "blur(0px)", duration: 0.32, ease: "expo.out" }}, 0);
    tl.fromTo("#i-tag", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, ease: "power2.out" }}, 0.1);
    lineIn(tl, "#i-ln1", 0.17);
    lineOut(tl, "#i-ln1", 1.42);
    lineIn(tl, "#i-ln2", 1.55);
    strike(tl, "#i-ln2", 2.75);
    lineOut(tl, "#i-ln2", 3.22);
    tl.fromTo("#i-scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, 0.1);
    tl.fromTo("#i-scrim", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.25, immediateRender: false }}, 3.22);
    tl.set("#i-mouth-talk", {{ opacity: 0 }}, 0);
    talk(tl, "#i-mouth-talk", 0.2, 3);
    talk(tl, "#i-mouth-talk", 1.55, 2);
    tl.fromTo("#i-head", {{ rotation: 0, svgOrigin: "560 1250" }}, {{ rotation: 4, duration: 0.55, ease: "sine.inOut", yoyo: true, repeat: 1, svgOrigin: "560 1250" }}, 0.2);
    // batuk: telepon dijauhkan, badan tersentak dua kali
    tl.fromTo("#i-arm", {{ rotation: 0, svgOrigin: "648 1312" }}, {{ rotation: 14, duration: 0.18, ease: "power2.out", svgOrigin: "648 1312" }}, 2.42);
    tl.fromTo("#i-eyes-happy", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.05 }}, 2.48);
    tl.fromTo("#i-eyes-open", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.05 }}, 2.48);
    tl.fromTo("#i-eyeballs", {{ scaleY: 1, svgOrigin: "560 1176" }}, {{ scaleY: 0.15, duration: 0.06, svgOrigin: "560 1176" }}, 2.50);
    tl.fromTo("#i-mouth-smile", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.05 }}, 2.50);
    tl.fromTo("#i-mouth-flat", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.05 }}, 2.50);
    tl.fromTo("#i-body", {{ y: 0 }}, {{ keyframes: [
      {{ y: -10, duration: 0.07, ease: "power2.out" }}, {{ y: 2, duration: 0.12, ease: "power2.in" }},
      {{ y: -12, duration: 0.07, ease: "power2.out" }}, {{ y: 0, duration: 0.16, ease: "power2.in" }} ] }}, 2.52);
    tl.fromTo("#i-head", {{ rotation: 0, svgOrigin: "560 1250" }}, {{ rotation: -9, duration: 0.2, ease: "power2.out", svgOrigin: "560 1250", immediateRender: false }}, 2.52);
    // senyum dipaksa kembali
    tl.fromTo("#i-eyeballs", {{ scaleY: 0.15, svgOrigin: "560 1176" }}, {{ scaleY: 1, duration: 0.1, svgOrigin: "560 1176", immediateRender: false }}, 3.00);
    tl.fromTo("#i-arm", {{ rotation: 14, svgOrigin: "648 1312" }}, {{ rotation: 0, duration: 0.3, ease: "power2.inOut", svgOrigin: "648 1312", immediateRender: false }}, 3.05);
    // kamera ke meja: obat & hasil lab
    tl.fromTo("#i-cam", {{ x: 0, y: 0, scale: 1, svgOrigin: "770 1440" }}, {{ x: -160, y: -210, scale: 1.32, svgOrigin: "770 1440", duration: 1.0, ease: "power2.inOut" }}, 2.85);
    tl.fromTo("#i-dip", {{ opacity: 0 }}, {{ opacity: 0.4, duration: 0.1 }}, {ID-0.1});'''
open(f"{OUT}/compositions/ibu.html", "w").write(scene("ibu", ibu_body, ibu_js))

# ---------- AKHIR (split screen) ----------
AD = 4.4
aw, al, ar = kos_world("at")
akhir_css = '''
    .pane { position: absolute; left: 0; width: 1080px; height: 956px; overflow: hidden; }
    #a-top { top: 0; } #a-bot { top: 964px; }
    .pane svg { width: 1080px; height: 956px; display: block; }
    #a-line { top: 640px; height: 170px; }
    #a-line .ln { font-size: 50px; }
    #a-line .ln { position: absolute; }
    #a-ln2 { top: 82px !important; }
    #a-line .no { color: #ff9a91; }
    #a-line .hl { color: #ffd27a; }
    #a-scrim { top: 590px; height: 280px; }
'''
akhir_body = f'''    <div id="a-seam" style="position:absolute;inset:0;background:#08090c"></div>
    <div id="a-top" class="pane" data-layout-allow-overflow>
      <svg viewBox="20 880 900 797" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg" data-layout-ignore>
{aw}
{guy("at")}
      </svg>
    </div>
    <div id="a-bot" class="pane" data-layout-allow-overflow>
      <svg viewBox="110 840 900 797" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg" data-layout-ignore>
{ibu_world("ab")}
      </svg>
    </div>
    <div class="scrim" id="a-scrim"></div>
    <div id="a-line" class="sub clip" data-start="1.3" data-duration="{AD-1.3}" data-track-index="2" data-layout-allow-overlap>
      <div id="a-ln1" class="ln"><span class="w">Kita</span> <span class="w">sama-sama</span> <span class="w no">bohong,</span></div>
      <div id="a-ln2" class="ln"><span class="w">biar</span> <span class="w">yang</span> <span class="w">di</span> <span class="w">sana</span> <span class="w hl">tenang.</span></div>
    </div>'''
akhir_js = f'''{city_js("at", al, ar, AD)}
    {steam_js("ab", AD)}
    tl.fromTo("#a-top", {{ y: -956 }}, {{ y: 0, duration: 0.55, ease: "expo.out" }}, 0);
    tl.fromTo("#a-bot", {{ y: 956 }}, {{ y: 0, duration: 0.55, ease: "expo.out" }}, 0.06);
    // keduanya menurunkan telepon, bergantian
    tl.fromTo("#at-arm", {{ rotation: 0, svgOrigin: "362 1288" }}, {{ rotation: -118, duration: 0.7, ease: "power2.inOut", svgOrigin: "362 1288" }}, 0.6);
    sadden(tl, "at", 0.75, "430 1240");
    tl.fromTo("#ab-arm", {{ rotation: 0, svgOrigin: "648 1312" }}, {{ rotation: 112, duration: 0.7, ease: "power2.inOut", svgOrigin: "648 1312" }}, 0.95);
    sadden(tl, "ab", 1.1, "560 1250");
    blink(tl, "at", 2.4, "432 1176");
    blink(tl, "ab", 2.9, "560 1176");
    tl.fromTo("#a-scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, 1.2);
    lineIn(tl, "#a-ln1", 1.35);
    lineIn(tl, "#a-ln2", 2.05);'''
open(f"{OUT}/compositions/akhir.html", "w").write(scene("akhir", akhir_body, akhir_js, akhir_css))

# ---------- ROOT ----------
total = KD + ID + AD
def host(cid, start, dur):
    return f'''      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html"
        data-start="{start}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics"
        data-width="1080" data-height="1920"></div>'''
open(f"{OUT}/compositions/handle.html", "w").write(('''<template>
  <style>
    #root { position: absolute; inset: 0; pointer-events: none; }
    #h-pos { position: absolute; left: 0; top: 344px; width: 1080px; display: flex; justify-content: center; }
    #h-handle { display: flex; align-items: center; gap: 10px;
      padding: 8px 18px 9px 10px; border-radius: 999px; background: rgba(10, 12, 18, 0.5);
      border: 2px solid rgba(255, 255, 255, 0.28);
      font-family: "Nunito"; font-weight: 800; font-size: 28px; color: #fff; }
    #h-dot { width: 30px; height: 30px; border-radius: 50%; background: radial-gradient(circle at 35% 35%, #ffd27a, #f08a5d 60%, #b5452f); }
  </style>
  <div id="root" data-composition-id="handle" data-width="1080" data-height="1920">
    <div id="h-pos"><div id="h-handle"><span id="h-dot"></span><span id="h-name" data-var-text="handle">@arsyatalk</span></div></div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    // adegan split: tag pindah ke garis tengah di antara dua layar
    tl.fromTo("#h-pos", { y: 0 }, { y: 592, duration: 0.01 }, SPLIT_AT);
    window.__timelines["handle"] = tl;
  </script>
</template>
''').replace("SPLIT_AT", str(round(KD + ID + 0.05, 2))))
open(f"{OUT}/index.html", "w").write(f'''<!doctype html>
<html lang="id" data-composition-variables='[{{"id":"handle","type":"string","label":"Handle","default":"@arsyatalk"}}]'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #08090c; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total:.1f}" data-width="1080" data-height="1920">
{host("kos", 0, KD)}
{host("ibu", KD, ID)}
{host("akhir", round(KD+ID, 2), AD)}
      <div id="handle" data-composition-id="handle" data-composition-src="compositions/handle.html"
        data-start="0" data-duration="{total:.1f}" data-track-index="2" data-track-kind="graphics"
        data-width="1080" data-height="1920" style="z-index:10"></div>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
''')
print("ok", total)
