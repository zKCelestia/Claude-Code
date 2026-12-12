"""Pemeran tetap @arsyatalk — versi flat sederhana (dipilih bos 08-12-2026).
ARSYA : rambut cokelat tua jabrik + 2 jumput panjang di samping wajah, mata hijau, kaos hitam,
        kalung rantai, perban putih di pergelangan kanan, celana kargo hitam.
CEWEK : rambut cokelat tua panjang + poni rata, mata cokelat, anting bulat perak, kaos hitam berlogo, rok hitam.
Id & pivot sama dengan hfkit (faceSet/blink/R/walk_js tetap jalan). Pakai place2(...)."""
from hfkit import INK, PV

ARSYA = dict(name="arsya", skin="#ecc0a0", skin_d="#d4a281", hair="#4e2a22", hair_hi="#6b3a2e", iris="#5aa84f",
             top="#232329", dark="#34343d", rim="#4a4a56", pants="#1b1b20", shoe="#ece7de", style="spiky", lip=INK)
CEWEK = dict(name="cewek", skin="#f3cdb4", skin_d="#e0ad93", hair="#4a2822", hair_hi="#663830", iris="#5b3a2a",
             top="#232329", dark="#34343d", rim="#4a4a56", pants="#1b1b20", shoe="#ece7de", style="bangs", lip="#b4505a")


def face2(p, pal, cx=0, cy=-556):
    lx, rx, ey = cx - 22, cx + 22, cy - 2
    iris, lip = pal["iris"], pal["lip"]
    lash_w = 5.5 if pal["style"] == "bangs" else 4.5
    flick = (f'<path d="M{lx-12},{ey-6} l-6,-4 M{rx+12},{ey-6} l6,-4" stroke="{INK}" stroke-width="3" stroke-linecap="round" />'
             if pal["style"] == "bangs" else "")
    brow_n = (f'<path d="M{lx-11},{ey-19} L{lx+10},{ey-21}" /><path d="M{rx-10},{ey-21} L{rx+11},{ey-19}" />' if pal["style"] == "bangs"
              else f'<path d="M{lx-12},{ey-16} L{lx+11},{ey-21}" /><path d="M{rx-11},{ey-21} L{rx+12},{ey-16}" />')
    blush_o = 0.42 if pal["style"] == "bangs" else 0.22
    return f'''
      <g id="{p}-eyes-open">
        <g id="{p}-eyeballs">
          <ellipse cx="{lx}" cy="{ey+4}" rx="8.5" ry="10" fill="{iris}" /><ellipse cx="{rx}" cy="{ey+4}" rx="8.5" ry="10" fill="{iris}" />
          <circle cx="{lx}" cy="{ey+5}" r="4.2" fill="{INK}" /><circle cx="{rx}" cy="{ey+5}" r="4.2" fill="{INK}" />
          <circle cx="{lx+3}" cy="{ey+1}" r="2.4" fill="#fff" /><circle cx="{rx+3}" cy="{ey+1}" r="2.4" fill="#fff" />
        </g>
        <g fill="none" stroke="{INK}" stroke-linecap="round">
          <path d="M{lx-11},{ey-4} Q{lx},{ey-10} {lx+11},{ey-4}" stroke-width="{lash_w}" /><path d="M{rx-11},{ey-4} Q{rx},{ey-10} {rx+11},{ey-4}" stroke-width="{lash_w}" />
          {flick}
        </g>
        <g fill="none" stroke="{pal["hair"]}" stroke-width="5" stroke-linecap="round">{brow_n}</g>
      </g>
      <g id="{p}-brows-sad" fill="none" stroke="{pal["hair"]}" stroke-width="5" stroke-linecap="round" opacity="0">
        <path d="M{lx-12},{ey-14} L{lx+10},{ey-22}" /><path d="M{rx-10},{ey-22} L{rx+12},{ey-14}" />
      </g>
      <g id="{p}-eyes-happy" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round" opacity="0">
        <path d="M{lx-12},{ey+3} q12,-13 24,0" /><path d="M{rx-12},{ey+3} q12,-13 24,0" />
      </g>
      <g id="{p}-eyes-closed" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="0">
        <path d="M{lx-11},{ey+3} q11,8 22,0" /><path d="M{rx-11},{ey+3} q11,8 22,0" />
      </g>
      <path d="M{cx-3},{cy+12} q3,5 6,0" fill="none" stroke="{pal["skin_d"]}" stroke-width="3" stroke-linecap="round" />
      <circle cx="{lx-8}" cy="{cy+24}" r="11" fill="#ec8a80" opacity="{blush_o}" />
      <circle cx="{rx+8}" cy="{cy+24}" r="11" fill="#ec8a80" opacity="{blush_o}" />
      <g id="{p}-mouth-smile" opacity="0"><path d="M{cx-17},{cy+29} q17,15 34,0" fill="{"#fff" if pal["style"] == "spiky" else "none"}" stroke="{lip}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" /></g>
      <path id="{p}-mouth-soft" d="M{cx-12},{cy+33} q12,7 24,0" fill="none" stroke="{lip}" stroke-width="5" stroke-linecap="round" opacity="0" />
      <path id="{p}-mouth-flat" d="M{cx-11},{cy+35} q11,-2 22,0" fill="none" stroke="{lip}" stroke-width="5" stroke-linecap="round" opacity="0" />
      <path id="{p}-mouth-sad" d="M{cx-13},{cy+38} q13,-9 26,0" fill="none" stroke="{lip}" stroke-width="5" stroke-linecap="round" opacity="0" />
      <ellipse id="{p}-mouth-talk" cx="{cx}" cy="{cy+34}" rx="10" ry="8" fill="#6b2b2b" opacity="0" />
      <path id="{p}-mouth-laugh" d="M{cx-18},{cy+27} L{cx+18},{cy+27} Q{cx+16},{cy+50} {cx},{cy+50} Q{cx-16},{cy+50} {cx-18},{cy+27}Z" fill="#6b2b2b" opacity="0" />'''


