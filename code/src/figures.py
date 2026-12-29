"""Fig. 1 (flowchart of the proposed system) and Fig. 2 (push strength of the two re-rankings) of the report."""
import glob
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch

from src.common import grid

for _f in glob.glob("C:/Windows/Fonts/times*.ttf") + glob.glob(str(Path.home() / ".fonts" / "times*.ttf")):
    font_manager.fontManager.addfont(_f)
SERIF = ["Times New Roman", "Liberation Serif", "DejaVu Serif"]
COL = {"cf": "#6a4ce2", "cbf": "#00b894", "pp": "#f47230", "data": "#7a7a7a"}
TINT = {"cf": "#ece8fc", "cbf": "#dcf6ef", "pp": "#fde6da", "data": "#efefef"}


def flowchart(out):
    """Fig. 1: how S-Hybrid-P + RR-P builds a list. Violet = interaction-based (CF), aqua = content-based (tags),
    orange = per-player control from the niche share, gray = data and list assembly."""
    plt.rcdefaults()
    plt.rcParams.update({"font.family": "serif", "font.serif": SERIF, "font.size": 6.6, "mathtext.fontset": "stix"})
    W, H = 3.4, 3.15
    fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

    def box(x, y, w, h, kind, title, sub=None):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.05",
                                    fc=TINT[kind], ec=COL[kind], lw=0.9))
        if sub:
            ax.text(x + w/2, y + h*0.66, title, ha="center", va="center", fontweight="bold")
            ax.text(x + w/2, y + h*0.30, sub, ha="center", va="center", linespacing=1.1)
        else:
            ax.text(x + w/2, y + h/2, title, ha="center", va="center", fontweight="bold")
        return dict(x=x, y=y, w=w, h=h, cx=x + w/2, top=y + h, bot=y)

    def arrow(pts, color="#444444", ls="-"):
        xs, ys = zip(*pts)
        ax.plot(xs[:-1] + (xs[-1],), ys[:-1] + (ys[-1],), color=color, lw=0.8, ls=ls, solid_capstyle="butt")
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="-|>,head_length=0.35,head_width=0.18", color=color, lw=0.8, shrinkA=0, shrinkB=0))

    hist = box(0.08, 2.62, 2.12, 0.42, "data", "Player's training history", "positive games, niche share $NR_u$")
    tags = box(2.36, 2.62, 0.96, 0.42, "data", "Game tags", "TF-IDF vectors")
    F    = box(0.08, 1.82, 0.92, 0.48, "pp", "Per-player control", "$F(NR_u)$: niche-share\npercentile")
    ease = box(1.10, 1.82, 1.10, 0.48, "cf", "EASE", "games with\n≥ 20 reviews")
    cbf  = box(2.36, 1.82, 0.96, 0.48, "cbf", "Tag-CBF", "< 20 reviews,\nincl. cold-new")
    rr   = box(1.10, 1.12, 1.10, 0.46, "cf", "Popularity re-ranking", "$s$′$\\,= s - \\lambda_u \\hat{p}_i$,\n$\\lambda_u = 0.5\\,F$")
    mrg  = box(1.10, 0.48, 2.22, 0.42, "data", "Switching: slot sharing", "$\\lfloor \\rho_u p \\rfloor$ rule, $\\rho_u = 0.2\\,F$; other slots from re-ranked EASE")
    top  = box(1.62, 0.04, 1.18, 0.28, "data", "Top-10 list")

    # data flow (solid)
    arrow([(0.54, hist["bot"]), (0.54, F["top"])])
    arrow([(ease["cx"], hist["bot"]), (ease["cx"], ease["top"])])
    arrow([(2.05, hist["bot"]), (2.05, 2.46), (2.62, 2.46), (2.62, cbf["top"])])
    arrow([(3.05, tags["bot"]), (3.05, cbf["top"])])
    arrow([(ease["cx"], ease["bot"]), (ease["cx"], rr["top"])])
    arrow([(rr["cx"], rr["bot"]), (rr["cx"], mrg["top"])])
    arrow([(cbf["cx"], cbf["bot"]), (cbf["cx"], mrg["top"])])
    arrow([(top["cx"], mrg["bot"]), (top["cx"], top["top"])])
    # per-player control (dashed orange)
    arrow([(0.54, F["bot"]), (0.54, rr["y"] + rr["h"]/2), (rr["x"], rr["y"] + rr["h"]/2)], color=COL["pp"], ls=(0, (3, 1.6)))
    arrow([(0.54, rr["y"] + rr["h"]/2), (0.54, mrg["y"] + mrg["h"]/2), (mrg["x"], mrg["y"] + mrg["h"]/2)], color=COL["pp"], ls=(0, (3, 1.6)))

    leg = [Patch(fc=TINT["cf"], ec=COL["cf"], lw=0.9, label="interaction-based (CF)"),
           Patch(fc=TINT["cbf"], ec=COL["cbf"], lw=0.9, label="content-based (tags)"),
           Patch(fc=TINT["pp"], ec=COL["pp"], lw=0.9, label="per-player control"),
           Patch(fc=TINT["data"], ec=COL["data"], lw=0.9, label="data, list assembly"),
           Line2D([0], [0], color=COL["pp"], lw=0.8, ls=(0, (3, 1.6)), label="control signal")]
    ax.legend(handles=leg, loc="lower left", bbox_to_anchor=(0.0, 0.0), frameon=False, fontsize=5.6,
              handlelength=1.4, handleheight=0.9, borderaxespad=0.15, labelspacing=0.25)
    fig.savefig(out / "fig_flowchart.png", dpi=600)
    fig.savefig(out / "fig_flowchart.pdf")
    plt.close(fig)


