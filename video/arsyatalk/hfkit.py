import math, os, random, sys, json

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

def sub_js(sid, words, layout, scene_dur, hold_last=False, gap=0.22):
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
            out_at = min(nxt - gap, last_end + 2.2)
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

