"""Builds the HyperFrames (open-source HTML + GSAP video renderer) plates for the CBoI documentary:
chapter title cards and the two animated data charts. Each plate is a full-frame 1920x1080 MP4 that
edit.py uses in place of its own drawing for that scene (narration audio stays edit.py's).

    python3 longform/hyperframes/build.py            # writes longform/cboi/hf/scene_NN.mp4
Needs Node 22+, FFmpeg and `npx hyperframes` (downloads itself)."""
import json, os, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from cboi.script import SCENES  # noqa: E402
OUT = HERE.parent / "cboi" / "hf"; OUT.mkdir(exist_ok=True)
WORK = Path(os.environ.get("HF_WORK", "/tmp/hfwork"))

HEAD = """<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1920, height=1080"/>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;700&family=Inter:wght@500;600;700&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
:root{--ink:#F4EFE6;--muted:#9c958a;--red:#C8102E;--green:#2f9e6b;--ground:#060606}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden;background:var(--ground)}
#root{position:relative;width:100%;height:100%;font-family:Inter;color:var(--ink)}
.bg{position:absolute;inset:-80px;background:radial-gradient(ellipse at 50% 45%,#2a1210 0%,#120807 38%,#050505 75%)}
.grain{position:absolute;inset:0;opacity:.10;background-image:repeating-radial-gradient(circle at 17% 32%,#fff 0 1px,transparent 1px 3px),repeating-radial-gradient(circle at 73% 61%,#fff 0 1px,transparent 1px 4px)}
.vig{position:absolute;inset:0;background:radial-gradient(ellipse at center,transparent 45%,rgba(0,0,0,.8) 100%)}
.tag{position:absolute;right:64px;top:48px;font-family:Oswald;font-size:22px;letter-spacing:.2em;color:#cfc8bc}
</style>@@CSS@@</head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="@@D@@" data-width="1920" data-height="1080">
<div class="bg clip" data-start="0" data-duration="@@D@@" data-track-index="0"></div>
<div class="grain clip" data-start="0" data-duration="@@D@@" data-track-index="1"></div>
@@BODY@@
<div class="vig clip" data-start="0" data-duration="@@D@@" data-track-index="8"></div>
<div class="tag clip" data-start="0" data-duration="@@D@@" data-track-index="9">FINANCEHUBW</div>
</div><script>const tl=gsap.timeline({paused:true});
tl.fromTo(".bg",{scale:1.0},{scale:1.08,duration:@@D@@,ease:"none"},0);
@@JS@@
window.__timelines["main"]=tl;tl.seek(0);</script></body></html>"""


def page(dur, css, body, js):
    return (HEAD.replace("@@CSS@@", f"<style>{css}</style>").replace("@@D@@", str(dur))
            .replace("@@BODY@@", body).replace("@@JS@@", js))


def title(kicker, name, dur=7, cage=0.0):
    css = """#k{position:absolute;left:0;right:0;top:360px;text-align:center;font-family:Oswald;font-weight:500;font-size:34px;letter-spacing:.5em;color:var(--muted)}
#r{position:absolute;left:50%;top:430px;width:120px;margin-left:-60px;height:5px;background:var(--red);transform-origin:center}
#t{position:absolute;left:120px;right:120px;top:470px;text-align:center;font-family:Oswald;font-weight:700;font-size:118px;line-height:1.05;text-transform:uppercase}
#t span{display:inline-block}"""
    words = "".join(f'<span class="w">{w}&nbsp;</span>' for w in name.split())
    body = (f'<div id="k" class="clip" data-start="0" data-duration="{dur}" data-track-index="2">{kicker.upper()}</div>'
            f'<div id="r" class="clip" data-start="0" data-duration="{dur}" data-track-index="3"></div>'
            f'<div id="t" class="clip" data-start="0" data-duration="{dur}" data-track-index="4">{words}</div>')
    if cage:   # recurring motif: the cage behind the chapter card, brighter as the bank gets closer to release
        body = (f'<video id="cg" class="clip" src="cage.mp4" muted data-start="0" data-duration="{dur}" data-track-index="1" '
                f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:{cage:.2f}"></video>'
                f'<div id="sc" class="clip" data-start="0" data-duration="{dur}" data-track-index="7" style="position:absolute;inset:0;'
                f'background:radial-gradient(ellipse 1000px 400px at 50% 47%,rgba(5,5,5,.96) 0 60%,transparent 100%)"></div>' + body)
    js = """tl.fromTo("#k",{opacity:0,letterSpacing:"1.1em"},{opacity:1,letterSpacing:".5em",duration:1.1,ease:"power3.out"},0.1)
.fromTo("#r",{scaleX:0},{scaleX:1,duration:.5,ease:"power4.out"},0.45)
.fromTo("#t .w",{opacity:0,y:50,filter:"blur(12px)"},{opacity:1,y:0,filter:"blur(0px)",duration:.6,stagger:.09,ease:"power3.out"},0.6)
.to("#t",{scale:1.03,duration:6,ease:"none"},0.6);"""
    if cage:
        js += 'tl.fromTo("#cg",{scale:1.0},{scale:1.1,duration:%d,ease:"none"},0);' % dur
    return page(dur, css, body, js)


