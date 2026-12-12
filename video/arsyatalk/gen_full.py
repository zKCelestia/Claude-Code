#!/usr/bin/env python3
"""Generator HyperFrames untuk film penuh 'Telepon Ibu' (naskah: Muse/Asa, konsep: Liz).
Pemakaian: python3 gen_full.py <folder-proyek>"""
import math, os, random, sys

OUT = sys.argv[1]
os.makedirs(f"{OUT}/compositions", exist_ok=True)

SKIN, SKIN_D = "#d9a07a", "#c08560"
INK = "#1d1a1f"

# =====================================================================
# RIG KARAKTER
# =====================================================================
def face(p, cx, cy):
    lx, rx, ey = cx - 22, cx + 22, cy - 2
    return f'''
    <g id="{p}-eyes-happy" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round">
      <path d="M{lx-12},{ey} q12,-13 24,0" /><path d="M{rx-12},{ey} q12,-13 24,0" />
    </g>
    <g id="{p}-eyes-open" opacity="0">
      <g id="{p}-eyeballs" fill="{INK}">
        <ellipse cx="{lx}" cy="{ey+6}" rx="6.5" ry="8" /><ellipse cx="{rx}" cy="{ey+6}" rx="6.5" ry="8" />
        <circle cx="{lx+2}" cy="{ey+3}" r="2" fill="#fff" opacity="0.9" /><circle cx="{rx+2}" cy="{ey+3}" r="2" fill="#fff" opacity="0.9" />
      </g>
      <g fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round">
        <path d="M{lx-12},{ey-14} L{lx+10},{ey-20}" /><path d="M{rx-10},{ey-20} L{rx+12},{ey-14}" />
      </g>
    </g>
    <g id="{p}-tears" opacity="0">
      <path d="M{lx-9},{ey+17} q9,5 18,0" fill="none" stroke="#bfe0ff" stroke-width="4" stroke-linecap="round" />
      <path d="M{rx-9},{ey+17} q9,5 18,0" fill="none" stroke="#bfe0ff" stroke-width="4" stroke-linecap="round" />
      <path id="{p}-tear" d="M{rx+6},{ey+18} q5,9 0,13 q-5,-4 0,-13Z" fill="#cfe8ff" />
    </g>
    <circle cx="{lx-8}" cy="{cy+28}" r="11" fill="#e07a6a" opacity="0.28" />
    <circle cx="{rx+8}" cy="{cy+28}" r="11" fill="#e07a6a" opacity="0.28" />
    <path id="{p}-mouth-smile" d="M{cx-17},{cy+32} q17,15 34,0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" />
    <ellipse id="{p}-mouth-talk" cx="{cx}" cy="{cy+36}" rx="11" ry="8" fill="#6b2b2b" opacity="0" />
    <path id="{p}-mouth-flat" d="M{cx-12},{cy+38} q12,-4 24,0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="0" />'''


def guy(p, letter=False):
    hood = "#55688e"
    crumple = ""
    if letter:
        crumple = f'''
    <g id="{p}-letter">
      <path d="M560,1392 L588,1380 L606,1394 L630,1386 L642,1410 L634,1436 L646,1452 L620,1462 L600,1452 L578,1462 L566,1440 L552,1430 Z" fill="#f2eee6" stroke="#cfc8ba" stroke-width="2" />
      <path d="M572,1404 L600,1420 L626,1404 M584,1446 L604,1430 L630,1444" fill="none" stroke="#d8d1c3" stroke-width="2" />
      <text x="596" y="1428" text-anchor="middle" font-family="Poppins" font-size="13" font-weight="700" fill="#c9412f" transform="rotate(-8 596 1428)">PHK</text>
    </g>'''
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
    <g id="{p}-hand2">{crumple}
      <circle cx="600" cy="1420" r="21" fill="{SKIN}" />
    </g>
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


def mom(p, dx=0):
    top, hij = "#a0684f", "#6e5a8c"
    return f'''
  <g id="{p}-mom" transform="translate({dx} 0)">
    <g id="{p}-body">
      <path d="M466,1292 Q560,1262 654,1292 Q684,1400 674,1470 L446,1470 Q436,1400 466,1292Z" fill="{top}" />
      <path d="M470,1340 q20,-12 40,0 t40,0 t40,0 t40,0 t40,0" fill="none" stroke="#c48a5e" stroke-width="5" opacity="0.7" />
      <path d="M470,1390 q20,-12 40,0 t40,0 t40,0 t40,0 t40,0" fill="none" stroke="#c48a5e" stroke-width="5" opacity="0.7" />
      <path d="M476,1110 Q560,1046 644,1110 L672,1306 Q560,1336 448,1306 Z" fill="{hij}" />
      <g id="{p}-arm2">
        <path d="M484,1322 Q470,1420 540,1452" fill="none" stroke="{top}" stroke-width="42" stroke-linecap="round" />
        <circle cx="548" cy="1454" r="20" fill="{SKIN}" />
      </g>
      <g id="{p}-head">
        <ellipse cx="560" cy="1150" rx="84" ry="90" fill="{hij}" />
        <ellipse cx="560" cy="1170" rx="58" ry="64" fill="{SKIN}" />
        <path d="M502,1150 Q560,1096 618,1150 Q600,1118 560,1116 Q520,1118 502,1150Z" fill="#5d4b78" />
        <g stroke="#b07a58" stroke-width="2.5" fill="none" stroke-linecap="round" opacity="0.8">
          <path d="M514,1178 l-8,4" /><path d="M606,1178 l8,4" />
        </g>
        {face(p, 560, 1172)}
      </g>
      <g id="{p}-arm2up" opacity="0">
        <path d="M484,1322 Q468,1270 532,1222" fill="none" stroke="{top}" stroke-width="42" stroke-linecap="round" />
        <circle cx="552" cy="1214" r="22" fill="{SKIN}" />
      </g>
      <g id="{p}-arm">
        <path d="M648,1312 L700,1384 L634,1220" fill="none" stroke="{top}" stroke-width="42" stroke-linecap="round" stroke-linejoin="round" />
        <rect x="610" y="1140" width="34" height="76" rx="8" fill="#15171f" transform="rotate(10 627 1178)" />
        <circle cx="632" cy="1212" r="20" fill="{SKIN}" />
      </g>
    </g>
  </g>'''


