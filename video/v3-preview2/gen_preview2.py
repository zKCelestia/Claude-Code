#!/usr/bin/env python3
"""Preview gaya v3 + acuan kedua: label bab mono, subtitle kotak seleksi, ilustrasi flat
outline tebal yang muncul pas disebut, panah lengkung digambar, jam + kalender gerak.
Narasi: yt-ai-monetisasi 63,5-79,8 dtk (tanpa kredit). Tulis index.html di folder ini."""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ALL = json.load(open(os.path.join(HERE, '../yt-ai-monetisasi/data/whisper.json')))
T0, DUR = 63.5, 16.3
W = {i: (ALL[i]['w'], ALL[i]['s'] - T0, ALL[i]['e'] - T0) for i in range(130, 163)}
def s(i): return W[i][1]

INK, NAVY, PINK, TEAL, MUST, RED, GREEN = '#1f2233', '#2d3a6b', '#e8457c', '#1aa3a3', '#e0a526', '#e5484d', '#0e8a63'
OL = f'stroke="{INK}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"'

# ---------- subtitle kotak seleksi ----------
PHR = [(130, 2), (132, 2), (134, 3), (137, 1), (138, 2), (140, 1), (141, 4), (145, 3), (148, 2),
       (150, 2), (152, 3), (155, 3), (158, 3), (161, 2)]
DM = '#b06d00'
ACC = {133: RED, 157: GREEN, 162: '#d33a3f', 135: DM, 136: DM, 137: DM, 141: DM, 142: DM, 146: DM, 147: DM}

def captions():
    h, js = [], []
    for pi, (a, n) in enumerate(PHR):
        spans = ''.join(f'<span class="cw" id="c{k}"><span class="sel" id="sl{k}"><i></i><b></b></span><span class="tx" id="t{k}">{W[k][0]}</span></span> '
                        for k in range(a, a + n))
        h.append(f'<div class="cap" id="cp{pi}">{spans.strip()}</div>')
        t_in = s(a) - 0.12
        js.append(f'tl.fromTo("#cp{pi}",{{opacity:0}},{{opacity:1,duration:.12}},{t_in:.3f});')
        for k in range(a, a + n):
            col = ACC.get(k, INK)
            js.append(f'tl.fromTo("#t{k}",{{color:"#a7a39b",filter:"blur(7px)",opacity:.55}},{{color:"{col}",filter:"blur(0px)",opacity:1,duration:.14,immediateRender:false}},{s(k) - .03:.3f});')
            js.append(f'tl.fromTo("#sl{k}",{{opacity:0,scaleX:.6}},{{opacity:1,scaleX:1,duration:.12,ease:"power2.out"}},{s(k) - .03:.3f});')
            nxt = s(k + 1) - .03 if k + 1 < a + n else (s(PHR[pi + 1][0]) - .15 if pi + 1 < len(PHR) else DUR)
            js.append(f'tl.to("#sl{k}",{{opacity:0,duration:.08}},{nxt:.3f});')
            if k + 1 < a + n:
                js.append(f'tl.to("#t{k}",{{color:"{ACC.get(k, "#8f8b84")}",duration:.1}},{nxt:.3f});')
        if pi + 1 < len(PHR):
            js.append(f'tl.to("#cp{pi}",{{opacity:0,y:-18,duration:.12}},{s(PHR[pi + 1][0]) - .14:.3f});')
        # kata di frasa ini mulai blur (belum diucap)
        for k in range(a, a + n):
            js.append(f'tl.set("#t{k}",{{color:"#a7a39b",filter:"blur(7px)",opacity:.55}},{max(0, t_in):.3f});')
    return '\n    '.join(h), '\n'.join(js)

# ---------- label bab mono (ketik) ----------
CH = [(0.0, '// 01 — pintunya'), (2.45, '// 02 — mulai kapan'), (6.45, '// 03 — syaratnya'), (10.4, '// 04 — lu yang mana?')]
def chapters():
    h, js = [], []
    for i, (t, txt) in enumerate(CH):
        h.append(f'<div class="chp" id="ch{i}">' + ''.join(f'<span id="ch{i}_{j}">{c}</span>' for j, c in enumerate(txt)) + '</div>')
        for j in range(len(txt)):
            js.append(f'tl.fromTo("#ch{i}_{j}",{{opacity:0}},{{opacity:1,duration:.01}},{t + .05 + j * .025:.3f});')
        if i + 1 < len(CH):
            js.append(f'tl.to("#ch{i}",{{opacity:0,duration:.1}},{CH[i + 1][0] - .02:.3f});')
    return '\n  '.join(h), '\n'.join(js)

