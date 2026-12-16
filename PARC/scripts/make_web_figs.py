"""Render web figures for the PARC project page from the per-panel CSVs in figure_data/."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

FD = Path(sys.argv[1])          # figure_data/
OUT = Path(sys.argv[2])         # docs/assets/figs
OUT.mkdir(parents=True, exist_ok=True)

INK, MUT = "#241B2F", "#6E6478"
PURPLE, GOLD, GREY, TEAL, BLUE = "#6A3D8F", "#B8742A", "#9A949F", "#3E8E7E", "#2F6DB5"
plt.rcParams.update({
    "font.family": "Arial", "font.size": 10, "axes.labelsize": 10.5,
    "xtick.labelsize": 9.5, "ytick.labelsize": 9.5, "legend.fontsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8,
    "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "text.color": INK, "legend.frameon": False, "figure.facecolor": "white",
    "savefig.facecolor": "white", "savefig.bbox": "tight", "savefig.pad_inches": 0.08,
})


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=220)
    plt.close(fig)


# 1. Nine competing pathways of one reactant (data of paper Fig. 1b)
d = pd.read_csv(FD / "fig1b.csv").sort_values("pathway_rank")
x = d.pathway_rank.to_numpy()
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for i, r in d.iterrows():
    ys = [r.barrier_CC, r["barrier_GFN2-xTB"], r.barrier_AIQM1]
    ax.plot([r.pathway_rank] * 2, [min(ys), max(ys)], color="#D9D3DE", lw=1, zorder=1)
ax.scatter(x, d.barrier_CC, s=46, color=INK, zorder=3, label="CCSD(T)-F12a")
ax.scatter(x - 0.12, d["barrier_GFN2-xTB"], s=40, marker="s", color=GOLD, zorder=3, label="GFN2-xTB")
ax.scatter(x + 0.12, d.barrier_AIQM1, s=46, marker="^", color=TEAL, zorder=3, label="AIQM1")
ax.scatter([1], [d.barrier_CC.iloc[0]], s=260, facecolors="none", edgecolors=INK, lw=1.1, zorder=4)
ax.scatter([2 - 0.12], [d["barrier_GFN2-xTB"].iloc[1]], s=260, facecolors="none", edgecolors=GOLD, lw=1.1, zorder=4)
ax.text(1, d.barrier_CC.iloc[0] - 9, "CC lowest", ha="center", va="top", fontsize=9, color=INK)
ax.text(2.25, d["barrier_GFN2-xTB"].iloc[1] - 4, "xTB and AIQM1 lowest", ha="left", va="center", fontsize=9, color=GOLD)
ax.set_xticks(x)
ax.set_xlabel("Pathway of one C$_5$H$_3$NO reactant (ordered by CC barrier)")
ax.set_ylabel("Forward barrier (kcal/mol)")
ax.set_ylim(0, 120)
ax.legend(loc="upper left", ncol=3, bbox_to_anchor=(0, 1.12))
save(fig, "pathways")

# 2. Forward-barrier parity on the 1,192-reaction test set (data of paper Fig. 2)
d = pd.read_csv(FD / "fig2a.csv")
fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.6), sharey=True)
for ax, col, name, color in [(axes[0], "pred_UMA-pre", "Pretrained UMA", GREY),
                             (axes[1], "pred_UMA-FT", "PARC", PURPLE)]:
    mae = (d[col] - d.ref_forward).abs().mean()
    ax.scatter(d.ref_forward, d[col], s=5, alpha=0.45, color=color, linewidths=0)
    lim = (0, 160)
    ax.plot(lim, lim, color=MUT, lw=0.8, ls="--")
    ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
    ax.set_xlabel("CCSD(T)-F12a barrier (kcal/mol)")
    ax.text(0.04, 0.96, f"{name}\nMAE {mae:.2f} kcal/mol", transform=ax.transAxes,
            va="top", fontsize=10, color=color if name == "PARC" else INK, fontweight="bold")
axes[0].set_ylabel("Predicted barrier (kcal/mol)")
save(fig, "parity")

# 3. Signed disagreement Delta = pretrained UMA - PARC (data of paper Fig. 3a, 3b)
a = pd.read_csv(FD / "fig3a.csv")
roc = pd.read_csv(FD / "fig3b.csv")
fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.6, 3.4), gridspec_kw=dict(width_ratios=[1.45, 1]))
grid = np.linspace(-8, 14, 400)
for tier, color in [("easy", BLUE), ("intermediate", GOLD), ("difficult", PURPLE)]:
    v = a.loc[a.cat_f == tier, "delta_pre_minus_FT"].to_numpy()
    bw = 1.06 * v.std() * len(v) ** -0.2
    kde = np.exp(-0.5 * ((grid[:, None] - v[None, :]) / bw) ** 2).sum(1) / (len(v) * bw * np.sqrt(2 * np.pi))
    ax.fill_between(grid, kde, color=color, alpha=0.18, lw=0)
    ax.plot(grid, kde, color=color, lw=1.6, label=f"{tier}: mean {v.mean():+.2f} (n = {len(v)})")
ax.axvline(0, color=MUT, lw=0.8, ls=":")
ax.set_xlabel("Δ = pretrained UMA − PARC barrier (kcal/mol)")
ax.set_ylabel("Density")
ax.set_ylim(0, 0.37)
ax.legend(loc="upper right", fontsize=8.8)
styles = {"Δ (no reference needed)": (PURPLE, "-", 2.0, "Δ, no reference"),
          "|Pretrained UMA error|": (GREY, "--", 1.2, "|pretrained UMA error|"),
          "|AIQM1 error|": (TEAL, "--", 1.2, "|AIQM1 error|"),
          "|PARC error|": (GOLD, "--", 1.2, "|PARC error|")}
for score, g in roc.groupby("score", sort=False):
    color, ls, lw, label = styles.get(score, (MUT, ":", 1, score))
    bx.plot(g.fpr, g.tpr, color=color, ls=ls, lw=lw, label=f"{label}  AUC {g.auc.iloc[0]:.2f}")
bx.plot([0, 1], [0, 1], color="#CCCCCC", lw=0.8)
bx.set_xlabel("False-positive rate"); bx.set_ylabel("True-positive rate")
bx.set_xlim(0, 1); bx.set_ylim(0, 1.0); bx.set_aspect("equal")
bx.legend(loc="lower right", fontsize=7.8)
bx.set_title("Flagging the difficult tier", fontsize=10, color=INK)
fig.tight_layout(w_pad=2.5)
save(fig, "delta")
print("written:", sorted(p.name for p in OUT.iterdir()))