# =====================================================================
# DUNIA
# =====================================================================
def kos_world(p, rain_n=46, drawer_open=False, laptop_on=False, seed=3):
    rnd = random.Random(seed)
    lights = []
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
                    bld += f'<rect id="{p}-lt{i}" x="{col}" y="{row}" width="12" height="16" fill="#ffd27a" opacity="0.8" />'
        x += w + 4
    rr = random.Random(seed + 100)
    rain = ""
    for i in range(rain_n):
        rx, ry = rr.uniform(170, 910), rr.uniform(300, 1000)
        rain += f'<line class="{p}-rain" x1="{rx:.0f}" y1="{ry:.0f}" x2="{rx-8:.0f}" y2="{ry+46:.0f}" stroke="#a9bde3" stroke-width="2.5" opacity="{rr.uniform(.25,.55):.2f}" />'
    drops = "".join(f'<circle cx="{rr.uniform(180,900):.0f}" cy="{rr.uniform(440,960):.0f}" r="{rr.uniform(3,7):.1f}" fill="#c8d6f0" opacity="0.35" />' for _ in range(26))
    drawer = ""
    if drawer_open:
        drawer = f'''
    <g id="{p}-drawer">
      <path d="M786,1500 L994,1500 L1006,1586 L774,1586 Z" fill="#4a3a28" />
      <path d="M796,1506 L984,1506 L990,1540 L790,1540 Z" fill="#2c2218" />
      <g transform="translate(850 1522) rotate(-6)">
        <rect x="-62" y="-22" width="124" height="46" rx="2" fill="#f4f0e6" />
        <text x="0" y="-4" text-anchor="middle" font-family="Poppins" font-size="15" font-weight="700" fill="#c9412f">SURAT PHK</text>
        <rect x="-44" y="6" width="88" height="3" fill="#c9c2b6" /><rect x="-44" y="13" width="64" height="3" fill="#c9c2b6" />
      </g>
      <g transform="translate(948 1526) rotate(4)">
        <rect x="-30" y="-14" width="60" height="28" rx="5" fill="#6b4a2e" /><rect x="-30" y="-14" width="60" height="8" rx="3" fill="#7c5838" />
      </g>
      <rect x="774" y="1574" width="232" height="16" fill="#3b2e20" />
    </g>'''
    screen = '<rect x="938" y="1308" width="128" height="114" rx="4" fill="#161b27" />'
    if laptop_on:
        screen = f'''<g id="{p}-laptopon">
        <rect x="938" y="1308" width="128" height="114" rx="4" fill="#eef3fb" />
        <rect x="938" y="1308" width="128" height="22" rx="4" fill="#2f6fd6" />
        <text x="1002" y="1324" text-anchor="middle" font-family="Poppins" font-size="11" font-weight="700" fill="#fff">m-Banking</text>
        <text x="950" y="1352" font-family="Poppins" font-size="12" font-weight="500" fill="#6a7487">Saldo</text>
        <text x="950" y="1380" font-family="Poppins" font-size="22" font-weight="700" fill="#c9412f">Rp12.400</text>
        <rect x="950" y="1396" width="80" height="5" fill="#cdd6e4" />
      </g>'''
    return f'''
  <defs>
    <linearGradient id="{p}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1122" /><stop offset="1" stop-color="#1d2c4d" /></linearGradient>
    <radialGradient id="{p}-lamp" cx="950" cy="1180" r="620" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffc874" stop-opacity="0.5" /><stop offset="1" stop-color="#ffc874" stop-opacity="0" /></radialGradient>
    <radialGradient id="{p}-screen" cx="350" cy="1190" r="160" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#9fc0ff" stop-opacity="0.35" /><stop offset="1" stop-color="#9fc0ff" stop-opacity="0" /></radialGradient>
    <radialGradient id="{p}-lap" cx="1000" cy="1370" r="220" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#cfe0ff" stop-opacity="0.45" /><stop offset="1" stop-color="#cfe0ff" stop-opacity="0" /></radialGradient>
    <clipPath id="{p}-win"><rect x="170" y="430" width="740" height="540" /></clipPath>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#1f2638" />
  <g clip-path="url(#{p}-win)">
    <rect x="170" y="430" width="740" height="540" fill="url(#{p}-sky)" />
    {bld}
    <g id="{p}-rainall">{rain}</g>
    {drops}
  </g>
  <rect x="160" y="420" width="760" height="560" fill="none" stroke="#11151f" stroke-width="22" />
  <line x1="540" y1="420" x2="540" y2="980" stroke="#11151f" stroke-width="14" />
  <rect x="140" y="980" width="800" height="22" fill="#2b3348" />
  <!-- jam dinding kos -->
  <g>
    <circle cx="1000" cy="560" r="46" fill="#dfe3ea" stroke="#11151f" stroke-width="6" />
    <line x1="1000" y1="560" x2="1000" y2="534" stroke="#11151f" stroke-width="5" stroke-linecap="round" />
    <line x1="1000" y1="560" x2="1020" y2="566" stroke="#11151f" stroke-width="4" stroke-linecap="round" />
    <line id="{p}-ksec" x1="1000" y1="566" x2="1000" y2="522" stroke="#c9412f" stroke-width="2.5" stroke-linecap="round" />
  </g>
  <rect x="-400" y="1560" width="1880" height="800" fill="#151a26" />
  <g stroke="#1c2232" stroke-width="3">{"".join(f'<line x1="-400" y1="{y}" x2="1480" y2="{y}" />' for y in (1640, 1740, 1860, 2000))}</g>
  <!-- kasur -->
  <rect x="-60" y="1330" width="380" height="160" rx="18" fill="#39435e" />
  <rect x="-60" y="1310" width="380" height="50" rx="16" fill="#e2dccf" />
  <path d="M-60,1380 Q140,1350 330,1420 L330,1490 L-60,1490Z" fill="#6c5a8a" />
  <!-- kipas angin dinding -->
  <g>
    <rect x="86" y="1138" width="28" height="60" rx="6" fill="#2a3144" />
    <circle cx="100" cy="1110" r="62" fill="#2a3144" opacity="0.55" />
    <g id="{p}-fan">
      {"".join(f'<ellipse cx="100" cy="1076" rx="16" ry="34" fill="#b9c3d6" opacity="0.85" transform="rotate({a} 100 1110)" />' for a in (0, 120, 240))}
    </g>
    <circle cx="100" cy="1110" r="62" fill="none" stroke="#8c96aa" stroke-width="4" />
    <circle cx="100" cy="1110" r="12" fill="#6c768c" />
  </g>
  <!-- rak & lampu -->
  <rect x="900" y="1130" width="170" height="18" fill="#5a4a3a" />
  <path d="M940,1130 L958,1064 L1012,1064 L1030,1130Z" fill="#ffd796" />
  <!-- tagihan tertempel di dinding -->
  <g transform="translate(800 1262) rotate(-4)">
    <rect x="-78" y="-58" width="156" height="118" rx="3" fill="#ece7dc" />
    <rect x="-24" y="-66" width="48" height="16" fill="#e9dca8" opacity="0.85" />
    <text x="-62" y="-24" font-family="Poppins" font-size="19" font-weight="700" fill="#2b2b2b">TAGIHAN KOS</text>
    <rect x="-62" y="-12" width="110" height="5" fill="#b8b2a6" /><rect x="-62" y="0" width="90" height="5" fill="#b8b2a6" />
    <g transform="rotate(-9 20 34)"><rect x="-44" y="18" width="128" height="34" rx="4" fill="none" stroke="#c9412f" stroke-width="3.5" />
    <text x="20" y="42" text-anchor="middle" font-family="Poppins" font-size="16" font-weight="700" fill="#c9412f">JATUH TEMPO</text></g>
  </g>
  <!-- meja lipat -->
  <rect x="760" y="1520" width="18" height="80" fill="#3f3224" /><rect x="1056" y="1520" width="18" height="80" fill="#3f3224" />
  <rect x="740" y="1440" width="360" height="24" fill="#6b5640" />
  <rect x="740" y="1464" width="360" height="58" fill="#56442f" />
  <rect x="800" y="1474" width="180" height="38" rx="3" fill="#4d3c29" /><rect x="878" y="1488" width="24" height="7" rx="3" fill="#a8916d" />
  {drawer}
  <!-- mi instan setengah habis, air di gelas plastik -->
  <g>
    <path d="M752,1402 L852,1402 Q846,1442 802,1442 Q758,1442 752,1402Z" fill="#f1ede4" />
    <rect x="752" y="1412" width="100" height="10" fill="#c9412f" opacity="0.85" />
    <ellipse cx="802" cy="1402" rx="50" ry="9" fill="#e7c76a" />
    <path d="M772,1400 q8,-6 16,0 t16,0 t16,0" fill="none" stroke="#c99a3a" stroke-width="3" />
    <line x1="812" y1="1396" x2="858" y2="1346" stroke="#d9cba6" stroke-width="5" stroke-linecap="round" />
    <line x1="820" y1="1398" x2="868" y2="1354" stroke="#d9cba6" stroke-width="5" stroke-linecap="round" />
    <path d="M876,1384 L912,1384 L906,1440 L882,1440 Z" fill="#cfe2f2" opacity="0.55" stroke="#e6f1fa" stroke-width="2" />
    <rect x="879" y="1408" width="30" height="30" fill="#9cc4e4" opacity="0.4" />
  </g>
  <!-- laptop -->
  <rect x="926" y="1296" width="152" height="136" rx="8" fill="#2a2f3a" />
  {screen}
  <path d="M912,1432 L1092,1432 L1100,1442 L904,1442 Z" fill="#3a404d" />
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{p}-lamp)" />
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{p}-screen)" />
  {"" if not laptop_on else f'<rect x="-400" y="-400" width="1880" height="2720" fill="url(#{p}-lap)" />'}''', lights