def tag(text, color, x, y, idn, w=None):
    w = w or (len(text) * 19 + 50)
    return (f'<g id="{idn}" transform="translate({x},{y})"><rect x="{-w/2}" y="-26" width="{w}" height="52" rx="10" fill="{color}" {OL}/>'
            f'<text x="0" y="10" text-anchor="middle" font-family="Mono" font-size="28" font-weight="500" fill="#fff" letter-spacing="2">{text}</text></g>')

# ---------- adegan ----------
P1 = f'''<svg class="stg" viewBox="0 0 640 620" style="left:300px;top:520px;width:640px;height:620px">
  {tag("YOUTUBE PARTNER PROGRAM", PINK, 320, 40, "dTag", 520)}
  <rect x="70" y="96" width="500" height="500" rx="18" fill="{NAVY}" {OL}/>
  <rect x="112" y="138" width="416" height="458" fill="#ffe9a8" stroke="{INK}" stroke-width="6"/>
  <g id="glow"><rect x="300" y="138" width="40" height="458" fill="#fff6c9"/></g>
  <rect id="dL" x="112" y="138" width="203" height="458" fill="{TEAL}" {OL}/>
  <rect id="dR" x="325" y="138" width="203" height="458" fill="{TEAL}" {OL}/>
  <circle cx="290" cy="380" r="10" fill="{MUST}" {OL}/><circle cx="350" cy="380" r="10" fill="{MUST}" {OL}/>
  <path id="dArr1" d="M20 360 L95 360" fill="none" stroke="{RED}" stroke-width="8" stroke-linecap="round"/>
  <path id="dArr2" d="M620 360 L545 360" fill="none" stroke="{RED}" stroke-width="8" stroke-linecap="round"/>
</svg>'''

P2 = f'''<svg class="stg" viewBox="0 0 700 640" style="left:290px;top:500px;width:700px;height:640px">
  <g id="cal" transform="translate(150,60)">
    <rect x="0" y="40" width="400" height="430" rx="26" fill="#fffaf2" {OL}/>
    <path d="M0 66 Q0 40 26 40 L374 40 Q400 40 400 66 L400 150 L0 150 Z" fill="{RED}" {OL}/>
    <rect x="80" y="10" width="22" height="64" rx="10" fill="#fff" {OL}/><rect x="298" y="10" width="22" height="64" rx="10" fill="#fff" {OL}/>
    <g id="pg" style="transform-box:fill-box;transform-origin:50% 0%">
      <text id="mon" x="200" y="122" text-anchor="middle" font-family="Pop" font-weight="800" font-size="58" fill="#fff">DES 2026</text>
      <text id="day" x="200" y="372" text-anchor="middle" font-family="Pop" font-weight="800" font-size="210" fill="{INK}">15</text>
    </g>
    <text x="200" y="440" text-anchor="middle" font-family="Mono" font-size="26" fill="#8a857c" letter-spacing="3">MULAI BERLAKU</text>
  </g>
  {tag("PENDAFTAR BARU", TEAL, 350, 590, "pTag")}
  <path id="pArr" d="M240 590 C 90 590 70 470 140 400" fill="none" stroke="{TEAL}" stroke-width="7" stroke-linecap="round" stroke-dasharray="320" stroke-dashoffset="320"/>
  <path id="pArrH" d="M118 418 L140 398 L152 426" fill="none" stroke="{TEAL}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>
</svg>'''

