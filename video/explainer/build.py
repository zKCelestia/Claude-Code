"""Generator video explainer vertikal (gaya kartu + karakter + caption per kata) untuk HyperFrames.

Pakai:
    python video/explainer/build.py video/btc/spec.json
lalu render di folder proyek:
    node .claude/skills/hyperframes/scripts/plugin-cli.mjs render --quality looks -o out.mp4

Masukan (spec.json):
- audio: file narasi (relatif ke folder proyek), words: timing Whisper [{w, s, e}]
- chapters: tiap bab punya narasi (teks persis naskah), judul, warna, kartu, pose, zoom.
Teks caption diambil dari naskah; timing diambil dari Whisper lalu diselaraskan.
"""
from __future__ import annotations

import difflib
import html
import json
import re
import sys
from pathlib import Path

W, H = 1080, 1920


# ---------- penyelarasan naskah <-> Whisper ----------

def norm(t: str) -> str:
    return re.sub(r"[^0-9a-z]", "", t.lower())


def align(script_tokens: list[str], whisper: list[dict]) -> list[tuple[float, float]]:
    """Beri tiap token naskah waktu (mulai, selesai). Token yang tak cocok diinterpolasi."""
    a = [norm(t) for t in script_tokens]
    b = [norm(w["w"]) for w in whisper]
    times: list[tuple[float, float] | None] = [None] * len(a)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            w = whisper[blk.b + k]
            times[blk.a + k] = (float(w["s"]), float(w["e"]))
    # isi celah: bagi rentang di antara jangkar menurut panjang huruf
    i = 0
    end_audio = float(whisper[-1]["e"]) if whisper else 0.0
    while i < len(a):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(a) and times[j] is None:
            j += 1
        t0 = times[i - 1][1] if i > 0 else 0.0
        t1 = times[j][0] if j < len(a) else end_audio
        lens = [max(1, len(a[k])) for k in range(i, j)]
        tot = sum(lens)
        cur = t0
        for k, ln in zip(range(i, j), lens):
            d = (t1 - t0) * ln / tot
            times[k] = (cur, cur + d)
            cur += d
        i = j
    return times  # type: ignore[return-value]


# ---------- markup kecil ----------

def mk(text: str) -> str:
    """[g]hijau[/g], [r]merah[/r], [y]kuning[/y]; sisanya di-escape."""
    s = html.escape(text)
    for tag, cls in (("g", "cg"), ("r", "cr"), ("y", "cy")):
        s = s.replace(f"[{tag}]", f'<span class="{cls}">').replace(f"[/{tag}]", "</span>")
    return s


def caption_word(tok: str) -> str:
    return re.sub(r"[.,!?;:]+$", "", tok)


# ---------- pembangun ----------

class Cues:
    def __init__(self, tokens, times, start_idx, end_idx):
        self.tokens, self.times, self.a, self.b = tokens, times, start_idx, end_idx

    def at(self, phrase: str) -> float:
        p = [norm(x) for x in phrase.split()]
        toks = [norm(t) for t in self.tokens]
        for i in range(self.a, self.b - len(p) + 1):
            if toks[i:i + len(p)] == p:
                return self.times[i][0]
        raise SystemExit(f"cue tidak ketemu di bab: {phrase!r}")


