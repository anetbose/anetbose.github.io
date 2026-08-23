#!/usr/bin/env python3
"""Figures for the sensitivity analysis: Sobol tornado diagrams and Monte Carlo
distributions. Palette and chrome follow the validated reference palette
(light mode): enforcement = blue #2a78d6, circumvention = orange #eb6834."""

import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
BASE = "#c3c2b7"
BLUE = "#2a78d6"    # enforcement-side parameters
ORANGE = "#eb6834"  # circumvention-side parameters
AQUA = "#1baf7a"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans"],
    "text.color": INK, "axes.edgecolor": BASE, "axes.labelcolor": INK2,
    "xtick.color": MUTED, "ytick.color": INK2,
    "axes.titlecolor": INK, "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
})

results = json.load(open("results.json"))

LABELS = {
    "E1": "E1 Data fragmentation", "E2": "E2 Entity resolution",
    "E3": "E3 Multilingual analysis", "E4": "E4 Misdeclared exports",
    "E5": "E5 Physical inspection", "E6": "E6 Legal authority",
    "E7": "E7 Jurisdictional barriers", "E8": "E8 Post-export visibility",
    "E9": "E9 Interagency coordination", "E10": "E10 Procurement timelines",
    "C1": "C1 Documentation coherence", "C2": "C2 Multi-step coordination",
    "C3": "C3 Shell company creation", "C4": "C4 Human intermediaries",
    "C5": "C5 Financial routing", "C6": "C6 Counter-detection",
    "C7": "C7 KYC bypass", "C8": "C8 Network reconstitution",
    "C9": "C9 Physical handling",
}
KIND = {"w": "weight", "r": "relaxability", "a": "adoptability"}


def tornado(ax, model_key, title, top=14):
    idx = results["sobol"][model_key]["indices"][:top][::-1]
    names, vals, colors = [], [], []
    for d in idx:
        cid, kind = d["param"].rsplit("_", 1)
        names.append(f"{LABELS[cid]}  ({KIND[kind]})")
        vals.append(max(d["ST"], 0))
        colors.append(BLUE if cid.startswith("E") else ORANGE)
    y = np.arange(len(vals))
    ax.barh(y, vals, height=0.62, color=colors, zorder=3)
    ax.set_yticks(y, names, fontsize=8.5)
    ax.set_xlabel("Sobol total-effect index  $S_T$", fontsize=9)
    ax.set_title(title, fontsize=10.5, loc="left", pad=10, fontweight="bold")
    ax.xaxis.grid(True, color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    # direct-label the leading bar only
    ax.text(vals[-1] + 0.004, y[-1], f"{vals[-1]:.2f}", va="center",
            fontsize=8.5, color=INK2)


fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6))
tornado(axes[0], "r",
        "Relaxability-only model  (38 parameters, E10 included)")
tornado(axes[1], "rxa",
        "r × a model  (47 params, E10 dropped)")
handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE),
           plt.Rectangle((0, 0), 1, 1, color=ORANGE)]
fig.legend(handles, ["Enforcement-side parameter", "Circumvention-side parameter"],
           loc="lower center", ncol=2, frameon=False, fontsize=9,
           bbox_to_anchor=(0.5, -0.02))
fig.suptitle("What drives the variance of the balance score",
             x=0.015, ha="left", fontsize=13, fontweight="bold")
fig.tight_layout(rect=[0, 0.04, 1, 0.94])
fig.savefig("tornado.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# ---- Monte Carlo distributions
mc_r = np.load("mc_r.npy")
mc_rxa = np.load("mc_rxa.npy")

fig, ax = plt.subplots(figsize=(9.2, 4.2))
bins = np.linspace(-0.05, 0.40, 140)
for data, color, label in [
    (mc_r, BLUE, "Relaxability only  $B$"),
    (mc_rxa, AQUA, "Relaxability × adoptability  $B_a$ (E10 dropped)"),
]:
    hist, edges = np.histogram(data, bins=bins, density=True)
    centers = (edges[:-1] + edges[1:]) / 2
    ax.fill_between(centers, hist, color=color, alpha=0.25, lw=0)
    ax.plot(centers, hist, color=color, lw=2, label=label)

ax.axvline(0, color=INK2, lw=1.2, ls=(0, (4, 3)))
ax.text(-0.006, 5.4, "B = 0\nconclusion flips\nleft of here",
        ha="right", va="center", fontsize=8.5, color=INK2)
s_r = results["monte_carlo"]["r"]
s_a = results["monte_carlo"]["rxa"]
ax.text(s_r["mean"], 11.6, f"mean {s_r['mean']:+.3f}", ha="center",
        fontsize=8.5, color=BLUE)
ax.text(s_a["mean"], 10.3, f"mean {s_a['mean']:+.3f}", ha="center",
        fontsize=8.5, color=AQUA)
ax.set_ylim(0, 13)
ax.set_xlabel("Balance score", fontsize=9.5)
ax.set_ylabel("Density", fontsize=9.5)
ax.set_title("Uniform Monte Carlo, N = 200,000 per model", fontsize=10.5,
             loc="left", pad=10, fontweight="bold")
ax.legend(frameon=False, fontsize=9, loc="upper right")
ax.yaxis.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(length=0)
ax.set_ylim(bottom=0)
fig.suptitle("The sign holds everywhere sampled", x=0.015, ha="left",
             fontsize=13, fontweight="bold")
fig.tight_layout(rect=[0, 0.02, 1, 0.93])
fig.savefig("mc_distributions.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print("wrote tornado.png, mc_distributions.png")
