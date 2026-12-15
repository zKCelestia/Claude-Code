"""Helper ilustrasi flat garis tebal untuk mode gabungan build_v3.py.

Semua fungsi mengembalikan potongan SVG (string). Kanvas standar adegan: stage() =
svg 1080x900 yang ditempel di y=510 (di bawah subtitle, di atas karakter kiri bawah).
Pojok kanan bawah (x>600, y>680 lokal) kosong buat catatan sumber.
Untuk animasi, tiap helper membungkus isi di <g transform=translate> luar + <g id> dalam,
jadi GSAP bisa scale/geser #id tanpa merusak posisinya.
"""
from __future__ import annotations

import html

INK, NAVY, PINK, TEAL, MUST, RED, GREEN = "#1f2233", "#2d3a6b", "#e8457c", "#1aa3a3", "#e0a526", "#e5484d", "#0e8a63"
CREAM, SKIN, GREY, BLUE = "#fffaf2", "#f3c9a5", "#9aa3a0", "#4d8af0"


def ol(w: int = 6) -> str:
    return f'stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"'


OL = ol()


def esc(s: str) -> str:
    return html.escape(s)


def stage(inner: str, top: int = 480) -> str:
    return (f'<svg viewBox="0 0 1080 900" style="left:0;top:{top}px;width:1080px;height:900px">'
            f'{inner}</svg>')


def g(idn: str, x: float, y: float, inner: str, s: float = 1) -> str:
    sc = f" scale({s})" if s != 1 else ""
    return f'<g transform="translate({x},{y}){sc}"><g id="{idn}">{inner}</g></g>'


def text(x, y, s, size=40, fill=INK, weight=800, anchor="middle", font="Pop", idn=None, ls=0):
    i = f' id="{idn}"' if idn else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text{i} x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-weight="{weight}" '
            f'font-size="{size}" fill="{fill}"{l}>{esc(s)}</text>')


def mono(x, y, s, size=26, fill="#6e695f", anchor="middle", idn=None):
    return text(x, y, s, size, fill, 500, anchor, "Mono", idn, 2)


def tag(idn, s, color, x, y, w=None, size=28, fg="#fff"):
    w = w or int(len(s) * size * 0.68 + 54)
    inner = (f'<rect x="{-w / 2}" y="-28" width="{w}" height="56" rx="12" fill="{color}" {OL}/>'
             + text(0, size * 0.36, s, size, fg, 500, font="Mono", ls=2))
    return g(idn, x, y, inner)


def pill(idn, s, color, x, y, size=40, fg="#fff", w=None):
    w = w or int(len(s) * size * 0.62 + 70)
    inner = (f'<rect x="{-w / 2}" y="{-size * 0.95}" width="{w}" height="{size * 1.9}" rx="{size * 0.95}" fill="{color}" {OL}/>'
             + text(0, size * 0.36, s, size, fg, 800))
    return g(idn, x, y, inner)


def person(idn, x, y, col=NAVY, s=1.0, toga=False, item=None, skin=SKIN):
    """Orang flat, titik (x,y) = kaki. Tinggi ~180*s. item: 'map' | 'ijazah' | 'poster' | None."""
    p = [f'<rect x="-15" y="-46" width="13" height="46" rx="6" fill="{INK}"/>',
         f'<rect x="2" y="-46" width="13" height="46" rx="6" fill="{INK}"/>',
         f'<path d="M-30 -42 L-30 -100 Q-30 -122 -8 -122 L8 -122 Q30 -122 30 -100 L30 -42 Z" fill="{col}" {OL}/>',
         f'<circle cx="0" cy="-146" r="26" fill="{skin}" {OL}/>',
         f'<circle cx="-8" cy="-148" r="3.5" fill="{INK}"/><circle cx="9" cy="-148" r="3.5" fill="{INK}"/>']
    if toga:
        p.append(f'<path d="M-40 -170 L0 -186 L40 -170 L0 -154 Z" fill="{INK}" {ol(4)}/>'
                 f'<path d="M30 -173 L34 -146" stroke="{MUST}" stroke-width="5" stroke-linecap="round"/>'
                 f'<circle cx="34" cy="-142" r="6" fill="{MUST}"/>')
    if item == "map":
        p.append(f'<rect x="18" y="-92" width="34" height="44" rx="4" fill="{MUST}" {ol(5)}/>')
    elif item == "ijazah":
        p.append(f'<rect x="16" y="-96" width="48" height="22" rx="10" fill="{CREAM}" {ol(5)}/>'
                 f'<rect x="34" y="-96" width="8" height="22" fill="{RED}"/>')
    elif item == "poster":
        p.append(f'<rect x="-64" y="-130" width="128" height="86" rx="8" fill="{CREAM}" {ol(5)}/>'
                 + text(0, -96, "DICARI:", 22, RED, 800) + text(0, -64, "SAYA", 30, INK, 800))
    return g(idn, x, y, "".join(p), s)