def hair_back(pal, view):
    h = pal["hair"]
    if pal["style"] == "spiky":
        crown = ("M-80,-556 L-104,-604 L-74,-612 L-100,-664 L-56,-650 L-58,-716 L-18,-676 L4,-736 L26,-678 L66,-712 L58,-652 "
                 "L102,-664 L78,-612 L106,-598 L80,-552 Q76,-520 70,-500 L56,-560 Q0,-610 -56,-560 L-70,-500 Q-76,-520 -80,-556Z")
        s = f'<path d="{crown}" fill="{h}" />'
        if view == "back":
            s += (f'<ellipse cx="0" cy="-566" rx="68" ry="72" fill="{h}" />'
                  f'<path d="M-58,-520 L-40,-486 L-26,-514 L-8,-480 L8,-512 L24,-482 L40,-514 L58,-520Z" fill="{h}" />'
                  f'<path d="M-40,-660 L-20,-628 M20,-680 L10,-640 M50,-650 L36,-616" stroke="{pal["hair_hi"]}" stroke-width="4" stroke-linecap="round" />')
        return s
    s = f'<path d="M-74,-572 Q-86,-672 0,-676 Q86,-672 74,-572 Q86,-524 76,-484 L-76,-484 Q-86,-524 -74,-572Z" fill="{h}" />'
    if view == "back":
        s += (f'<path d="M-74,-572 Q-86,-672 0,-676 Q86,-672 74,-572 Q86,-470 76,-380 Q84,-300 60,-262 Q30,-250 0,-262 Q-30,-250 -60,-262 '
              f'Q-84,-300 -76,-380 Q-86,-470 -74,-572Z" fill="{h}" />'
              f'<path d="M-30,-600 Q-40,-480 -26,-330 M20,-610 Q34,-470 22,-300" fill="none" stroke="{pal["hair_hi"]}" stroke-width="4" stroke-linecap="round" />')
    return s


