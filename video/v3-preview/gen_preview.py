#!/usr/bin/env python3
"""Preview gaya v3 (UI bersih, judul besar per kata, kartu hidup) untuk 14,6 detik
pertama narasi yt-ai-monetisasi. Tulis index.html di folder ini."""
import json, random, os

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, '../yt-ai-monetisasi/data/whisper.json')))
DUR = 14.6

def ws(i):
    return WORDS[i]['s']

# frasa judul: (indeks kata pertama, jumlah kata, {indeks kata: kelas warna})
PHRASES = [
    (0, 1, {}), (1, 2, {}), (3, 2, {}), (5, 1, {5: 'red'}), (6, 2, {}),
    (8, 2, {9: 'green'}),
    (10, 2, {}), (12, 2, {13: 'green'}), (14, 2, {}), (16, 2, {}), (18, 2, {18: 'red', 19: 'red'}),
    (20, 2, {}), (22, 2, {}), (24, 3, {26: 'green'}), (27, 2, {}), (29, 1, {29: 'glow'}),
]

def phrase_html():
    out = []
    for pi, (a, n, acc) in enumerate(PHRASES):
        words = [WORDS[a + k]['w'] for k in range(n)]
        longest = max(len(w) for w in words)
        total = sum(len(w) for w in words) + n - 1
        size = min(176, int(960 / (longest * 0.60)))
        if total * 0.60 * size > 960 * 2:  # nggak muat dua baris
            size = int(960 * 2 / (total * 0.60))
        spans = ''.join(
            f'<span class="w {acc.get(a + k, "")}" id="w{a + k}">{WORDS[a + k]["w"]}</span> '
            for k in range(n))
        out.append(f'<div class="ph" id="ph{pi}" style="font-size:{size}px">{spans.strip()}</div>')
    return '\n        '.join(out)

def phrase_js():
    js = []
    for pi, (a, n, acc) in enumerate(PHRASES):
        for k in range(n):
            t = max(0, ws(a + k) - 0.04)
            js.append(f'tl.fromTo("#w{a + k}",{{opacity:0,filter:"blur(18px)",y:34,scale:1.08}},'
                      f'{{opacity:1,filter:"blur(0px)",y:0,scale:1,duration:0.24,ease:"power3.out"}},{t:.3f});')
        if pi + 1 < len(PHRASES):
            t_out = ws(PHRASES[pi + 1][0]) - 0.06
            js.append(f'tl.to("#ph{pi}",{{opacity:0,filter:"blur(16px)",y:-26,duration:0.16,ease:"power2.in"}},{t_out:.3f});')
    # kata terakhir: glow berdenyut pelan
    js.append('tl.fromTo("#w29",{textShadow:"0 0 0px rgba(61,220,151,0)"},{textShadow:"0 0 46px rgba(61,220,151,.75)",duration:0.5,yoyo:true,repeat:1,ease:"sine.inOut"},13.45);')
    return '\n    '.join(js)

def particles():
    random.seed(11)
    html, js = [], []
    for i in range(22):
        x = random.randint(40, 1040); y = random.randint(200, 1880)
        s = random.choice([8, 10, 12, 14, 18]); c = random.choice(['m', 'm', 'g'])
        html.append(f'<i class="pt {c}" id="pt{i}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"></i>')
        dy = random.randint(90, 220); dx = random.randint(-30, 30)
        js.append(f'tl.fromTo("#pt{i}",{{x:0,y:0,opacity:0}},{{x:{dx},y:-{dy},opacity:{random.uniform(.35, .8):.2f},duration:{DUR},ease:"none"}},0);')
    return '\n      '.join(html), '\n    '.join(js)

