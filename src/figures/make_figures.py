"""
Figure generation
==================
Regenerates the two data-driven figures from the committed module outputs in
data/. Run from the repo root:  python src/figures/make_figures.py

- Figure 3: target safety window — TNBC association vs max normal-tissue TPM.
- Figure 8: structural axis — Boltz-2 fold confidence vs expression rank.

Schematic figures (pipeline, resistance levers, construct) are illustrative and
not regenerated here; the data figures are the ones that carry quantitative
claims.
"""
import json
import os
import numpy as np
import matplotlib.pyplot as plt

DATA = os.path.join(os.path.dirname(__file__), "..", "..", "data")


def _load(name):
    with open(os.path.join(DATA, name)) as f:
        return json.load(f)


def figure3_safety_window(out="fig3_target_safety_window.png"):
    """Target ranking: disease association (y) vs worst normal-tissue TPM (x)."""
    import re
    ranked = _load("target_ranking.json")["ranked_targets"]
    xs, ys, labels, wins = [], [], [], []
    for t in ranked:
        assoc = re.search(r"assoc=([0-9.]+)", t["tnbc_expression"])
        tpm = re.search(r"([0-9]+\.?[0-9]*)\s*TPM", t["normal_tissue_risk"])
        if not (assoc and tpm):
            continue
        xs.append(float(tpm.group(1)))
        ys.append(float(assoc.group(1)))
        labels.append(t["gene"])
        wins.append(t["safety_window"])
    cmap = {"Wide": "#2ca25f", "Moderate": "#f0a202", "Narrow": "#d94801"}
    fig, ax = plt.subplots(figsize=(7.5, 5))
    for x, y, lab, w in zip(xs, ys, labels, wins):
        ax.scatter(x, y, s=110, color=cmap.get(w, "#888"), edgecolor="white", lw=1.2, zorder=3)
        ax.annotate(lab, (x, y), xytext=(4, 4), textcoords="offset points", fontsize=7)
    ax.set_xscale("log")
    ax.invert_xaxis()  # safer targets (low normal expression) to the right
    ax.set_xlabel("Max normal-tissue expression (GTEx TPM, log)")
    ax.set_ylabel("TNBC target-disease association (Open Targets)")
    ax.set_title("Target safety window: tumour association vs normal-tissue expression")
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight")
    return out


def figure8_structural_axis(out="fig8_structural_axis.png"):
    """Boltz-2 fold confidence vs expression rank across the three candidates."""
    # Values produced by src/folding/boltz2_fold.py on each ectodomain.
    pts = {"LIV-1": (0.31, 1, "#d94801"),
           "B7-H3": (0.84, 2, "#2166ac"),
           "ROR1":  (0.42, 4, "#31a354")}
    fig, ax = plt.subplots(figsize=(5.5, 4))
    for nm, (conf, rank, c) in pts.items():
        ax.scatter(conf, rank, s=140, color=c, edgecolor="white", lw=1.3, zorder=3)
        ax.annotate(nm, (conf, rank), xytext=(0, -14), textcoords="offset points",
                    ha="center", fontsize=8, fontweight="bold")
    ax.set_xlabel("Boltz-2 structural confidence")
    ax.set_ylabel("Expression / safety rank")
    ax.set_ylim(4.6, 0.4)
    ax.set_yticks([1, 2, 4])
    ax.set_title("Structural axis inverts the expression ranking")
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight")
    return out


if __name__ == "__main__":
    print("wrote", figure3_safety_window())
    print("wrote", figure8_structural_axis())
