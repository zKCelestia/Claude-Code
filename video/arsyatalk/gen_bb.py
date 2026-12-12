#!/usr/bin/env python3
"""Generator HyperFrames 'Berhenti Berharap' (naskah: Muse/Asa, suara: ARSYACASSANO, animasi: Liz).
Pemakaian: python3 gen_bb.py <folder-proyek>"""
import math, os, random, sys, json

OUT = sys.argv[1]
os.makedirs(f"{OUT}/compositions", exist_ok=True)
json.dump({"id": "berhenti-berharap", "name": "berhenti-berharap", "createdAt": "2026-12-07T16:40:00.000Z"},
          open(f"{OUT}/meta.json", "w"), indent=2)

SKIN, SKIN_D, INK = "#d9a07a", "#c08560", "#1d1a1f"
GOLD = "#f2c14e"
TOKOH = dict(top="#6f8f7a", dark="#5a7765", pants="#2d3242", shoe="#e9e4da", hair=INK, style="short")
FRIEND = dict(top="#a8565a", dark="#8d4549", pants="#3a3346", shoe="#d8d2c8", hair="#2a1d1a", style="long")
W1 = dict(top="#5d6b8c", dark="#4c5876", pants="#2a2c36", shoe="#cfc9bf", hair=INK, style="short")
W2 = dict(top="#8c6a5d", dark="#75584c", pants="#33303a", shoe="#cfc9bf", hair="#2b1e1a", style="long")

# pivot lokal rig (kaki di y=0)
PV = {"legL": "-28 -258", "legR": "28 -258", "armL": "-76 -446", "armR": "76 -446", "head": "0 -500",
      "torso": "0 -236", "eyeballs": "0 -552", "flip": "0 -300", "glow": "0 -380", "body": "0 0"}

# =====================================================================
# RIG
# =====================================================================
def face(p, cx, cy):
    lx, rx, ey = cx - 22, cx + 22, cy - 2
    return f'''
      <g id="{p}-eyes-open">
        <g id="{p}-eyeballs" fill="{INK}">
          <ellipse cx="{lx}" cy="{ey+5}" rx="6.5" ry="8" /><ellipse cx="{rx}" cy="{ey+5}" rx="6.5" ry="8" />
          <circle cx="{lx+2}" cy="{ey+2}" r="2" fill="#fff" opacity="0.9" /><circle cx="{rx+2}" cy="{ey+2}" r="2" fill="#fff" opacity="0.9" />
        </g>
        <g fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round">
          <path d="M{lx-11},{ey-17} L{lx+10},{ey-19}" /><path d="M{rx-10},{ey-19} L{rx+11},{ey-17}" />
        </g>
      </g>
      <g id="{p}-brows-sad" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round" opacity="0">
        <path d="M{lx-12},{ey-14} L{lx+10},{ey-21}" /><path d="M{rx-10},{ey-21} L{rx+12},{ey-14}" />
      </g>
      <g id="{p}-eyes-happy" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round" opacity="0">
        <path d="M{lx-12},{ey+2} q12,-13 24,0" /><path d="M{rx-12},{ey+2} q12,-13 24,0" />
      </g>
      <g id="{p}-eyes-closed" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="0">
        <path d="M{lx-11},{ey+3} q11,8 22,0" /><path d="M{rx-11},{ey+3} q11,8 22,0" />
      </g>
      <circle cx="{lx-8}" cy="{cy+26}" r="11" fill="#e07a6a" opacity="0.28" />
      <circle cx="{rx+8}" cy="{cy+26}" r="11" fill="#e07a6a" opacity="0.28" />
      <path id="{p}-mouth-smile" d="M{cx-16},{cy+30} q16,14 32,0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="0" />
      <path id="{p}-mouth-soft" d="M{cx-12},{cy+33} q12,7 24,0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="0" />
      <path id="{p}-mouth-flat" d="M{cx-11},{cy+35} q11,-2 22,0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="0" />
      <path id="{p}-mouth-sad" d="M{cx-13},{cy+38} q13,-9 26,0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="0" />
      <ellipse id="{p}-mouth-talk" cx="{cx}" cy="{cy+34}" rx="10" ry="8" fill="#6b2b2b" opacity="0" />
      <path id="{p}-mouth-laugh" d="M{cx-18},{cy+27} L{cx+18},{cy+27} Q{cx+16},{cy+50} {cx},{cy+50} Q{cx-16},{cy+50} {cx-18},{cy+27}Z" fill="#6b2b2b" opacity="0" />'''


def person(p, pal, view="front", hand_r="", glow=True, extra=""):
    top, dark, pants, shoe, hair = pal["top"], pal["dark"], pal["pants"], pal["shoe"], pal["hair"]
    legs = f'''
      <g id="{p}-legL"><path d="M-28,-258 L-32,-24" stroke="{pants}" stroke-width="46" stroke-linecap="round" fill="none" />
        <ellipse cx="-40" cy="-8" rx="32" ry="14" fill="{shoe}" /></g>
      <g id="{p}-legR"><path d="M28,-258 L32,-24" stroke="{pants}" stroke-width="46" stroke-linecap="round" fill="none" />
        <ellipse cx="40" cy="-8" rx="32" ry="14" fill="{shoe}" /></g>'''
    torso = f'''
      <g id="{p}-torso">
        <path d="M-80,-462 Q0,-490 80,-462 Q100,-360 88,-236 L-88,-236 Q-100,-360 -80,-462Z" fill="{top}" />
        <path d="M-86,-252 L86,-252" stroke="{dark}" stroke-width="12" />
        {"" if view == "back" else f'<path d="M-30,-472 Q0,-440 30,-472" fill="none" stroke="{dark}" stroke-width="10" stroke-linecap="round" />'}
      </g>'''
    gl = ""
    if glow and view == "front":
        gl = f'''
      <defs><radialGradient id="{p}-gg"><stop offset="0" stop-color="#fff4d0" stop-opacity="1" /><stop offset="0.35" stop-color="#ffd27a" stop-opacity="0.75" />
        <stop offset="1" stop-color="#ffb347" stop-opacity="0" /></radialGradient></defs>
      <g id="{p}-glow" opacity="0"><circle cx="0" cy="-380" r="86" fill="url(#{p}-gg)" /><circle cx="0" cy="-380" r="9" fill="#fff6dc" /></g>'''
    arms = f'''
      <g id="{p}-armL"><path d="M-76,-446 Q-104,-356 -98,-268" fill="none" stroke="{top}" stroke-width="38" stroke-linecap="round" />
        <circle cx="-98" cy="-262" r="18" fill="{SKIN}" /></g>
      <g id="{p}-armR"><path d="M76,-446 Q104,-356 98,-268" fill="none" stroke="{top}" stroke-width="38" stroke-linecap="round" />
        <circle cx="98" cy="-262" r="18" fill="{SKIN}" />{hand_r}</g>'''
    if view == "back":
        head = f'''
      <rect x="-16" y="-506" width="32" height="40" fill="{SKIN_D}" />
      <g id="{p}-head">
        <ellipse cx="-62" cy="-552" rx="12" ry="17" fill="{SKIN_D}" /><ellipse cx="62" cy="-552" rx="12" ry="17" fill="{SKIN_D}" />
        <ellipse cx="0" cy="-560" rx="62" ry="68" fill="{SKIN}" />
        <path d="M-64,-552 Q-70,-644 0,-648 Q70,-644 64,-552 Q60,-512 34,-500 Q0,-494 -34,-500 Q-60,-512 -64,-552Z" fill="{hair}" />
      </g>'''
    else:
        back_hair = ""
        if pal["style"] == "long":
            back_hair = f'<path d="M-72,-578 Q-82,-662 0,-666 Q82,-662 72,-578 L80,-452 Q40,-436 0,-440 Q-40,-436 -80,-452Z" fill="{hair}" />'
            fringe = f'<path d="M-63,-566 Q-62,-642 0,-642 Q62,-642 63,-566 Q44,-612 -6,-614 Q-46,-606 -63,-566Z" fill="{hair}" />'
        else:
            fringe = f'<path d="M-64,-566 Q-72,-648 0,-650 Q72,-648 64,-566 Q52,-604 8,-606 Q-34,-602 -56,-582Z" fill="{hair}" />'
        head = f'''
      <rect x="-16" y="-506" width="32" height="40" fill="{SKIN_D}" />
      <g id="{p}-head">
        {back_hair}
        <ellipse cx="-62" cy="-552" rx="12" ry="17" fill="{SKIN_D}" /><ellipse cx="62" cy="-552" rx="12" ry="17" fill="{SKIN_D}" />
        <ellipse cx="0" cy="-560" rx="62" ry="68" fill="{SKIN}" />
        {fringe}
        {face(p, 0, -556)}
      </g>'''
    return f'''<g id="{p}-body">{legs}{torso}{gl}{arms}{extra}{head}
    </g>'''


def place(p, pal, x, y, s=1.0, view="front", hand_r="", glow=True, extra_attr="", extra=""):
    return f'''
  <g id="{p}-pos" {extra_attr}><g transform="translate({x} {y}) scale({s})"><g id="{p}-flip">
    {person(p, pal, view, hand_r, glow, extra)}
  </g></g></g>'''


# =====================================================================
# JS
# =====================================================================
JS_HELPERS = r'''
    const wrapY = (span) => (v) => ((((parseFloat(v) + span / 2) % span) + span) % span - span / 2) + "px";
    function faceSet(tl, p, at, eyes, mouth, sad) {
      ["open", "happy", "closed"].forEach((e) => tl.set(`#${p}-eyes-${e}`, { opacity: e === eyes ? 1 : 0 }, at));
      ["smile", "soft", "flat", "sad", "talk", "laugh"].forEach((m) => tl.set(`#${p}-mouth-${m}`, { opacity: m === mouth ? 1 : 0 }, at));
      tl.set(`#${p}-brows-sad`, { opacity: sad ? 1 : 0 }, at);
    }
    function blink(tl, p, at) {
      tl.fromTo(`#${p}-eyeballs`, { scaleY: 1, svgOrigin: "0 -552" }, { keyframes: [{ scaleY: 0.1, duration: 0.06 }, { scaleY: 1, duration: 0.09 }], svgOrigin: "0 -552", immediateRender: false }, at);
    }
'''

def base_js(p, glow=True):
    js = [f'tl.set("#{p}-{k}", {{ rotation: 0, svgOrigin: "{PV[k]}" }}, 0);' for k in ("legL", "legR", "armL", "armR", "head")]
    js += [f'tl.set("#{p}-torso", {{ scaleX: 1, scaleY: 1, svgOrigin: "{PV["torso"]}" }}, 0);',
           f'tl.set("#{p}-body", {{ x: 0, y: 0 }}, 0);',
           f'tl.set("#{p}-head", {{ y: 0 }}, 0);',
           f'tl.set("#{p}-pos", {{ x: 0, y: 0 }}, 0);',
           f'tl.set("#{p}-flip", {{ scaleX: 1, svgOrigin: "{PV["flip"]}" }}, 0);']
    return js

