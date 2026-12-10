import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

# Liberation Sans Narrow has no U+20B9 (rupee); matplotlib's font-family fallback
# renders the missing glyph from DejaVu Sans while keeping the condensed face.
FAM = ["Liberation Sans Narrow", "DejaVu Sans"]
BOLD = fm.FontProperties(family=FAM, weight="bold")
REG  = fm.FontProperties(family=FAM, weight="normal")

PAPER="#EFE7D4"; INK="#1E1D1B"; RED="#A5111D"; GREEN="#2F6A41"; MUTED="#7C7466"
YEARS=["FY15","FY16","FY17","FY18","FY19","FY20","FY21","FY22","FY23","FY24","FY25","FY26"]
VALS=[606,-1418,-2439,-5105,-5641,-1121,-888,1045,1582,2549,3785,4369]
X=np.arange(len(YEARS))
RS="\u20b9"

def money(v):
    s=f"{abs(v):,}"
    return f"({s})" if v<0 else s

def render(path,w,h,compact=False):
    k=w/16.0
    fig=plt.figure(figsize=(w,h),dpi=150); fig.patch.set_facecolor(PAPER)
    ax=fig.add_axes([0.13,0.27,0.80,0.54] if compact else [0.075,0.215,0.895,0.635])
    ax.set_facecolor(PAPER); ax.set_aspect("auto")
    rng=np.random.default_rng(7)
    ax.imshow(rng.normal(0,1,(300,600)),extent=[-0.6,11.6,-7600,5700],aspect="auto",
              cmap="gray",alpha=0.035,zorder=0,interpolation="bilinear")

    fig.patches.append(plt.Rectangle((0,0.945),1,0.012,transform=fig.transFigure,
                                     facecolor=RED,edgecolor="none",zorder=5))
    fig.text(0.022,0.963,"FINANCEHUBW  \u00b7  CASE FILE 04  \u00b7  CENTRAL BANK OF INDIA",
             fontproperties=BOLD, fontsize=11*k, color=RED, va="center")
    fig.text(0.978,0.963,"A DOCUMENTARY", fontproperties=BOLD, fontsize=11*k, color=MUTED, va="center", ha="right")
    fig.text(0.022,0.905,"THE PROFIT THAT CAME BACK", fontproperties=BOLD, fontsize=33*k, color=INK, va="center")
    fig.text(0.022,0.862,f"Central Bank of India  \u00b7  net profit / (loss), FY15-FY26  \u00b7  {RS} crore, standalone, as reported",
             fontproperties=REG, fontsize=14*k, color=MUTED, va="center")

    ax.axvspan(2.5, 8.45, color="#000000", alpha=0.045, zorder=1)
    ax.text(5.5, 5400, "RBI PROMPT CORRECTIVE ACTION  \u00b7  Jun 2017 \u2192 lifted 20 Sep 2022",
            fontproperties=BOLD, fontsize=11.5*k, color=MUTED, ha="center", va="center", zorder=6)

    for i,v in enumerate(VALS):
        ax.bar(i,v,width=0.62,color=(GREEN if v>0 else RED),zorder=3,linewidth=0)
    for i,v in enumerate(VALS):
        if v>0:
            ax.text(i,v+170,money(v),fontproperties=BOLD,fontsize=13*k,color=GREEN,ha="center",va="bottom",zorder=6)
        else:
            ax.text(i,v-170,money(v),fontproperties=BOLD,fontsize=13*k,color=RED,ha="center",va="top",zorder=6)

    ax.plot([4],[-6430],marker="v",markersize=9,markerfacecolor="none",markeredgecolor=INK,
            markeredgewidth=1.6,zorder=7)
    ax.annotate("RBI divergence, Nov 2019:\nloss: reported (5,641) \u2192 after RBI review (6,430)",
                xy=(4,-6430),xytext=(6.35,-5950),fontproperties=REG,fontsize=11*k,color=INK,
                ha="center",va="center",zorder=7,arrowprops=dict(arrowstyle="-",color=INK,lw=1.1))

    ax.plot([1,6],[-6900,-6900],color=INK,lw=1.4,zorder=6)
    ax.plot([1,1],[-6900,-6720],color=INK,lw=1.4,zorder=6)
    ax.plot([6,6],[-6900,-6720],color=INK,lw=1.4,zorder=6)
    ax.text(3.5,-7180,"6 CONSECUTIVE LOSS YEARS  (FY16-FY21)",fontproperties=BOLD,fontsize=11.5*k,
            color=INK,ha="center",va="center",zorder=6)

    ax.plot([7,11],[5050,5050],color=GREEN,lw=1.4,zorder=6)
    ax.plot([7,7],[5050,4870],color=GREEN,lw=1.4,zorder=6)
    ax.plot([11,11],[5050,4870],color=GREEN,lw=1.4,zorder=6)
    ax.text(9.0,5330,"5 CONSECUTIVE PROFITABLE YEARS",fontproperties=BOLD,fontsize=11.5*k,
            color=GREEN,ha="center",va="center",zorder=6)

    ax.axhline(0,color=INK,lw=1.6,zorder=4)
    ax.set_ylim(-7600,5700); ax.set_xlim(-0.6,11.6)
    ax.set_yticks([]); ax.set_xticks(X)
    ax.set_xticklabels(YEARS,fontproperties=BOLD,fontsize=13*k,color=INK)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(axis="x",length=0,pad=8)

    fig.text(0.022,0.105,"SOURCE  Central Bank of India audited annual results & analyst presentations  \u00b7  Business Standard  \u00b7  RBI  \u00b7  PIB",
             fontproperties=BOLD,fontsize=10.5*k,color=MUTED,va="center")
    fig.text(0.022,0.068,f"FY26 profit includes a one-time deferred-tax benefit of {RS}632 crore.  FY19 divergence disclosed 19 Nov 2019.",
             fontproperties=REG,fontsize=10.5*k,color=MUTED,va="center")
    fig.text(0.022,0.031,"FY15 606  \u00b7  FY16 (1,418)  \u00b7  FY17 (2,439)  \u00b7  FY18 (5,105)  \u00b7  FY19 (5,641)  \u00b7  FY20 (1,121)  \u00b7  FY21 (888)  \u00b7  FY22 1,045  \u00b7  FY23 1,582  \u00b7  FY24 2,549  \u00b7  FY25 3,785  \u00b7  FY26 4,369",
             fontproperties=REG,fontsize=9.5*k,color="#9A9282",va="center")

    fig.savefig(path,facecolor=PAPER)
    plt.close(fig)

render("longform/cboi/charts/profit.png",16,9,False)
render("longform/cboi/charts/profit_square.png",9,9,True)
print("RENDERED")