def hair_front(pal):
    h, hi = pal["hair"], pal["hair_hi"]
    if pal["style"] == "spiky":
        fringe = ("M-64,-570 L-60,-626 Q0,-664 60,-626 L64,-570 L50,-596 L42,-584 L30,-610 L18,-582 L6,-612 L-6,-584 "
                  "L-18,-612 L-30,-586 L-40,-608 L-50,-586Z")
        locks = ("M-60,-596 Q-76,-520 -70,-444 L-60,-446 Q-62,-520 -48,-590Z"
                 " M60,-596 Q76,-520 70,-444 L60,-446 Q62,-520 48,-590Z")
        return (f'<path d="{fringe}" fill="{h}" /><path d="{locks}" fill="{h}" />'
                f'<path d="M-24,-640 L-12,-616 M14,-646 L8,-620" stroke="{hi}" stroke-width="4" stroke-linecap="round" />')
    if pal["style"] == "short":
        sweep = "M-66,-566 Q-70,-650 0,-652 Q70,-650 68,-584 Q40,-612 4,-604 Q-30,-598 -50,-574 Q-58,-590 -66,-566Z"
        return (f'<path d="{sweep}" fill="{h}" />'
                f'<path d="M-20,-636 Q10,-628 40,-614" fill="none" stroke="{hi}" stroke-width="4" stroke-linecap="round" />')
    bangs = ("M-64,-572 Q-66,-644 0,-646 Q66,-644 64,-572 L58,-586 Q44,-580 32,-588 Q16,-580 0,-588 Q-16,-580 -32,-588 "
             "Q-44,-580 -58,-586Z")
    strands = ("M-62,-590 Q-74,-520 -62,-470 Q-70,-420 -60,-372 L-48,-392 Q-54,-450 -50,-480 Q-56,-530 -50,-582Z"
               " M62,-590 Q74,-520 62,-470 Q70,-420 60,-372 L48,-392 Q54,-450 50,-480 Q56,-530 50,-582Z")
    return (f'<path d="{bangs}" fill="{h}" /><path d="{strands}" fill="{h}" />'
            f'<path d="M-30,-632 Q-20,-640 -6,-634" fill="none" stroke="{hi}" stroke-width="4" stroke-linecap="round" />')