def base_face(p):
    return [f'tl.set("#{p}-eyeballs", {{ x: 0, y: 0, scaleY: 1, svgOrigin: "{PV["eyeballs"]}" }}, 0);']

def R(p, part, a, b, d, at, ease="power2.inOut"):
    o = PV[part]
    return f'tl.fromTo("#{p}-{part}", {{ rotation: {a}, svgOrigin: "{o}" }}, {{ rotation: {b}, svgOrigin: "{o}", duration: {d}, ease: "{ease}", immediateRender: false }}, {at:.2f});'

def FT(sel, frm, to, at):
    """frm/to: isi objek JS (tanpa kurung kurawal). immediateRender:false ditambahkan."""
    return f'tl.fromTo("{sel}", {{ {frm} }}, {{ {to}, immediateRender: false }}, {at:.2f});'

def walk_js(p, at, dur, step=0.5, amp=15, bob=7, arms=True):
    n = max(2, round(dur / (step / 2)))
    half = dur / n
    js = [
        f'tl.fromTo("#{p}-legL", {{ rotation: -{amp}, svgOrigin: "{PV["legL"]}" }}, {{ rotation: {amp}, svgOrigin: "{PV["legL"]}", duration: {half:.3f}, ease: "sine.inOut", yoyo: true, repeat: {n-1}, immediateRender: false }}, {at:.2f});',
        f'tl.fromTo("#{p}-legR", {{ rotation: {amp}, svgOrigin: "{PV["legR"]}" }}, {{ rotation: -{amp}, svgOrigin: "{PV["legR"]}", duration: {half:.3f}, ease: "sine.inOut", yoyo: true, repeat: {n-1}, immediateRender: false }}, {at:.2f});',
        f'tl.fromTo("#{p}-body", {{ y: 0 }}, {{ y: -{bob}, duration: {half/2:.3f}, ease: "sine.out", yoyo: true, repeat: {2*n-1}, immediateRender: false }}, {at:.2f});',
        f'tl.to(["#{p}-legL", "#{p}-legR"], {{ rotation: 0, duration: 0.18, ease: "power2.out" }}, {at+dur:.2f});',
    ]
    if arms:
        a2 = amp * 0.6
        js += [
            f'tl.fromTo("#{p}-armL", {{ rotation: {a2}, svgOrigin: "{PV["armL"]}" }}, {{ rotation: -{a2}, svgOrigin: "{PV["armL"]}", duration: {half:.3f}, ease: "sine.inOut", yoyo: true, repeat: {n-1}, immediateRender: false }}, {at:.2f});',
            f'tl.fromTo("#{p}-armR", {{ rotation: -{a2}, svgOrigin: "{PV["armR"]}" }}, {{ rotation: {a2}, svgOrigin: "{PV["armR"]}", duration: {half:.3f}, ease: "sine.inOut", yoyo: true, repeat: {n-1}, immediateRender: false }}, {at:.2f});',
            f'tl.to(["#{p}-armL", "#{p}-armR"], {{ rotation: 0, duration: 0.18, ease: "power2.out" }}, {at+dur:.2f});',
        ]
    return js

def city(p, x0, x1, base, hmin, hmax, seed, prob=0.42, color="#0d1322", lit="#ffd27a"):
    rnd = random.Random(seed)
    svg, lights, x = "", [], x0
    while x < x1:
        w = rnd.randint(90, 160); h = rnd.randint(hmin, hmax); y = base - h
        svg += f'<rect x="{x}" y="{y}" width="{w}" height="{h+40}" fill="{color}" />'
        for row in range(y + 24, base - 20, 44):
            for col in range(x + 16, x + w - 16, 30):
                if rnd.random() < prob:
                    i = len(lights); lights.append(i)
                    svg += f'<rect id="{p}-lt{i}" x="{col}" y="{row}" width="12" height="16" fill="{lit}" opacity="0.8" />'
        x += w + 6
    return svg, lights

def city_js(p, lights, dur, seed=11):
    rnd = random.Random(seed); js = []
    for i in lights:
        if rnd.random() < 0.25:
            js.append(f'tl.fromTo("#{p}-lt{i}", {{ opacity: 0.8 }}, {{ opacity: 0.12, duration: 0.05, yoyo: true, repeat: 1, repeatDelay: {rnd.uniform(0.2,0.7):.2f} }}, {rnd.uniform(0.2, dur-0.8):.2f});')
    return js

def rain(p, x0, x1, y0, y1, n, seed=5):
    rr = random.Random(seed); s = ""
    for _ in range(n):
        rx, ry = rr.uniform(x0, x1), rr.uniform(y0, y1)
        s += f'<line class="{p}-rain" x1="{rx:.0f}" y1="{ry:.0f}" x2="{rx-7:.0f}" y2="{ry+42:.0f}" stroke="#a9bde3" stroke-width="2.4" opacity="{rr.uniform(.2,.5):.2f}" />'
    return s

def rain_js(p, dur, span, speed=900):
    return f'''gsap.utils.toArray("#root .{p}-rain").forEach((el) => {{
      tl.fromTo(el, {{ x: 0, y: 0 }}, {{ x: -{int(dur*speed*0.16)}, y: {int(dur*speed)}, duration: {dur}, ease: "none", modifiers: {{ y: wrapY({span}), x: (v) => (parseFloat(v) % 90) + "px" }} }}, 0);
    }});'''

def steam(p, cls, x, y, n=2):
    return "".join(f'<path class="{p}-{cls}" d="M{x+i*16-8},{y} q-9,-16 0,-32 q9,-16 0,-32" fill="none" stroke="#fff3e0" stroke-width="4" stroke-linecap="round" opacity="0" />' for i in range(n))

def steam_js(p, cls, dur, peak=0.5):
    reps = math.ceil(dur / 1.6)
    return f'''gsap.utils.toArray("#root .{p}-{cls}").forEach((el, i) => {{
      const s = gsap.timeline({{ repeat: {reps} }});
      s.fromTo(el, {{ y: 12, opacity: 0 }}, {{ y: -10, opacity: {peak}, duration: 0.8, ease: "sine.out" }})
       .to(el, {{ y: -46, opacity: 0, duration: 0.8, ease: "sine.in" }});
      tl.add(s, i * 0.55);
    }});'''

def tick_js(sel, origin, dur):
    n = int(dur)
    return f'tl.fromTo("{sel}", {{ rotation: 0, svgOrigin: "{origin}" }}, {{ rotation: {6*n}, svgOrigin: "{origin}", duration: {n}, ease: "steps({n})" }}, 0);'

def clock(p, x, y, r=50, face_c="#efe4d1", rim="#1a1410"):
    return f'''<g><circle cx="{x}" cy="{y}" r="{r}" fill="{face_c}" stroke="{rim}" stroke-width="7" />
    <line x1="{x}" y1="{y}" x2="{x}" y2="{y-r*0.55:.0f}" stroke="{rim}" stroke-width="6" stroke-linecap="round" />
    <line x1="{x}" y1="{y}" x2="{x+r*0.42:.0f}" y2="{y+r*0.1:.0f}" stroke="{rim}" stroke-width="5" stroke-linecap="round" />
    <line id="{p}-sec" x1="{x}" y1="{y+8}" x2="{x}" y2="{y-r*0.82:.0f}" stroke="#b5452f" stroke-width="2.5" stroke-linecap="round" />
    <circle cx="{x}" cy="{y}" r="5" fill="#b5452f" /></g>'''

# =====================================================================
# SUBTITLE BERHALAMAN
# =====================================================================
def mkwords(off, seq):
    return [(w, round(s + off, 3), round(e + off, 3), f) for (w, s, e, f) in seq]

def pages_of(words, layout):
    pages, i = [], 0
    for pg in layout:
        lines = []
        for n in pg:
            lines.append(list(range(i, i + n))); i += n
        pages.append(lines)
    assert i == len(words), (i, len(words))
    return pages

def sub_html(sid, words, layout, big_last=False):
    pages = pages_of(words, layout)
    out = [f'    <div id="{sid}" class="sub" data-layout-allow-overlap data-hold>']
    for k, lines in enumerate(pages):
        cls = "pg" + (" one" if len(lines) == 1 else "") + (" three" if len(lines) == 3 else "") + (" big" if big_last and k == len(pages) - 1 else "")
        out.append(f'      <div id="{sid}-pg{k}" class="{cls}">')
        for li, idxs in enumerate(lines):
            spans = []
            for wi in idxs:
                w, s, e, f = words[wi]
                if f == "hl":
                    spans.append(f'<span id="{sid}-w{wi}" class="w hl"><b class="g" id="{sid}-g{wi}">{w}</b></span>')
                else:
                    spans.append(f'<span id="{sid}-w{wi}" class="w">{w}</span>')
            out.append(f'        <div class="ln ln{li}">{" ".join(spans)}</div>')
        out.append('      </div>')
    out.append('    </div>')
    return "\n".join(out)

def sub_js(sid, words, layout, scene_dur, hold_last=False):
    pages = pages_of(words, layout)
    js = []
    for k, lines in enumerate(pages):
        for idxs in lines:
            for wi in idxs:
                w, s, e, f = words[wi]
                js.append(f'tl.fromTo("#{sid}-w{wi}", {{ opacity: 0, filter: "blur(10px)", y: 8 }}, {{ opacity: 1, filter: "blur(0px)", y: 0, duration: 0.26, ease: "power3.out" }}, {max(s-0.04,0):.2f});')
                if f == "hl":
                    js.append(f'tl.fromTo("#{sid}-g{wi}", {{ scale: 1.22, textShadow: "0 0 0px rgba(255,200,90,0)" }}, {{ scale: 1, textShadow: "0 0 26px rgba(255,200,90,0.85)", duration: 0.7, ease: "power2.out" }}, {max(s-0.04,0):.2f});')
        last_end = words[lines[-1][-1]][2]
        if k + 1 < len(pages):
            nxt = words[pages[k+1][0][0]][1]
            out_at = min(nxt - 0.22, last_end + 2.2)
        else:
            if hold_last:
                continue
            out_at = scene_dur - 0.7
        js.append(f'tl.fromTo("#{sid}-pg{k}", {{ opacity: 1, filter: "blur(0px)" }}, {{ opacity: 0, filter: "blur(8px)", duration: 0.2, ease: "power2.in", immediateRender: false }}, {out_at:.2f});')
    return js