def build(spec_path: Path) -> Path:
    spec = json.loads(spec_path.read_text())
    proj = spec_path.parent
    whisper = json.loads((proj / spec["words"]).read_text())
    audio_dur = float(spec["audio_duration"])
    handle = spec.get("handle", "")
    poses = spec["poses"]  # {nama: path}
    v2 = spec.get("style") == "v2"

    # token naskah per bab
    tokens, ranges = [], []
    for ch in spec["chapters"]:
        t = ch["narration"].split()
        ranges.append((len(tokens), len(tokens) + len(t)))
        tokens += t
    times = align(tokens, whisper)

    n = len(spec["chapters"])
    starts = []
    for k, (a, _) in enumerate(ranges):
        starts.append(0.0 if k == 0 else max(0.0, times[a][0] - 0.12))
    total = round(audio_dur + 1.2, 2)
    ends = starts[1:] + [total]

    css, body, js, audio = [], [], [], []
    sfx_n = 0

    # sfx_pack (opsional, di spec): peran -> file di assets/sfx/ (+ volume). Tanpa pack: perilaku lama (.wav).
    # Peran: slam, stamp, person, pop, check, badge, scratch, scratch_win, meter, meter_fill,
    #        chapter, shake, meme. Item/pose/meme boleh override pakai "sfx": "nama" | ["a","b"] | "none".
    pack = spec.get("sfx_pack", {})
    sfx_events = []

    def sfx(kind: str, t: float, dur: float):
        sfx_events.append((t, kind, dur))

    legacy = {"slam": "stamp", "stamp": "stamp", "person": "whoosh", "pop": "pop", "check": "pop", "badge": "pop",
              "scratch": "scratch", "meter": "pop", "chapter": "whoosh", "meme": "boom"}

    def role(r: str, t: float, dur: float, override=None):
        names = override if override is not None else pack.get(r, {}).get("kind", legacy.get(r))
        if names in (None, "none", ""):
            return
        for nm in ([names] if isinstance(names, str) else names):
            sfx(nm, t, dur)

    def emit_sfx():
        nonlocal sfx_n
        last = {}
        for t, kind, dur in sorted(sfx_events):
            if kind in last and t - last[kind] < 0.18:
                continue  # suara sama nempel dobel: buang
            last[kind] = t
            sfx_n += 1
            meta = next((v for v in pack.values() if v.get("kind") == kind), {})
            fn = kind if "." in kind else kind + meta.get("ext", ".wav")
            d = float(meta.get("dur", dur))
            vol = f' data-volume="{meta["volume"]}"' if "volume" in meta else ""
            audio.append(f'<audio id="sfx{sfx_n}" src="assets/sfx/{fn}" data-start="{max(0.0, t):.3f}" data-duration="{d}"{vol} data-track-index="9"></audio>')

    # --- latar, label, kartu per bab ---
    for k, ch in enumerate(spec["chapters"]):
        t0, t1 = starts[k], ends[k]
        cid = f"c{k}"
        col, line = ch["bg"], ch.get("stripe", "rgba(0,0,0,0.05)")
        cue = Cues(tokens, times, *ranges[k])
        bgcss = ch.get("bg_css") or f"repeating-linear-gradient(90deg,{col} 0 34px,{line} 34px 37px)"
        body.append(f'<div id="{cid}bg" class="bg" style="background:{bgcss};"></div>')
        layout = ch.get("layout", "classic")
        body.append(f'<div id="{cid}desk" class="desk" style="background:{ch.get("desk", "#2f9e6b")};"><i></i></div>')
        acc = ch.get("accent", ch.get("desk", "#ffd43b"))
        if v2:
            # judul gaya lower-third: kotak nomor berwarna + judul di panel gelap, garis aksen di bawah
            body.append(f'<div id="{cid}tag" class="tag2" data-layout-allow-safe-zone><span class="tn" style="background:{acc}">{k + 1:02d}</span>'
                        f'<span class="tt">{html.escape(ch["title"])}<i id="{cid}tl" style="background:{acc}"></i></span></div>')
        else:
            body.append(f'<div id="{cid}tag" class="tag">{k:02d} · {html.escape(ch["title"])}</div>')
            if handle:
                body.append(f'<div id="{cid}handle" class="handle">• {html.escape(handle)}</div>')
            body.append(f'<div id="{cid}pill" class="pill">{k + 1}/{n}</div>')

        items_html = []
        for j, it in enumerate(ch.get("card", [])):
            iid = f"{cid}i{j}"
            kind = it["type"]
            if kind == "heading":
                items_html.append(f'<div id="{iid}" class="it h">{mk(it["text"])}</div>')
            elif kind == "line":
                items_html.append(f'<div id="{iid}" class="it ln">{mk(it["text"])}</div>')
            elif kind == "small":
                items_html.append(f'<div id="{iid}" class="it sm">{mk(it["text"])}</div>')
            elif kind == "strike":
                items_html.append(f'<div id="{iid}" class="it ln st"><span>{mk(it["text"])}<b id="{iid}x"></b></span></div>')
            elif kind == "row":
                items_html.append(f'<div id="{iid}" class="it row"><span class="k">{mk(it["label"])}</span><span class="v">{mk(it["value"])}</span></div>')
            elif kind == "badge":
                items_html.append(f'<div id="{iid}" class="it bw"><span class="badge" style="background:{it.get("color", "#ff8a1f")}">{mk(it["text"])}</span></div>')
            elif kind == "stamp":
                items_html.append(f'<div id="{iid}" class="stamp">{mk(it["text"])}</div>')
            elif kind == "slam":
                items_html.append(f'<div id="{iid}" class="it slam" style="font-size:{it.get("size", 150)}px">{mk(it["text"])}</div>')
            elif kind == "paper":
                items_html.append(f'<div id="{iid}" class="it paper"><div class="pt">{mk(it["title"])}</div><div class="ps">{mk(it.get("sub", ""))}</div><div class="po">{mk(it.get("org", ""))}</div></div>')
            elif kind == "chips":
                chips = "".join(f'<span>{mk(x)}</span>' for x in it["items"])
                items_html.append(f'<div id="{iid}" class="it chips">{chips}</div>')
            elif kind == "step":
                arrow = '<div class="arr">↓</div>' if it.get("arrow") else ""
                items_html.append(f'<div id="{iid}" class="it step">{arrow}<div class="sb"><span class="se">{html.escape(it.get("emoji", ""))}</span><span>{mk(it["text"])}</span></div></div>')
            elif kind == "stat":
                items_html.append(f'<div id="{iid}" class="it stat"><div class="sv">{mk(it["value"])}</div><div class="sl">{mk(it["label"])}</div></div>')
            elif kind == "person":
                q = f'<div class="pq">“{mk(it["quote"])}”</div>' if it.get("quote") else ""
                items_html.append(
                    f'<div id="{iid}" class="it person"><div class="pf"><img src="{html.escape(it["photo"])}" alt="" />'
                    f'<div class="pc">{html.escape(it.get("credit", ""))}</div></div>'
                    f'<div class="pi"><div class="pn">{mk(it["name"])}</div><div class="pr">{mk(it.get("role", ""))}</div>{q}</div></div>')
            elif kind == "search":
                items_html.append(
                    f'<div id="{iid}" class="it search"><div class="sq"><span>🔍</span>{html.escape(it["query"])}</div>'
                    f'<div class="sr"><div class="s1">{mk(it.get("from", "1 Dolar AS sama dengan"))}</div><div class="s2">{mk(it["result"])}</div>'
                    f'<div class="s3">{mk(it.get("note", ""))}</div></div></div>')
            elif kind == "illus":
                cap = f'<div class="ic">{mk(it["caption"])}</div>' if it.get("caption") else ""
                items_html.append(
                    f'<div id="{iid}" class="it illus"><div class="iw"><img src="{html.escape(it["src"])}" alt="" />'
                    f'<span class="il">ILUSTRASI</span></div>{cap}</div>')
            elif kind == "scratch":
                # rekap kartu scratch (bukan screenshot): lapisan foil digosok saat muncul
                items_html.append(
                    f'<div id="{iid}" class="it scr"><div class="sl">{mk(it.get("head", "KARTU SCRATCH"))}</div>'
                    f'<div class="sm2"><div class="sw">YOU WON</div><div class="sv">{mk(it["value"])}</div></div>'
                    f'<div class="sa">{mk(it["amount"])}</div><span class="rk">REKAP</span>'
                    f'<div id="{iid}f" class="foil"><span>GOSOK</span></div></div>')
            elif kind == "shot":
                # foto/screenshot asli dalam bingkai; "foil": true = ketutup lapisan gosok dulu
                cls = "it shot" + (" half" if it.get("half") else "")
                foil = f'<div id="{iid}f" class="foil"><span>GOSOK</span></div>' if it.get("foil") else ""
                cap = f'<div class="shc">{mk(it["caption"])}</div>' if it.get("caption") else ""
                sty = f' style="width:{it["w"]}px;margin-left:auto;margin-right:auto"' if it.get("w") else ""
                items_html.append(f'<div id="{iid}" class="{cls}"{sty}><div class="shf"><img src="{html.escape(it["src"])}" alt="" />{foil}</div>{cap}</div>')
            elif kind == "meter":
                pct = float(it["pct"])
                items_html.append(
                    f'<div id="{iid}" class="it meter"><div class="mh"><span>{mk(it["label"])}</span><b>{mk(it["value"])}</b></div>'
                    f'<div class="mbar"><i id="{iid}b" style="width:{pct:.1f}%"></i><em style="left:{pct:.1f}%">{it.get("pct_label", f"{pct:.0f}%")}</em></div>'
                    f'<div class="mf"><span>{mk(it.get("left", ""))}</span><span>{mk(it.get("right", ""))}</span></div></div>')
            elif kind == "big":
                items_html.append(f'<div id="{iid}" class="it big">{mk(it["text"])}</div>')
            elif kind == "emoji":
                items_html.append(f'<div id="{iid}" class="it emo">{html.escape(it["text"])}</div>')
            elif kind == "check":
                items_html.append(f'<div id="{iid}" class="it chk"><b>{html.escape(str(it["n"]))}</b><span>{mk(it["text"])}</span></div>')
            elif kind == "dm":
                lines = "".join(f"<p>{mk(x)}</p>" for x in it["lines"])
                items_html.append(f'<div id="{iid}" class="it dm"><div class="who"><i></i><span class="bar"></span><em>{html.escape(it.get("meta", ""))}</em></div>{lines}</div>')
            elif kind == "chart" and it.get("shape") == "pump_dump":
                items_html.append(
                    f'<div id="{iid}" class="it chart"><svg viewBox="0 0 860 220" width="860" height="220">'
                    f'<polyline id="{iid}d" points="10,190 150,180 260,170 360,120 450,40 520,15" fill="none" stroke="#2bb673" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/>'
                    f'<polyline id="{iid}u" points="520,15 560,205 850,208" fill="none" stroke="#e5484d" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/>'
                    f'</svg></div>')
            elif kind == "chart":
                items_html.append(
                    f'<div id="{iid}" class="it chart"><svg viewBox="0 0 860 200" width="860" height="200">'
                    f'<polyline id="{iid}d" points="10,40 120,70 230,60 330,120 430,175" fill="none" stroke="#e5484d" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/>'
                    f'<polyline id="{iid}u" points="430,175 540,140 640,120 740,60 850,15" fill="none" stroke="#2bb673" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/>'
                    f'</svg></div>')
            else:
                raise SystemExit(f"jenis kartu tak dikenal: {kind}")

            at = cue.at(it["at"]) if "at" in it else t0 + 0.35
            if kind == "slam":
                js.append(f'tl.fromTo("#{iid}",{{opacity:0,scale:2.4,rotation:-6}},{{opacity:1,scale:1,rotation:0,duration:0.26,ease:"power4.in"}},{at:.3f});')
                js.append(f'tl.fromTo("#root",{{y:-10}},{{y:0,duration:0.3,ease:"elastic.out(1.2,0.3)"}},{at + 0.26:.3f});')
                role("slam", at + 0.22, 0.3, it.get("sfx"))
            elif kind == "person":
                js.append(f'tl.fromTo("#{iid}",{{opacity:0,x:-80,rotation:-3}},{{opacity:1,x:0,rotation:0,duration:0.4,ease:"back.out(1.8)"}},{at:.3f});')
                role("person", at, 0.5, it.get("sfx"))
            elif kind == "stat":
                js.append(f'tl.fromTo("#{iid}",{{opacity:0,scale:0.6,y:30}},{{opacity:1,scale:1,y:0,duration:0.35,ease:"back.out(2.2)"}},{at:.3f});')
                role("pop", at, 0.15, it.get("sfx"))
            elif kind == "stamp":
                js.append(f'tl.fromTo("#{iid}",{{opacity:0,scale:1.8,rotation:-14}},{{opacity:1,scale:1,rotation:-9,duration:0.28,ease:"power4.in"}},{at:.3f});')
                role("stamp", at + 0.25, 0.3, it.get("sfx"))
            elif kind == "scratch":
                js.append(f'tl.fromTo("#{iid}",{{opacity:0,x:60,rotation:3}},{{opacity:1,x:0,rotation:0,duration:0.32,ease:"back.out(2)"}},{at:.3f});')
                js.append(f'tl.fromTo("#{iid}f",{{clipPath:"inset(0% 0% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 100%)",duration:0.55,ease:"power2.inOut"}},{at + 0.3:.3f});')
                role("scratch", at + 0.3, 0.5, it.get("sfx"))
                role("scratch_win", at + 0.82, 1.0)
            elif kind == "shot":
                js.append(f'tl.fromTo("#{iid}",{{opacity:0,scale:0.82,rotation:-3}},{{opacity:1,scale:1,rotation:0,duration:0.34,ease:"back.out(2)"}},{at:.3f});')
                if it.get("foil"):
                    js.append(f'tl.fromTo("#{iid}f",{{clipPath:"inset(0% 0% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 100%)",duration:0.55,ease:"power2.inOut"}},{at + 0.3:.3f});')
                    role("scratch", at + 0.3, 0.5, it.get("sfx"))
                    role("scratch_win", at + 0.82, 1.0)
                else:
                    role("pop", at, 0.15, it.get("sfx"))
            elif kind == "meter":
                js.append(f'tl.fromTo("#{iid}",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"back.out(2)"}},{at:.3f});')
                js.append(f'tl.fromTo("#{iid}b",{{scaleX:0}},{{scaleX:1,duration:1.1,ease:"power3.out"}},{at + 0.2:.3f});')
                role("meter", at, 0.15, it.get("sfx"))
                role("meter_fill", at + 0.15, 1.2)
            elif kind == "chart":
                js.append(f'tl.set("#{iid}",{{opacity:1}},{at:.3f});')
                js.append(f'tl.fromTo("#{iid}d",{{strokeDasharray:1,strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.9,ease:"power2.in"}},{at:.3f});')
                up = cue.at(it["up_at"]) if "up_at" in it else at + 1.2
                js.append(f'tl.fromTo("#{iid}u",{{strokeDasharray:1,strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.8,ease:"power2.out"}},{up:.3f});')
            else:
                js.append(f'tl.fromTo("#{iid}",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"back.out(2)"}},{at:.3f});')
                role("check" if kind == "check" else "badge" if kind == "badge" else "pop", at, 0.15, it.get("sfx"))
            if kind == "strike":
                sa = cue.at(it["strike_at"])
                js.append(f'tl.fromTo("#{iid}x",{{scaleX:0}},{{scaleX:1,duration:0.3,ease:"power2.out"}},{sa:.3f});')
                js.append(f'tl.to("#{iid}",{{color:"#9a9a9a",duration:0.2}},{sa:.3f});')

        shine = f'<div class="shw" data-layout-allow-overflow><i id="{cid}sh"></i></div>' if v2 and layout != "hero" else ""
        body.append(f'<div id="{cid}card" class="card {layout}{" v2" if v2 else ""}">{shine}<div class="lab">{html.escape(ch["label"])}</div>{"".join(items_html)}</div>')
        if shine:
            js.append(f'tl.fromTo("#{cid}sh",{{x:-300}},{{x:1300,duration:0.7,ease:"power2.inOut"}},{t0 + 0.35:.3f});')

        # tampil/sembunyi bab
        if v2:
            grp = [f"#{cid}bg", f"#{cid}tag", f"#{cid}card"]
            js.append(f'tl.fromTo("#{cid}tl",{{scaleX:0}},{{scaleX:1,duration:0.4,ease:"power3.out"}},{t0 + 0.2:.3f});')
            js.append(f'tl.fromTo("#pf{k}",{{scaleX:0}},{{scaleX:1,duration:{max(0.1, t1 - t0):.3f},ease:"none"}},{t0:.3f});')
        else:
            grp = [f"#{cid}bg", f"#{cid}tag", f"#{cid}pill", f"#{cid}card"] + ([f"#{cid}handle"] if handle else [])
        js.append(f'tl.set({json.dumps(grp)},{{opacity:1}},{t0:.3f});')
        if k < n - 1:
            js.append(f'tl.set({json.dumps(grp + [f"#{cid}desk"])},{{opacity:0}},{t1:.3f});')
        js.append(f'tl.fromTo("#{cid}tag",{{x:-420}},{{x:0,duration:0.35,ease:"power3.out"}},{t0:.3f});')
        js.append(f'tl.fromTo("#{cid}card",{{y:-60,rotation:-4,scale:0.92}},{{y:0,rotation:-0.8,scale:1,duration:0.45,ease:"back.out(1.6)"}},{t0 + 0.05:.3f});')
        if k > 0:
            role("chapter", max(0.0, t0 - 0.1), 0.6, ch.get("sfx"))
            wcol = ch.get("wipe", ch.get("desk", "#151515"))
            js.append(f'tl.set("#wipe",{{backgroundColor:"{wcol}"}},{t0 - 0.3:.3f});')
            js.append(f'tl.fromTo("#wipe",{{x:1400}},{{x:0,duration:0.28,ease:"power3.in",immediateRender:false}},{t0 - 0.3:.3f});')
            js.append(f'tl.to("#wipe",{{x:-1400,duration:0.34,ease:"power3.out"}},{t0 + 0.02:.3f});')
            if v2:
                js.append(f'tl.fromTo("#wipe2",{{x:1400}},{{x:0,duration:0.28,ease:"power3.in",immediateRender:false}},{t0 - 0.24:.3f});')
                js.append(f'tl.to("#wipe2",{{x:-1400,duration:0.34,ease:"power3.out"}},{t0 + 0.06:.3f});')
        cx, cy, cs = (LAYOUT_CHAR_FIT if spec.get("pose_fit") == "auto" else LAYOUT_CHAR).get(layout, (0, 0, 1))
        if k == 0:
            js.append(f'tl.set("#charpos",{{x:{cx},y:{cy},scale:{cs}}},0);')
        else:
            js.append(f'tl.set("#charpos",{{x:{cx},y:{cy},scale:{cs}}},{t0:.3f});')

        # pose
        for p in ch["poses"]:
            pt = t0 if p["at"] == "_start" else cue.at(p["at"])
            js.append(f'pose("{p["pose"]}",{pt:.3f});')
            if p.get("shake"):
                js.append(f'tl.fromTo("#breath",{{x:-14}},{{x:0,duration:0.35,ease:"elastic.out(1.2,0.25)"}},{pt:.3f});')
                role("shake", pt, 1.0, p.get("sfx"))
            elif "sfx" in p:
                role("pose", pt, 1.0, p["sfx"])
        # zoom + meja
        # meme reaction: bingkai meme (teks atas/bawah) dengan pose karakter, muncul sebentar di atas kartu
        for j, m in enumerate(ch.get("meme", [])):
            mid = f"{cid}m{j}"
            ma = cue.at(m["at"]) + float(m.get("offset", 0))
            mb = ma + float(m.get("hold", 1.6))
            src = poses[m["pose"]]
            body.append(
                f'<div id="{mid}" class="meme" data-layout-allow-overlap><div class="mt">{mk(m.get("top", ""))}</div>'
                f'<div class="mi" style="background-image:url(\'{html.escape(src)}\')"></div>'
                f'<div class="mb">{mk(m.get("bottom", ""))}</div></div>')
            js.append(f'tl.set("#{mid}",{{opacity:1}},{ma:.3f});')
            js.append(f'tl.fromTo("#{mid}",{{scale:1.6,rotation:-8}},{{scale:1,rotation:-2.5,duration:0.22,ease:"power4.in"}},{ma:.3f});')
            js.append(f'tl.fromTo("#{mid}",{{x:-16}},{{x:0,duration:0.4,ease:"elastic.out(1.3,0.25)"}},{ma + 0.22:.3f});')
            js.append(f'tl.to("#{mid}",{{opacity:0,scale:0.85,duration:0.18,ease:"power2.in"}},{mb:.3f});')
            role("meme", ma + 0.18, 1.0, m.get("sfx"))
        # zoom (meja naik) cuma cocok di layout classic: di split/hero karakter lebih kecil dan ketutup meja
        for z in (ch.get("zoom", []) if layout == "classic" else []):
            za = cue.at(z["at"])
            zb = za + float(z.get("hold", 2.5))
            js.append(f'tl.to("#charwrap",{{scale:1.32,duration:0.25,ease:"power3.out"}},{za:.3f});')
            js.append(f'tl.fromTo("#{cid}desk",{{opacity:1,y:420}},{{y:0,duration:0.25,ease:"power3.out"}},{za:.3f});')
            js.append(f'tl.to("#charwrap",{{scale:1,duration:0.3,ease:"power3.inOut"}},{zb:.3f});')
            js.append(f'tl.to("#{cid}desk",{{y:420,duration:0.3,ease:"power3.inOut"}},{zb:.3f});')

    # --- karakter ---
    fit = pose_fit(proj, poses) if spec.get("pose_fit") == "auto" else {}
    imgs = "".join(f'<img id="p_{name}" class="pose" src="{html.escape(src)}" alt=""{fit.get(name, "")} />' for name, src in poses.items())
    glow = '<div id="glow"></div><div id="floor"></div>' if v2 else ""
    body.append(f'<div id="charpos"><div id="charwrap">{glow}<div id="breath">{imgs}</div></div></div>')
    body.append('<div id="wipe"></div>')
    if v2:
        body.append('<div id="wipe2"></div><div id="vig"></div>')
        segs = "".join(f'<span><i id="pf{k}"></i></span>' for k in range(n))
        body.append(f'<div id="prog">{segs}</div>')
        if handle:
            av = spec.get("avatar")
            avh = f'<img src="{html.escape(av)}" alt="" />' if av else ""
            body.append(f'<div id="hbadge" data-layout-allow-safe-zone><span class="av">{avh}</span><span class="hn">{html.escape(handle)}</span></div>')
        js.append('tl.fromTo("#hbadge",{opacity:0,x:60},{opacity:1,x:0,duration:0.5,ease:"back.out(1.8)"},0.15);')
        js.append('tl.fromTo("#prog",{opacity:0},{opacity:1,duration:0.4},0.1);')
        js.append(f'tl.fromTo("#glow",{{scale:0.94}},{{scale:1.06,duration:1.6,ease:"sine.inOut",yoyo:true,repeat:{int(total / 1.6)}}},0);')

    # --- caption chip per kata ---
    chunks, cur = [], []
    for i, tok in enumerate(tokens):
        cur.append(i)
        if len(cur) == 3 or re.search(r"[.,!?;:]$", tok) or any(i + 1 == r[0] for r in ranges):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    cap = []
    for ci, ch_idx in enumerate(chunks):
        ccls = "chip2" if v2 else "chip"
        chips = "".join(f'<span id="w{i}" class="{ccls}">{html.escape(caption_word(tokens[i]))}</span>' for i in ch_idx)
        cap.append(f'<div id="k{ci}" class="chunk">{chips}</div>')
        a = times[ch_idx[0]][0]
        b = times[chunks[ci + 1][0]][0] if ci + 1 < len(chunks) else total
        b = min(b, times[ch_idx[-1]][1] + 0.9)
        js.append(f'tl.set("#k{ci}",{{opacity:1}},{a:.3f});tl.set("#k{ci}",{{opacity:0}},{b:.3f});')
        js.append(f'tl.fromTo("#k{ci}",{{scale:0.9}},{{scale:1,duration:0.15,ease:"back.out(3)"}},{a:.3f});')
        for i in ch_idx:
            if v2:
                js.append(f'tl.set("#w{i}",{{color:"#ffd43b"}},{times[i][0]:.3f});')
                js.append(f'tl.fromTo("#w{i}",{{y:0}},{{y:-8,duration:0.08,ease:"power2.out"}},{times[i][0]:.3f});')
                js.append(f'tl.to("#w{i}",{{y:0,color:"#ffffff",duration:0.1}},{times[i][1]:.3f});')
            else:
                js.append(f'tl.set("#w{i}",{{backgroundColor:"#ffd43b",color:"#111"}},{times[i][0]:.3f});')
                js.append(f'tl.set("#w{i}",{{backgroundColor:"#ffffff",color:"#111"}},{times[i][1]:.3f});')
    body.append(f'<div id="caps"{' class="v2"' if v2 else ""}>{"".join(cap)}</div>')

    def gcue(v):
        if isinstance(v, (int, float)):
            return float(v)
        return Cues(tokens, times, 0, len(tokens)).at(v)

    mus = spec.get("music")
    if isinstance(mus, dict):
        mus = [dict(mus)]
    for mi, m in enumerate(mus or []):
        ms = gcue(m.get("start", 0)) + float(m.get("offset", 0))
        me = gcue(m["stop"]) + float(m.get("stop_offset", 0)) if "stop" in m else total
        mdur = min(float(m["duration"]), me - ms)
        fo = m.get("fade_out", 1.8)
        audio.insert(0, f'<audio id="bgm{mi}" src="{html.escape(m["src"])}" data-start="{ms:.3f}" data-duration="{mdur:.2f}" '
                        f'data-volume="{m.get("volume", 0.14)}" data-fade-in="{m.get("fade_in", 0.8)}" data-fade-out="{fo}" data-track-index="{7 - mi}"></audio>')
    for x in spec.get("sfx", []):
        sfx(x["kind"], gcue(x["at"]) + float(x.get("offset", 0)), float(x.get("dur", 1.0)))
    emit_sfx()
    audio.insert(0, f'<audio id="vo" src="{html.escape(spec["audio"])}" data-start="0" data-duration="{audio_dur:.2f}" data-track-index="8"></audio>')

    page = TEMPLATE.format(
        W=W, H=H, total=total, rootcls=' class="v2"' if v2 else "",
        body="\n      ".join(body + audio),
        js="\n      ".join(js),
        first_pose=spec["chapters"][0]["poses"][0]["pose"],
    )
    out = proj / "index.html"
    out.write_text(page)
    for name, content in (("hyperframes.json", HF_JSON), ("meta.json", json.dumps({"id": proj.name, "name": proj.name})),
                          ("package.json", json.dumps({"name": proj.name, "private": True, "type": "module"}, indent=2))):
        p = proj / name
        if not p.exists():
            p.write_text(content)
    print(f"OK {out}  durasi {total}s  bab {n}  kata {len(tokens)}  chunk {len(chunks)}  sfx {sfx_n}")
    for k in range(n):
        print(f"  bab {k:02d} {starts[k]:6.2f} - {ends[k]:6.2f}  {spec['chapters'][k]['title']}")
    return out