def rerank_lambda(cfg, agg, out):
    """Fig. 2: effect of lambda (global) or lambda_max (per-player) on W-Hybrid (test, K = 10; band: ±1 std)."""
    plt.rcdefaults()
    plt.rcParams.update({"mathtext.fontset": "custom", "mathtext.rm": "Times New Roman", "mathtext.it": "Times New Roman:italic",
                         "font.family": "serif", "font.serif": SERIF, "font.size": 7, "axes.linewidth": 0.6,
                         "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2.5, "ytick.major.size": 2.5})
    lams = grid(cfg, "GlobalReRank", False)
    sel = {"Global": cfg["selected"]["WG_lambda"], "PerPlayer": cfg["selected"]["WP_lambda_max"]}
    sty = {"Global": dict(c="#257de0", m="o", lab="Global re-ranking"),
           "PerPlayer": dict(c="#f47230", m="s", lab="Per-player re-ranking")}
    panels = [("explorer", "ndcg@10", "(a) Exploratory players\nNDCG@10"),
              ("explorer", "niche_recall@10", "(b) Exploratory players\nNiche-R@10"),
              ("mainstream", "ndcg@10", "(c) Mainstream players\nNDCG@10")]
    fig, axs = plt.subplots(1, 3, figsize=(3.4, 1.75))
    for ax, (grp, met, title) in zip(axs, panels):
        for v in ["Global", "PerPlayer"]:
            m, sd = [], []
            for l in lams:
                r = agg[(agg.model == f"{v}_a{cfg['selected']['alpha']}_l{l:g}") & (agg.group == grp) & (agg.metric == met)]
                assert len(r) == 1, (v, l, grp, met)
                m.append(100 * r["mean"].iloc[0]); sd.append(100 * r["std"].iloc[0])
            s = sty[v]
            lo = [a - b for a, b in zip(m, sd)]; hi = [a + b for a, b in zip(m, sd)]
            X = list(range(len(lams)))
            ax.fill_between(X, lo, hi, color=s["c"], alpha=0.15, lw=0)
            ax.plot(X, m, color=s["c"], marker=s["m"], ms=2.6, lw=1.1, label=s["lab"], zorder=3)
            i = lams.index(sel[v])
            ax.plot(X[i], m[i], marker=s["m"], ms=6.5, mfc="none", mec=s["c"], mew=0.9, zorder=4)
        ax.set_title(title, fontsize=6.3, pad=3, linespacing=1.1)
        ax.set_xticks(range(len(lams))); ax.set_xticklabels(["0", "0.1", "0.25", "0.5", "1"], fontsize=5.5)
        ax.tick_params(axis="y", labelsize=6)
        ax.grid(color="#e6e6e6", lw=0.4); ax.set_axisbelow(True)
        for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    axs[0].set_ylabel("×100", fontsize=6)
    fig.text(0.5, 0.135, r"Push strength: $\lambda$ (global) or $\lambda_{\mathrm{max}}$ (per-player)", ha="center", fontsize=6.3)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False, fontsize=6.3, bbox_to_anchor=(0.5, -0.025), handlelength=1.8, columnspacing=1.4)
    fig.tight_layout(rect=(0, 0.17, 1, 1), w_pad=0.6)
    fig.savefig(out / "fig_rerank_lambda.png", dpi=600)
    fig.savefig(out / "fig_rerank_lambda.pdf")
    plt.close(fig)