CSS = '''
    #root { position: absolute; inset: 0; overflow: hidden; background: #0b0d14; }
    .art { position: absolute; inset: 0; width: 1080px; height: 1920px; }
    .tag { position: absolute; top: 292px; left: 0; width: 1080px; text-align: center;
      font-family: "Poppins"; font-weight: 500; font-size: 28px; letter-spacing: 0.28em; color: rgba(255, 246, 232, 0.82); }
    .scrim { position: absolute; left: 110px; top: 620px; width: 860px; height: 280px; border-radius: 50%;
      background: radial-gradient(closest-side, rgba(6, 8, 14, 0.62), rgba(6, 8, 14, 0)); }
    .sub { position: absolute; left: 0; top: 680px; width: 1080px; height: 170px; }
    .sub .pg { position: absolute; inset: 0; }
    .sub .ln { position: absolute; left: 0; width: 1080px; text-align: center; white-space: nowrap;
      font-family: "Poppins"; font-weight: 600; font-size: 50px; line-height: 78px; letter-spacing: -0.01em; color: #fff;
      text-shadow: 0 2px 3px rgba(0, 0, 0, 0.45), 0 8px 34px rgba(0, 0, 0, 0.55); }
    .sub .ln0 { top: 0; } .sub .ln1 { top: 78px; }
    .sub .one .ln0 { top: 40px; }
    .sub .three .ln0 { top: -40px; } .sub .three .ln1 { top: 38px; } .sub .three .ln2 { top: 116px; }
    .sub .big .ln { font-size: 60px; line-height: 86px; } .sub .big .ln1 { top: 86px; }
    .sub .w { display: inline-block; position: relative; }
    .sub .hl { color: #ffd27a; }
    .sub .g { display: inline-block; font-weight: 700; }
    .flash { position: absolute; inset: 0; background: #fff6e6; opacity: 0; pointer-events: none; }
'''

def scene(cid, body, js, extra_css=""):
    return f'''<template>
  <style>{CSS}{extra_css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{JS_HELPERS}
    {chr(10).join("    " + l for l in js).lstrip()}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
'''

def frame_common(sc, dur, tag_a, tag_b=None, swap_at=None, hold=False):
    """dip masuk/keluar, tag, scrim. Mengembalikan (html, js)."""
    html = f'''    <div id="{sc}-dip" style="position:absolute;inset:0;background:#000;opacity:0"></div>
    <div id="{sc}-flash" class="flash"></div>
    <div id="{sc}-tagA" class="tag">{tag_a}</div>
    {f'<div id="{sc}-tagB" class="tag" style="opacity:0">{tag_b}</div>' if tag_b else ""}
    <div id="{sc}-scrim" class="scrim"></div>'''
    js = [f'tl.fromTo("#{sc}-dip", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.45, ease: "power2.out" }}, 0);',
          f'tl.fromTo("#{sc}-dip", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4, ease: "power2.in", immediateRender: false }}, {dur-0.4:.2f});']
    if not hold:
        js.append(f'tl.fromTo("#{sc}-scrim", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.3 }}, {dur-0.7:.2f});')
    if tag_b:
        js += [f'tl.fromTo("#{sc}-tagA", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.25 }}, {swap_at:.2f});',
               f'tl.fromTo("#{sc}-tagB", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35 }}, {swap_at+0.1:.2f});',
               f'tl.fromTo("#{sc}-flash", {{ opacity: 0 }}, {{ keyframes: [{{ opacity: 0.35, duration: 0.1 }}, {{ opacity: 0, duration: 0.45, ease: "power2.out" }}] }}, {swap_at-0.05:.2f});']
    return html, js

def svg_open(sc, extra=""):
    return f'''    <svg id="{sc}-art" class="art" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg" data-layout-ignore {extra}>
      <g id="{sc}-cam">'''

SVG_CLOSE = '''
      </g>
    </svg>'''

def grade_js(sc, swap_at):
    return [f'tl.fromTo("#{sc}-art", {{ filter: "saturate(0.45) brightness(0.82) sepia(0.15)" }}, {{ filter: "saturate(1) brightness(1) sepia(0)", duration: 0.6, ease: "power2.out" }}, {swap_at:.2f});']

# =====================================================================
# DATA SUARA (waktu kata ElevenLabs, tanpa tag arahan)
# =====================================================================
VO = {
 "b1": [("Orang",.08,.4,""),("yang",.48,.56,""),("sudah",.6,.8,""),("berhenti",.88,1.2,""),("berharap",1.32,1.76,""),("sama",1.8,2.0,""),("orang",2.12,2.24,""),("lain,",2.32,2.92,""),
        ("biasanya",3.2,3.76,""),("bukan",4.0,4.24,""),("karena",4.28,4.48,""),("sombong.",4.56,5.16,""),
        ("Tapi",6.24,6.48,""),("karena",6.52,6.72,""),("dia",6.8,6.96,""),("sadar,",7.0,7.72,""),("hidup",7.92,8.32,""),("jauh",8.56,8.96,""),("lebih",9.0,9.2,""),("tenang.",9.32,9.92,"hl")],
 "b2": [("Dulu,",.144,.88,""),("kamu",1.6,1.76,""),("bantuin",1.84,2.24,""),("orang,",2.32,3.0,""),("terus",3.2,3.44,""),("berharap",3.52,3.84,""),("dia",3.92,4.08,""),("ingat.",4.16,4.8,""),
        ("Pas",5.04,5.2,""),("dia",5.28,5.44,""),("lupa,",5.48,6.04,""),("kamu",6.24,6.56,""),("yang",6.64,6.72,""),("sakit",6.8,6.96,""),("hati.",7.04,7.68,""),
        ("Sekarang?",8.064,8.8,""),("Bantu",9.109,9.36,""),("saja.",9.44,10.2,""),("Diingat",10.4,10.72,""),("syukur,",10.8,11.44,"hl"),("tidak",11.52,11.76,""),("juga",11.8,12.0,""),("tidak",12.08,12.2,""),("apa-apa.",12.24,12.96,"")],
 "b3": [("Dulu,",.144,.92,""),("kamu",1.52,1.68,""),("kasih",1.76,2.0,""),("perhatian,",2.08,3.04,""),("terus",3.28,3.68,""),("nunggu",3.76,3.92,""),("dibalas",4.0,4.48,""),("sama",4.533,4.64,""),("besarnya.",4.72,5.6,""),
        ("Sekarang",5.984,6.4,""),("kamu",6.453,6.56,""),("mengerti:",6.64,7.4,""),("boleh",7.76,7.96,""),("suka,",8.0,8.68,""),("tapi",8.88,9.28,""),("tidak",9.52,9.72,""),("harus",9.76,10.0,""),("berharap",10.08,10.4,""),("lebih.",10.48,11.12,"hl")],
 "b4": [("Dulu,",.48,.92,""),("kamu",1.68,1.92,""),("pengin",2.0,2.32,""),("semua",2.4,2.64,""),("orang",2.72,2.88,""),("mengerti",2.92,3.36,""),("kamu,",3.493,4.08,""),("jadi",4.16,4.56,""),("kamu",4.72,4.88,""),("jelasin",4.96,5.44,""),("semuanya.",5.52,6.08,""),
        ("Sekarang?",6.64,7.12,""),("Yang",7.76,7.84,""),("mengerti,",7.92,8.72,""),("mengerti.",8.76,9.36,""),("Yang",9.68,9.84,""),("tidak,",9.92,10.64,""),("biarin",10.72,10.96,""),("lewat.",11.04,11.76,"hl")],
 "b5": [("Karena",.08,.32,""),("makin",.4,.64,""),("sedikit",.72,1.2,""),("yang",1.28,1.36,""),("kamu",1.4,1.6,""),("harapkan",1.68,2.08,""),("dari",2.12,2.24,""),("orang",2.32,2.56,""),("lain,",2.64,3.08,""),
        ("makin",3.88,4.16,""),("sedikit",4.24,4.56,"hl"),("juga",4.64,4.88,""),("yang",4.96,5.04,""),("bisa",5.08,5.28,""),("menyakitimu.",5.36,6.32,"")],
 "b6": [("Tapi",.08,.32,""),("jujur,",.4,1.24,""),("tenang",1.52,1.76,""),("seperti",1.84,2.16,""),("ini",2.24,2.64,""),("kadang",2.96,3.28,""),("ada",3.36,3.44,""),("harganya.",3.52,4.52,""),("Rasanya",4.88,5.28,""),("sepi.",5.4,5.88,""),
        ("Tidak",6.4,6.56,""),("apa-apa.",6.64,7.48,""),("Pelan-pelan",7.68,8.16,""),("temani",8.24,8.48,""),("dirimu",8.56,8.88,""),("dulu.",8.92,9.48,""),("Batas",9.68,9.92,""),("itu",10.0,10.16,""),("dilatih,",10.2,10.92,""),("bukan",11.04,11.2,""),("langsung",11.28,11.52,""),("jadi.",11.76,12.16,""),
        ("Karena",12.4,12.8,""),("tidak",13.04,13.24,""),("semua",13.28,13.6,""),("hal",13.68,13.92,""),("pantas",13.96,14.32,""),("dapat",14.4,14.64,""),("energimu.",14.76,15.44,""),("Tapi",16.633,16.8,""),("kamu...",16.88,17.6,""),("selalu",17.84,18.16,""),("pantas.",18.24,19.12,"hl")],
}
LAYOUT = {
 "b1": [[4, 4], [2, 2], [4, 4]],
 "b2": [[4, 4], [3, 4], [3], [2, 4]],
 "b3": [[3, 3], [3], [3, 2], [3, 2]],
 "b4": [[4, 3], [3, 1], [1, 3], [4]],
 "b5": [[3, 3, 3], [3, 3]],
 "b6": [[2, 3], [3, 2], [2], [1, 3], [3, 3], [4, 3], [2, 2]],
}
VO_DUR = {"b1": 9.87, "b2": 13.0, "b3": 11.07, "b4": 11.8, "b5": 6.26, "b6": 19.06}
SC = []

def write(cid, body, js, css=""):
    open(f"{OUT}/compositions/{cid}.html", "w").write(scene(cid, body, js, css))