ticks = ''.join(f'<line x1="0" y1="-118" x2="0" y2="-100" stroke="{INK}" stroke-width="6" transform="rotate({k * 30})"/>' for k in range(12))
bars = ''.join(f'<rect id="wb{k}" x="{-88 + k * 16}" y="-30" width="9" height="60" rx="4" fill="#fff" style="transform-box:fill-box;transform-origin:50% 50%"/>' for k in range(12))
P3 = f'''<svg class="stg" viewBox="0 0 760 660" style="left:280px;top:500px;width:760px;height:660px">
  <g id="clk" transform="translate(170,230)">
    <circle r="150" fill="#fffaf2" {OL}/>{ticks}
    <line id="hh" x1="0" y1="0" x2="0" y2="-62" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>
    <line id="mh" x1="0" y1="0" x2="0" y2="-104" stroke="{RED}" stroke-width="7" stroke-linecap="round"/>
    <circle r="12" fill="{INK}"/>
  </g>
  <g id="clkL" transform="translate(170,440)"><rect x="-150" y="-36" width="300" height="72" rx="36" fill="{NAVY}" {OL}/>
    <text x="0" y="14" text-anchor="middle" font-family="Pop" font-weight="800" font-size="40" fill="#fff"><tspan id="nJ">0</tspan> JAM</text></g>
  <text x="170" y="520" text-anchor="middle" font-family="Mono" font-size="26" fill="#8a857c" letter-spacing="3">JAM TAYANG</text>
  <g id="orP" transform="translate(380,250)"><rect x="-62" y="-32" width="124" height="64" rx="32" fill="{MUST}" {OL}/>
    <text x="0" y="12" text-anchor="middle" font-family="Mono" font-weight="500" font-size="30" fill="{INK}">ATAU</text></g>
  <g id="phn" transform="translate(590,240)">
    <rect x="-118" y="-210" width="236" height="420" rx="40" fill="{NAVY}" {OL}/>
    <rect x="-100" y="-186" width="200" height="372" rx="26" fill="#3d4f8f"/>
    <rect x="-34" y="-196" width="68" height="16" rx="8" fill="{INK}"/>
    <circle cx="0" cy="-60" r="44" fill="#fff" {OL}/><path d="M-12 -82 L22 -60 L-12 -38 Z" fill="{INK}"/>
    <g transform="translate(0,60)">{bars}</g>
    <rect x="-70" y="128" width="140" height="40" rx="12" fill="{RED}"/>
    <text x="0" y="157" text-anchor="middle" font-family="Mono" font-size="28" fill="#fff" letter-spacing="2">SHORTS</text>
  </g>
  <g id="phL" transform="translate(590,520)"><rect x="-150" y="-36" width="300" height="72" rx="36" fill="{PINK}" {OL}/>
    <text x="0" y="14" text-anchor="middle" font-family="Pop" font-weight="800" font-size="40" fill="#fff"><tspan id="nV">0</tspan> JUTA</text></g>
  <text x="590" y="600" text-anchor="middle" font-family="Mono" font-size="26" fill="#8a857c" letter-spacing="3">VIEWS SHORTS</text>
</svg>'''