def exits(dur=24):
    """Who got out of the RBI's cage, and when: other weak banks leave, Central Bank of India is last (scene 42)."""
    css = """#h{position:absolute;left:140px;top:110px;font-family:Oswald;font-weight:700;font-size:56px}
#ln{position:absolute;left:180px;right:180px;top:560px;height:4px;background:#5a544c;transform-origin:left}
.yr{position:absolute;top:590px;font-family:Oswald;font-size:30px;color:#9c958a;width:120px;margin-left:-60px;text-align:center}
.ev{position:absolute;width:420px;margin-left:-210px;text-align:center;font-family:Oswald;font-size:34px}
.dot{position:absolute;top:548px;width:28px;height:28px;margin-left:-14px;border-radius:50%}
#n{position:absolute;left:140px;bottom:70px;font-size:22px;color:#9c958a}"""
    x = lambda yr: 180 + (yr - 2017) / 5.6 * 1560
    ev = [(2017.45, "June 2017: into the cage", "#C8102E", 380), (2021.7, "Sept 2021: Indian Overseas Bank and UCO Bank let out", "#b8aa96", 380),
          (2022.72, "Sept 2022: Central Bank of India, last one out", "#2f9e6b", 660)]
    parts = [f'<div id="h" class="clip" data-start="0" data-duration="{dur}" data-track-index="2">Getting out of the cage</div>',
             f'<div id="ln" class="clip" data-start="0" data-duration="{dur}" data-track-index="3"></div>',
             f'<div id="n" class="clip" data-start="0" data-duration="{dur}" data-track-index="2">RBI Prompt Corrective Action. Source: RBI press releases</div>']
    js = ['tl.fromTo("#h",{opacity:0,x:-30},{opacity:1,x:0,duration:.7,ease:"power3.out"},0.1)'
          '.fromTo("#ln",{scaleX:0},{scaleX:1,duration:1.4,ease:"power2.out"},0.4);']
    for k, yr in enumerate(range(2017, 2023)):
        parts.append(f'<div id="y{k}" class="yr clip" data-start="0" data-duration="{dur}" data-track-index="4" style="left:{x(yr):.0f}px">{yr}</div>')
        js.append(f'tl.fromTo("#y{k}",{{opacity:0}},{{opacity:1,duration:.3}},{0.5 + k * 0.2:.2f});')
    for k, (yr, txt, col, top) in enumerate(ev):
        t0 = 1.8 + k * 1.6
        parts.append(f'<div id="d{k}" class="dot clip" data-start="0" data-duration="{dur}" data-track-index="5" style="left:{x(yr):.0f}px;background:{col}"></div>')
        parts.append(f'<div id="e{k}" class="ev clip" data-start="0" data-duration="{dur}" data-track-index="6" style="left:{min(1560, max(360, x(yr))):.0f}px;top:{top}px;color:{col}">{txt}</div>')
        js.append(f'tl.fromTo("#d{k}",{{scale:0}},{{scale:1,duration:.4,ease:"back.out(2)"}},{t0:.2f})'
                  f'.fromTo("#e{k}",{{opacity:0,y:15}},{{opacity:1,y:0,duration:.5}},{t0 + 0.2:.2f});')
    return page(dur, css, "\n".join(parts), "\n".join(js))