# =====================================================================
# ADEGAN 1 — benang emas putus satu per satu (kamar, 22.00)
# =====================================================================
def scene1():
    sc, D, O = "s1", 12.0, 0.6
    p = "s1p"
    w = mkwords(O, VO["b1"])
    cty, lts = city(sc, 150, 930, 1210, 260, 620, 3)
    TX, TY = 470, 1660
    CH = (TX, TY - 380)
    ghosts = [(80, 1060), (1010, 1000), (1010, 1500), (70, 1560), (250, 1850), (860, 1840)]
    gsvg, thr, sp = "", "", ""
    for i, (gx, gy) in enumerate(ghosts):
        gsvg += f'''<g id="{sc}-gh{i}" opacity="0.32"><circle cx="{gx}" cy="{gy-78}" r="30" fill="#d9c49a" />
        <path d="M{gx-60},{gy+46} Q{gx-58},{gy-38} {gx},{gy-40} Q{gx+58},{gy-38} {gx+60},{gy+46}Z" fill="#d9c49a" /></g>'''
        mx, my = (gx + CH[0]) / 2, max(gy, CH[1]) + 70
        d = f"M{gx},{gy} Q{mx:.0f},{my:.0f} {CH[0]},{CH[1]}"
        thr += f'''<g id="{sc}-th{i}"><path d="{d}" pathLength="1" stroke-dasharray="1 1" fill="none" stroke="{GOLD}" stroke-width="10" opacity="0.18" />
        <path d="{d}" pathLength="1" stroke-dasharray="1 1" fill="none" stroke="#ffd97a" stroke-width="3.5" /></g>
        <circle id="{sc}-dot{i}" cx="{gx}" cy="{gy}" r="7" fill="{GOLD}" />'''
        sp += f'<circle id="{sc}-sp{i}" cx="{CH[0]}" cy="{CH[1]}" r="14" fill="none" stroke="#ffe39a" stroke-width="4" opacity="0" />'
    world = f'''
  <defs>
    <linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1122" /><stop offset="1" stop-color="#22305a" /></linearGradient>
    <radialGradient id="{sc}-lamp" cx="980" cy="1300" r="760" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffc874" stop-opacity="0.42" /><stop offset="1" stop-color="#ffc874" stop-opacity="0" /></radialGradient>
    <clipPath id="{sc}-win"><rect x="150" y="430" width="780" height="780" /></clipPath>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#1e2438" />
  <g clip-path="url(#{sc}-win)">
    <rect x="150" y="430" width="780" height="780" fill="url(#{sc}-sky)" />
    {cty}
    {rain(sc, 150, 930, 300, 1260, 60)}
  </g>
  <rect x="140" y="420" width="800" height="800" fill="none" stroke="#11151f" stroke-width="22" />
  <line x1="540" y1="420" x2="540" y2="1220" stroke="#11151f" stroke-width="14" />
  <rect x="120" y="1218" width="840" height="26" fill="#2b3348" />
  <path d="M60,400 Q120,900 70,1560 L150,1560 Q190,900 150,400Z" fill="#3a3550" />
  <rect x="-400" y="1600" width="1880" height="800" fill="#151a26" />
  <rect x="780" y="1470" width="220" height="22" fill="#6b5640" /><rect x="800" y="1492" width="18" height="120" fill="#4f3f2e" /><rect x="962" y="1492" width="18" height="120" fill="#4f3f2e" />
  <path d="M862,1418 L938,1418 L930,1468 L870,1468Z" fill="#f3ece0" /><ellipse cx="900" cy="1418" rx="38" ry="8" fill="#8a4f24" />
  <path d="M938,1428 q22,4 16,24 q-5,10 -20,8" fill="none" stroke="#f3ece0" stroke-width="6" />
  {steam(sc, "st", 900, 1404, 2)}
  {gsvg}
  {thr}
  {place(p, TOKOH, TX, TY)}
  {sp}
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-lamp)" />'''
    fh, fj = frame_common(sc, D, "KAMAR · 22.00 WIB")
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["b1"])
    js = base_js(p) + base_face(p) + [
        f'faceSet(tl, "{p}", 0, "open", "soft", false);',
        f'tl.set("#{p}-glow", {{ scale: 0.6, svgOrigin: "{PV["glow"]}" }}, 0);',
        f'tl.fromTo("#{sc}-cam", {{ scale: 1, svgOrigin: "470 1250" }}, {{ scale: 1.08, svgOrigin: "470 1250", duration: {D}, ease: "sine.inOut" }}, 0);',
        rain_js(sc, D, 900, 800), steam_js(sc, "st", D, 0.45),
        f'tl.fromTo("#{p}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ scaleY: 1.012, duration: 1.1, ease: "sine.inOut", yoyo: true, repeat: 5, svgOrigin: "{PV["torso"]}", immediateRender: false }}, 0.2);',
        f'blink(tl, "{p}", 1.7);', f'blink(tl, "{p}", 5.6);',
        f'tl.fromTo("#{p}-eyeballs", {{ x: 0 }}, {{ x: -3, duration: 0.5, ease: "power2.inOut", yoyo: true, repeat: 1, repeatDelay: 1.2 }}, 2.6);',
    ] + city_js(sc, lts, D)
    for i, t in enumerate([2.3, 3.2, 4.1, 5.0, 5.9, 6.8]):
        js += [FT(f"#{sc}-th{i} path", "strokeDashoffset: 0", "strokeDashoffset: 1, duration: 0.9, ease: \"power2.in\"", t),
               FT(f"#{sc}-th{i}", "opacity: 1", "opacity: 0, duration: 0.5", t + 0.6),
               FT(f"#{sc}-sp{i}", f'scale: 0.4, opacity: 1, svgOrigin: "{CH[0]} {CH[1]}"', f'scale: 3, opacity: 0, svgOrigin: "{CH[0]} {CH[1]}", duration: 0.55, ease: "power2.out"', t),
               FT(f"#{sc}-gh{i}", "opacity: 0.32", "opacity: 0.08, duration: 1.2", t + 0.5),
               FT(f"#{sc}-dot{i}", "opacity: 1", "opacity: 0, duration: 0.8", t + 0.7)]
    js += [f'faceSet(tl, "{p}", 7.75, "closed", "soft", false);',
           f'tl.fromTo("#{p}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ keyframes: [{{ scaleY: 1.04, duration: 0.8, ease: "sine.out" }}, {{ scaleY: 1, duration: 1.0, ease: "sine.inOut" }}], svgOrigin: "{PV["torso"]}", immediateRender: false }}, 7.9);',
           FT(f"#{p}-head", "y: 0", "keyframes: [{ y: -9, duration: 0.8, ease: \"sine.out\" }, { y: 0, duration: 1.0, ease: \"sine.inOut\" }]", 7.9),
           R(p, "armL", 0, 4, 0.8, 7.9, "sine.out"), R(p, "armR", 0, -4, 0.8, 7.9, "sine.out"),
           R(p, "armL", 4, 0, 1.0, 8.7, "sine.inOut"), R(p, "armR", -4, 0, 1.0, 8.7, "sine.inOut"),
           FT(f"#{p}-glow", f'opacity: 0, scale: 0.6, svgOrigin: "{PV["glow"]}"', f'opacity: 0.95, scale: 1.25, svgOrigin: "{PV["glow"]}", duration: 2.2, ease: "power2.out"', 8.3),
           f'faceSet(tl, "{p}", 9.7, "happy", "soft", false);'] + fj + sub_js(sc + "-sub", w, LAYOUT["b1"], D)
    write("a1", body, js)
    SC.append(("a1", D, "b1", O))

# =====================================================================
# ADEGAN 2 — kotak di depan pintu tetangga (DULU -> SEKARANG)
# =====================================================================
def box(id_, x, y, hidden=False):
    return f'''<g id="{id_}"{' opacity="0"' if hidden else ''}><rect x="{x-36}" y="{y-32}" width="72" height="62" rx="4" fill="#c8955c" />
      <rect x="{x-36}" y="{y-32}" width="72" height="14" fill="#b58049" /><rect x="{x-6}" y="{y-32}" width="12" height="62" fill="#e6d3a8" /></g>'''

def scene2():
    sc, D, O = "s2", 15.0, 0.5
    p = "s2p"; SW = 8.3
    w = mkwords(O, VO["b2"])
    TX, TY = 470, 1690
    BX, BY = TX, TY - 280
    bricks = "".join(f'<line x1="-400" y1="{y}" x2="1480" y2="{y}" stroke="#33241f" stroke-width="3" />' for y in range(420, 1600, 64))
    world = f'''
  <defs>
    <radialGradient id="{sc}-lamp" cx="960" cy="930" r="700" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd27a" stop-opacity="0.55" /><stop offset="1" stop-color="#ffd27a" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-in" cx="780" cy="1200" r="300" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#6a4a2e" /><stop offset="1" stop-color="#140d0a" /></radialGradient>
    <clipPath id="{sc}-door"><rect x="662" y="812" width="236" height="768" /></clipPath>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#3a2a24" />
  {bricks}
  {clock(sc, 200, 1000)}
  <rect x="640" y="796" width="280" height="800" fill="#2a1c16" />
  <rect x="662" y="812" width="236" height="768" fill="url(#{sc}-in)" />
  <g clip-path="url(#{sc}-door)"><g id="{sc}-nh">
    <path d="M940,1352 L760,1346" stroke="#7a5a8c" stroke-width="34" stroke-linecap="round" fill="none" />
    <circle cx="752" cy="1346" r="18" fill="{SKIN}" /></g></g>
  <g id="{sc}-door">
    <rect x="662" y="812" width="236" height="768" fill="#6e4a32" />
    <rect x="690" y="850" width="180" height="300" rx="6" fill="none" stroke="#5a3b27" stroke-width="8" />
    <rect x="690" y="1200" width="180" height="340" rx="6" fill="none" stroke="#5a3b27" stroke-width="8" />
    <circle cx="690" cy="1196" r="10" fill="#e0b860" />
  </g>
  <rect x="930" y="890" width="60" height="22" rx="6" fill="#2a1c16" /><circle cx="960" cy="930" r="22" fill="#ffe3a0" />
  <rect x="-400" y="1600" width="1880" height="800" fill="#2a201c" />
  <g stroke="#382b25" stroke-width="3">{"".join(f'<line x1="{x}" y1="1600" x2="{x-120}" y2="1920" />' for x in range(-200, 1400, 140))}</g>
  <rect x="650" y="1588" width="260" height="24" rx="6" fill="#7b5a3a" />
  <path d="M960,1600 L1040,1600 L1030,1520 L970,1520Z" fill="#8a4b32" /><path d="M1000,1520 q-40,-90 -10,-150 q20,60 10,150 q30,-80 60,-110 q-20,70 -60,110Z" fill="#4e7a4a" />
  {place(p, TOKOH, TX, TY)}
  {box(sc+"-box", BX, BY)}
  {box(sc+"-box2", BX, BY, hidden=True)}
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-lamp)" />'''
    fh, fj = frame_common(sc, D, "DULU · DEPAN RUMAH TETANGGA", "SEKARANG · DEPAN RUMAH TETANGGA", SW)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["b2"])
    def handoff(b, t):
        return [FT(f"#{sc}-door", 'scaleX: 1, svgOrigin: "898 1196"', 'scaleX: 0.12, svgOrigin: "898 1196", duration: 0.45, ease: "power2.inOut"', t),
                FT(f"#{sc}-nh", "x: 200", 'x: 0, duration: 0.4, ease: "power2.out"', t + 0.3),
                R(p, "armL", -18, -32, 0.35, t + 0.3), R(p, "armR", 18, -6, 0.35, t + 0.3),
                FT(f"#{sc}-{b}", "x: 0, y: 0", 'x: 240, y: -66, duration: 0.45, ease: "power2.inOut"', t + 0.3),
                FT(f"#{sc}-nh", "x: 0", 'x: 220, duration: 0.45, ease: "power2.in"', t + 0.95),
                FT(f"#{sc}-{b}", "x: 240, y: -66, opacity: 1", 'x: 440, y: -66, opacity: 0, duration: 0.45, ease: "power2.in"', t + 0.95),
                R(p, "armL", -32, 0, 0.4, t + 0.9), R(p, "armR", -6, 0, 0.4, t + 0.9),
                FT(f"#{sc}-door", 'scaleX: 0.12, svgOrigin: "898 1196"', 'scaleX: 1, svgOrigin: "898 1196", duration: 0.4, ease: "power2.in"', t + 1.25)]
    js = base_js(p) + base_face(p) + [
        f'tl.set("#{p}-armL", {{ rotation: -18, svgOrigin: "{PV["armL"]}" }}, 0);', f'tl.set("#{p}-armR", {{ rotation: 18, svgOrigin: "{PV["armR"]}" }}, 0);',
        f'faceSet(tl, "{p}", 0, "happy", "smile", false);',
        tick_js(f"#{sc}-sec", "200 1000", D),
        f'tl.fromTo("#{sc}-cam", {{ scale: 1.04, svgOrigin: "600 1300" }}, {{ scale: 1.1, svgOrigin: "600 1300", duration: {D}, ease: "sine.inOut" }}, 0);',
        FT(f'#{p}-pos', "x: -680", 'x: 0, duration: 1.5, ease: "power1.out"', 0.1),
        FT(f'#{sc}-box', "x: -680", 'x: 0, duration: 1.5, ease: "power1.out"', 0.1),
    ] + walk_js(p, 0.1, 1.5, step=0.5, arms=False) + handoff("box", 1.75) + [
        # menunggu ucapan terima kasih
        FT(f"#{p}-head", f'rotation: 0, svgOrigin: "{PV["head"]}"', f'rotation: 5, svgOrigin: "{PV["head"]}", duration: 0.5, ease: "sine.inOut", yoyo: true, repeat: 1, repeatDelay: 0.8', 3.6),
        f'blink(tl, "{p}", 4.4);',
        # kecewa: senyum turun, bahu turun
        f'faceSet(tl, "{p}", 5.75, "open", "sad", true);',
        FT(f"#{p}-eyeballs", "y: 0", 'y: 5, duration: 0.4, ease: "power2.out"', 5.8),
        R(p, "head", 0, 8, 0.6, 5.8, "power2.out"),
        FT(f"#{p}-body", "y: 0", 'y: 8, duration: 0.6, ease: "power2.out"', 5.8),
        R(p, "armL", 0, 3, 0.6, 5.8), R(p, "armR", 0, -3, 0.6, 5.8),
        f'blink(tl, "{p}", 7.0);',
        # SEKARANG: reset di depan pintu
        f'tl.set("#{p}-head", {{ rotation: 0, svgOrigin: "{PV["head"]}" }}, {SW});',
        f'tl.set("#{p}-body", {{ y: 0 }}, {SW});', f'tl.set("#{p}-eyeballs", {{ y: 0 }}, {SW});',
        f'tl.set("#{p}-armL", {{ rotation: -18, svgOrigin: "{PV["armL"]}" }}, {SW});', f'tl.set("#{p}-armR", {{ rotation: 18, svgOrigin: "{PV["armR"]}" }}, {SW});',
        f'tl.set("#{sc}-box2", {{ opacity: 1 }}, {SW});',
        f'faceSet(tl, "{p}", {SW}, "happy", "smile", false);',
    ] + handoff("box2", SW + 0.3) + [
        f'tl.set("#{p}-flip", {{ scaleX: -1, svgOrigin: "{PV["flip"]}" }}, {SW+1.45:.2f});',
        FT(f'#{p}-pos', "x: 0", 'x: -760, duration: 2.8, ease: "sine.inOut"', SW + 1.6),
    ] + walk_js(p, SW + 1.6, 2.8, step=0.44, amp=17, bob=11) + grade_js(sc, SW) + fj + sub_js(sc + "-sub", w, LAYOUT["b2"], D)
    write("a2", body, js)
    SC.append(("a2", D, "b2", O))