def ibu_world(p, variant="kitchen"):
    if variant == "kitchen":
        mom_svg = mom(p)
        table = f'''
  <rect x="150" y="1460" width="780" height="28" fill="#7a4e32" />
  <rect x="150" y="1488" width="780" height="34" fill="#5e3b27" />
  <rect x="190" y="1522" width="30" height="220" fill="#4a2e1f" /><rect x="860" y="1522" width="30" height="220" fill="#4a2e1f" />
  <!-- amplop hasil lab, terselip di bawah tatakan -->
  <g transform="translate(300 1452) rotate(-4)">
    <path d="M0,0 L150,-6 L156,14 L6,20 Z" fill="#f6f2ea" stroke="#d9d1c1" stroke-width="2" />
    <text x="14" y="12" font-family="Poppins" font-size="12" font-weight="700" fill="#b5452f">HASIL LAB</text>
  </g>
  <g id="{p}-tea">
    <ellipse cx="400" cy="1458" rx="62" ry="12" fill="#e9dcc5" />
    <path d="M360,1388 L440,1388 L430,1452 L370,1452Z" fill="#f3ece0" />
    <ellipse cx="400" cy="1388" rx="40" ry="9" fill="#8a4f24" />
    <path d="M440,1400 q26,4 18,26 q-6,12 -22,10" fill="none" stroke="#f3ece0" stroke-width="7" />
    <path class="{p}-steam" d="M392,1374 q-10,-18 0,-36 q10,-18 0,-36" fill="none" stroke="#fff3e0" stroke-width="4" stroke-linecap="round" opacity="0" />
  </g>
  <g id="{p}-meds">
    <g transform="translate(700 1400)">
      <rect x="-24" y="-8" width="48" height="66" rx="8" fill="#7a3f1d" />
      <rect x="-26" y="-22" width="52" height="18" rx="4" fill="#f1ede4" />
      <rect x="-20" y="14" width="40" height="28" fill="#f6f2ea" />
      <rect x="-14" y="22" width="28" height="4" fill="#c9412f" /><rect x="-14" y="31" width="20" height="3" fill="#b8b2a6" />
    </g>
    <g transform="translate(800 1440) rotate(-6)">
      <rect x="-50" y="-20" width="100" height="40" rx="6" fill="#cfd5dd" />
      {"".join(f'<circle cx="{-32+c*21}" cy="{-8+r*17}" r="6" fill="#e9edf2" stroke="#aab3bf" stroke-width="2" />' for r in range(2) for c in range(4))}
    </g>
  </g>'''
        extra_wall = ""
    else:  # dining: ibu makan sendirian
        mom_svg = mom(p, dx=-190)
        table = f'''
  <!-- kursi kosong di seberang -->
  <g fill="none" stroke="#6a4430" stroke-width="16" stroke-linejoin="round" stroke-linecap="round">
    <path d="M700,1470 L700,1236 Q700,1218 718,1218 L800,1218 Q818,1218 818,1236 L818,1470" />
    <line x1="700" y1="1270" x2="818" y2="1270" stroke-width="22" />
    <line x1="742" y1="1270" x2="742" y2="1470" stroke-width="10" /><line x1="776" y1="1270" x2="776" y2="1470" stroke-width="10" />
  </g>
  <rect x="100" y="1460" width="880" height="28" fill="#7a4e32" />
  <rect x="100" y="1488" width="880" height="34" fill="#5e3b27" />
  <rect x="140" y="1522" width="30" height="220" fill="#4a2e1f" /><rect x="910" y="1522" width="30" height="220" fill="#4a2e1f" />
  <!-- satu piring, satu gelas -->
  <ellipse cx="370" cy="1458" rx="76" ry="13" fill="#efe6d6" /><ellipse cx="370" cy="1455" rx="52" ry="8" fill="#ded2bd" />
  <path d="M336,1453 Q370,1426 404,1453 Z" fill="#fbf7ee" />
  <path d="M470,1400 L506,1400 L502,1456 L474,1456 Z" fill="#d8ecf5" opacity="0.7" stroke="#eef7fb" stroke-width="2" />
  <!-- di seberang: kosong -->
  <ellipse cx="760" cy="1460" rx="70" ry="10" fill="#6d4630" opacity="0.5" />'''
        extra_wall = '''
  <!-- TV mati di atas bufet -->
  <rect x="860" y="1150" width="240" height="300" fill="#4b2f20" />
  <rect x="872" y="1170" width="216" height="8" fill="#5c3a28" />
  <rect x="876" y="990" width="204" height="150" rx="8" fill="#141416" stroke="#2c2c30" stroke-width="6" />
  <path d="M900,1010 L960,1010 L920,1060 Z" fill="#ffffff" opacity="0.05" />
  <rect x="966" y="1140" width="24" height="12" fill="#2c2c30" />'''
    return f'''
  <defs>
    <radialGradient id="{p}-glow" cx="560" cy="900" r="1000" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8a5634" stop-opacity="0.9" /><stop offset="1" stop-color="#3a2519" stop-opacity="0" /></radialGradient>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#3a2519" />
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{p}-glow)" />
  <rect x="-400" y="1560" width="1880" height="800" fill="#24160f" />
  <g transform="translate(250 440) rotate(-3)">
    <rect x="0" y="0" width="190" height="230" fill="#c9a06a" /><rect x="14" y="14" width="162" height="202" fill="#e9dfcc" />
    <path d="M50,216 Q95,150 140,216Z" fill="#55688e" /><circle cx="95" cy="120" r="34" fill="{SKIN}" />
    <path d="M61,116 Q60,82 96,82 Q130,82 129,112 Q112,96 95,98 Q76,98 61,116Z" fill="{INK}" />
    <rect x="62" y="70" width="66" height="10" fill="{INK}" /><path d="M95,60 L140,74 L95,88 L50,74Z" fill="{INK}" />
    <path d="M83,128 q12,9 24,0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" />
  </g>
  <g>
    <circle cx="820" cy="540" r="70" fill="#efe4d1" stroke="#24160f" stroke-width="8" />
    <line x1="820" y1="540" x2="820" y2="504" stroke="#24160f" stroke-width="7" stroke-linecap="round" />
    <line x1="820" y1="540" x2="786" y2="536" stroke="#24160f" stroke-width="5" stroke-linecap="round" />
    <line id="{p}-sec" x1="820" y1="550" x2="820" y2="482" stroke="#b5452f" stroke-width="3" stroke-linecap="round" />
    <circle cx="820" cy="540" r="6" fill="#b5452f" />
  </g>
  {extra_wall}
  {mom_svg}
  {table}'''