def chart(head, labels, values, unit, note, dur=26, horizontal=False):
    vals = [float(v) for v in values]
    css = """#h{position:absolute;left:140px;top:110px;font-family:Oswald;font-weight:700;font-size:56px}
#n{position:absolute;left:140px;bottom:70px;font-size:22px;color:var(--muted)}
.bar{position:absolute;border-radius:3px}
.lab{position:absolute;font-family:Oswald;font-size:28px;color:#cfc8bc;text-align:center}
.val{position:absolute;font-family:Oswald;font-weight:700;font-size:30px;text-align:center}
#zero{position:absolute;left:140px;right:140px;height:2px;background:#5a544c}"""
    parts = [f'<div id="h" class="clip" data-start="0" data-duration="{dur}" data-track-index="2">{head}</div>',
             f'<div id="n" class="clip" data-start="0" data-duration="{dur}" data-track-index="2">{note}</div>']
    js = ['tl.fromTo("#h",{opacity:0,x:-30},{opacity:1,x:0,duration:.7,ease:"power3.out"},0.1);',
          'tl.fromTo("#n",{opacity:0},{opacity:1,duration:.8},1.0);']
    if not horizontal:   # profit bars around a zero line: gains green, losses red, one after another like a year-by-year reveal
        top, bot = 250, 900; mx, mn = max(vals + [0]), min(vals + [0]); span = mx - mn
        zy = top + (mx / span) * (bot - top); n = len(vals); slot = 1640 / n; w = slot * 0.62
        parts.append(f'<div id="zero" class="clip" data-start="0" data-duration="{dur}" data-track-index="3" style="top:{zy:.0f}px"></div>')
        js.append('tl.fromTo("#zero",{scaleX:0,transformOrigin:"left"},{scaleX:1,duration:.8,ease:"power2.out"},0.4);')
        for k, (lb, v) in enumerate(zip(labels, vals)):
            x = 140 + k * slot + (slot - w) / 2; hgt = abs(v) / span * (bot - top); col = "var(--green)" if v >= 0 else "var(--red)"
            y = zy - hgt if v >= 0 else zy; org = "bottom" if v >= 0 else "top"; t0 = 1.0 + k * 0.42
            parts.append(f'<div id="b{k}" class="bar clip" data-start="0" data-duration="{dur}" data-track-index="4" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{hgt:.0f}px;background:{col}"></div>')
            ly = zy + 14 if v >= 0 else zy - 44
            parts.append(f'<div id="l{k}" class="lab clip" data-start="0" data-duration="{dur}" data-track-index="5" style="left:{x - 20:.0f}px;width:{w + 40:.0f}px;top:{ly:.0f}px">{lb}</div>')
            vy = y - 44 if v >= 0 else y + hgt + 8
            parts.append(f'<div id="v{k}" class="val clip" data-start="0" data-duration="{dur}" data-track-index="6" style="left:{x - 40:.0f}px;width:{w + 80:.0f}px;top:{vy:.0f}px;color:{col}">{int(v):,}</div>')
            js.append(f'tl.fromTo("#b{k}",{{scaleY:0,transformOrigin:"{org}"}},{{scaleY:1,duration:.55,ease:"power3.out"}},{t0:.2f})'
                      f'.fromTo("#l{k}",{{opacity:0}},{{opacity:1,duration:.3}},{t0:.2f})'
                      f'.fromTo("#v{k}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:.35}},{t0 + 0.35:.2f});')
    else:                # ranked horizontal bars: biggest first, each sliding out to its length
        mx = max(vals); n = len(vals); rowh = 640 / n
        for k, (lb, v) in enumerate(zip(labels, vals)):
            y = 240 + k * rowh; wd = v / mx * 1150; t0 = 1.0 + k * 0.45; col = "var(--red)" if k == 0 else "#b8aa96"
            parts.append(f'<div id="l{k}" class="lab clip" data-start="0" data-duration="{dur}" data-track-index="5" style="left:140px;width:300px;text-align:right;top:{y + rowh * 0.18:.0f}px">{lb}</div>')
            parts.append(f'<div id="b{k}" class="bar clip" data-start="0" data-duration="{dur}" data-track-index="4" style="left:470px;top:{y + rowh * 0.12:.0f}px;width:{wd:.0f}px;height:{rowh * 0.66:.0f}px;background:{col}"></div>')
            parts.append(f'<div id="v{k}" class="val clip" data-start="0" data-duration="{dur}" data-track-index="6" style="left:{480 + wd:.0f}px;text-align:left;width:220px;top:{y + rowh * 0.16:.0f}px">{int(v):,}</div>')
            js.append(f'tl.fromTo("#b{k}",{{scaleX:0,transformOrigin:"left"}},{{scaleX:1,duration:.7,ease:"power3.out"}},{t0:.2f})'
                      f'.fromTo("#l{k}",{{opacity:0,x:-15}},{{opacity:1,x:0,duration:.35}},{t0:.2f})'
                      f'.fromTo("#v{k}",{{opacity:0}},{{opacity:1,duration:.35}},{t0 + 0.5:.2f});')
    return page(dur, css, "\n".join(parts), "\n".join(js))