loop_th = ''.join(f'<g transform="rotate({a}) translate(0,-78) rotate({-a})"><rect x="-34" y="-22" width="68" height="44" rx="8" fill="#9aa3a0" {OL}/><circle r="8" fill="#fff"/></g>' for a in (0, 120, 240))
P4 = f'''<svg class="stg" viewBox="0 0 1080 760" style="left:0;top:500px;width:1080px;height:760px">
  <g id="cA" transform="translate(270,200)">
    <rect x="-200" y="-150" width="400" height="300" rx="28" fill="#e3f4f2" {OL}/>
    {tag("BERKARYA", TEAL, 0, -150, "tA")}
    <rect x="-120" y="-80" width="240" height="150" rx="14" fill="#fffaf2" {OL}/>
    <path d="M-90 40 Q-40 -60 0 10 T 90 -30" fill="none" stroke="{PINK}" stroke-width="10" stroke-linecap="round"/>
    <circle cx="60" cy="-40" r="18" fill="{MUST}" {OL}/>
    <g id="okA" transform="translate(150,110)"><circle r="40" fill="{GREEN}" {OL}/><path d="M-16 0 L-4 13 L18 -12" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></g>
  </g>
  <g id="cB" transform="translate(810,200)">
    <rect x="-200" y="-150" width="400" height="300" rx="28" fill="#fbe4ec" {OL}/>
    {tag("PRODUKSI MASSAL", PINK, 0, -150, "tB")}
    <g transform="translate(0,15)"><circle id="lpC" r="78" fill="none" stroke="{INK}" stroke-width="5" stroke-dasharray="14 12"/>
      <g id="lpT">{loop_th}</g></g>
    <g id="noB" transform="translate(150,110)"><circle r="40" fill="{RED}" {OL}/><path d="M-13 -13 L13 13 M13 -13 L-13 13" stroke="#fff" stroke-width="9" stroke-linecap="round"/></g>
  </g>
  <path id="aA" d="M500 640 C 420 560 300 500 280 380" fill="none" stroke="{TEAL}" stroke-width="8" stroke-linecap="round" stroke-dasharray="420" stroke-dashoffset="420"/>
  <path id="aAh" d="M258 404 L280 376 L304 402" fill="none" stroke="{TEAL}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>
  <path id="aB" d="M580 640 C 660 560 780 500 800 380" fill="none" stroke="{PINK}" stroke-width="8" stroke-linecap="round" stroke-dasharray="420" stroke-dashoffset="420"/>
  <path id="aBh" d="M776 402 L800 376 L822 404" fill="none" stroke="{PINK}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>
</svg>'''

SC = [('sP1', 0, 2.45, P1), ('sP2', 2.45, 4.0, P2), ('sP3', 6.45, 3.95, P3), ('sP4', 10.4, DUR - 10.4, P4)]