SFX = [  # (file, start, durasi, volume)
    ('whoosh.wav', 0.00, 0.6, 0.35), ('pop2.mp3', 0.16, 0.52, 0.7), ('tick.mp3', 1.82, 0.52, 0.9),
    ('pop2.mp3', 1.95, 0.52, 0.8), ('whoosh.wav', 3.42, 0.6, 0.4), ('pop2.mp3', 3.62, 0.52, 0.7),
    ('levelup.mp3', 4.25, 0.84, 0.55), ('whoosh.wav', 4.88, 0.6, 0.4), ('pop2.mp3', 5.3, 0.52, 0.6),
    ('pop2.mp3', 6.27, 0.52, 0.8), ('tick.mp3', 7.95, 0.52, 0.6), ('tick.mp3', 8.2, 0.52, 0.6),
    ('tick.mp3', 8.45, 0.52, 0.6), ('stamp.wav', 9.25, 0.25, 0.9), ('whoosh.wav', 9.93, 0.6, 0.4),
    ('pop2.mp3', 10.35, 0.52, 0.6), ('pop2.mp3', 11.95, 0.52, 0.75), ('tick.mp3', 13.22, 0.52, 0.9),
    ('ding.mp3', 13.3, 0.52, 0.7),
]

def audio():
    a = [f'<audio id="vo" src="assets/narasi.mp3" data-start="0" data-duration="{DUR}" data-track-index="8"></audio>',
         f'<audio id="bgm" src="assets/music.mp3" data-start="0" data-duration="{DUR}" data-volume="0.07" data-fade-in="0.6" data-fade-out="1.0" data-track-index="7"></audio>']
    for i, (f, s, d, v) in enumerate(SFX):
        a.append(f'<audio id="sfx{i}" src="assets/sfx/{f}" data-start="{s}" data-duration="{d}" data-volume="{v}" data-track-index="9"></audio>')
    return '\n      '.join(a)

POSES = [(0.0, 'lirik'), (1.22, 'what'), (1.75, 'shock'), (2.64, 'mikir'), (3.74, 'smug'),
         (5.08, 'serius'), (5.86, 'nunjuk'), (7.06, 'lirik'), (8.55, 'facepalm'), (10.17, 'dadah2'),
         (11.7, 'what'), (12.55, 'ngeledek'), (13.24, 'smug')]
JUMP = {'shock', 'facepalm', 'ngeledek'}

def character():
    imgs = ''.join(f'<img id="pz{k}" src="assets/pose/{p}.png">' for k, (t, p) in enumerate(POSES))
    html = (f'<div id="chrL" class="clip full" data-start="0" data-duration="{DUR}" data-track-index="5" data-layout-allow-overlap data-layout-allow-overflow>'
            f'<div id="chr"><div id="chrBreath"><div id="chrSway"><div id="chrTalk"><div id="chrPop">{imgs}</div></div></div></div></div></div>')
    js = ['tl.fromTo("#chr",{y:760},{y:0,duration:.6,ease:"back.out(1.3)"},0.05);',
          'tl.to("#chr",{x:300,y:90,scale:1.14,duration:.45,ease:"power3.out"},3.5);',
          'tl.to("#chr",{x:0,y:0,scale:1,duration:.45,ease:"power3.inOut"},4.86);',
          'tl.to("#chr",{y:60,duration:.45,ease:"power3.inOut"},9.95);',
          'tl.fromTo("#chrBreath",{scaleX:1,scaleY:1},{scaleX:.992,scaleY:1.018,duration:.8,yoyo:true,repeat:17,ease:"sine.inOut"},0);',
          'tl.fromTo("#chrSway",{rotation:-1.4},{rotation:1.4,duration:1.5,yoyo:true,repeat:9,ease:"sine.inOut"},0);']
    for w in WORDS:
        if w['s'] < 14.2:
            js.append(f'tl.to("#chrTalk",{{y:-11,duration:.07,ease:"power2.out"}},{w["s"]:.3f});')
            js.append(f'tl.to("#chrTalk",{{y:0,duration:.11,ease:"power2.in"}},{w["s"] + .07:.3f});')
    for k, (t, p) in enumerate(POSES):
        js.append(f'tl.set("#pz{k}",{{opacity:1}},{t});')
        if k:
            js.append(f'tl.set("#pz{k-1}",{{opacity:0}},{t});')
            js.append(f'tl.fromTo("#chrPop",{{scaleX:1.07,scaleY:.92}},{{scaleX:1,scaleY:1,duration:.5,ease:"elastic.out(1,0.45)",immediateRender:false}},{t});')
        if p in JUMP:
            js.append(f'tl.to("#chrPop",{{y:-46,duration:.12,ease:"power2.out"}},{t});')
            js.append(f'tl.to("#chrPop",{{y:0,duration:.22,ease:"bounce.out"}},{t + .12:.2f});')
    js.append('tl.to("#chrPop",{rotation:3,duration:.05,yoyo:true,repeat:5},1.85);')
    js.append('tl.to("#chrPop",{rotation:-2.5,duration:.06,yoyo:true,repeat:3},9.28);')
    return html, '\n'.join(js)