def intro(name, sub, dur=7):
    """Branded intro: FINANCEHUBW wordmark reveal, then the film's title."""
    css = """#wm{position:absolute;left:0;right:0;top:300px;text-align:center;font-family:Oswald;font-weight:700;font-size:64px;letter-spacing:.42em;color:#F4EFE6}
#ln{position:absolute;left:50%;top:400px;width:520px;margin-left:-260px;height:4px;background:var(--red);transform-origin:center}
#pr{position:absolute;left:0;right:0;top:425px;text-align:center;font-family:Oswald;font-size:26px;letter-spacing:.6em;color:var(--muted)}
#t{position:absolute;left:100px;right:100px;top:520px;text-align:center;font-family:Oswald;font-weight:700;font-size:120px;line-height:1.02;text-transform:uppercase}
#s{position:absolute;left:0;right:0;top:810px;text-align:center;font-family:Inter;font-weight:600;font-size:40px;color:#d8cfc2}"""
    body = "".join(f'<div id="{k}" class="clip" data-start="0" data-duration="{dur}" data-track-index="{n}">{v}</div>' for n, (k, v) in
                   enumerate([("wm", "FINANCEHUBW"), ("ln", ""), ("pr", "A DOCUMENTARY"), ("t", name), ("s", sub)], 2))
    js = """tl.fromTo("#wm",{opacity:0,letterSpacing:"1.2em",filter:"blur(10px)"},{opacity:1,letterSpacing:".42em",filter:"blur(0px)",duration:1.2,ease:"power3.out"},0.1)
.fromTo("#ln",{scaleX:0},{scaleX:1,duration:.6,ease:"power4.out"},0.9)
.fromTo("#pr",{opacity:0},{opacity:1,duration:.6},1.2)
.fromTo("#t",{opacity:0,y:40,filter:"blur(14px)"},{opacity:1,y:0,filter:"blur(0px)",duration:.8,ease:"power3.out"},1.9)
.fromTo("#s",{opacity:0,y:20},{opacity:1,y:0,duration:.6},2.5)
.to("#t",{scale:1.04,duration:4.5,ease:"none"},1.9);"""
    return page(dur, css, body, js)


