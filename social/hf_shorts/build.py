"""HyperFrames Shorts (India "money truth" format): energetic voice, word-timed pop captions, big animated beats.

    python3 social/hf_shorts/build.py <short_id> <voice.mp3> <out.mp4>
Word timing: speech is found between silences (ffmpeg silencedetect) and words are spread over speech time by length,
so captions follow the voice without a speech-to-text model. Fonts are bundled from motion/fonts (no web fonts)."""
import json, re, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
SPECS = json.loads((Path(__file__).parent / "shorts.json").read_text(encoding="utf-8"))


def speech_spans(mp3):
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3]))
    log = subprocess.run(["ffmpeg", "-nostats", "-i", mp3, "-af", "silencedetect=n=-38dB:d=0.22", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    ev = [(m.group(1), float(m.group(2))) for m in re.finditer(r"silence_(start|end): ([0-9.]+)", log)]
    spans, cur = [], 0.0
    for kind, t in ev:
        if kind == "start":
            if t - cur > 0.05: spans.append((cur, t))
        else:
            cur = t
    if dur - cur > 0.1: spans.append((cur, dur))
    return spans, dur


def word_times(text, spans):
    words = text.split(); weights = [len(w) + 1.5 for w in words]; tot = sum(weights)
    speech = sum(b - a for a, b in spans); out, acc = [], 0.0
    def at(x):  # x seconds into speech -> clock time
        for a, b in spans:
            if x <= b - a: return a + x
            x -= b - a
        return spans[-1][1]
    for w, wt in zip(words, weights):
        d = wt / tot * speech; out.append((w, at(acc), d)); acc += d
    return out


def build(sid, mp3, out):
    spec = SPECS[sid]; spans, dur = speech_spans(mp3); wt = word_times(spec["say"], spans)
    keys = {k.lower() for k in spec.get("gold", [])}
    work = Path("/tmp/hfshort_" + sid)
    if not work.exists():
        subprocess.run(["npx", "-y", "hyperframes@latest", "init", str(work), "--non-interactive", "--skip-skills"], check=True)
    shutil.copy(mp3, work / "voice.mp3")
    for f in (ROOT / "motion" / "fonts").glob("*.ttf"): shutil.copy(f, work / f.name)
    # 3D story shots (longform/blender/hero.py renders, `broll3d` release) behind each beat, cropped to 9:16
    import os
    tok = os.environ.get("GH_TOKEN") or subprocess.check_output(["git", "-C", str(ROOT), "config", "--get", "remote.origin.url"], text=True).split(":")[2].split("@")[0]
    rel = json.loads(subprocess.check_output(["curl", "-s", "-H", f"Authorization: Bearer {tok}",
                                              "https://api.github.com/repos/financehubw/FinanceHubW/releases/tags/broll3d"]))
    ids = {a["name"]: a["id"] for a in rel["assets"]}
    for b in spec["beats"]:
        if b.get("bg") and not (work / f"{b['bg']}.mp4").exists():
            raw = work / f"raw_{b['bg']}.mp4"
            subprocess.run(["curl", "-sL", "-H", f"Authorization: Bearer {tok}", "-H", "Accept: application/octet-stream", "-o", str(raw),
                            f"https://api.github.com/repos/financehubw/FinanceHubW/releases/assets/{ids['hero_' + b['bg'] + '_0.mp4']}"], check=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-vf", "scale=-2:1920,crop=1080:1920,eq=brightness=0.04:saturation=1.15",
                            "-an", "-c:v", "libx264", "-crf", "18", str(work / f"{b['bg']}.mp4")], check=True)
    caps, js = [], []
    for g in range(0, len(wt), 3):
        grp = wt[g:g + 3]; t0 = grp[0][1]; t1 = (wt[g + 3][1] if g + 3 < len(wt) else dur) - 0.02
        inner = "".join(f'<span class="w{" k" if re.sub(r"[^a-z0-9₹]", "", w.lower()) in keys else ""}">{w.upper()}</span> '
                        for w, _, _ in grp)
        caps.append(f'<div id="c{g}" class="cap clip" data-start="{t0:.2f}" data-duration="{max(0.2, t1 - t0):.2f}" data-track-index="6">{inner}</div>')
        for j, (_, tw, _) in enumerate(grp):
            js.append(f'tl.fromTo("#c{g} .w:nth-child({j + 1})",{{opacity:0,y:40,scale:.7}},{{opacity:1,y:0,scale:1,duration:.18,ease:"back.out(3)"}},{tw:.2f});')
    beats, hits = [], []
    for k, b in enumerate(spec["beats"]):   # big visual beat, triggered when its cue word is spoken
        norm = lambda x: re.sub(r"[^a-z0-9₹]", "", x.lower())
        idx = next((i for i, (w, _, _) in enumerate(wt) if norm(w) == norm(b["cue"])), 0)
        t0 = 0.0 if k == 0 else wt[idx][1]   # hook on frame 1
        nxt = spec["beats"][k + 1]["cue"].lower() if k + 1 < len(spec["beats"]) else None
        t1 = next((tw for i, (w, tw, _) in enumerate(wt) if i > idx and nxt and norm(w) == norm(nxt)), dur)
        if b.get("style") in ("alert", "gold"):
            hits.append(t0)
        if b.get("bg"):
            beats.append(f'<video id="v{k}" class="bgv clip" src="{b["bg"]}.mp4" muted data-start="{t0:.2f}" data-duration="{max(0.4, t1 - t0):.2f}" data-track-index="2"></video>')
            js.append(f'tl.fromTo("#v{k}",{{opacity:0,scale:1.12}},{{opacity:1,scale:1,duration:.35,ease:"power2.out"}},{t0:.2f});')
        beats.append(f'<div id="b{k}" class="beat clip {b.get("style", "")}" data-start="{t0:.2f}" data-duration="{max(0.4, t1 - t0):.2f}" data-track-index="4">'
                     f'<div class="big">{b["big"]}</div><div class="sub">{b.get("sub", "")}</div></div>')
        js.append(f'tl.fromTo("#b{k} .big",{{opacity:0,scale:1.5,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.3,ease:"power4.out"}},{t0:.2f})'
                  f'.fromTo("#b{k} .sub",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.3}},{t0 + 0.2:.2f})'
                  f'.fromTo("#b{k}",{{y:0}},{{y:-30,duration:{max(0.4, t1 - t0):.2f},ease:"none"}},{t0:.2f});')
        if b.get("count"):
            a, z = b["count"]
            js.append(f'(()=>{{const c={{v:{a}}};tl.to(c,{{v:{z},duration:1.2,ease:"power2.out",onUpdate:()=>{{document.querySelector("#b{k} .big").textContent="{b.get("pre", "")}"+Math.round(c.v).toLocaleString("en-IN")+"{b.get("suf", "")}"}}}},{t0 + 0.1:.2f})}})();')
    html = f"""<!doctype html><html><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>
@font-face{{font-family:Fr;src:url(fraunces-latin-900-normal.ttf)}}@font-face{{font-family:Ar;font-weight:800;src:url(archivo-latin-800-normal.ttf)}}@font-face{{font-family:Ar;font-weight:600;src:url(archivo-latin-600-normal.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#0b0907}}
#root{{position:relative;width:100%;height:100%;color:#fff;font-family:Ar}}
.bg{{position:absolute;inset:-200px;background:radial-gradient(circle at 30% 30%,{spec.get("glow", "#5a1610")} 0%,#140c08 35%,#070605 70%)}}
.bgv{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.6) 0%,rgba(0,0,0,.45) 25%,rgba(0,0,0,.45) 55%,rgba(0,0,0,.88) 78%)}}
.grid{{position:absolute;inset:0;opacity:.08;background-image:linear-gradient(#fff 1px,transparent 1px),linear-gradient(90deg,#fff 1px,transparent 1px);background-size:90px 90px}}
.tag{{position:absolute;left:60px;top:80px;font-weight:800;font-size:30px;letter-spacing:.16em;color:#E9E1D2}}
.topic{{position:absolute;right:60px;top:74px;background:#F2B233;color:#181614;font-weight:800;font-size:28px;letter-spacing:.12em;padding:8px 18px}}
.beat{{position:absolute;left:60px;right:60px;top:560px;text-align:center}}
.big{{font-family:Fr;font-size:200px;line-height:1;text-shadow:0 14px 60px rgba(0,0,0,.6)}}
.sub{{display:inline-block;margin-top:34px;font-weight:600;font-size:52px;color:#F2B233;background:rgba(0,0,0,.62);padding:6px 22px;border-radius:6px}} .sub:empty{{display:none}}
.quote .big{{font-size:96px;line-height:1.1;font-style:italic}} .quote .sub{{font-size:38px;color:#E9E1D2}} .alert .big{{color:#ff4b3e}} .gold .big{{color:#F2B233}} .small .big{{font-size:130px}}
.cap{{position:absolute;left:50px;right:50px;top:1300px;text-align:center;font-weight:800;font-size:92px;line-height:1.08;text-shadow:0 6px 30px rgba(0,0,0,.9)}}
.cap .w{{display:inline-block}} .cap .k{{color:#F2B233}}
.bar{{position:absolute;left:0;bottom:0;height:12px;width:100%;background:#F2B233;transform-origin:left}}
.src{{position:absolute;left:60px;right:60px;bottom:60px;font-weight:600;font-size:24px;color:#9b938a}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
<div class="bg clip" data-start="0" data-duration="{dur:.2f}" data-track-index="0"></div>
<div class="grid clip" data-start="0" data-duration="{dur:.2f}" data-track-index="1"></div>
<div class="shade clip" data-start="0" data-duration="{dur:.2f}" data-track-index="3"></div>
<audio class="clip" src="voice.mp3" data-start="0" data-duration="{dur:.2f}" data-track-index="9"></audio>
<div class="tag clip" data-start="0" data-duration="{dur:.2f}" data-track-index="3">FINANCEHUBW</div>
<div class="topic clip" data-start="0" data-duration="{dur:.2f}" data-track-index="3">{spec["topic"]}</div>
{"".join(beats)}{"".join(caps)}
<div class="src clip" data-start="0" data-duration="{dur:.2f}" data-track-index="7">Source: {spec["source"]}</div>
<div class="bar clip" data-start="0" data-duration="{dur:.2f}" data-track-index="8"></div>
</div><script>const tl=gsap.timeline({{paused:true}});
tl.fromTo(".bg",{{x:0,y:0,scale:1}},{{x:-80,y:60,scale:1.15,duration:{dur:.2f},ease:"none"}},0);
tl.fromTo(".bar",{{scaleX:0}},{{scaleX:1,duration:{dur:.2f},ease:"none"}},0);
{chr(10).join(js)}
window.__timelines["main"]=tl;tl.seek(0);</script></body></html>"""
    (work / "index.html").write_text(html, encoding="utf-8")
    raw = work / "render.mp4"
    subprocess.run(["npx", "hyperframes", "render", "-o", str(raw)], cwd=work, check=True)
    # dark tense pulse under the voice (social/daily_short.py music), sub hits on the big beats, ducked under speech
    sys.path.insert(0, str(ROOT / "social"))
    from daily_short import music
    music(dur, work / "bed.wav", hits=hits)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-i", str(work / "bed.wav"), "-filter_complex",
                    "[1:a]volume=0.32[b];[b][0:a]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=350[bd];"
                    "[0:a][bd]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(Path(out).resolve())], check=True)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[3])