LAYOUT_CHAR = {"classic": (0, 0, 1), "split": (-255, 70, 0.84), "hero": (0, -30, 0.82)}
# dengan pose_fit auto semua pose disamakan ukuran kepalanya, jadi karakter bisa dinaikkan (nggak ada ruang kosong, teks nggak nutup muka)
LAYOUT_CHAR_FIT = {"classic": (0, 0, 1), "split": (-255, -180, 0.84), "hero": (0, -230, 0.82)}


def pose_fit(proj: Path, poses: dict) -> dict:
    """Samakan ukuran kepala semua pose (pose full-body vs setengah badan) lewat lebar/posisi img.

    Target: kepala selebar 437 px, puncak kepala di y 910, tengah kepala di x 540 (ukuran pose setengah badan lama).
    """
    import numpy as np
    from PIL import Image
    out = {}
    for name, src in poses.items():
        a = np.array(Image.open(proj / src).convert("RGBA"))[:, :, 3] > 128
        h, w = a.shape
        ys = np.where(a.any(1))[0]
        top, bot = ys[0], ys[-1]
        band = a[top:top + max(1, int(0.1 * (bot - top)))]
        cols = np.where(band.any(0))[0]
        head_w, head_cx = (cols[-1] - cols[0]) / w, (cols[-1] + cols[0]) / 2 / w
        width = 437 / head_w
        left = 540 - head_cx * width
        topy = 910 - top / h * width * h / w
        out[name] = f' style="width:{width:.0f}px;left:{left:.0f}px;top:{topy:.0f}px"'
    return out