def outro(dur=22):
    """End screen: room for YouTube's end-screen elements (next video left, subscribe right) + sources line."""
    css = """#h{position:absolute;left:0;right:0;top:120px;text-align:center;font-family:Oswald;font-weight:700;font-size:62px;letter-spacing:.06em}
.box{position:absolute;top:330px;height:420px;border:3px solid rgba(244,239,230,.35);border-radius:10px}
#v{left:180px;width:747px}#c{right:260px;width:420px;border-radius:50%}
.lab{position:absolute;top:780px;font-family:Oswald;font-size:30px;letter-spacing:.3em;color:#cfc8bc;text-align:center}
#lv{left:180px;width:747px}#lc{right:260px;width:420px}
#src{position:absolute;left:0;right:0;bottom:90px;text-align:center;font-family:Inter;font-size:28px;color:#9c958a}"""
    body = "".join(f'<div id="{k}" class="{c} clip" data-start="0" data-duration="{dur}" data-track-index="{n}">{v}</div>' for n, (k, c, v) in
                   enumerate([("h", "", "WHO IS THIS BANK REALLY PROTECTING?"), ("v", "box", ""), ("c", "box", ""),
                              ("lv", "lab", "WATCH NEXT"), ("lc", "lab", "SUBSCRIBE"),
                              ("src", "", "Every source is in the description · FinanceHubW")], 2))
    js = """tl.fromTo("#h",{opacity:0,y:-20},{opacity:1,y:0,duration:.8,ease:"power3.out"},0.2)
.fromTo(".box",{opacity:0,scale:.92},{opacity:1,scale:1,duration:.7,stagger:.15,ease:"back.out(1.6)"},0.7)
.fromTo(".lab",{opacity:0},{opacity:1,duration:.5,stagger:.15},1.1)
.fromTo("#src",{opacity:0},{opacity:1,duration:.8},1.6);"""
    return page(dur, css, body, js)


HERE_CHARTS = Path(__file__).resolve().parents[1] / "cboi" / "charts"


def still(img, dur=14):
    """A finished still (e.g. the sourced profit chart) with a slow push-in, so it never sits static."""
    css = "#s{position:absolute;inset:0;width:1920px;height:1080px;object-fit:contain;background:#EFE7D4}.bg{background:#EFE7D4}.grain{display:none}"
    body = f'<img id="s" class="clip" src="{img}" data-start="0" data-duration="{dur}" data-track-index="2"/>'
    js = 'tl.fromTo("#s",{opacity:0},{opacity:1,duration:.6},0).fromTo("#s",{scale:0.95},{scale:1.0,duration:%d,ease:"none"},0);' % dur
    return page(dur, css, body, js)


def jobs():
    for i, (spec, _n) in enumerate(SCENES):
        a = spec.split("|")
        if a[0] == "title":
            if a[1].lower().startswith("chapter"):
                ch = int(a[1].split()[1])
                yield i, title(a[1], a[2], cage={5: .35, 6: .4, 7: .6}.get(ch, 0.0))
            else:
                yield i, intro(a[1], a[2] if len(a) > 2 else "")
        elif a[0] == "chart" and "waterfall" in a[1] and (HERE_CHARTS / "waterfall.png").exists():
            yield i, still("waterfall.png", 16)
        elif a[0] == "chart" and "net profit" in a[1] and (HERE_CHARTS / "profit.png").exists():
            yield i, still("profit.png")
        elif a[0] == "chart":
            yield i, chart(a[1], a[2].split(","), a[3].split(","), a[4] if len(a) > 4 else "", a[5] if len(a) > 5 else "",
                           horizontal="Largest dues" in spec)
        elif spec.startswith("card|Other banks escape"):
            yield i, exits()
        elif i == len(SCENES) - 1:
            yield i, outro()


def main(only=None):
    WORK.mkdir(parents=True, exist_ok=True)
    proj = WORK / "proj"
    if not proj.exists():
        subprocess.run(["npx", "-y", "hyperframes@latest", "init", str(proj), "--non-interactive", "--skip-skills"], check=True)
    cage = os.environ.get("CAGE_CLIP")
    if cage:
        shutil.copy(cage, proj / "cage.mp4")
    for png in HERE_CHARTS.glob("*.png"):
        shutil.copy(png, proj / png.name)
    for i, html in jobs():
        if only and i not in only:
            continue
        (proj / "index.html").write_text(html, encoding="utf-8")
        out = OUT / f"scene_{i:02d}.mp4"
        subprocess.run(["npx", "hyperframes", "render", "-o", str(out)], cwd=proj, check=True)
        print("plate", out.name, flush=True)


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or None)