def person2(p, pal, view="front", hand_r="", glow=True, extra=""):
    top, dark, rim, pants, shoe = pal["top"], pal["dark"], pal["rim"], pal["pants"], pal["shoe"]
    sk, skd = pal["skin"], pal["skin_d"]
    girl = pal["style"] == "bangs"
    legs = f'''
      <g id="{p}-legL"><path d="M-28,-258 L-32,-24" stroke="{pants}" stroke-width="{38 if girl else 48}" stroke-linecap="round" fill="none" />
        <ellipse cx="-40" cy="-8" rx="32" ry="14" fill="{shoe}" /></g>
      <g id="{p}-legR"><path d="M28,-258 L32,-24" stroke="{pants}" stroke-width="{38 if girl else 48}" stroke-linecap="round" fill="none" />
        <ellipse cx="40" cy="-8" rx="32" ry="14" fill="{shoe}" /></g>'''
    if not girl:
        legs += f'<rect x="-62" y="-170" width="22" height="30" rx="4" fill="#26262c" /><rect x="40" y="-170" width="22" height="30" rx="4" fill="#26262c" />'
    skirt = (f'<path d="M-86,-262 L86,-262 L108,-96 Q0,-84 -108,-96Z" fill="{pants}" stroke="{rim}" stroke-width="3" />'
             f'<path d="M-40,-250 L-52,-104 M40,-250 L52,-104" stroke="{dark}" stroke-width="4" />') if girl else ""
    collar = "" if view == "back" else f'<path d="M-30,-472 Q0,-444 30,-472" fill="none" stroke="{dark}" stroke-width="10" stroke-linecap="round" />'
    neck_acc = ""
    if view != "back":
        if girl:
            neck_acc = (f'<g transform="translate(22 -404)"><circle r="10" fill="none" stroke="#e8e4dc" stroke-width="2.5" />'
                        f'<path d="M-6,-6 L6,6 M6,-6 L-6,6" stroke="#e8e4dc" stroke-width="2.5" stroke-linecap="round" /></g>')
        elif not pal.get("plain"):
            neck_acc = f'<path d="M-36,-474 Q0,-416 36,-474" fill="none" stroke="#6e6e7a" stroke-width="5" stroke-dasharray="7 3" />'
    torso = f'''
      <g id="{p}-torso">
        <path d="M-80,-462 Q0,-490 80,-462 Q{98 if not girl else 92},-360 {88 if not girl else 80},-236 L-{88 if not girl else 80},-236 Q-{98 if not girl else 92},-360 -80,-462Z" fill="{top}" stroke="{rim}" stroke-width="3" />
        {"" if girl else f'<path d="M-86,-252 L86,-252" stroke="{dark}" stroke-width="10" />'}
        {collar}{neck_acc}
      </g>'''
    gl = ""
    if glow and view == "front":
        gl = f'''
      <defs><radialGradient id="{p}-gg"><stop offset="0" stop-color="#fff4d0" stop-opacity="1" /><stop offset="0.35" stop-color="#ffd27a" stop-opacity="0.75" />
        <stop offset="1" stop-color="#ffb347" stop-opacity="0" /></radialGradient></defs>
      <g id="{p}-glow" opacity="0"><circle cx="0" cy="-380" r="86" fill="url(#{p}-gg)" /><circle cx="0" cy="-380" r="9" fill="#fff6dc" /></g>'''
    wrapL = ('<g><rect x="-114" y="-300" width="32" height="20" rx="5" fill="#f4f1ea" />'
             '<path d="M-112,-292 L-84,-288" stroke="#cfc9bd" stroke-width="2" /></g>') if (not girl and view != "back" and not pal.get("plain")) else ""
    arms = f'''
      <g id="{p}-armL"><path d="M-76,-446 Q-104,-356 -98,-268" fill="none" stroke="{sk}" stroke-width="30" stroke-linecap="round" />
        <path d="M-78,-448 Q-98,-400 -98,-372" fill="none" stroke="{top}" stroke-width="44" stroke-linecap="round" />
        <circle cx="-98" cy="-262" r="18" fill="{sk}" />{wrapL}</g>
      <g id="{p}-armR"><path d="M76,-446 Q104,-356 98,-268" fill="none" stroke="{sk}" stroke-width="30" stroke-linecap="round" />
        <path d="M78,-448 Q98,-400 98,-372" fill="none" stroke="{top}" stroke-width="44" stroke-linecap="round" />
        <circle cx="98" cy="-262" r="18" fill="{sk}" />{hand_r}</g>'''
    hoops = ('<circle cx="-64" cy="-522" r="13" fill="none" stroke="#d9dde6" stroke-width="3.5" />'
             '<circle cx="64" cy="-522" r="13" fill="none" stroke="#d9dde6" stroke-width="3.5" />') if girl else ""
    if view == "back":
        head = f'''
      <rect x="-16" y="-506" width="32" height="40" fill="{skd}" />
      <g id="{p}-head">
        <ellipse cx="-62" cy="-552" rx="12" ry="17" fill="{skd}" /><ellipse cx="62" cy="-552" rx="12" ry="17" fill="{skd}" />
        <ellipse cx="0" cy="-560" rx="62" ry="68" fill="{sk}" />
        {hair_back(pal, "back")}
      </g>'''
    else:
        head = f'''
      <rect x="-16" y="-506" width="32" height="40" fill="{skd}" />
      <g id="{p}-head">
        {hair_back(pal, "front")}
        <ellipse cx="-62" cy="-552" rx="12" ry="17" fill="{skd}" /><ellipse cx="62" cy="-552" rx="12" ry="17" fill="{skd}" />
        <ellipse cx="0" cy="-560" rx="62" ry="68" fill="{sk}" />
        {hoops}
        {face2(p, pal)}
        {hair_front(pal)}
      </g>'''
    long_back = ""
    if girl and view != "back":
        long_back = (f'<path d="M-82,-526 Q-104,-430 -92,-340 Q-100,-296 -78,-270 Q-40,-262 0,-268 Q40,-262 78,-270 '
                     f'Q100,-296 92,-340 Q104,-430 82,-526Z" fill="{pal["hair"]}" />')
    return f'''<g id="{p}-body">{long_back}{legs}{skirt}{torso}{gl}{arms}{extra}{head}
    </g>'''


def place2(p, pal, x, y, s=1.0, view="front", hand_r="", glow=True, extra_attr="", extra=""):
    return f'''
  <g id="{p}-pos" {extra_attr}><g transform="translate({x} {y}) scale({s})"><g id="{p}-flip">
    {person2(p, pal, view, hand_r, glow, extra)}
  </g></g></g>'''


place3, person3 = place2, person2