HF_JSON = json.dumps({
    "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
    "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
    "media": {"autoProxy": True},
}, indent=2)

TEMPLATE = """<!doctype html>
<html lang="id">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #cfeee0; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; font-family: "Poppins", sans-serif; color: #111; }}
      .bg {{ position: absolute; inset: 0; opacity: 0; }}
      .tag {{ position: absolute; left: 56px; top: 110px; z-index: 6; opacity: 0; background: #151515; color: #fff; font-family: "Oswald", sans-serif; font-weight: 700; font-size: 50px; letter-spacing: 0.02em; padding: 8px 26px 10px; transform: rotate(-1.2deg); box-shadow: 6px 6px 0 rgba(0,0,0,0.22); text-transform: uppercase; }}
      .handle {{ position: absolute; left: 62px; top: 196px; z-index: 6; opacity: 0; background: #2f6bff; color: #fff; font-weight: 700; font-size: 24px; padding: 4px 14px; border-radius: 8px; }}
      .pill {{ position: absolute; right: 56px; top: 118px; z-index: 6; opacity: 0; background: #fff; border: 4px solid #151515; border-radius: 40px; font-family: "Oswald", sans-serif; font-weight: 700; font-size: 36px; padding: 2px 24px; }}
      .card {{ position: absolute; left: 60px; width: 960px; top: 290px; z-index: 5; opacity: 0; background: #fff; border: 5px solid #151515; border-radius: 20px; box-shadow: 12px 12px 0 #151515; padding: 54px 52px 40px; transform: rotate(-0.8deg); }}
      .lab {{ position: absolute; top: -26px; left: 44px; background: #fff; border: 4px solid #151515; border-radius: 16px; font-family: "Space Mono", monospace; font-weight: 700; font-size: 26px; padding: 2px 16px; text-transform: uppercase; letter-spacing: 0.06em; }}
      .it {{ opacity: 0; }}
      .h {{ font-family: "Archivo Black", sans-serif; font-size: 76px; line-height: 1.04; text-transform: uppercase; margin: 6px 0 10px; }}
      .ln {{ font-weight: 700; font-size: 46px; line-height: 1.25; margin: 6px 0; }}
      .sm {{ font-size: 30px; color: #666; margin: 4px 0 8px; }}
      .st span {{ position: relative; display: inline-block; }}
      .st b {{ position: absolute; left: -6px; right: -6px; top: 52%; height: 8px; background: #e5484d; border-radius: 4px; transform-origin: left center; transform: scaleX(0); }}
      .row {{ display: flex; justify-content: space-between; align-items: baseline; border-bottom: 3px dashed #d8d8d8; padding: 10px 0; }}
      .row .k {{ font-family: "Space Mono", monospace; font-weight: 700; font-size: 34px; color: #555; }}
      .row .v {{ font-family: "Archivo Black", sans-serif; font-size: 62px; }}
      .bw {{ margin-top: 18px; }}
      .badge {{ display: inline-block; color: #fff; border: 4px solid #151515; border-radius: 40px; font-family: "Archivo Black", sans-serif; font-size: 32px; padding: 6px 26px; box-shadow: 4px 4px 0 #151515; text-transform: uppercase; }}
      .chart {{ margin: 0 0 6px; }}
      #charpos {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; z-index: 2; transform-origin: 540px 1920px; }}
      #wipe {{ position: absolute; left: -110px; top: 0; width: 1300px; height: {H}px; z-index: 6; background: #151515; }}
      .card.split {{ left: 470px; width: 560px; top: 300px; padding: 46px 34px 32px; transform: rotate(0.8deg); }}
      .split .h {{ font-size: 56px; }} .split .ln {{ font-size: 36px; }} .split .sm {{ font-size: 26px; }}
      .split .row .k {{ font-size: 24px; }} .split .row .v {{ font-size: 44px; }}
      .card.hero {{ background: none; border: none; box-shadow: none; left: 30px; width: 1020px; top: 300px; padding: 0; text-align: center; transform: none; }}
      .card.hero .lab {{ display: none; }}
      .slam {{ font-family: "Archivo Black", sans-serif; line-height: 0.98; text-transform: uppercase; letter-spacing: -0.02em; color: #fff; -webkit-text-stroke: 8px #151515; paint-order: stroke fill; text-shadow: 10px 10px 0 #151515; margin: 6px 0; }}
      .slam .cy {{ background: none; color: #ffd43b; padding: 0; }} .slam .cr {{ color: #ff5a5f; }} .slam .cg {{ color: #3ddc84; }}
      .paper {{ border: 3px solid #d6d6d6; background: #fbfbf8; padding: 26px 30px; margin: 6px 0 14px; text-align: center; box-shadow: 0 10px 24px rgba(0,0,0,0.12); }}
      .paper .pt {{ font-family: Georgia, "Times New Roman", serif; font-size: 54px; line-height: 1.1; }}
      .paper .ps {{ font-family: Georgia, serif; font-style: italic; font-size: 28px; color: #444; margin-top: 8px; }}
      .paper .po {{ font-family: Georgia, serif; font-size: 28px; margin-top: 12px; }}
      .chips {{ display: flex; flex-wrap: wrap; gap: 14px; margin: 10px 0; }}
      .chips span {{ background: #151515; color: #fff; font-family: "Oswald", sans-serif; font-weight: 700; font-size: 34px; padding: 4px 20px 8px; border-radius: 12px; }}
      .step {{ margin: 0; }}
      .step .arr {{ text-align: center; font-size: 40px; font-weight: 800; line-height: 1; color: #999; margin: 2px 0; }}
      .step .sb {{ display: flex; align-items: center; gap: 18px; background: #f3f4f8; border: 4px solid #151515; border-radius: 18px; padding: 12px 20px; font-weight: 800; font-size: 34px; line-height: 1.15; }}
      .step .se {{ font-size: 50px; flex: none; }}
      .stat {{ display: inline-block; vertical-align: top; width: 48%; margin: 10px 0; padding: 18px 14px; text-align: center; background: #f3f4f8; border: 4px solid #151515; border-radius: 18px; box-shadow: 5px 5px 0 #151515; }}
      .stat:nth-of-type(odd) {{ margin-right: 3%; }}
      .stat .sv {{ font-family: "Archivo Black", sans-serif; font-size: 66px; line-height: 1.05; }}
      .stat .sl {{ font-family: "Space Mono", monospace; font-weight: 700; font-size: 24px; color: #555; margin-top: 6px; text-transform: uppercase; }}
      .big {{ font-family: "Archivo Black", sans-serif; font-size: 150px; line-height: 1; letter-spacing: -0.02em; margin: 4px 0 8px; }}
      .emo {{ font-size: 120px; line-height: 1.1; text-align: center; margin: 6px 0; }}
      .chk {{ display: flex; align-items: center; gap: 24px; font-weight: 800; font-size: 44px; line-height: 1.15; margin: 12px 0; }}
      .chk b {{ flex: none; width: 76px; height: 76px; border-radius: 50%; background: #2bb673; color: #fff; border: 4px solid #151515; display: flex; align-items: center; justify-content: center; font-family: "Archivo Black", sans-serif; font-size: 40px; }}
      .person {{ display: flex; gap: 26px; align-items: flex-start; margin: 8px 0 14px; padding: 18px; background: #f3f4f8; border: 4px solid #151515; border-radius: 20px; box-shadow: 6px 6px 0 #151515; }}
      .person .pf {{ flex: 0 0 230px; }}
      .person img {{ display: block; width: 230px; height: 280px; object-fit: cover; object-position: 50% 18%; border: 4px solid #151515; border-radius: 14px; background: #ddd; }}
      .person .pc {{ font-family: "Space Mono", monospace; font-size: 15px; line-height: 1.2; color: #666; margin-top: 6px; }}
      .person .pn {{ font-family: "Archivo Black", sans-serif; font-size: 46px; line-height: 1.02; }}
      .person .pr {{ font-family: "Space Mono", monospace; font-weight: 700; font-size: 23px; color: #555; margin-top: 8px; text-transform: uppercase; }}
      .person .pq {{ font-family: "Poppins", sans-serif; font-weight: 700; font-style: italic; font-size: 32px; line-height: 1.25; margin-top: 14px; }}
      .search {{ margin: 8px 0 14px; }}
      .search .sq {{ display: flex; gap: 14px; align-items: center; background: #fff; border: 4px solid #151515; border-radius: 60px; padding: 14px 28px; font-family: "Poppins", sans-serif; font-weight: 700; font-size: 34px; }}
      .search .sr {{ margin-top: 14px; background: #fff; border: 4px solid #151515; border-radius: 20px; padding: 20px 28px; box-shadow: 6px 6px 0 #151515; }}
      .search .s1 {{ font-family: "Poppins", sans-serif; font-size: 30px; color: #555; }}
      .search .s2 {{ font-family: "Archivo Black", sans-serif; font-size: 88px; line-height: 1.05; }}
      .search .s3 {{ font-family: "Space Mono", monospace; font-size: 22px; color: #777; margin-top: 6px; }}
      .illus {{ margin: 8px 0 14px; }}
      .illus .iw {{ position: relative; border: 5px solid #151515; border-radius: 18px; overflow: hidden; box-shadow: 6px 6px 0 #151515; background: #eee; }}
      .illus img {{ display: block; width: 100%; max-height: 560px; object-fit: cover; }}
      .illus .il {{ position: absolute; right: 12px; bottom: 12px; background: rgba(21,21,21,0.82); color: #fff; font-family: "Space Mono", monospace; font-weight: 700; font-size: 20px; letter-spacing: 0.08em; padding: 4px 10px; border-radius: 8px; }}
      .illus .ic {{ font-family: "Poppins", sans-serif; font-weight: 700; font-size: 32px; line-height: 1.25; margin-top: 12px; }}
      .meme {{ position: absolute; left: 140px; top: 330px; width: 800px; height: 1000px; z-index: 8; opacity: 0; background: #000; border: 10px solid #fff; outline: 6px solid #151515; box-shadow: 18px 18px 0 rgba(0,0,0,0.45); overflow: hidden; }}
      .meme .mi {{ position: absolute; inset: 0; background-size: 115% auto; background-position: 50% 6%; background-repeat: no-repeat; background-color: #2a2d36; }}
      .meme .mt, .meme .mb {{ position: absolute; left: 20px; right: 20px; z-index: 2; text-align: center; font-family: "Oswald", sans-serif; font-weight: 700; font-size: 92px; line-height: 1.0; color: #fff; text-transform: uppercase; -webkit-text-stroke: 6px #000; paint-order: stroke fill; letter-spacing: 0.01em; }}
      .meme .mt {{ top: 22px; }} .meme .mb {{ bottom: 26px; }}
      .dm {{ background: #eef1f6; border: 4px solid #151515; border-radius: 26px 26px 26px 6px; padding: 22px 28px; font-size: 36px; line-height: 1.3; margin: 6px 0 10px; }}
      .dm .who {{ display: flex; align-items: center; gap: 14px; margin-bottom: 12px; }}
      .dm .who i {{ width: 54px; height: 54px; border-radius: 50%; background: #9aa3b2; }}
      .dm .who .bar {{ width: 220px; height: 30px; background: #151515; border-radius: 6px; }}
      .dm .who em {{ font-style: normal; font-size: 24px; color: #777; }}
      .dm p {{ margin: 4px 0; }}
      .stamp {{ position: absolute; right: 26px; bottom: -40px; opacity: 0; border: 8px solid #e5484d; color: #e5484d; font-family: "Archivo Black", sans-serif; font-size: 52px; padding: 4px 22px; border-radius: 12px; background: rgba(255,255,255,0.9); text-transform: uppercase; }}
      .cg {{ color: #1f9d5c; }} .cr {{ color: #e5484d; }} .cy {{ background: #ffd43b; padding: 0 8px; border-radius: 6px; }}
      #charwrap {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; z-index: 2; transform-origin: 540px 930px; }}
      #breath {{ position: absolute; inset: 0; transform-origin: 540px 1920px; }}
      .pose {{ position: absolute; left: 90px; top: 760px; width: 900px; opacity: 0; transform-origin: 50% 40%; }}
      #root.v2 .pose {{ filter: drop-shadow(0 16px 26px rgba(0,0,0,0.28)); }}
      .desk {{ position: absolute; left: 0; right: 0; bottom: 0; height: 400px; z-index: 3; opacity: 0; border-top: 10px solid rgba(0,0,0,0.25); }}
      .desk i {{ position: absolute; left: 0; right: 0; top: 0; height: 26px; background: rgba(255,255,255,0.18); }}
      #caps {{ position: absolute; left: 0; right: 0; top: 1600px; height: 120px; z-index: 7; }}
      .chunk {{ position: absolute; left: 0; right: 0; top: 0; display: flex; justify-content: center; gap: 16px; opacity: 0; }}
      .tag2 {{ position: absolute; left: 56px; top: 246px; z-index: 6; opacity: 0; display: flex; align-items: stretch; filter: drop-shadow(0 10px 18px rgba(0,0,0,0.35)); }}
      .tag2 .tn {{ font-family: "Archivo Black", sans-serif; font-size: 46px; color: #111; padding: 8px 18px 6px; border-radius: 16px 0 0 16px; border: 4px solid #111; line-height: 1.1; }}
      .tag2 .tt {{ position: relative; font-family: "Archivo Black", sans-serif; font-size: 46px; color: #fff; background: rgba(17,17,20,0.92); padding: 8px 26px 6px 22px; border-radius: 0 16px 16px 0; border: 4px solid #111; border-left: none; text-transform: uppercase; letter-spacing: 0.01em; line-height: 1.1; }}
      .tag2 .tt i {{ position: absolute; left: 22px; right: 26px; bottom: 6px; height: 6px; border-radius: 3px; transform-origin: left center; }}
      #prog {{ position: absolute; left: 56px; top: 210px; width: 560px; height: 10px; z-index: 6; display: flex; gap: 8px; opacity: 0; }}
      #prog span {{ flex: 1; height: 10px; border-radius: 5px; background: rgba(0,0,0,0.16); overflow: hidden; }}
      #prog i {{ display: block; width: 100%; height: 100%; background: #151515; transform-origin: left center; transform: scaleX(0); }}
      #hbadge {{ position: absolute; right: 56px; top: 184px; z-index: 6; opacity: 0; display: flex; align-items: center; gap: 12px; background: rgba(17,17,20,0.78); border: 3px solid rgba(255,255,255,0.85); border-radius: 40px; padding: 5px 22px 5px 5px; box-shadow: 0 8px 20px rgba(0,0,0,0.3); }}
      #hbadge .av {{ width: 50px; height: 50px; border-radius: 50%; overflow: hidden; background: #ffd43b; border: 2px solid #fff; }}
      #hbadge .av img {{ width: 100%; height: 100%; object-fit: cover; }}
      #hbadge .hn {{ font-family: "Poppins", sans-serif; font-weight: 800; font-size: 28px; color: #fff; letter-spacing: 0.01em; }}
      #glow {{ position: absolute; left: 90px; top: 700px; width: 900px; height: 900px; border-radius: 50%; background: radial-gradient(closest-side, rgba(255,255,255,0.55), rgba(255,255,255,0)); filter: blur(30px); }}
      #floor {{ position: absolute; left: 240px; top: 1830px; width: 600px; height: 70px; border-radius: 50%; background: radial-gradient(closest-side, rgba(0,0,0,0.35), rgba(0,0,0,0)); }}
      #wipe2 {{ position: absolute; left: -110px; top: 0; width: 1300px; height: {H}px; z-index: 6; background: #111114; }}
      #vig {{ position: absolute; inset: 0; z-index: 4; pointer-events: none; background: radial-gradient(ellipse 80% 70% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.16) 100%); }}
      .shw {{ position: absolute; inset: 0; border-radius: inherit; overflow: hidden; pointer-events: none; z-index: 3; }}
      .shw i {{ position: absolute; top: -20%; left: 0; width: 140px; height: 140%; background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.75), rgba(255,255,255,0)); transform: rotate(18deg); }}
      .card.v2 {{ top: 360px; }} .card.split.v2 {{ top: 370px; }} .card.hero.v2 {{ top: 350px; }}
      #caps.v2 {{ top: 1380px; }}
      #caps.v2 .chunk {{ gap: 8px 26px; flex-wrap: wrap; padding: 0 80px; }}
      .split .scr .sa {{ font-size: 30px; }}
      .chip2 {{ display: inline-block; font-family: "Archivo Black", sans-serif; font-size: 64px; line-height: 1.05; color: #fff; text-transform: uppercase; -webkit-text-stroke: 12px #111; paint-order: stroke fill; text-shadow: 0 6px 0 #111, 0 10px 18px rgba(0,0,0,0.45); padding: 0 4px; }}
      .scr {{ position: relative; display: flex; align-items: center; gap: 22px; margin: 10px 0; padding: 16px 22px; background: linear-gradient(135deg, #fff7d6, #ffe08a); border: 4px solid #151515; border-radius: 18px; box-shadow: 5px 5px 0 #151515; overflow: hidden; }}
      .scr .sl {{ position: absolute; left: 22px; top: 8px; font-family: "Space Mono", monospace; font-weight: 700; font-size: 18px; letter-spacing: 0.08em; color: #7a5b00; }}
      .scr .sm2 {{ flex: none; margin-top: 18px; }}
      .scr .sw {{ font-family: "Oswald", sans-serif; font-weight: 700; font-size: 24px; color: #7a5b00; line-height: 1; }}
      .scr .sv {{ font-family: "Archivo Black", sans-serif; font-size: 58px; line-height: 1.05; color: #1f9d5c; }}
      .scr .sa {{ margin-top: 18px; font-family: "Archivo Black", sans-serif; font-size: 38px; line-height: 1.1; }}
      .scr .rk {{ position: absolute; right: 10px; bottom: 8px; background: rgba(21,21,21,0.82); color: #fff; font-family: "Space Mono", monospace; font-weight: 700; font-size: 15px; letter-spacing: 0.08em; padding: 2px 8px; border-radius: 6px; }}
      .scr .foil {{ position: absolute; inset: 0; z-index: 2; background: repeating-linear-gradient(45deg, #c9ccd3 0 14px, #b2b6bf 14px 28px); display: flex; align-items: center; justify-content: center; }}
      .scr .foil span {{ font-family: "Archivo Black", sans-serif; font-size: 40px; color: rgba(255,255,255,0.8); letter-spacing: 0.3em; }}
      .meter {{ margin: 12px 0 16px; }}
      .shot {{ margin: 12px 0; }}
      .shot.half {{ display: inline-block; vertical-align: top; width: calc(50% - 12px); }}
      .shot.half + .shot.half {{ margin-left: 24px; }}
      .shot .shf {{ position: relative; border: 5px solid #151515; border-radius: 18px; overflow: hidden; box-shadow: 7px 7px 0 #151515; background: #111; line-height: 0; }}
      .shot .shf img {{ display: block; width: 100%; height: auto; }}
      .shot .foil {{ position: absolute; inset: 0; z-index: 2; background: repeating-linear-gradient(45deg, #c9ccd3 0 14px, #b2b6bf 14px 28px); display: flex; align-items: center; justify-content: center; }}
      .shot .foil span {{ font-family: "Archivo Black", sans-serif; font-size: 40px; color: rgba(255,255,255,0.85); letter-spacing: 0.3em; line-height: 1; }}
      .shot .shc {{ margin-top: 10px; font-family: "Space Mono", monospace; font-weight: 700; font-size: 22px; color: #555; line-height: 1.25; }}
      .meter .mh {{ display: flex; justify-content: space-between; align-items: baseline; }}
      .meter .mh span {{ font-family: "Space Mono", monospace; font-weight: 700; font-size: 28px; color: #555; text-transform: uppercase; }}
      .meter .mh b {{ font-family: "Archivo Black", sans-serif; font-size: 66px; font-weight: 400; }}
      .meter .mbar {{ position: relative; height: 44px; margin-top: 8px; background: #eceef3; border: 4px solid #151515; border-radius: 24px; overflow: visible; }}
      .meter .mbar i {{ position: absolute; left: 0; top: 0; bottom: 0; border-radius: 20px; background: linear-gradient(90deg, #2bb673, #9be15d); transform-origin: left center; }}
      .meter .mbar em {{ position: absolute; top: 50%; transform: translate(calc(-100% - 10px), -50%); font-style: normal; background: #151515; color: #fff; font-family: "Space Mono", monospace; font-weight: 700; font-size: 22px; padding: 2px 10px; border-radius: 8px; }}
      .meter .mf {{ display: flex; justify-content: space-between; margin-top: 8px; font-family: "Space Mono", monospace; font-weight: 700; font-size: 22px; color: #555; }}
      .chip {{ display: inline-block; background: rgba(255,255,255,0.7); color: #8a8a8a; font-weight: 800; font-size: 58px; line-height: 1; padding: 14px 24px 16px; border: 4px solid #151515; border-radius: 16px; box-shadow: 5px 5px 0 #151515; }}
    </style>
  </head>
  <body>
    <div id="root"{rootcls} data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
      {body}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      const POSES = Array.from(document.querySelectorAll(".pose")).map((e) => "#" + e.id);
      function pose(name, t) {{
        tl.set(POSES, {{ opacity: 0 }}, t);
        tl.set("#p_" + name, {{ opacity: 1 }}, t);
        tl.fromTo("#p_" + name, {{ y: 26, scale: 0.97 }}, {{ y: 0, scale: 1, duration: 0.25, ease: "back.out(2.4)" }}, t);
      }}
      // napas pelan sepanjang video
      tl.fromTo("#breath", {{ scaleY: 1 }}, {{ scaleY: 1.012, duration: 1.4, ease: "sine.inOut", yoyo: true, repeat: Math.floor({total} / 1.4) }}, 0);
      if (document.querySelector("#wipe")) tl.set("#wipe", {{ x: 1400, skewX: -12 }}, 0);
      if (document.querySelector("#wipe2")) tl.set("#wipe2", {{ x: 1400, skewX: -12 }}, 0);
      {js}
      window.__timelines["main"] = tl;
      window.addEventListener("hf-seek", (e) => tl.time(e.detail.time, true));
      tl.seek(0);
    </script>
  </body>
</html>
"""


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("pakai: python video/explainer/build.py <spec.json>")
    build(Path(sys.argv[1]))