SCENE_JS = f'''
// P1 pintu menyempit
tl.from("#dTag",{{y:-40,opacity:0,duration:.35,ease:"back.out(2)"}},0.15);
tl.set("#dL",{{attr:{{width:57}}}},0);
tl.set("#dR",{{attr:{{x:471,width:57}}}},0);
tl.to("#dL",{{attr:{{width:203}},duration:.75,ease:"power3.inOut"}},{s(132) - .05:.3f});
tl.to("#dR",{{attr:{{x:325,width:203}},duration:.75,ease:"power3.inOut"}},{s(132) - .05:.3f});
tl.fromTo("#dArr1",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:.3}},{s(132):.3f});
tl.fromTo("#dArr2",{{x:40,opacity:0}},{{x:0,opacity:1,duration:.3}},{s(132):.3f});
tl.to("#sP1 .stg",{{x:-6,duration:.04,yoyo:true,repeat:5}},{s(133) + .1:.3f});
// P2 kalender
tl.from("#cal",{{y:80,opacity:0,duration:.4,ease:"back.out(1.6)"}},2.47);
[["JAN 2027","8",{s(134) + .05:.3f}],["FEB 2027","1",{s(136) - .1:.3f}]].forEach(([m,d,t])=>{{
  tl.to("#pg",{{scaleY:0,duration:.09,ease:"power2.in"}},t);
  tl.set("#mon",{{textContent:m}},t+.09); tl.set("#day",{{textContent:d}},t+.09);
  tl.to("#pg",{{scaleY:1,duration:.12,ease:"back.out(2)"}},t+.09);
}});
tl.to("#cal",{{scale:1.06,transformOrigin:"50% 50%",duration:.12,yoyo:true,repeat:1}},{s(137):.3f});
tl.from("#pTag",{{scale:0,opacity:0,transformOrigin:"50% 50%",duration:.3,ease:"back.out(2.4)"}},{s(138) - .05:.3f});
tl.to("#pArr",{{strokeDashoffset:0,duration:.45,ease:"power2.out"}},{s(138) + .2:.3f});
tl.to("#pArrH",{{opacity:1,duration:.05}},{s(138) + .62:.3f});
// P3 jam + HP
tl.from("#clk",{{scale:0,opacity:0,transformOrigin:"50% 50%",duration:.4,ease:"back.out(1.8)"}},6.47);
tl.from("#clkL",{{y:40,opacity:0,duration:.3}},{s(141):.3f});
tl.fromTo("#mh",{{rotation:0}},{{rotation:2160,svgOrigin:"0 0",duration:3.6,ease:"power1.inOut"}},6.5);
tl.fromTo("#hh",{{rotation:0}},{{rotation:180,svgOrigin:"0 0",duration:3.6,ease:"power1.inOut"}},6.5);
(()=>{{const o={{v:0}};tl.to(o,{{v:8000,duration:1.1,ease:"power2.out",onUpdate:()=>{{document.getElementById("nJ").textContent=Math.round(o.v).toLocaleString("id-ID")}}}},{s(141):.3f})}})();
tl.from("#orP",{{scale:0,transformOrigin:"50% 50%",duration:.25,ease:"back.out(3)"}},{s(145):.3f});
tl.from("#phn",{{y:120,opacity:0,duration:.4,ease:"back.out(1.6)"}},{s(145) + .1:.3f});
tl.from("#phL",{{y:40,opacity:0,duration:.3}},{s(146):.3f});
(()=>{{const o={{v:0}};tl.to(o,{{v:20,duration:.8,ease:"power2.out",onUpdate:()=>{{document.getElementById("nV").textContent=Math.round(o.v)}}}},{s(146):.3f})}})();
{''.join(f'tl.fromTo("#wb{k}",{{scaleY:.25}},{{scaleY:{random.Random(k).uniform(.5, 1.25):.2f},duration:.18,yoyo:true,repeat:9,ease:"sine.inOut"}},{s(146) + k * .03:.3f});' for k in range(12))}
// P4 cabang
tl.from("#cA",{{y:60,opacity:0,duration:.4,ease:"back.out(1.6)"}},10.45);
tl.from("#cB",{{y:60,opacity:0,duration:.4,ease:"back.out(1.6)"}},10.6);
tl.to("#aA",{{strokeDashoffset:0,duration:.5,ease:"power2.out"}},{s(155):.3f});
tl.to("#aAh",{{opacity:1,duration:.05}},{s(155) + .48:.3f});
tl.from("#okA",{{scale:0,transformOrigin:"50% 50%",duration:.3,ease:"back.out(3)"}},{s(157):.3f});
tl.to("#cA",{{scale:1.05,transformOrigin:"50% 50%",duration:.15,yoyo:true,repeat:1}},{s(157):.3f});
tl.to("#aB",{{strokeDashoffset:0,duration:.5,ease:"power2.out"}},{s(159):.3f});
tl.to("#aBh",{{opacity:1,duration:.05}},{s(159) + .48:.3f});
tl.to("#lpT",{{rotation:360,svgOrigin:"0 0",duration:2.2,repeat:2,ease:"none"}},{s(158):.3f});
tl.to("#lpC",{{strokeDashoffset:-104,duration:2.2,repeat:2,ease:"none"}},{s(158):.3f});
tl.from("#noB",{{scale:0,transformOrigin:"50% 50%",duration:.3,ease:"back.out(3)"}},{s(162):.3f});
tl.to("#cB",{{x:"+=8",duration:.05,yoyo:true,repeat:5}},{s(162) + .2:.3f});
'''

SFX = [('whoosh.wav', 0.0, .3), ('pop2.mp3', .15, .6), ('whoosh.wav', s(132), .35), ('stamp.wav', s(133) + .1, .7),
       ('whoosh.wav', 2.43, .4), ('pop2.mp3', 2.5, .6), ('tick.mp3', s(134) + .05, .8), ('tick.mp3', s(136) - .1, .8),
       ('ding.mp3', s(137), .6), ('pop2.mp3', s(138), .7), ('swish.mp3', s(138) + .2, .5),
       ('whoosh.wav', 6.43, .4), ('pop2.mp3', 6.5, .6), ('levelup.mp3', s(141) + .1, .5), ('pop2.mp3', s(145), .8),
       ('levelup.mp3', s(146) + .1, .5),
       ('whoosh.wav', 10.38, .4), ('pop2.mp3', 10.5, .6), ('swish.mp3', s(155), .5), ('ding.mp3', s(157), .7),
       ('swish.mp3', s(159), .5), ('stamp.wav', s(162), .8)]
SFX_DUR = {'whoosh.wav': .6, 'pop2.mp3': .52, 'tick.mp3': .52, 'ding.mp3': .52, 'levelup.mp3': .84, 'stamp.wav': .25, 'swish.mp3': .52}