# =====================================================================
# SKRIP BERSAMA
# =====================================================================
JS_HELPERS = r'''
    const wrapY = (span) => (v) => ((((parseFloat(v) + span / 2) % span) + span) % span - span / 2) + "px";
    function sadden(tl, p, at, headOrigin) {
      tl.fromTo(`#${p}-head`, { rotation: 0, scaleY: 1, svgOrigin: headOrigin }, { keyframes: [
        { scaleY: 1.03, rotation: -2, duration: 0.12, ease: "power2.out" },
        { scaleY: 0.97, rotation: 7, duration: 0.2, ease: "power2.in" },
        { scaleY: 1, rotation: 6, duration: 0.35, ease: "power3.out" } ], svgOrigin: headOrigin, immediateRender: false }, at);
      tl.fromTo(`#${p}-eyes-happy`, { opacity: 1 }, { opacity: 0, duration: 0.08, immediateRender: false }, at + 0.2);
      tl.fromTo(`#${p}-eyes-open`, { opacity: 0 }, { opacity: 1, duration: 0.08, immediateRender: false }, at + 0.2);
      tl.fromTo(`#${p}-mouth-smile`, { opacity: 1 }, { opacity: 0, duration: 0.1, immediateRender: false }, at + 0.24);
      tl.fromTo(`#${p}-mouth-flat`, { opacity: 0 }, { opacity: 1, duration: 0.1, immediateRender: false }, at + 0.24);
    }
    function blink(tl, p, at, origin) {
      tl.fromTo(`#${p}-eyeballs`, { scaleY: 1, svgOrigin: origin }, { keyframes: [{ scaleY: 0.1, duration: 0.06 }, { scaleY: 1, duration: 0.09 }], svgOrigin: origin, immediateRender: false }, at);
    }
    function strike(tl, sel, at) {
      tl.fromTo(`${sel} .strike`, { scaleX: 0, transformOrigin: "0% 50%" }, { scaleX: 1, duration: 0.3, ease: "power2.inOut" }, at);
      tl.fromTo(`${sel} .lie`, { color: "#ffffff" }, { color: "#ffb3ad", duration: 0.25, immediateRender: false }, at + 0.05);
    }
    function subOut(tl, sel, at) {
      tl.fromTo(sel, { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(10px)", duration: 0.22, ease: "power2.in", immediateRender: false }, at);
    }
'''

def city_js(p, lights, dur, rain_speed=1000, seed=11):
    rnd = random.Random(seed)
    js = []
    for i in lights:
        if rnd.random() < 0.3:
            at = rnd.uniform(0.1, dur - 0.5)
            js.append(f'tl.fromTo("#{p}-lt{i}", {{ opacity: 0.8 }}, {{ opacity: 0.12, duration: 0.05, yoyo: true, repeat: 1, repeatDelay: {rnd.uniform(0.15,0.6):.2f} }}, {at:.2f});')
    js.append(f'''gsap.utils.toArray("#root .{p}-rain").forEach((el) => {{
      tl.fromTo(el, {{ x: 0, y: 0 }}, {{ x: -{int(dur*rain_speed*0.17)}, y: {int(dur*rain_speed)}, duration: {dur}, ease: "none", modifiers: {{ y: wrapY(620), x: (v) => (parseFloat(v) % 110) + "px" }} }}, 0);
    }});''')
    js.append(f'tl.fromTo("#{p}-fan", {{ rotation: 0, svgOrigin: "100 1110" }}, {{ rotation: {int(dur*300)}, svgOrigin: "100 1110", duration: {dur}, ease: "none" }}, 0);')
    return "\n    ".join(js)

def steam_js(p, dur, peak=0.55):
    reps = math.ceil(dur / 1.5)
    return f'''gsap.utils.toArray("#root .{p}-steam").forEach((el, i) => {{
      const s = gsap.timeline({{ repeat: {reps} }});
      s.fromTo(el, {{ y: 14, opacity: 0 }}, {{ y: -10, opacity: {peak}, duration: 0.75, ease: "sine.out" }})
       .to(el, {{ y: -44, opacity: 0, duration: 0.75, ease: "sine.in" }});
      tl.add(s, i * 0.5);
    }});'''

def tick_js(sel, origin, dur, step=1.0):
    n = int(dur / step)
    return f'tl.fromTo("{sel}", {{ rotation: 0, svgOrigin: "{origin}" }}, {{ rotation: {6*n}, svgOrigin: "{origin}", duration: {n*step:.2f}, ease: "steps({n})" }}, 0);'

def mouth_js(sel, words):
    """Gerak mulut dari waktu kata ElevenLabs: buka di awal kata, tutup di tengah/akhir."""
    js = [f'tl.set("{sel}", {{ opacity: 0 }}, 0);']
    for (_, s, e) in words:
        d = e - s
        js.append(f'tl.set("{sel}", {{ opacity: 1 }}, {s:.2f});')
        if d > 0.38:
            js.append(f'tl.set("{sel}", {{ opacity: 0 }}, {s + d*0.45:.2f});')
            js.append(f'tl.set("{sel}", {{ opacity: 1 }}, {s + d*0.6:.2f});')
        js.append(f'tl.set("{sel}", {{ opacity: 0 }}, {e - 0.04:.2f});')
    return "\n    ".join(js)

def sub_html(sid, lines, cls="sub"):
    """lines: list of list of (word, t, flags) ; flags: 'lie','no','hl'"""
    out = [f'    <div id="{sid}" class="{cls}" data-layout-allow-overlap data-hold>']
    for li, line in enumerate(lines):
        spans = []
        for wi, (w, t, f) in enumerate(line):
            c = "w" + (" " + f if f else "")
            inner = w + ('<i class="strike"></i>' if f == "lie" else "")
            spans.append(f'<span id="{sid}-{li}-{wi}" class="{c}">{inner}</span>')
        out.append(f'      <div class="ln ln{li}">{" ".join(spans)}</div>')
    out.append('    </div>')
    return "\n".join(out)

def sub_js(sid, lines):
    js = []
    for li, line in enumerate(lines):
        for wi, (w, t, f) in enumerate(line):
            js.append(f'tl.fromTo("#{sid}-{li}-{wi}", {{ opacity: 0, filter: "blur(10px)", y: 8 }}, {{ opacity: 1, filter: "blur(0px)", y: 0, duration: 0.24, ease: "power3.out" }}, {max(t-0.04,0):.2f});')
    return "\n    ".join(js)