# =====================================================================
# ADEGAN 3 — warung malam (DULU sendiri -> SEKARANG berdua)
# =====================================================================
def scene3():
    sc, D, O = "s3", 13.0, 0.5
    p, f = "s3p", "s3f"; SW = 6.3
    w = mkwords(O, VO["b3"])
    TX, TY = 330, 1720
    awn = "".join(f'<path d="M{x},880 L{x+90},880 L{x+90},950 Q{x+45},985 {x},950Z" fill="{"#b8473b" if (x//90)%2==0 else "#efe3cc"}" />' for x in range(0, 1080, 90))
    jars = "".join(f'<rect x="{x}" y="{y}" width="46" height="60" rx="8" fill="{c}" opacity="0.85" />' for x, y, c in
                   [(120,1080,"#d9a441"),(180,1080,"#c25b3f"),(240,1080,"#e4c77a"),(820,1070,"#7da35a"),(880,1070,"#d9a441"),(940,1070,"#c25b3f"),(150,1200,"#e4c77a"),(880,1190,"#e4c77a")])
    phone_in_hand = f'<g id="{p}-ph" opacity="0"><rect x="-18" y="-326" width="36" height="62" rx="7" fill="#15171f" /><rect x="-14" y="-320" width="28" height="48" rx="4" fill="#9fc0ff" opacity="0.8" /></g>'
    world = f'''
  <defs>
    <radialGradient id="{sc}-bulb" cx="540" cy="1050" r="640" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd27a" stop-opacity="0.6" /><stop offset="1" stop-color="#ffd27a" stop-opacity="0" /></radialGradient>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="#131624" />
  {"".join(f'<circle cx="{x}" cy="{y}" r="2" fill="#fff" opacity="0.5" />' for x, y in [(120,500),(300,420),(820,460),(960,560),(640,380),(200,620),(900,700)])}
  <rect x="40" y="940" width="1000" height="560" fill="#4a3326" />
  <rect x="80" y="1150" width="920" height="14" fill="#3a271d" /><rect x="80" y="1270" width="920" height="14" fill="#3a271d" />
  {jars}
  {awn}
  <rect x="0" y="866" width="1080" height="16" fill="#7a2f27" />
  <g id="{sc}-bulbg"><line x1="540" y1="882" x2="540" y2="1030" stroke="#222" stroke-width="3" /><circle cx="540" cy="1044" r="18" fill="#fff1c4" /></g>
  {place(p, TOKOH, TX, TY, extra=phone_in_hand)}
  <g id="{sc}-now" opacity="0">{place(f, FRIEND, 760, 1720)}</g>
  <rect x="80" y="1450" width="920" height="26" fill="#8a5a3a" /><rect x="80" y="1476" width="920" height="60" fill="#6b4329" />
  <rect x="120" y="1536" width="28" height="240" fill="#4f311f" /><rect x="932" y="1536" width="28" height="240" fill="#4f311f" />
  <rect x="-400" y="1760" width="1880" height="600" fill="#0f1119" />
  <ellipse cx="330" cy="1452" rx="80" ry="14" fill="#efe6d6" /><path d="M290,1450 Q330,1418 370,1450Z" fill="#fbf7ee" /><path d="M335,1446 q20,-14 36,-2" fill="#c96a3a" />
  {steam(sc, "fd1", 330, 1420, 2)}
  <g id="{sc}-dulu"><path d="M450,1404 L480,1404 L477,1452 L453,1452Z" fill="#d8ecf5" opacity="0.6" /></g>
  <g id="{sc}-now2" opacity="0">
    <path d="M440,1398 L478,1398 L474,1452 L444,1452Z" fill="#c9773a" opacity="0.9" /><path d="M640,1398 L678,1398 L674,1452 L644,1452Z" fill="#c9773a" opacity="0.9" />
    {steam(sc, "gl", 459, 1386, 1)}{steam(sc, "gl", 659, 1386, 1)}
    <ellipse cx="760" cy="1452" rx="80" ry="14" fill="#efe6d6" /><path d="M720,1450 Q760,1418 800,1450Z" fill="#fbf7ee" /><path d="M765,1446 q20,-14 36,-2" fill="#5f8a4a" />
    {steam(sc, "fd2", 760, 1420, 2)}
    <rect x="182" y="1440" width="70" height="14" rx="5" fill="#15171f" />
  </g>
  {phone_card(sc)}
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-bulb)" />'''
    fh, fj = frame_common(sc, D, "DULU · WARUNG MALAM", "SEKARANG · WARUNG MALAM", SW)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["b3"])
    js = base_js(p) + base_face(p) + base_js(f) + base_face(f) + [
        f'faceSet(tl, "{p}", 0, "open", "soft", false);', f'faceSet(tl, "{f}", 0, "happy", "smile", false);',
        f'tl.fromTo("#{sc}-bulbg", {{ rotation: -3, svgOrigin: "540 882" }}, {{ rotation: 3, svgOrigin: "540 882", duration: 1.6, ease: "sine.inOut", yoyo: true, repeat: {int(D/1.6)} }}, 0);',
        f'tl.fromTo("#{sc}-cam", {{ scale: 1.02, svgOrigin: "540 1300" }}, {{ scale: 1.08, svgOrigin: "540 1300", duration: {D}, ease: "sine.inOut" }}, 0);',
        steam_js(sc, "fd1", D, 0.35),
        # DULU: pegang HP, chat dibaca, tidak dibalas
        R(p, "armL", 0, -38, 0.4, 0.4), R(p, "armR", 0, 38, 0.4, 0.4),
        f'tl.fromTo("#{p}-ph", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, 0.55);',
        FT(f"#{p}-eyeballs", "y: 0", 'y: 5, duration: 0.3', 0.5),
        R(p, "head", 0, 5, 0.4, 0.5),
        FT(f"#{sc}-card", 'opacity: 0, scale: 0.92, svgOrigin: "790 1200"', 'opacity: 1, scale: 1, svgOrigin: "790 1200", duration: 0.4, ease: "back.out(1.6)"', 0.7),
        FT(f"#{sc}-bub", 'opacity: 0, scale: 0.6, svgOrigin: "900 1180"', 'opacity: 1, scale: 1, svgOrigin: "900 1180", duration: 0.35, ease: "back.out(2)"', 1.3),
        FT(f"#{sc}-st1", "opacity: 0", "opacity: 1, duration: 0.2", 1.5),
        FT(f"#{sc}-st1", "opacity: 1", "opacity: 0, duration: 0.15", 2.9),
        FT(f"#{sc}-st2", "opacity: 0", "opacity: 1, duration: 0.2", 2.95),
        f'blink(tl, "{p}", 3.4);',
        f'faceSet(tl, "{p}", 3.9, "open", "flat", false);',
        FT(f"#{sc}-card", "opacity: 1", "opacity: 0, duration: 0.4", 4.5),
        f'tl.fromTo("#{p}-ph", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.2, immediateRender: false }}, 4.6);',
        R(p, "armL", -38, 0, 0.4, 4.5), R(p, "armR", 38, 0, 0.4, 4.5),
        # makan sendirian
        FT(f"#{p}-armR", f'rotation: 0, svgOrigin: "{PV["armR"]}"', f'keyframes: [{{ rotation: 22, duration: 0.3 }}, {{ rotation: 0, duration: 0.35 }}, {{ rotation: 22, duration: 0.3 }}, {{ rotation: 0, duration: 0.35 }}], svgOrigin: "{PV["armR"]}", ease: "sine.inOut"', 5.0),
        f'tl.fromTo("#{p}-head", {{ y: 0 }}, {{ y: 6, duration: 0.3, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }}, 5.0);',
        # SEKARANG
        f'tl.set("#{sc}-dulu", {{ opacity: 0 }}, {SW});', f'tl.set("#{sc}-now", {{ opacity: 1 }}, {SW});', f'tl.set("#{sc}-now2", {{ opacity: 1 }}, {SW});',
        f'tl.set("#{p}-head", {{ rotation: 0, y: 0, svgOrigin: "{PV["head"]}" }}, {SW});', f'tl.set("#{p}-eyeballs", {{ y: 0 }}, {SW});',
        f'faceSet(tl, "{p}", {SW}, "happy", "laugh", false);',
        FT(f"#{p}-head", f'rotation: 0, svgOrigin: "{PV["head"]}"', f'keyframes: [{{ rotation: -6, duration: 0.18 }}, {{ rotation: 2, duration: 0.18 }}, {{ rotation: -5, duration: 0.18 }}, {{ rotation: 1, duration: 0.18 }}, {{ rotation: -4, duration: 0.2 }}, {{ rotation: 0, duration: 0.3 }}], svgOrigin: "{PV["head"]}"', SW + 0.3),
        FT(f"#{p}-body", "y: 0", 'y: -4, duration: 0.18, yoyo: true, repeat: 5, ease: "sine.inOut"', SW + 0.3),
        f'faceSet(tl, "{p}", {SW+1.9:.2f}, "happy", "smile", false);',
        f'faceSet(tl, "{f}", {SW+0.2:.2f}, "happy", "laugh", false);',
        FT(f"#{f}-head", f'rotation: 0, svgOrigin: "{PV["head"]}"', f'keyframes: [{{ rotation: 5, duration: 0.2 }}, {{ rotation: -2, duration: 0.2 }}, {{ rotation: 4, duration: 0.2 }}, {{ rotation: 0, duration: 0.3 }}], svgOrigin: "{PV["head"]}"', SW + 0.2),
        f'faceSet(tl, "{f}", {SW+1.5:.2f}, "open", "talk", false);',
        f'faceSet(tl, "{f}", {SW+1.7:.2f}, "open", "smile", false);',
        f'faceSet(tl, "{f}", {SW+1.9:.2f}, "open", "talk", false);',
        f'faceSet(tl, "{f}", {SW+2.1:.2f}, "open", "smile", false);',
        f'faceSet(tl, "{f}", {SW+2.35:.2f}, "open", "talk", false);',
        f'faceSet(tl, "{f}", {SW+2.6:.2f}, "happy", "smile", false);',
        FT(f"#{f}-eyeballs", "x: 0", "x: -5, duration: 0.2", SW + 1.4),
        f'faceSet(tl, "{p}", {SW+3.2:.2f}, "happy", "laugh", false);',
        f'faceSet(tl, "{p}", {SW+4.0:.2f}, "happy", "smile", false);',
        f'blink(tl, "{f}", {SW+4.4:.2f});',
        steam_js(sc, "gl", D, 0.4), steam_js(sc, "fd2", D, 0.35),
    ] + grade_js(sc, SW) + fj + sub_js(sc + "-sub", w, LAYOUT["b3"], D)
    write("a3", body, js)
    SC.append(("a3", D, "b3", O))