def audio():
    a = [f'<audio id="vo" src="assets/narasi.mp3" data-start="0" data-duration="{DUR}" data-track-index="8"></audio>',
         f'<audio id="bgm" src="assets/music.mp3" data-start="0" data-duration="{DUR}" data-volume="0.07" data-fade-in="0.5" data-fade-out="1.2" data-track-index="7"></audio>']
    for i, (f, t, v) in enumerate(sorted(SFX, key=lambda e: e[1])):
        a.append(f'<audio id="sfx{i}" src="assets/sfx/{f}" data-start="{t:.3f}" data-duration="{SFX_DUR[f]}" data-volume="{v}" data-track-index="{9 + i % 3}"></audio>')
    return '\n  '.join(a)

POSES = [(0.0, 'serius'), (s(133), 'kaget', True), (2.5, 'mikir'), (s(138), 'nunjuk'), (s(141), 'shock'), (s(146), 'what'),
         (10.5, 'mikir'), (s(157), 'smug'), (s(161), 'ngeledek')]
def character():
    names = sorted({p[1] for p in POSES})
    imgs = ''.join(f'<img id="pz_{n}" src="assets/pose/{n}.png">' for n in names)
    h = (f'<div id="chrL" class="clip full" data-start="0" data-duration="{DUR}" data-track-index="5" data-layout-allow-overlap data-layout-allow-overflow>'
         f'<div id="chr"><div id="chrBreath"><div id="chrSway"><div id="chrTalk"><div id="chrPop">{imgs}</div></div></div></div></div></div>')
    js = ['tl.fromTo("#chr",{y:760},{y:120,duration:.6,ease:"back.out(1.3)"},0.05);',
          f'tl.fromTo("#chrBreath",{{scaleX:1,scaleY:1}},{{scaleX:.992,scaleY:1.018,duration:.8,yoyo:true,repeat:{int(DUR / .8)},ease:"sine.inOut"}},0);',
          f'tl.fromTo("#chrSway",{{rotation:-1.4}},{{rotation:1.4,duration:1.5,yoyo:true,repeat:{int(DUR / 1.5)},ease:"sine.inOut"}},0);',
          'tl.to("#chr",{x:272,y:230,duration:.5,ease:"power3.inOut"},10.42);']
    for k in range(130, 163):
        js.append(f'tl.to("#chrTalk",{{y:-11,duration:.07,ease:"power2.out",overwrite:"auto"}},{s(k):.3f});')
        js.append(f'tl.to("#chrTalk",{{y:0,duration:.11,ease:"power2.in"}},{s(k) + .07:.3f});')
    prev = None
    for e in POSES:
        t, p = e[0], e[1]
        js.append(f'tl.set("#pz_{p}",{{opacity:1}},{t:.3f});')
        if prev:
            js.append(f'tl.set("#pz_{prev}",{{opacity:0}},{t:.3f});')
            js.append(f'tl.fromTo("#chrPop",{{scaleX:1.07,scaleY:.92}},{{scaleX:1,scaleY:1,duration:.5,ease:"elastic.out(1,0.45)",immediateRender:false}},{t:.3f});')
        if len(e) > 2 or p in ('kaget', 'shock', 'ngeledek'):
            js.append(f'tl.to("#chrPop",{{y:-46,duration:.12,ease:"power2.out"}},{t:.3f});')
            js.append(f'tl.to("#chrPop",{{y:0,duration:.22,ease:"bounce.out"}},{t + .12:.3f});')
        if len(e) > 2:
            js.append(f'tl.to("#chrPop",{{rotation:3,duration:.05,yoyo:true,repeat:5}},{t + .1:.3f});')
        prev = p
    return h, '\n'.join(js)

def particles():
    r = random.Random(11); h, js = [], []
    for i in range(18):
        x, y, z = r.randint(40, 1040), r.randint(200, 1880), r.choice([8, 10, 12, 14])
        c = r.choice([PINK, TEAL, MUST, '#c9c2b6'])
        h.append(f'<i class="pt" id="pt{i}" style="left:{x}px;top:{y}px;width:{z}px;height:{z}px;background:{c}"></i>')
        js.append(f'tl.fromTo("#pt{i}",{{x:0,y:0,opacity:0}},{{x:{r.randint(-30, 30)},y:-{r.randint(90, 220)},opacity:{r.uniform(.3, .6):.2f},duration:{DUR},ease:"none"}},0);')
    return '\n      '.join(h), '\n'.join(js)