CSS = '''
    #root { position: absolute; inset: 0; overflow: hidden; background: #111; }
    .art { position: absolute; inset: 0; width: 1080px; height: 1920px; }
    .tag { position: absolute; top: 292px; left: 0; width: 1080px; text-align: center;
      font-family: "Poppins"; font-weight: 500; font-size: 28px; letter-spacing: 0.28em; color: rgba(255, 246, 232, 0.8); }
    .scrim { position: absolute; left: 110px; top: 620px; width: 860px; height: 280px; border-radius: 50%;
      background: radial-gradient(closest-side, rgba(6, 8, 14, 0.6), rgba(6, 8, 14, 0)); }
    .sub { position: absolute; left: 0; top: 680px; width: 1080px; height: 160px; }
    .sub .ln { position: absolute; left: 0; width: 1080px; text-align: center; white-space: nowrap;
      font-family: "Poppins"; font-weight: 600; font-size: 54px; line-height: 80px; letter-spacing: -0.01em; color: #fff;
      text-shadow: 0 2px 3px rgba(0, 0, 0, 0.45), 0 8px 34px rgba(0, 0, 0, 0.55); }
    .sub .ln0 { top: 0; } .sub .ln1 { top: 80px; }
    .sub .w { display: inline-block; position: relative; }
    .sub .strike { position: absolute; left: -4px; right: -4px; top: 52%; height: 5px; border-radius: 3px; background: #ff6b62;
      box-shadow: 0 0 12px rgba(255, 107, 98, 0.6); }
    .sub .no { color: #ff9a91; } .sub .hl { color: #ffd27a; }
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

def words(off, seq):
    """seq: (kata, start, end, flag) dari ElevenLabs -> waktu adegan"""
    return [(w, round(s + off, 3), round(e + off, 3), f) for (w, s, e, f) in seq]

# =====================================================================
# DATA SUARA (waktu kata dari ElevenLabs, take A)
# =====================================================================
VO = {
 "v1": [("Aku",.16,.40,""),("baik",.48,.88,""),("kok,",.96,1.08,""),("Bu.",1.12,1.48,""),
        ("Makan",2.387,2.64,""),("juga",2.72,2.88,""),("teratur.",2.96,3.92,"lie")],
 "v2": [("Jangan",.24,.48,""),("pikirin",.56,.96,""),("Ibu,",1.04,1.40,""),("Nak.",1.44,2.04,""),
        ("Ibu",3.20,3.44,""),("sehat",3.52,3.92,"lie"),("kok.",4.0,4.64,"")],
 "v3": [("Kerjaan",.16,.64,""),("lancar",.72,1.12,"lie"),("kok,",1.2,1.44,""),("Bu.",1.52,1.76,""),
        ("Gajian",2.8,3.28,""),("juga",3.36,3.52,""),("aman.",3.6,4.4,"")],
 "v4": [("Di",.08,.16,""),("sini",.24,.48,""),("rame",.56,.96,"lie"),("kok,",1.04,1.227,""),("Nak.",1.253,1.56,""),
        ("Tetangga",2.48,2.88,""),("sering",2.96,3.2,""),("mampir.",3.24,4.24,"")],
 "v5": [("Bu...",.32,1.36,""),("aku",1.68,1.92,""),("sebenarnya...",2.0,3.04,""),
        ("Nggak,",3.987,4.64,""),("nggak",4.68,4.8,""),("apa-apa.",4.84,5.6,"lie")],
 "v6a": [("Dah",.24,.40,""),("ya,",.48,.64,""),("Bu.",.72,1.04,"")],
 "v6b": [("Dah",.24,.40,""),("ya,",.48,.68,""),("Nak.",.72,1.36,"")],
}
SPLIT = {"v1": 4, "v2": 4, "v3": 4, "v4": 5, "v5": 3, "v6a": 3, "v6b": 3}

def lines_of(key, off):
    ws = words(off, VO[key])
    k = SPLIT[key]
    to = lambda seq: [(w, s, f) for (w, s, e, f) in seq]
    return [to(ws[:k]), to(ws[k:])] if k < len(ws) else [to(ws)], ws

# =====================================================================
# ADEGAN
# =====================================================================
SC = []  # (id, dur, vo list[(key, offset_in_scene)])

def kos_scene(cid, p, dur, vo_key, vo_off, tag, cam, strike_at, acting, rain_n=46, rain_speed=1000,
              drawer=False, laptop=False, letter=False, whip_in=None, whip_out="up", dip_in=False, tick=1.0, breathe=True):
    world, lights = kos_world(p, rain_n=rain_n, drawer_open=drawer, laptop_on=laptop)
    lines, ws = lines_of(vo_key, vo_off)
    last = ws[-1][2]
    out_at = dur - 0.75
    body = f'''    <svg class="art" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg" data-layout-ignore>
      <g id="{p}-whip"><g id="{p}-cam">
{world}
{guy(p, letter=letter)}
      </g></g>
      <rect id="{p}-dip" x="0" y="0" width="1080" height="1920" fill="#000" opacity="0" />
    </svg>
    <div id="{p}-tag" class="tag">{tag}</div>
    <div class="scrim" id="{p}-scrim"></div>
{sub_html(p + "-sub", lines)}'''
    fx, fy, sc, tx, ty, t0, t1 = cam
    js = [city_js(p, lights, dur, rain_speed=rain_speed),
          tick_js(f"#{p}-ksec", "1000 560", dur, tick),
          mouth_js(f"#{p}-mouth-talk", [(w, s, e) for (w, s, e, f) in ws]),
          sub_js(p + "-sub", lines),
          (f'tl.fromTo("#{p}-torso", {{ scaleY: 1, svgOrigin: "440 1566" }}, {{ scaleY: 1.015, duration: 0.9, ease: "sine.inOut", yoyo: true, repeat: {int(dur/0.9)}, svgOrigin: "440 1566" }}, 0);' if breathe else ""),
          f'tl.fromTo("#{p}-cam", {{ x: 0, y: 0, scale: 1, svgOrigin: "{fx} {fy}" }}, {{ x: {tx}, y: {ty}, scale: {sc}, svgOrigin: "{fx} {fy}", duration: {t1-t0:.2f}, ease: "power2.inOut" }}, {t0});',
          f'strike(tl, "#{p}-sub", {strike_at});',
          f'subOut(tl, "#{p}-sub", {out_at:.2f});',
          f'tl.fromTo("#{p}-scrim", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.25, immediateRender: false }}, {out_at:.2f});',
          acting]
    if whip_in:
        sgn = 1 if whip_in == "up" else -1
        js.append(f'tl.fromTo("#{p}-whip", {{ y: {520*sgn}, filter: "blur(22px)" }}, {{ y: 0, filter: "blur(0px)", duration: 0.34, ease: "expo.out" }}, 0);')
    if dip_in:
        js.append(f'tl.fromTo("#{p}-dip", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.6, ease: "power2.out" }}, 0);')
    if whip_out:
        sgn = -1 if whip_out == "up" else 1
        js.append(f'tl.fromTo("#{p}-whip", {{ y: 0, filter: "blur(0px)" }}, {{ y: {520*sgn}, filter: "blur(22px)", duration: 0.24, ease: "power3.in", immediateRender: false }}, {dur-0.24:.2f});')
        js.append(f'tl.fromTo("#{p}-tag", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.2, ease: "power3.in" }}, {dur-0.24:.2f});')
    else:
        js.append(f'tl.fromTo("#{p}-dip", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: "power2.in", immediateRender: false }}, {dur-0.5:.2f});')
    open(f"{OUT}/compositions/{cid}.html", "w").write(scene(cid, body, "\n    ".join(js)))


def ibu_scene(cid, p, dur, vo_key, vo_off, tag, variant, cam, strike_at, acting, whip_in="up", whip_out="down", dip_out=False):
    world = ibu_world(p, variant)
    lines, ws = lines_of(vo_key, vo_off)
    out_at = dur - 0.75
    body = f'''    <svg class="art" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg" data-layout-ignore>
      <g id="{p}-whip"><g id="{p}-cam">
{world}
      </g></g>
      <rect id="{p}-dip" x="0" y="0" width="1080" height="1920" fill="#000" opacity="0" />
    </svg>
    <div id="{p}-tag" class="tag">{tag}</div>
    <div class="scrim" id="{p}-scrim"></div>
{sub_html(p + "-sub", lines)}'''
    fx, fy, s0, s1, x0, y0, x1, y1, t0, t1 = cam
    js = [steam_js(p, dur, 0.32),
          tick_js(f"#{p}-sec", "820 540", dur),
          mouth_js(f"#{p}-mouth-talk", [(w, s, e) for (w, s, e, f) in ws]),
          sub_js(p + "-sub", lines),
          f'tl.fromTo("#{p}-cam", {{ x: {x0}, y: {y0}, scale: {s0}, svgOrigin: "{fx} {fy}" }}, {{ x: {x1}, y: {y1}, scale: {s1}, svgOrigin: "{fx} {fy}", duration: {t1-t0:.2f}, ease: "power2.inOut" }}, {t0});',
          f'strike(tl, "#{p}-sub", {strike_at});',
          f'subOut(tl, "#{p}-sub", {out_at:.2f});',
          f'tl.fromTo("#{p}-scrim", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.25, immediateRender: false }}, {out_at:.2f});',
          acting]
    sgn = 1 if whip_in == "up" else -1
    js.append(f'tl.fromTo("#{p}-whip", {{ y: {520*sgn}, filter: "blur(22px)" }}, {{ y: 0, filter: "blur(0px)", duration: 0.34, ease: "expo.out" }}, 0);')
    js.append(f'tl.fromTo("#{p}-tag", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, ease: "power2.out" }}, 0.1);')
    if dip_out:
        js.append(f'tl.fromTo("#{p}-dip", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.55, ease: "power2.in", immediateRender: false }}, {dur-0.55:.2f});')
    else:
        sg = -1 if whip_out == "up" else 1
        js.append(f'tl.fromTo("#{p}-whip", {{ y: 0, filter: "blur(0px)" }}, {{ y: {520*sg}, filter: "blur(22px)", duration: 0.24, ease: "power3.in", immediateRender: false }}, {dur-0.24:.2f});')
        js.append(f'tl.fromTo("#{p}-tag", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.2, ease: "power3.in", immediateRender: false }}, {dur-0.24:.2f});')
    open(f"{OUT}/compositions/{cid}.html", "w").write(scene(cid, body, "\n    ".join(js)))


# ---------- ADEGAN 1: anak, makan teratur ----------
D1, O1 = 9.0, 0.5
kos_scene("a1", "s1", D1, "v1", O1, "ANAK · JAKARTA, 21.03",
          cam=(830, 1360, 1.32, -190, -210, 5.0, 6.8), strike_at=6.95,
          acting='''tl.fromTo("#s1-head", { rotation: 0, svgOrigin: "430 1240" }, { rotation: -4, duration: 0.7, ease: "sine.inOut", yoyo: true, repeat: 3, svgOrigin: "430 1240" }, 0.4);
    sadden(tl, "s1", 4.55, "430 1240");
    tl.fromTo("#s1-eyeballs", { x: 0, y: 0 }, { x: 4, y: 5, duration: 0.3, ease: "power2.out" }, 4.8);
    blink(tl, "s1", 7.6, "432 1176");''',
          whip_in=None, whip_out="up")
# hook: baris pertama sudah ada di frame 0 -> timpa animasi masuk baris 1 agar tampil sejak awal
SC.append(("a1", D1, [("v1", O1)]))

# ---------- ADEGAN 2: ibu, sehat ----------
D2, O2 = 9.5, 0.5
ibu_scene("a2", "s2", D2, "v2", O2, "IBU · RUMAH, 21.04", "kitchen",
          cam=(600, 1430, 1, 1.35, 0, 0, -40, 0, 5.5, 7.0), strike_at=7.1,
          acting='''tl.fromTo("#s2-head", { rotation: 0, svgOrigin: "560 1250" }, { rotation: 4, duration: 0.6, ease: "sine.inOut", yoyo: true, repeat: 1, svgOrigin: "560 1250" }, 0.6);
    // batuk ditahan: tangan menutup mulut, badan tersentak, lalu senyum lagi
    tl.fromTo("#s2-arm2", { opacity: 1 }, { opacity: 0, duration: 0.06 }, 2.5);
    tl.fromTo("#s2-arm2up", { opacity: 0 }, { opacity: 1, duration: 0.06 }, 2.5);
    tl.fromTo("#s2-arm", { rotation: 0, svgOrigin: "648 1312" }, { rotation: 14, duration: 0.18, ease: "power2.out", svgOrigin: "648 1312" }, 2.5);
    tl.fromTo("#s2-eyes-happy", { opacity: 1 }, { opacity: 0, duration: 0.05 }, 2.52);
    tl.fromTo("#s2-eyes-open", { opacity: 0 }, { opacity: 1, duration: 0.05 }, 2.52);
    tl.fromTo("#s2-eyeballs", { scaleY: 1, svgOrigin: "560 1176" }, { scaleY: 0.15, duration: 0.06, svgOrigin: "560 1176" }, 2.54);
    tl.fromTo("#s2-mouth-smile", { opacity: 1 }, { opacity: 0, duration: 0.05 }, 2.52);
    tl.fromTo("#s2-body", { y: 0 }, { keyframes: [
      { y: -10, duration: 0.07, ease: "power2.out" }, { y: 2, duration: 0.12, ease: "power2.in" },
      { y: -12, duration: 0.07, ease: "power2.out" }, { y: 0, duration: 0.16, ease: "power2.in" } ] }, 2.6);
    tl.fromTo("#s2-head", { rotation: 0, svgOrigin: "560 1250" }, { rotation: -9, duration: 0.2, ease: "power2.out", svgOrigin: "560 1250", immediateRender: false }, 2.6);
    tl.fromTo("#s2-head", { rotation: -9, svgOrigin: "560 1250" }, { rotation: 0, duration: 0.35, ease: "power2.inOut", svgOrigin: "560 1250", immediateRender: false }, 3.3);
    tl.fromTo("#s2-arm2up", { opacity: 1 }, { opacity: 0, duration: 0.06, immediateRender: false }, 3.35);
    tl.fromTo("#s2-arm2", { opacity: 0 }, { opacity: 1, duration: 0.06, immediateRender: false }, 3.35);
    tl.fromTo("#s2-arm", { rotation: 14, svgOrigin: "648 1312" }, { rotation: 0, duration: 0.3, ease: "power2.inOut", svgOrigin: "648 1312", immediateRender: false }, 3.35);
    tl.fromTo("#s2-eyes-open", { opacity: 1 }, { opacity: 0, duration: 0.06, immediateRender: false }, 3.45);
    tl.fromTo("#s2-eyes-happy", { opacity: 0 }, { opacity: 1, duration: 0.06, immediateRender: false }, 3.45);
    tl.fromTo("#s2-mouth-smile", { opacity: 0 }, { opacity: 1, duration: 0.06, immediateRender: false }, 3.45);
    tl.fromTo("#s2-eyeballs", { scaleY: 0.15, svgOrigin: "560 1176" }, { scaleY: 1, duration: 0.05, svgOrigin: "560 1176", immediateRender: false }, 3.45);''',
          whip_in="up", whip_out="down")
SC.append(("a2", D2, [("v2", O2)]))

# ---------- ADEGAN 3: anak, kerjaan lancar ----------
D3, O3 = 10.0, 0.5
kos_scene("a3", "s3", D3, "v3", O3, "ANAK · JAKARTA, 21.05",
          cam=(900, 1460, 1.5, -340, -230, 5.4, 7.0), strike_at=7.2,
          acting='''// senyum dipaksa, bahu ditegakkan
    tl.fromTo("#s3-torso", { scaleX: 1, scaleY: 1, svgOrigin: "440 1566" }, { scaleX: 1.04, scaleY: 1.02, duration: 0.3, ease: "power2.out", svgOrigin: "440 1566" }, 0.3);
    tl.fromTo("#s3-head", { y: 0 }, { keyframes: [{ y: -8, duration: 0.3, ease: "power2.out" }, { y: -8, duration: 1.6 }, { y: 0, duration: 0.12, ease: "power2.in" }, { y: -6, duration: 0.2, ease: "power2.out" }] }, 0.3);
    // melirik ke samping
    sadden(tl, "s3", 5.0, "430 1240");
    tl.fromTo("#s3-eyeballs", { x: 0 }, { x: 7, duration: 0.25, ease: "power2.out" }, 5.25);
    // tangan gemetar sedikit
    tl.fromTo("#s3-arm", { rotation: 0, svgOrigin: "362 1288" }, { keyframes: [
      {rotation: 1.4, duration: 0.07}, {rotation: -1.2, duration: 0.07}, {rotation: 1.1, duration: 0.07}, {rotation: -1.3, duration: 0.07},
      {rotation: 1.2, duration: 0.07}, {rotation: -1.0, duration: 0.07}, {rotation: 0.8, duration: 0.07}, {rotation: 0, duration: 0.07}], svgOrigin: "362 1288", repeat: 3 }, 5.6);
    blink(tl, "s3", 8.2, "432 1176");''',
          rain_n=96, rain_speed=1500, drawer=True, laptop=True, whip_in="down", whip_out="up", tick=0.5, breathe=False)
SC.append(("a3", D3, [("v3", O3)]))

# ---------- ADEGAN 4: ibu, rame ----------
D4, O4 = 10.0, 0.5
# kamera mulai rapat di wajah ibu (dx -190 => wajah di x 370), lalu mundur memperlihatkan meja
ibu_scene("a4", "s4", D4, "v4", O4, "IBU · RUMAH, 21.06", "dining",
          cam=(370, 1180, 1.55, 1, 170, -180, 0, 0, 5.4, 7.6), strike_at=7.7,
          acting='''tl.fromTo("#s4-head", { rotation: 0, svgOrigin: "560 1250" }, { rotation: 4, duration: 0.6, ease: "sine.inOut", yoyo: true, repeat: 3, svgOrigin: "560 1250" }, 0.4);
    // tatapan jatuh ke kursi kosong, senyum mengecil
    sadden(tl, "s4", 5.1, "560 1250");
    tl.fromTo("#s4-eyeballs", { x: 0, y: 0 }, { x: 7, y: 4, duration: 0.35, ease: "power2.out" }, 5.35);
    blink(tl, "s4", 8.4, "560 1176");''',
          whip_in="up", dip_out=True)
SC.append(("a4", D4, [("v4", O4)]))

# ---------- ADEGAN 5: anak, hampir jujur ----------
D5, O5 = 10.0, 0.4
kos_scene("a5", "s5", D5, "v5", O5, "ANAK · JAKARTA, 21.08",
          cam=(600, 1420, 2.0, -120, -420, 6.2, 7.3), strike_at=7.5,
          acting='''// senyum runtuh, mata berkaca, tarik napas, senyum dipasang lagi
    sadden(tl, "s5", 0.5, "430 1240");
    tl.fromTo("#s5-tears", { opacity: 0 }, { opacity: 1, duration: 0.6, ease: "power2.out" }, 1.3);
    tl.fromTo("#s5-tear", { y: 0, opacity: 0 }, { keyframes: [{ opacity: 1, duration: 0.2 }, { y: 34, duration: 0.9, ease: "power2.in" }, { opacity: 0, duration: 0.15 }] }, 2.6);
    tl.fromTo("#s5-torso", { scaleY: 1, svgOrigin: "440 1566" }, { keyframes: [{ scaleY: 1.05, duration: 0.6, ease: "sine.out" }, { scaleY: 1, duration: 0.8, ease: "sine.inOut" }], svgOrigin: "440 1566" }, 3.3);
    tl.fromTo("#s5-head", { y: 0 }, { keyframes: [{ y: -8, duration: 0.6, ease: "sine.out" }, { y: 0, duration: 0.8, ease: "sine.inOut" }] }, 3.3);
    tl.fromTo("#s5-mouth-flat", { opacity: 1 }, { opacity: 0, duration: 0.1, immediateRender: false }, 4.2);
    tl.fromTo("#s5-mouth-smile", { opacity: 0 }, { opacity: 1, duration: 0.1, immediateRender: false }, 4.2);
    blink(tl, "s5", 4.1, "432 1176");
    // tangan meremas surat PHK, lalu melepas
    tl.fromTo("#s5-letter", { scale: 1, svgOrigin: "600 1420" }, { keyframes: [
      { scale: 0.82, duration: 0.35, ease: "power3.out" }, { scale: 0.86, duration: 0.25 }, { scale: 0.78, duration: 0.3, ease: "power3.out" },
      { scale: 0.78, duration: 0.6 }, { scale: 1, duration: 0.9, ease: "power2.inOut" } ], svgOrigin: "600 1420" }, 6.8);
    tl.fromTo("#s5-hand2", { scale: 1, svgOrigin: "600 1420" }, { keyframes: [
      { scale: 1.12, duration: 0.35, ease: "power3.out" }, { scale: 1.08, duration: 0.25 }, { scale: 1.14, duration: 0.3, ease: "power3.out" },
      { scale: 1.14, duration: 0.6 }, { scale: 1, duration: 0.9, ease: "power2.inOut" } ], svgOrigin: "600 1420", immediateRender: false }, 6.8);''',
          rain_n=46, rain_speed=800, letter=True, whip_in=None, dip_in=True, whip_out=None, breathe=False)
SC.append(("a5", D5, [("v5", O5)]))

# ---------- ADEGAN 6: split screen ----------
D6 = 12.0
O6A, O6B = 1.0, 2.4
tw, tl_ = kos_world("t6", rain_n=46)
la, wa = lines_of("v6a", O6A)
lb, wb = lines_of("v6b", O6B)
CLOSE = [[("Kita", 7.2, ""), ("sama-sama", 7.38, ""), ("bohong,", 7.62, "no")],
         [("tapi", 8.5, ""), ("sayangnya", 8.7, "hl"), ("sungguhan.", 9.0, "")]]

def phone_card(pid, x, y, portrait):
    return f'''
      <g id="{pid}" opacity="0">
        <rect x="{x}" y="{y}" width="190" height="360" rx="26" fill="#111318" stroke="#2c2f38" stroke-width="6" />
        <rect x="{x+12}" y="{y+14}" width="166" height="332" rx="18" fill="#2b3550" />
        {portrait}
        <rect x="{x+12}" y="{y+258}" width="166" height="88" rx="0" fill="#000" opacity="0.35" />
        <text x="{x+95}" y="{y+292}" text-anchor="middle" font-family="Poppins" font-size="15" font-weight="600" fill="#fff">Panggilan berakhir</text>
        <text x="{x+95}" y="{y+318}" text-anchor="middle" font-family="Poppins" font-size="14" font-weight="500" fill="#c9d3e6">07:12</text>
        <rect id="{pid}-off" x="{x+12}" y="{y+14}" width="166" height="332" rx="18" fill="#050506" opacity="0" />
      </g>'''

def portrait_mom(x, y):
    return f'''<g transform="translate({x} {y})">
          <rect x="0" y="0" width="166" height="258" fill="#d9b48a" />
          <ellipse cx="83" cy="120" rx="52" ry="56" fill="#6e5a8c" /><ellipse cx="83" cy="132" rx="36" ry="40" fill="{SKIN}" />
          <path d="M30,258 Q83,170 136,258Z" fill="#6e5a8c" />
          <path d="M66,128 q6,-6 12,0 M88,128 q6,-6 12,0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" />
          <path d="M71,148 q12,9 24,0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" />
        </g>'''

def portrait_son(x, y):
    return f'''<g transform="translate({x} {y})">
          <rect x="0" y="0" width="166" height="258" fill="#9fb6d8" />
          <path d="M28,258 Q83,170 138,258Z" fill="#55688e" /><circle cx="83" cy="130" r="40" fill="{SKIN}" />
          <path d="M43,126 Q42,86 84,86 Q126,86 124,120 Q104,102 84,104 Q62,104 43,126Z" fill="{INK}" />
          <path d="M66,128 q6,-6 12,0 M88,128 q6,-6 12,0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" />
          <path d="M71,146 q12,9 24,0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" />
        </g>'''

split_css = '''
    .pane { position: absolute; left: 0; width: 1080px; height: 956px; overflow: hidden; }
    #s6-top { top: 0; } #s6-bot { top: 964px; }
    .pane svg { width: 1080px; height: 956px; display: block; }
    #s6-subb { top: 1000px; height: 80px; }
    #s6-tag { top: 1012px; }
    #s6-close .ln { font-size: 52px; }
    #s6-dim { position: absolute; inset: 0; background: #05070c; opacity: 0; }
