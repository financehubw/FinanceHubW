"""Waterfall: cumulative net profit/(loss) FY15-FY26 - the picture behind 'The profit came back. The loss did not.'"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
FAM = ["Liberation Sans Narrow", "DejaVu Sans"]
B = fm.FontProperties(family=FAM, weight="bold"); N = fm.FontProperties(family=FAM)
PAPER, INK, RED, GREEN, MUTED = "#EFE7D4", "#1E1D1B", "#A5111D", "#2F6A41", "#7C7466"
Y = ["FY15","FY16","FY17","FY18","FY19","FY20","FY21","FY22","FY23","FY24","FY25","FY26"]
V = [606,-1418,-2439,-5105,-5641,-1121,-888,1045,1582,2549,3785,4369]
RS = "₹"
fig = plt.figure(figsize=(16, 9), dpi=150); fig.patch.set_facecolor(PAPER)
ax = fig.add_axes([0.075, 0.17, 0.895, 0.66]); ax.set_facecolor(PAPER)
fig.patches.append(plt.Rectangle((0, .945), 1, .012, transform=fig.transFigure, facecolor=RED))
fig.text(.022, .963, "FINANCEHUBW  ·  CASE FILE 08  ·  CENTRAL BANK OF INDIA", fontproperties=B, fontsize=11, color=RED, va="center")
fig.text(.022, .905, "THE PROFIT CAME BACK. THE LOSS DID NOT.", fontproperties=B, fontsize=33, color=INK, va="center")
fig.text(.022, .862, f"Running total of net profit / (loss) since FY15  ·  {RS} crore, standalone, as reported", fontproperties=N, fontsize=14, color=MUTED, va="center")
run = 0; tops = []
for i, v in enumerate(V):
    lo, hi = sorted((run, run + v))
    ax.bar(i, hi - lo, bottom=lo, width=.62, color=GREEN if v > 0 else RED, zorder=3, linewidth=0)
    if i < len(V) - 1: ax.plot([i + .31, i + .69], [run + v] * 2, color=MUTED, lw=1, zorder=2)
    lab = f"+{v:,}" if v > 0 else f"({-v:,})"
    ax.text(i, (hi + 250) if v > 0 else (lo - 250), lab, fontproperties=B, fontsize=13, color=GREEN if v > 0 else RED,
            ha="center", va="bottom" if v > 0 else "top", zorder=6)
    run += v; tops.append(run)
low = min(tops)
ax.axhline(low, color=MUTED, lw=1, ls=(0, (4, 4)), zorder=1)
ax.text(.0, low - 650, f"Deepest point, FY21: ({-low:,})", fontproperties=N, fontsize=12, color=MUTED, va="top")
ax.annotate("", xy=(11.62, run), xytext=(11.62, 0), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.6))
ax.text(11.45, -1250, f"Still ({-run:,})\nbelow where it started", fontproperties=B, fontsize=14, color=INK, ha="right", va="center")
ax.axhline(0, color=INK, lw=1.6, zorder=4)
ax.set_xlim(-.6, 12.1); ax.set_ylim(low - 2000, 2600); ax.set_yticks([])
ax.set_xticks(range(12)); ax.set_xticklabels(Y, fontproperties=B, fontsize=13, color=INK)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(axis="x", length=0, pad=8)
fig.text(.022, .085, "SOURCE  Central Bank of India results via Screener  ·  Business Standard / PTI (FY16, FY17)", fontproperties=B, fontsize=10.5, color=MUTED, va="center")
fig.text(.022, .05, "Running total of reported annual results only. It excludes the government's capital infusions, which never show up as profit.", fontproperties=N, fontsize=10.5, color=MUTED, va="center")
fig.savefig("longform/cboi/charts/waterfall.png", facecolor=PAPER)
print("ok", run, low)