cap_h, cap_js = captions()
ch_h, ch_js = chapters()
chr_h, chr_js = character()
pt_h, pt_js = particles()
scenes = '\n  '.join(f'<div id="{i}" class="clip full" data-start="{t}" data-duration="{d:.3f}" data-track-index="2">'
                     f'<div class="cam" id="cam{i}">{svg}</div></div>' for i, t, d, svg in SC)
cam_js = '\n'.join(f'tl.fromTo("#cam{i}",{{scale:1}},{{scale:1.04,duration:{d:.3f},ease:"none"}},{t});' for i, t, d, _ in SC)

HTML = f'''<!doctype html>
<html><head><meta charset="utf-8">
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-600-normal.woff2);font-weight:600}}
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-700-normal.woff2);font-weight:700}}
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:"Mono";src:url(assets/fonts/jetbrains-mono-latin-500-normal.woff2);font-weight:500}}
*{{box-sizing:border-box;margin:0;padding:0}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#f6f2ec;font-family:"Pop",sans-serif;color:{INK}}}
.full{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.pt{{position:absolute;border-radius:3px}}
#hdr{{position:absolute;top:92px;left:0;width:1080px;display:flex;justify-content:center}}
.pill{{display:flex;align-items:center;gap:16px;padding:10px 30px 10px 10px;background:rgba(255,255,255,.85);border:1px solid rgba(0,0,0,.06);border-radius:60px;box-shadow:0 10px 30px rgba(40,30,20,.08);font-weight:600;font-size:30px}}
.pill img{{width:58px;height:58px;border-radius:50%;object-fit:cover}}
.chp{{position:absolute;left:84px;top:214px;font-family:"Mono",monospace;font-size:32px;color:#6e695f;letter-spacing:.04em}}
.cap{{position:absolute;left:40px;top:300px;width:1000px;text-align:center;font-weight:700;font-size:92px;letter-spacing:-0.03em;line-height:1.15;opacity:0}}
.cw{{position:relative;display:inline-block;padding:0 6px}}
.tx{{position:relative;z-index:2}}
.sel{{position:absolute;left:-4px;right:-4px;top:8px;bottom:2px;background:rgba(77,138,240,.16);border:3px solid #4d8af0;border-radius:6px;opacity:0;z-index:1;transform-origin:0 50%}}
.sel i,.sel b{{position:absolute;width:16px;height:16px;border-radius:50%;background:#4d8af0}}
.sel i{{left:-9px;top:-9px}} .sel b{{right:-9px;bottom:-9px}}
.cam{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:50% 45%}}
.stg{{position:absolute;overflow:visible}}
#chr{{position:absolute;left:-40px;top:1060px;width:616px;height:1100px;transform-origin:50% 100%}}
#chr div{{position:absolute;left:0;top:0;width:616px;height:1100px;transform-origin:50% 100%}}
#chr img{{position:absolute;left:0;top:0;width:616px;height:1100px;opacity:0}}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
  <img id="bg" class="clip full" src="assets/bg.png" data-start="0" data-duration="{DUR}" data-track-index="0">
  <div id="pts" class="clip full" data-start="0" data-duration="{DUR}" data-track-index="1">
      {pt_h}
  </div>
  {scenes}
  {chr_h}
  <div id="txt" class="clip full" data-start="0" data-duration="{DUR}" data-track-index="3" data-layout-allow-overlap>
    <div id="hdr"><div class="pill"><img src="assets/avatar.png">@arsyacassano</div></div>
    {ch_h}
    {cap_h}
  </div>
  {audio()}
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{pt_js}
{cam_js}
{SCENE_JS}
{ch_js}
{cap_js}
{chr_js}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body></html>
'''
open(os.path.join(HERE, 'index.html'), 'w').write(HTML)
print('index.html ditulis')