'''
split_body = f'''    <div style="position:absolute;inset:0;background:#08090c"></div>
    <div id="s6-top" class="pane" data-layout-allow-overflow>
      <svg viewBox="20 880 900 797" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg" data-layout-ignore>
{tw}
{guy("t6")}
{phone_card("t6-phone", 700, 1200, portrait_mom(712, 1214))}
      </svg>
    </div>
    <div id="s6-bot" class="pane" data-layout-allow-overflow>
      <svg viewBox="110 840 900 797" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg" data-layout-ignore>
{ibu_world("b6", "kitchen")}
{phone_card("b6-phone", 780, 1180, portrait_son(792, 1194))}
      </svg>
    </div>
    <div id="s6-dim"></div>
    <div id="s6-tag" class="tag">21.10</div>
    <div class="scrim" id="s6-scrim"></div>
{sub_html("s6-suba", la)}
{sub_html("s6-subb", lb)}
{sub_html("s6-close", CLOSE)}'''
split_js = "\n    ".join([
    city_js("t6", tl_, D6, rain_speed=700),
    steam_js("b6", D6, 0.25),
    tick_js("#b6-sec", "820 540", D6),
    mouth_js("#t6-mouth-talk", [(w, s, e) for (w, s, e, f) in wa]),
    mouth_js("#b6-mouth-talk", [(w, s, e) for (w, s, e, f) in wb]),
    'tl.fromTo("#s6-top", { y: -956 }, { y: 0, duration: 0.6, ease: "expo.out" }, 0);',
    'tl.fromTo("#s6-bot", { y: 956 }, { y: 0, duration: 0.6, ease: "expo.out" }, 0.06);',
    'tl.fromTo("#s6-tag", { opacity: 0 }, { keyframes: [{ opacity: 1, duration: 0.4 }, { opacity: 1, duration: 1.3 }, { opacity: 0, duration: 0.3 }] }, 0.4);',
    sub_js("s6-suba", la), sub_js("s6-subb", lb),
    'subOut(tl, "#s6-suba", 3.3);', 'subOut(tl, "#s6-subb", 4.6);',
    # menurunkan telepon bersamaan
    'tl.fromTo("#t6-arm", { rotation: 0, svgOrigin: "362 1288" }, { rotation: -118, duration: 0.8, ease: "power2.inOut", svgOrigin: "362 1288" }, 4.4);',
    'tl.fromTo("#b6-arm", { rotation: 0, svgOrigin: "648 1312" }, { rotation: 112, duration: 0.8, ease: "power2.inOut", svgOrigin: "648 1312" }, 4.4);',
    'sadden(tl, "t6", 4.6, "430 1240");', 'sadden(tl, "b6", 4.7, "560 1250");',
    'tl.fromTo(["#t6-tears", "#b6-tears"], { opacity: 0 }, { opacity: 1, duration: 0.8 }, 6.0);',
    # layar HP: wallpaper saling memasang foto, lalu padam bersamaan
    'tl.fromTo(["#t6-phone", "#b6-phone"], { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, 5.1);',
    'tl.fromTo(["#t6-phone-off", "#b6-phone-off"], { opacity: 0 }, { opacity: 1, duration: 0.25, ease: "power2.in" }, 6.5);',
    'tl.fromTo(["#t6-phone", "#b6-phone"], { opacity: 1 }, { opacity: 0, duration: 0.4, immediateRender: false }, 7.0);',
    # hujan mereda, lampu meredup
    'tl.fromTo("#t6-rainall", { opacity: 1 }, { opacity: 0, duration: 2.4, ease: "power2.inOut" }, 5.0);',
    'tl.fromTo("#s6-dim", { opacity: 0 }, { opacity: 0.28, duration: 2.0, ease: "power2.inOut" }, 6.0);',
    'blink(tl, "t6", 9.8, "432 1176");', 'blink(tl, "b6", 10.4, "560 1176");',
    'tl.fromTo("#s6-scrim", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 7.0);',
    sub_js("s6-close", CLOSE),
])
open(f"{OUT}/compositions/a6.html", "w").write(scene("a6", split_body, split_js, split_css))
SC.append(("a6", D6, [("v6a", O6A), ("v6b", O6B)]))

# =====================================================================
# ROOT
# =====================================================================
hosts, audios, t = [], [], 0.0
VO_FILE = {"v1": "v1a", "v2": "v2a", "v3": "v3a", "v4": "v4a", "v5": "v5a", "v6a": "v6a", "v6b": "v6b"}
VO_DUR = {"v1": 3.97, "v2": 4.68, "v3": 4.36, "v4": 4.28, "v5": 5.56, "v6a": 1.23, "v6b": 1.41}
VO_VOL = {"v6b": 1.5, "v5": 1.2}
split_at = 0
for cid, dur, vos in SC:
    hosts.append(f'''      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html"
        data-start="{t:.2f}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics"
        data-width="1080" data-height="1920"></div>''')
    for key, off in vos:
        audios.append(f'      <audio id="vo-{key}" class="clip" src="assets/vo/{VO_FILE[key]}.mp3" data-start="{t+off:.2f}" data-duration="{VO_DUR[key]-0.06:.2f}" data-track-index="3" data-volume="{VO_VOL.get(key, 1)}"></audio>')
    if cid == "a6":
        split_at = t
    t += dur
total = round(t, 2)

open(f"{OUT}/compositions/handle.html", "w").write(('''<template>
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
    tl.fromTo("#h-pos", { y: 0 }, { y: 592, duration: 0.01 }, SPLIT_AT);
    window.__timelines["handle"] = tl;
  </script>
</template>
''').replace("SPLIT_AT", f"{split_at + 0.05:.2f}"))

nl = "\n"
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
print("ok", total, "split_at", split_at)