def phone_card(sc):
    x, y = 640, 960
    return f'''<g id="{sc}-card" opacity="0">
    <rect x="{x}" y="{y}" width="300" height="500" rx="30" fill="#111318" stroke="#2c2f38" stroke-width="6" />
    <rect x="{x+12}" y="{y+14}" width="276" height="472" rx="22" fill="#e9e3d8" />
    <rect x="{x+12}" y="{y+14}" width="276" height="70" rx="22" fill="#2f6b5a" /><rect x="{x+12}" y="{y+60}" width="276" height="24" fill="#2f6b5a" />
    <circle cx="{x+50}" cy="{y+50}" r="18" fill="#d9c49a" />
    <text x="{x+80}" y="{y+57}" font-family="Poppins" font-size="22" font-weight="600" fill="#fff">Dia</text>
    <g id="{sc}-bub"><rect x="{x+70}" y="{y+180}" width="206" height="76" rx="16" fill="#cfeec0" />
      <text x="{x+86}" y="{y+214}" font-family="Poppins" font-size="19" font-weight="600" fill="#1f2a1f">Udah makan</text>
      <text x="{x+86}" y="{y+240}" font-family="Poppins" font-size="19" font-weight="600" fill="#1f2a1f">belum?</text></g>
    <text id="{sc}-st1" x="{x+274}" y="{y+280}" text-anchor="end" font-family="Poppins" font-size="16" font-weight="500" fill="#7a8088" opacity="0">19.42 ✓</text>
    <text id="{sc}-st2" x="{x+274}" y="{y+280}" text-anchor="end" font-family="Poppins" font-size="16" font-weight="600" fill="#2f86d6" opacity="0">Dibaca 19.42 ✓✓</text>
  </g>'''

