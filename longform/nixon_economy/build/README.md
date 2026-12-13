# Nixon documentary: local build (free tools only)

Primary Nixon long video: **"The Night Nixon Broke the Dollar (1971)"**, about 25.5 min. It replaces the separate 16-min cut.

## One-time setup (free)
```
pip install bpy kokoro-onnx soundfile pillow numpy
mkdir -p ~/.cache/kokoro && cd ~/.cache/kokoro
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```
ffmpeg is required.

## Build order
| Step | Command | Output (in `out/`, git-ignored except thumbs) |
|---|---|---|
| 1 Script checks | `python ../production/tools/build.py` | storyboard, chapters, CHECKS: PASS |
| 2 Scratch narration | `python vo.py` | `vo/narration.wav`, `vo/timings.json`, `vo/captions.srt` |
| 3 3D clips | `python scenes3d.py all` (preview: `<clip> 150 10 33`; final: `<clip> 200 64 100`) | `3d/*.mp4` |
| 4 Thumbnails | `python thumbnails.py` | `thumbs/*.png` |
| 5 Assembly | `python assemble.py` | `shots/`, `edl.csv`, `master/nixon_master_final.mp4` + `.srt` (`--name=` to change; the preserved `nixon_master*.mp4` names are refused) |

- **Archive footage:** drop public-domain clips into `footage/<asset_id>/`, log them in `footage/credits.csv`, delete `out/shots/`, and re-run step 5. Until then, archive shots are labeled placeholder slates.
- **Final voice (needs approval: ElevenLabs credits):** record "Brian" per sentence using the `sentences[].id` and text in `out/vo/timings.json`. Then swap the engine in `vo.py` (one function, `_say`) and re-run steps 2 and 5. Timings, captions and the edit follow automatically.
- **Data:** `data/series.json` holds the chart values. Rows marked `verified: false` must be re-pulled from FRED/BLS/LBMA before the final render. Values on screen must match exactly (style-bible §4).