THUMBS = ''.join(f'<div class="th" id="th{i}"><b></b><i></i><u></u></div>' for i in range(5))
pt_html, pt_js = particles()
chr_html, chr_js = character()

HTML = f'''<!doctype html>
<html><head><meta charset="utf-8">
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-500-normal.woff2);font-weight:500}}
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-600-normal.woff2);font-weight:600}}
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-700-normal.woff2);font-weight:700}}
@font-face{{font-family:"Pop";src:url(assets/fonts/poppins-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:"Mono";src:url(assets/fonts/jetbrains-mono-latin-500-normal.woff2);font-weight:500}}
:root{{--ink:#121614;--grey:#8a9591;--green:#0e8a63;--mint:#3ddc97;--red:#e5484d;--card:#ffffff}}
*{{box-sizing:border-box;margin:0;padding:0}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#eef2f1;font-family:"Pop",sans-serif;color:var(--ink)}}
.full{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.pt{{position:absolute;border-radius:2px}} .pt.m{{background:#5fd9a8}} .pt.g{{background:#b9c3c0}}
#hdr{{position:absolute;top:92px;left:0;width:1080px;display:flex;justify-content:center}}
.pill{{display:flex;align-items:center;gap:16px;padding:10px 30px 10px 10px;background:rgba(255,255,255,.78);border:1px solid rgba(0,0,0,.06);border-radius:60px;box-shadow:0 10px 30px rgba(20,40,35,.08);font-weight:600;font-size:30px}}
.pill img{{width:58px;height:58px;border-radius:50%;object-fit:cover}}
#hl{{position:absolute;top:236px;left:60px;width:960px;height:400px}}
.ph{{position:absolute;left:0;top:0;width:960px;text-align:center;font-weight:800;line-height:1.02;letter-spacing:-0.035em}}
.w{{display:inline-block;opacity:0}}
.w.red{{color:var(--red)}} .w.green{{color:var(--green)}} .w.glow{{color:var(--green)}}
.cam{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:50% 45%}}
.card{{position:absolute;left:90px;width:900px;background:var(--card);border-radius:40px;border:1px solid rgba(10,40,30,.07);box-shadow:0 40px 80px rgba(20,50,40,.13),0 4px 14px rgba(20,50,40,.06);padding:44px 48px}}
.mono{{font-family:"Mono",monospace;font-size:24px;letter-spacing:.16em;text-transform:uppercase;color:#7d8a86}}
.ttl{{font-size:44px;font-weight:700;display:flex;align-items:center;gap:20px}}
.chip{{display:inline-flex;align-items:center;gap:10px;padding:8px 22px;border-radius:40px;font-weight:600;font-size:28px}}
.chip.g{{background:#e3f7ee;color:var(--green);border:1px solid #bfe9d6}}
.chip.r{{background:#fde8e8;color:var(--red);border:1px solid #f5c2c2}}
.chip.n{{background:#f1f4f3;color:#55605c}}
.row{{display:flex;justify-content:space-between;align-items:center;padding:26px 0;border-top:1px solid #edf0ef;font-size:36px;font-weight:600}}
.bar{{height:16px;border-radius:10px;background:#edf1f0;overflow:hidden;margin-top:16px}}
.bar i{{display:block;height:100%;width:100%;background:var(--green);transform-origin:0 50%}}
.btn{{margin-top:30px;height:96px;border-radius:24px;background:var(--ink);color:#fff;font-weight:700;font-size:34px;display:flex;align-items:center;justify-content:center}}
.yt{{width:64px;height:46px;border-radius:12px;background:var(--red);display:flex;align-items:center;justify-content:center}}
.yt:after{{content:"";border-left:18px solid #fff;border-top:11px solid transparent;border-bottom:11px solid transparent;margin-left:4px}}
.cw{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform:scale(.88);transform-origin:50% 0}}
#chr{{position:absolute;left:-40px;top:1060px;width:616px;height:1100px;transform-origin:50% 100%}}
#chr div{{position:absolute;left:0;top:0;width:616px;height:1100px;transform-origin:50% 100%}}
#chr img{{position:absolute;left:0;top:0;width:616px;height:1100px;opacity:0}}
.stamp{{position:absolute;padding:14px 34px;border:7px solid var(--red);color:var(--red);font-weight:800;font-size:54px;border-radius:18px;background:rgba(255,255,255,.92);letter-spacing:.02em}}
.th{{width:136px;height:92px;border-radius:16px;background:linear-gradient(135deg,#7c8784,#a9b3b0);position:relative;overflow:hidden}}
.th b{{position:absolute;left:50%;top:50%;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.85)}}
.th i{{position:absolute;left:12px;bottom:12px;width:70px;height:8px;border-radius:4px;background:rgba(255,255,255,.7)}}
.th u{{position:absolute;left:12px;bottom:26px;width:100px;height:8px;border-radius:4px;background:rgba(255,255,255,.85)}}
.tg{{width:150px;height:84px;border-radius:50px;background:#d9dfdd;position:relative}}
.tg b{{position:absolute;top:8px;left:8px;width:68px;height:68px;border-radius:50%;background:#fff;box-shadow:0 4px 10px rgba(0,0,0,.15)}}
#cur{{position:absolute;left:0;top:0;width:64px;height:80px}}
.rip{{position:absolute;width:150px;height:150px;margin:-75px 0 0 -75px;border-radius:50%;border:5px solid var(--mint);opacity:0}}
.ring{{position:absolute;border:4px solid var(--mint);border-radius:28px;box-shadow:0 0 0 10px rgba(61,220,151,.14);opacity:0}}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
  <img id="bg" class="clip full" src="assets/bg.png" data-start="0" data-duration="{DUR}" data-track-index="0">
  <div id="pts" class="clip full" data-start="0" data-duration="{DUR}" data-track-index="1">
      {pt_html}
  </div>

  <!-- A: hook 0-3.45 -->
  <div id="sA" class="clip full" data-start="0" data-duration="3.45" data-track-index="2">
    <div class="cam" id="camA"><div class="cw">
      <div class="card" id="cA" style="top:720px">
        <div class="ttl"><span class="yt"></span>Monetisasi channel</div>
        <div class="mono" style="margin-top:12px">Status · pengajuan</div>
        <div class="row" style="margin-top:26px"><span>Isi konten</span><span class="chip n" id="aChip">✦ dibuat pakai AI</span></div>
        <div class="row"><span>Kelayakan</span><span class="chip r" id="aRes" style="opacity:0">✕ Nggak bisa?</span></div>
        <div class="btn" id="aBtn">Ajukan monetisasi</div>
      </div>
    </div></div>
  </div>

  <!-- B: setengah benar 3.45-4.9 -->
  <div id="sB" class="clip full" data-start="3.45" data-duration="1.45" data-track-index="2">
    <div class="cam" id="camB"><div class="cw">
      <div class="card" id="cB" style="top:650px;left:190px;width:700px;padding:36px 40px;text-align:center">
        <div class="mono">Klaim "AI dilarang"</div>
        <svg width="520" height="290" viewBox="0 0 520 290" style="margin-top:8px">
          <path d="M40 260 A220 220 0 0 1 480 260" fill="none" stroke="#edf1f0" stroke-width="34" stroke-linecap="round"/>
          <path id="gArc" d="M40 260 A220 220 0 0 1 480 260" fill="none" stroke="#0e8a63" stroke-width="34" stroke-linecap="round" stroke-dasharray="691" stroke-dashoffset="691"/>
        </svg>
        <div style="margin-top:-120px;font-weight:800;font-size:96px"><span id="gNum">0</span>%</div>
        <div class="chip g" style="margin-top:10px">BENAR</div>
      </div>
    </div></div>
  </div>

  <!-- C: yang dilarang 4.9-9.95 -->
  <div id="sC" class="clip full" data-start="4.9" data-duration="5.05" data-track-index="2">
    <div class="cam" id="camC"><div class="cw">
      <div class="card" id="cC" style="top:700px">
        <div class="mono">Kebijakan monetisasi</div>
        <div class="ttl" style="margin-top:10px">Yang dibayar vs nggak</div>
        <div id="r1" class="row" style="margin-top:28px;border-top:none"><span>🤖 Pakai AI</span><span class="chip g" id="r1c" style="opacity:0">✓ Boleh</span></div>
        <div id="r2" style="border-top:1px solid #edf0ef;padding-top:26px">
          <div class="row" style="border:none;padding:0"><span>🏭 Konten produksi massal</span></div>
          <div style="display:flex;gap:16px;margin-top:22px">{THUMBS}</div>
          <div style="margin-top:20px;display:flex;justify-content:space-between;align-items:center"><span class="mono">template · repetitif</span><span class="chip r" id="r2c" style="opacity:0">✕ Nggak dibayar</span></div>
        </div>
        <div class="ring" id="ringC" style="left:28px;top:176px;width:844px;height:112px"></div>
      </div>
      <div class="stamp" id="stC" style="left:430px;top:1300px;opacity:0">NGGAK DIBAYAR</div>
    </div></div>
  </div>

  <!-- D: tetap bisa 9.95-14.6 -->
  <div id="sD" class="clip full" data-start="9.95" data-duration="4.65" data-track-index="2">
    <div class="cam" id="camD"><div class="cw">
      <div class="card" id="cD" style="top:700px">
        <div class="ttl"><span class="yt"></span>Kebijakan YouTube</div>
        <div class="mono" style="margin-top:12px">Sumber · YouTube Help</div>
        <div class="row" style="margin-top:26px"><span>Channel pakai AI</span><span class="chip g" id="d1" style="opacity:0">✓ Oke</span></div>
        <div class="row"><span>Status monetisasi</span><span class="chip n" id="dSt">menunggu</span></div>
        <div class="bar"><i id="dBar"></i></div>
        <div class="row" style="margin-top:22px"><span style="font-size:40px;font-weight:700">Monetisasi</span><div class="tg" id="tg"><b id="tgb"></b></div></div>
      </div>
    </div></div>
  </div>

  {chr_html}

  <div id="hdrL" class="clip full" data-start="0" data-duration="{DUR}" data-track-index="3" data-layout-allow-overlap>
    <div id="hdr"><div class="pill"><img src="assets/avatar.png">@arsyacassano</div></div>
    <div id="hl">
        {phrase_html()}
    </div>
  </div>

  <div id="curL" class="clip full" data-start="0" data-duration="{DUR}" data-track-index="4" data-layout-allow-overlap>
    <div class="rip" id="ripA" style="left:540px;top:1094px"></div>
    <div class="rip" id="ripD" style="left:844px;top:1146px"></div>
    <svg id="cur" viewBox="0 0 64 80"><path d="M6 4 L6 66 L22 52 L33 76 L44 71 L33 48 L54 48 Z" fill="#121614" stroke="#fff" stroke-width="4" stroke-linejoin="round"/></svg>
  </div>

  {audio()}
</div>
<script>
const tl = gsap.timeline({{paused:true}});
// gerak kamera pelan per adegan
[["#camA",0,3.45],["#camB",3.45,1.45],["#camC",4.9,5.05],["#camD",9.95,4.65]].forEach(([s,t,d])=>tl.fromTo(s,{{scale:1}},{{scale:1.045,duration:d,ease:"none"}},t));
// partikel
{pt_js}
// judul
{phrase_js()}

// A
tl.from("#cA",{{y:140,opacity:0,scale:.94,duration:.55,ease:"power3.out"}},0.05);
tl.fromTo("#cur",{{x:980,y:1820}},{{x:520,y:1076,duration:.9,ease:"power2.inOut"}},0.85);
tl.to("#cur",{{scale:.84,duration:.08,yoyo:true,repeat:1,transformOrigin:"10% 10%"}},1.82);
tl.to("#aBtn",{{scale:.96,duration:.08,yoyo:true,repeat:1}},1.82);
tl.fromTo("#ripA",{{scale:.2,opacity:.9}},{{immediateRender:false,scale:1.3,opacity:0,duration:.45,ease:"power2.out"}},1.84);
tl.fromTo("#aRes",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.4)"}},1.95);
tl.to("#aRes",{{x:-10,duration:.05,yoyo:true,repeat:5}},2.25);
tl.to("#cur",{{x:1120,y:1500,duration:.6,ease:"power2.in"}},2.7);
// B
tl.from("#cB",{{y:120,opacity:0,scale:.92,duration:.4,ease:"power3.out"}},3.45);
tl.to("#gArc",{{attr:{{"stroke-dashoffset":345.5}},duration:.75,ease:"power2.out"}},3.6);
const g={{v:0}}; tl.to(g,{{v:50,duration:.75,ease:"power2.out",onUpdate:()=>{{document.getElementById("gNum").textContent=Math.round(g.v)}}}},3.6);
// C
tl.from("#cC",{{y:140,opacity:0,scale:.94,duration:.5,ease:"power3.out"}},4.92);
tl.fromTo("#ringC",{{opacity:0}},{{opacity:1,duration:.25}},5.3);
tl.fromTo("#r1c",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.4)"}},6.25);
tl.to("#ringC",{{y:132,height:300,duration:.45,ease:"power3.inOut"}},7.05);
tl.to("#r1",{{opacity:.45,duration:.3}},7.1);
[0,1,2,3,4].forEach(i=>tl.fromTo("#th"+i,{{opacity:0,scale:.5,y:20}},{{opacity:1,scale:1,y:0,duration:.22,ease:"back.out(2)"}},7.9+i*0.17));
tl.fromTo("#r2c",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.4)"}},9.2);
tl.fromTo("#stC",{{opacity:0,scale:2.2,rotation:-14}},{{opacity:1,scale:1,rotation:-7,duration:.22,ease:"power4.in"}},9.06);
tl.to("#camC",{{x:-8,y:6,duration:.04,yoyo:true,repeat:3}},9.28);
// D
tl.from("#cD",{{y:140,opacity:0,scale:.94,duration:.5,ease:"power3.out"}},9.97);
tl.fromTo("#dBar",{{scaleX:0}},{{scaleX:.62,duration:1.4,ease:"power2.inOut"}},10.4);
tl.fromTo("#d1",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.4)"}},11.92);
tl.set("#cur",{{x:1120,y:1700}},12.2);
tl.to("#cur",{{x:829,y:1134,duration:.9,ease:"power2.inOut"}},12.25);
tl.to("#cur",{{scale:.84,duration:.08,yoyo:true,repeat:1,transformOrigin:"10% 10%"}},13.22);
tl.fromTo("#ripD",{{scale:.2,opacity:.9}},{{immediateRender:false,scale:1.3,opacity:0,duration:.45,ease:"power2.out"}},13.24);
tl.to("#tg",{{backgroundColor:"#0e8a63",duration:.2}},13.26);
tl.to("#tgb",{{x:66,duration:.22,ease:"back.out(2)"}},13.26);
tl.to("#dBar",{{scaleX:1,duration:.4,ease:"power2.out"}},13.26);
tl.set("#dSt",{{textContent:"✓ Tetap bisa",className:"chip g"}},13.3);
tl.fromTo("#dSt",{{scale:.7}},{{immediateRender:false,scale:1,duration:.3,ease:"back.out(2.4)"}},13.3);
tl.to("#cur",{{x:1120,y:1600,duration:.6,ease:"power2.in"}},13.85);
// karakter
{chr_js}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body></html>
'''
open(os.path.join(HERE, 'index.html'), 'w').write(HTML)
print('index.html ditulis')