# =====================================================================
# ADEGAN 4 — jalan kota (DULU menjelaskan -> SEKARANG pergi bawa kopi)
# =====================================================================
def scene4():
    sc, D, O = "s4", 14.0, 0.5
    p, a, b = "s4p", "s4a", "s4b"; SW = 6.9
    w = mkwords(O, VO["b4"])
    far, lf = city(sc + "f", -40, 1120, 1300, 200, 520, 21, 0.3, "#1a2034", "#e9c27a")
    near, ln = city(sc, -60, 1140, 1640, 250, 600, 9, 0.38, "#11151f")
    cup = f'<g id="{p}-cup" opacity="0"><path d="M84,-290 L114,-290 L110,-244 L88,-244Z" fill="#f1ede4" /><rect x="82" y="-298" width="34" height="10" rx="3" fill="#6b4a32" /></g>'
    leaves = "".join(f'<path class="{sc}-lf" d="M{x},{y} q10,-8 20,0 q-10,8 -20,0Z" fill="{c}" />' for x, y, c in
                     [(-40,1300,"#c98a3a"),(-120,1480,"#a8642e"),(-60,1180,"#d9a441"),(-200,1580,"#c98a3a"),(-160,1360,"#b5742f")])
    world = f'''
  <defs>
    <linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1022" /><stop offset="1" stop-color="#2a2f52" /></linearGradient>
    <linearGradient id="{sc}-cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd27a" stop-opacity="0.38" /><stop offset="1" stop-color="#ffd27a" stop-opacity="0" /></linearGradient>
  </defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sky)" />
  {far}
  {near}
  <path d="M120,1650 L120,930 Q120,900 150,900 L210,900" fill="none" stroke="#2b2f3c" stroke-width="14" />
  <path d="M960,1650 L960,930 Q960,900 930,900 L870,900" fill="none" stroke="#2b2f3c" stroke-width="14" />
  <ellipse cx="214" cy="912" rx="30" ry="12" fill="#ffe3a0" /><ellipse cx="866" cy="912" rx="30" ry="12" fill="#ffe3a0" />
  <path d="M190,920 L80,1660 L360,1660 L238,920Z" fill="url(#{sc}-cone)" /><path d="M842,920 L720,1660 L1000,1660 L890,920Z" fill="url(#{sc}-cone)" />
  <rect x="-400" y="1640" width="1880" height="90" fill="#3b3f4f" /><rect x="-400" y="1730" width="1880" height="14" fill="#555a6b" />
  <rect x="-400" y="1744" width="1880" height="600" fill="#1d2029" />
  {"".join(f'<rect x="{x}" y="1826" width="90" height="10" fill="#c9c3a8" opacity="0.5" />' for x in range(-80, 1200, 200))}
  <g id="{sc}-grp">
    {place(a, W1, 700, 1690, 0.96)}
    {place(b, W2, 880, 1700, 0.96)}
    <g id="{sc}-wh" opacity="0"><ellipse cx="792" cy="1010" rx="56" ry="34" fill="#f4efe6" opacity="0.9" />
      <circle cx="772" cy="1010" r="6" fill="#555" /><circle cx="792" cy="1010" r="6" fill="#555" /><circle cx="812" cy="1010" r="6" fill="#555" /></g>
  </g>
  {place(p, TOKOH, 330, 1680, hand_r=cup)}
  <g id="{sc}-bub1" opacity="0"><rect x="120" y="905" width="420" height="78" rx="22" fill="#f4efe6" /><path d="M300,980 L320,1024 L340,980Z" fill="#f4efe6" />
    <text x="330" y="956" text-anchor="middle" font-family="Poppins" font-size="30" font-weight="600" fill="#2a2a2a">Bukan gitu maksudku...</text></g>
  <g id="{sc}-bub2" opacity="0"><rect x="150" y="905" width="360" height="78" rx="22" fill="#f4efe6" /><path d="M300,980 L320,1024 L340,980Z" fill="#f4efe6" />
    <text x="330" y="956" text-anchor="middle" font-family="Poppins" font-size="30" font-weight="600" fill="#2a2a2a">Dengerin dulu...</text></g>
  {leaves}'''
    fh, fj = frame_common(sc, D, "DULU · JALAN KOTA", "SEKARANG · JALAN KOTA", SW)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["b4"])
    talk = []
    t = 1.1
    while t < 5.7:
        talk.append(f'faceSet(tl, "{p}", {t:.2f}, "open", "talk", false);')
        talk.append(f'faceSet(tl, "{p}", {t+0.13:.2f}, "open", "flat", false);')
        t += 0.27
    js = base_js(p) + base_face(p) + base_js(a) + base_face(a) + base_js(b) + base_face(b) + [
        f'faceSet(tl, "{p}", 0, "open", "flat", false);', f'faceSet(tl, "{a}", 0, "open", "flat", false);', f'faceSet(tl, "{b}", 0, "open", "flat", false);',
        f'tl.set("#{a}-armL", {{ rotation: -26, svgOrigin: "{PV["armL"]}" }}, 0);', f'tl.set("#{a}-armR", {{ rotation: 26, svgOrigin: "{PV["armR"]}" }}, 0);',
        f'tl.set("#{b}-armL", {{ rotation: -26, svgOrigin: "{PV["armL"]}" }}, 0);', f'tl.set("#{b}-armR", {{ rotation: 26, svgOrigin: "{PV["armR"]}" }}, 0);',
        f'tl.set("#{sc}-grp", {{ x: 0, y: 0, scale: 1, svgOrigin: "800 1700" }}, 0);',
        f'tl.fromTo("#{sc}-cam", {{ scale: 1.03, svgOrigin: "540 1400" }}, {{ scale: 1.09, svgOrigin: "540 1400", duration: {D}, ease: "sine.inOut" }}, 0);',
        FT(f"#{p}-eyeballs", "x: 0", "x: 6, duration: 0.3", 0.4),
        FT(f"#{a}-eyeballs", "x: 0", "x: -5, duration: 0.3", 0.6), FT(f"#{b}-eyeballs", "x: 0", "x: -6, duration: 0.3", 0.7),
        FT(f"#{sc}-bub1", 'opacity: 0, scale: 0.6, svgOrigin: "330 1000"', 'opacity: 1, scale: 1, svgOrigin: "330 1000", duration: 0.3, ease: "back.out(2)"', 1.0),
        FT(f"#{sc}-bub1", "opacity: 1", "opacity: 0, duration: 0.15", 3.5),
        FT(f"#{sc}-bub2", 'opacity: 0, scale: 0.6, svgOrigin: "330 1000"', 'opacity: 1, scale: 1, svgOrigin: "330 1000", duration: 0.3, ease: "back.out(2)"', 3.6),
        FT(f"#{sc}-bub2", "opacity: 1", "opacity: 0, duration: 0.25", 5.8),
        FT(f"#{p}-armR", f'rotation: 0, svgOrigin: "{PV["armR"]}"', f'keyframes: [{{rotation: -55, duration: 0.28}}, {{rotation: -20, duration: 0.24}}, {{rotation: -70, duration: 0.26}}, {{rotation: -30, duration: 0.24}}, {{rotation: -60, duration: 0.26}}, {{rotation: -15, duration: 0.24}}, {{rotation: -65, duration: 0.26}}, {{rotation: -25, duration: 0.24}}, {{rotation: -58, duration: 0.26}}, {{rotation: -18, duration: 0.24}}, {{rotation: -62, duration: 0.26}}, {{rotation: -24, duration: 0.24}}, {{rotation: -50, duration: 0.26}}, {{rotation: -20, duration: 0.24}}, {{rotation: -55, duration: 0.26}}, {{rotation: -10, duration: 0.3}}], svgOrigin: "{PV["armR"]}", ease: "sine.inOut"', 1.1),
        FT(f"#{p}-armL", f'rotation: 0, svgOrigin: "{PV["armL"]}"', f'keyframes: [{{rotation: 30, duration: 0.3}}, {{rotation: 10, duration: 0.3}}, {{rotation: 40, duration: 0.3}}, {{rotation: 12, duration: 0.3}}, {{rotation: 35, duration: 0.3}}, {{rotation: 8, duration: 0.3}}, {{rotation: 38, duration: 0.3}}, {{rotation: 14, duration: 0.3}}, {{rotation: 32, duration: 0.3}}, {{rotation: 10, duration: 0.3}}, {{rotation: 30, duration: 0.3}}, {{rotation: 12, duration: 0.3}}, {{rotation: 28, duration: 0.3}}, {{rotation: 5, duration: 0.4}}], svgOrigin: "{PV["armL"]}", ease: "sine.inOut"', 1.2),
        FT(f"#{p}-head", f'rotation: 0, svgOrigin: "{PV["head"]}"', f'keyframes: [{{rotation: -4, duration: 0.4}}, {{rotation: 3, duration: 0.4}}, {{rotation: -3, duration: 0.4}}, {{rotation: 4, duration: 0.4}}, {{rotation: -2, duration: 0.4}}, {{rotation: 3, duration: 0.4}}, {{rotation: 0, duration: 0.4}}], svgOrigin: "{PV["head"]}", ease: "sine.inOut"', 1.2),
        f'blink(tl, "{a}", 2.2);', f'blink(tl, "{b}", 3.1);',
        FT(f"#{a}-eyeballs", "x: -5", "x: 5, duration: 0.25", 3.3), FT(f"#{a}-eyeballs", "x: 5", "x: -5, duration: 0.25", 4.4),
    ] + talk + [
        # lelah
        f'faceSet(tl, "{p}", 5.9, "open", "sad", true);',
        R(p, "armR", -10, 3, 0.5, 5.9), R(p, "armL", 5, -3, 0.5, 5.9),
        R(p, "head", 0, 8, 0.6, 5.95, "power2.out"),
        FT(f"#{p}-body", "y: 0", 'y: 8, duration: 0.6, ease: "power2.out"', 5.95),
        FT(f"#{p}-eyeballs", "x: 6, y: 0", 'x: 0, y: 5, duration: 0.4', 6.0),
        # SEKARANG
        f'tl.set("#{p}-head", {{ rotation: 0, svgOrigin: "{PV["head"]}" }}, {SW});', f'tl.set("#{p}-body", {{ y: 0 }}, {SW});',
        f'tl.set("#{p}-armL", {{ rotation: 0, svgOrigin: "{PV["armL"]}" }}, {SW});', f'tl.set("#{p}-armR", {{ rotation: 0, svgOrigin: "{PV["armR"]}" }}, {SW});',
        f'tl.set("#{p}-eyeballs", {{ x: 0, y: 0 }}, {SW});',
        f'tl.set("#{p}-cup", {{ opacity: 1 }}, {SW});',
        f'faceSet(tl, "{p}", {SW}, "happy", "soft", false);',
        f'tl.set("#{p}-flip", {{ scaleX: -1, svgOrigin: "{PV["flip"]}" }}, {SW});',
        f'tl.set("#{sc}-grp", {{ x: 60, y: -40, scale: 0.84, svgOrigin: "800 1700" }}, {SW});',
        f'tl.set("#{a}-eyeballs", {{ x: 5 }}, {SW});', f'tl.set("#{b}-eyeballs", {{ x: -5 }}, {SW});',
        R(a, "head", 0, 9, 0.5, SW + 0.4), R(b, "head", 0, -9, 0.5, SW + 0.4),
        FT(f"#{sc}-wh", "opacity: 0", 'opacity: 1, duration: 0.3, yoyo: true, repeat: 5, repeatDelay: 0.5', SW + 0.6),
        f'faceSet(tl, "{a}", {SW+0.6:.2f}, "open", "talk", false);', f'faceSet(tl, "{a}", {SW+0.8:.2f}, "open", "flat", false);',
        f'faceSet(tl, "{a}", {SW+1.1:.2f}, "open", "talk", false);', f'faceSet(tl, "{a}", {SW+1.3:.2f}, "open", "flat", false);',
        f'faceSet(tl, "{b}", {SW+1.6:.2f}, "open", "talk", false);', f'faceSet(tl, "{b}", {SW+1.8:.2f}, "open", "flat", false);',
        FT(f"#{p}-pos", "x: 0", 'x: -600, duration: 6.0, ease: "sine.inOut"', SW + 0.5),
    ] + walk_js(p, SW + 0.5, 6.0, step=0.6, amp=13, bob=6) + [
        f'gsap.utils.toArray("#root .{sc}-lf").forEach((el, i) => {{ tl.fromTo(el, {{ x: 0, y: 0, rotation: 0 }}, {{ x: 1400, y: -120 + i * 40, rotation: 540, duration: 6, ease: "sine.inOut", svgOrigin: "0 0" }}, 1 + i * 1.6); }});',
    ] + city_js(sc, ln, D) + grade_js(sc, SW) + fj + sub_js(sc + "-sub", w, LAYOUT["b4"], D)
    write("a4", body, js)
    SC.append(("a4", D, "b4", O))

# =====================================================================
# ADEGAN 5 — sendiri di tengah kota, cahaya di dada makin terang
# =====================================================================
def scene5():
    sc, D, O = "s5", 9.5, 0.5
    p = "s5p"
    w = mkwords(O, VO["b5"])
    sk, lts = city(sc, -60, 1140, 1720, 120, 380, 31, 0.35, "#0e1220")
    rr = random.Random(8)
    stars = "".join(f'<circle id="{sc}-star{i}" cx="{rr.uniform(0,1080):.0f}" cy="{rr.uniform(330,1300):.0f}" r="{rr.uniform(1.5,3.2):.1f}" fill="#fff" opacity="{rr.uniform(.3,.8):.2f}" />' for i in range(46))
    CH = (540, 1700 - 380)
    ends = [(-40, 1020), (1120, 1120), (1110, 1760)]
    thr = ""
    for i, (gx, gy) in enumerate(ends):
        mx, my = (gx + CH[0]) / 2, max(gy, CH[1]) + 60
        d = f"M{gx},{gy} Q{mx:.0f},{my:.0f} {CH[0]},{CH[1]}"
        thr += f'''<g id="{sc}-th{i}"><path d="{d}" pathLength="1" stroke-dasharray="1 1" fill="none" stroke="{GOLD}" stroke-width="10" opacity="0.18" />
        <path d="{d}" pathLength="1" stroke-dasharray="1 1" fill="none" stroke="#ffd97a" stroke-width="3.5" /></g>'''
    world = f'''
  <defs><linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#090d1c" /><stop offset="1" stop-color="#2c3358" /></linearGradient>
  <radialGradient id="{sc}-halo" cx="540" cy="1320" r="520" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffcf7a" stop-opacity="0.35" /><stop offset="1" stop-color="#ffcf7a" stop-opacity="0" /></radialGradient></defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-sky)" />
  {stars}
  {sk}
  <path d="M-400,1700 Q540,1640 1480,1700 L1480,2400 L-400,2400Z" fill="#121626" />
  <rect id="{sc}-halo" x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-halo)" opacity="0" />
  {thr}
  {place(p, TOKOH, 540, 1700)}
  <circle id="{sc}-ring" cx="{CH[0]}" cy="{CH[1]}" r="60" fill="none" stroke="#ffe39a" stroke-width="4" opacity="0" />'''
    fh, fj = frame_common(sc, D, "KOTA · MALAM")
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["b5"])
    js = base_js(p) + base_face(p) + [
        f'faceSet(tl, "{p}", 0, "open", "flat", false);',
        f'tl.set("#{p}-glow", {{ opacity: 0.45, scale: 0.8, svgOrigin: "{PV["glow"]}" }}, 0);',
        f'tl.fromTo("#{sc}-cam", {{ scale: 1, svgOrigin: "540 1320" }}, {{ scale: 1.12, svgOrigin: "540 1320", duration: {D}, ease: "sine.inOut" }}, 0);',
        f'gsap.utils.toArray("#root [id^=\'{sc}-star\']").forEach((el, i) => {{ tl.fromTo(el, {{ opacity: 0.25 }}, {{ opacity: 0.9, duration: 0.9 + (i % 5) * 0.2, yoyo: true, repeat: 5, ease: "sine.inOut" }}, (i % 7) * 0.3); }});',
        f'blink(tl, "{p}", 2.3);',
        FT(f"#{sc}-th0 path", "strokeDashoffset: 0", 'strokeDashoffset: 1, duration: 1.1, ease: "power2.in"', 4.3),
        FT(f"#{sc}-th0", "opacity: 1", "opacity: 0, duration: 0.5", 5.0),
        FT(f"#{sc}-th1 path", "strokeDashoffset: 0", 'strokeDashoffset: 1, duration: 1.1, ease: "power2.in"', 4.9),
        FT(f"#{sc}-th1", "opacity: 1", "opacity: 0, duration: 0.5", 5.6),
        FT(f"#{sc}-th2", "opacity: 1", "opacity: 0.45, duration: 1.5", 5.5),
        FT(f"#{p}-glow", f'opacity: 0.45, scale: 0.8, svgOrigin: "{PV["glow"]}"', f'opacity: 1, scale: 1.75, svgOrigin: "{PV["glow"]}", duration: 3.6, ease: "power2.inOut"', 4.6),
        FT(f"#{sc}-halo", "opacity: 0", "opacity: 1, duration: 3.5, ease: \"power2.inOut\"", 4.8),
        FT(f"#{sc}-ring", f'scale: 0.6, opacity: 0.9, svgOrigin: "{CH[0]} {CH[1]}"', f'scale: 5, opacity: 0, svgOrigin: "{CH[0]} {CH[1]}", duration: 1.6, ease: "power2.out"', 6.9),
        f'faceSet(tl, "{p}", 6.85, "open", "soft", false);',
        R(p, "armL", 0, -4, 0.8, 7.0, "sine.out"), R(p, "armR", 0, 4, 0.8, 7.0, "sine.out"),
        f'tl.fromTo("#{p}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ keyframes: [{{ scaleY: 1.035, duration: 0.7, ease: "sine.out" }}, {{ scaleY: 0.99, duration: 0.9, ease: "sine.inOut" }}], svgOrigin: "{PV["torso"]}", immediateRender: false }}, 6.9);',
        f'blink(tl, "{p}", 8.1);',
    ] + city_js(sc, lts, D) + fj + sub_js(sc + "-sub", w, LAYOUT["b5"], D)
    write("a5", body, js)
    SC.append(("a5", D, "b5", O))