def arrow(idn, d, head, color=TEAL, w=8, length=600):
    """Panah digambar: path (stroke-dashoffset) + kepala (opacity). Animasikan dengan draw()."""
    return (f'<path id="{idn}" d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-dasharray="{length}" stroke-dashoffset="{length}"/>'
            f'<path id="{idn}h" d="{head}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="0"/>')


def chair(idn, x, y, col=TEAL, s=1.0):
    inner = (f'<rect x="-34" y="-120" width="68" height="70" rx="12" fill="{col}" {OL}/>'
             f'<rect x="-44" y="-56" width="88" height="22" rx="8" fill="{col}" {OL}/>'
             f'<path d="M-34 -34 L-38 0 M34 -34 L38 0" {ol(8)}/>')
    return g(idn, x, y, inner, s)


def bubble(idn, x, y, s, w=None, color="#fff", size=38, tail="left"):
    w = w or int(len(s) * size * 0.56 + 60)
    tx = -w / 2 + 40 if tail == "left" else w / 2 - 40
    inner = (f'<path d="M{-w / 2} -42 Q{-w / 2} -60 {-w / 2 + 18} -60 L{w / 2 - 18} -60 Q{w / 2} -60 {w / 2} -42 '
             f'L{w / 2} 22 Q{w / 2} 40 {w / 2 - 18} 40 L{tx + 22} 40 L{tx - 10} 76 L{tx} 40 L{-w / 2 + 18} 40 '
             f'Q{-w / 2} 40 {-w / 2} 22 Z" fill="{color}" {OL}/>' + text(0, 4, s, size, INK, 700))
    return g(idn, x, y, inner)


def src_note(s, idn=None):
    """Catatan sumber kecil di pojok kanan bawah stage."""
    return mono(880, 735, s, 24, "#7d7a72", "end", idn)


# ---------- potongan js ----------

def pop(idn, at, dur=0.32, ease="back.out(2.2)", origin="50% 50%"):
    return f'tl.from("#{idn}",{{scale:0,opacity:0,transformOrigin:"{origin}",duration:{dur},ease:"{ease}"}},{at});'


def rise(idn, at, dy=60, dur=0.4):
    return f'tl.from("#{idn}",{{y:{dy},opacity:0,duration:{dur},ease:"back.out(1.6)"}},{at});'


def draw(idn, at, dur=0.5):
    return (f'tl.to("#{idn}",{{strokeDashoffset:0,duration:{dur},ease:"power2.out"}},{at});'
            f'tl.to("#{idn}h",{{opacity:1,duration:.05}},{at}+{dur - .04:.2f});')


def shake(idn, at, dx=8, n=5):
    # nilai mutlak (bukan "+="): aman kalau ada tween x lain di dekatnya
    return f'tl.fromTo("#{idn}",{{x:-{dx}}},{{x:{dx},duration:.05,yoyo:true,repeat:{n},immediateRender:false}},{at});tl.set("#{idn}",{{x:0}},{at}+{.05 * (n + 1):.2f});'


def count(idn, at, to, dec=0, dur=0.9, suffix=""):
    return (f'(()=>{{const o={{v:0}};tl.to(o,{{v:{to},duration:{dur},ease:"power2.out",onUpdate:()=>{{'
            f'document.getElementById("{idn}").textContent=o.v.toLocaleString("id-ID",{{minimumFractionDigits:{dec},'
            f'maximumFractionDigits:{dec}}})+"{suffix}"}}}},{at})}})();')