# =====================================================================
# ADEGAN 6 — meja, lalu jendela; refleksi tersenyum balik
# =====================================================================
def scene6():
    sc, D, O = "s6", 23.0, 0.6
    p, q, r = "s6p", "s6q", "s6r"   # p: duduk di meja, q: berdiri membelakangi, r: refleksi
    w = mkwords(O, VO["b6"])
    PAN = 7.7
    cA, lA = city(sc + "a", 700, 1060, 1140, 200, 520, 41)
    cB, lB = city(sc, 200, 880, 1600, 300, 800, 43)
    world = f'''
  <defs>
    <linearGradient id="{sc}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1122" /><stop offset="1" stop-color="#25335c" /></linearGradient>
    <radialGradient id="{sc}-lamp" cx="820" cy="1300" r="620" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffc874" stop-opacity="0.5" /><stop offset="1" stop-color="#ffc874" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-scr" cx="380" cy="1200" r="220" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#cfe0ff" stop-opacity="0.35" /><stop offset="1" stop-color="#cfe0ff" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-warm" cx="-60" cy="1500" r="900" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffc874" stop-opacity="0.42" /><stop offset="1" stop-color="#ffc874" stop-opacity="0" /></radialGradient>
    <radialGradient id="{sc}-aura" cx="430" cy="1440" r="380" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd27a" stop-opacity="0.55" /><stop offset="1" stop-color="#ffd27a" stop-opacity="0" /></radialGradient>
    <clipPath id="{sc}-cA"><rect x="-20" y="-400" width="1120" height="2720" /></clipPath>
    <clipPath id="{sc}-cB"><rect x="0" y="-400" width="1100" height="2720" /></clipPath>
    <clipPath id="{sc}-winA"><rect x="700" y="460" width="360" height="680" /></clipPath>
    <clipPath id="{sc}-glass"><rect x="200" y="720" width="680" height="880" /></clipPath>
  </defs>
  <g clip-path="url(#{sc}-cA)"><g id="{sc}-A">
    <rect x="-400" y="-400" width="1880" height="2720" fill="#262033" />
    <g clip-path="url(#{sc}-winA)"><rect x="700" y="460" width="360" height="680" fill="url(#{sc}-sky)" />{cA}{rain(sc+"a", 700, 1060, 360, 1180, 30, 7)}</g>
    <rect x="690" y="450" width="380" height="700" fill="none" stroke="#141019" stroke-width="20" />
    {clock(sc + "a", 160, 1000, 46)}
    {place(p, TOKOH, 330, 1740)}
    <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-scr)" />
    <path d="M470,1300 L640,1300 L650,1452 L460,1452Z" fill="#b8bcc6" /><circle cx="555" cy="1376" r="12" fill="#d8dbe2" />
    <rect x="40" y="1452" width="900" height="26" fill="#7a5a3e" /><rect x="40" y="1478" width="900" height="70" fill="#5e432d" />
    <rect x="70" y="1548" width="26" height="400" fill="#4a3424" /><rect x="884" y="1548" width="26" height="400" fill="#4a3424" />
    <path d="M150,1404 L194,1404 L190,1452 L154,1452Z" fill="#e8d9c0" />{steam(sc, "ma", 172, 1392, 2)}
    <path d="M840,1452 L860,1300 L770,1240" fill="none" stroke="#3a3040" stroke-width="10" stroke-linecap="round" />
    <path d="M730,1210 L820,1210 L800,1268 L750,1268Z" fill="#ffd796" />
    <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-lamp)" />
  </g></g>
  <g id="{sc}-B"><g clip-path="url(#{sc}-cB)">
    <rect x="-400" y="-400" width="1880" height="2720" fill="#231d2e" />
    <g clip-path="url(#{sc}-glass)">
      <rect x="200" y="720" width="680" height="880" fill="url(#{sc}-sky)" />
      {cB}
      <g id="{sc}-rainB">{rain(sc, 200, 880, 600, 1640, 60, 9)}</g>
      <g id="{sc}-refl" opacity="0.36">{place(r, TOKOH, 700, 1890, 1.1)}</g>
      <rect x="200" y="720" width="680" height="880" fill="#9fb4d8" opacity="0.06" />
    </g>
    <rect x="186" y="706" width="708" height="908" fill="none" stroke="#141019" stroke-width="28" />
    <line x1="540" y1="706" x2="540" y2="1614" stroke="#141019" stroke-width="16" />
    <rect x="160" y="1600" width="760" height="44" fill="#3a2f40" />
    {clock(sc, 985, 1020, 46)}
    <rect x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-warm)" />
    <rect id="{sc}-aura" x="-400" y="-400" width="1880" height="2720" fill="url(#{sc}-aura)" opacity="0" />
    {place(q, TOKOH, 430, 1960, 1.25, view="back")}
    {steam(sc, "mb", 528, 1236, 2)}
  </g></g>'''
    fh, fj = frame_common(sc, D, "KAMAR · MALAM", hold=True)
    body = svg_open(sc) + world + SVG_CLOSE + "\n" + fh + "\n" + sub_html(sc + "-sub", w, LAYOUT["b6"], big_last=True)
    js = base_js(p) + base_face(p) + base_js(q) + base_js(r) + base_face(r) + [
        f'faceSet(tl, "{p}", 0, "open", "flat", false);', f'faceSet(tl, "{r}", 0, "open", "flat", false);',
        f'tl.set("#{r}-glow", {{ opacity: 0.3, scale: 0.7, svgOrigin: "{PV["glow"]}" }}, 0);',
        f'tl.set("#{sc}-B", {{ x: 1080 }}, 0);',
        tick_js(f"#{sc}a-sec", "160 1000", PAN + 1), tick_js(f"#{sc}-sec", "985 1020", D),
        rain_js(sc + "a", PAN + 1, 820, 700), rain_js(sc, D, 1040, 700),
        steam_js(sc, "ma", PAN + 1, 0.4), steam_js(sc, "mb", D, 0.4),
        f'tl.fromTo("#{sc}-cam", {{ scale: 1.02, svgOrigin: "540 1300" }}, {{ scale: 1.07, svgOrigin: "540 1300", duration: {D}, ease: "sine.inOut" }}, 0);',
        FT(f"#{p}-eyeballs", "x: 0, y: 0", "x: 6, y: 3, duration: 0.4", 0.3),
        f'blink(tl, "{p}", 2.6);',
        # menunduk sebentar
        R(p, "head", 0, 9, 0.7, 5.2, "power2.out"),
        FT(f"#{p}-head", "y: 0", 'y: 10, duration: 0.7, ease: "power2.out"', 5.2),
        f'faceSet(tl, "{p}", 5.6, "closed", "flat", false);',
        R(p, "head", 9, 0, 0.7, 7.0, "power2.inOut"),
        FT(f"#{p}-head", "y: 10", 'y: 0, duration: 0.7, ease: "power2.inOut"', 7.0),
        f'faceSet(tl, "{p}", 7.1, "open", "soft", false);',
        # pan ke jendela
        FT(f"#{sc}-A", "x: 0", 'x: -1080, duration: 1.2, ease: "power2.inOut"', PAN),
        FT(f"#{sc}-B", "x: 1080", 'x: 0, duration: 1.2, ease: "power2.inOut"', PAN),
        FT(f"#{sc}-rainB", "opacity: 1", 'opacity: 0.2, duration: 9, ease: "sine.inOut"', 9.5),
        R(q, "head", 0, 4, 0.8, 9.3, "sine.inOut"), R(q, "head", 4, -3, 1.0, 12.6, "sine.inOut"),
        f'tl.fromTo("#{q}-torso", {{ scaleY: 1, svgOrigin: "{PV["torso"]}" }}, {{ scaleY: 1.015, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: 9, svgOrigin: "{PV["torso"]}", immediateRender: false }}, 9.0);',
        f'blink(tl, "{r}", 11.0);',
        FT(f"#{r}-eyeballs", "y: 0", "y: 4, duration: 0.5", 9.4), FT(f"#{r}-eyeballs", "y: 4", "y: 0, duration: 0.5", 12.6),
        FT(f"#{r}-glow", f'opacity: 0.3, scale: 0.7, svgOrigin: "{PV["glow"]}"', f'opacity: 1, scale: 1.7, svgOrigin: "{PV["glow"]}", duration: 9, ease: "sine.inOut"', 10.0),
        FT(f"#{sc}-aura", "opacity: 0", 'opacity: 1, duration: 8, ease: "sine.inOut"', 11.0),
        FT(f"#{sc}-refl", "opacity: 0.36", 'opacity: 0.55, duration: 3, ease: "sine.inOut"', 16.4),
        f'faceSet(tl, "{r}", 17.2, "open", "soft", false);',
        f'faceSet(tl, "{r}", 18.5, "happy", "smile", false);',
        R(r, "head", 0, -4, 0.8, 18.5, "sine.inOut"),
    ] + city_js(sc, lB, D) + fj + sub_js(sc + "-sub", w, LAYOUT["b6"], D, hold_last=True)
    write("a6", body, js)
    SC.append(("a6", D, "b6", O))


for fn in (scene1, scene2, scene3, scene4, scene5, scene6):
    fn()

# =====================================================================
# ROOT
# =====================================================================
hosts, audios, t = [], [], 0.0
for cid, dur, key, off in SC:
    hosts.append(f'''      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html"
        data-start="{t:.2f}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics"
        data-width="1080" data-height="1920"></div>''')
    audios.append(f'      <audio id="vo-{key}" class="clip" src="assets/vo/{key}.mp3" data-start="{t+off:.2f}" data-duration="{VO_DUR[key]-0.06:.2f}" data-track-index="3" data-volume="1"></audio>')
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
