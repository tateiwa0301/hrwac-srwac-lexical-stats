"""
plot_differences.py
Draw three figures from hr_and_sr_all.csv (made by classify_differences.py):

  1_hist_log_ratio.png : distribution of log_ratio, stacked by category
                         (left: all lemmas, right: only reliable differences)
  2_volcano.png        : log_ratio (x) vs G2 (y, log scale) -- how big the
                         difference is vs how sure we are
  3_top_lexical.png    : the lexical lemmas with the most reliable differences,
                         shown as bars of log_ratio (side A vs side B)

"Reliable" = G2 above a threshold. By default the threshold is Bonferroni-
corrected: p < alpha / (number of lemmas compared), converted to G2
(1 degree of freedom). Override with --g2-threshold.
Additionally a lemma must have |log_ratio| >= --min-log-ratio (default 1,
i.e. at least a 2x difference) to appear in figures 2 (labels) and 3.

File names, titles, colours and default thresholds live in settings.py.

Usage:
    python plot_differences.py --input hr_and_sr_all.csv --outdir figures
"""

import argparse
import csv
import math
import os

import settings

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    raise SystemExit("matplotlib is required:  pip install matplotlib")

COLORS = settings.COLORS
CAT_ORDER = ["lexical", "pronunciation", "proper_noun", "foreign"]
CLIP = 12.0  # log_ratio values beyond +-CLIP are drawn at the edge


def chi2_isf_df1(p):
    """G2 value whose upper-tail probability (1 d.o.f.) is p."""
    lo, hi = 0.0, 400.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if math.erfc(math.sqrt(mid / 2)) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def load(path):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            r["log_ratio"] = float(r["log_ratio"])
            r["G2"] = float(r["G2"])
            rows.append(r)
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True)
    p.add_argument("--outdir", default="figures")
    p.add_argument("--label-a", default=settings.LABEL_A, help="label of corpus A (positive log_ratio)")
    p.add_argument("--label-b", default=settings.LABEL_B, help="label of corpus B (negative log_ratio)")
    p.add_argument("--alpha", type=float, default=settings.ALPHA)
    p.add_argument("--g2-threshold", type=float, default=None,
                   help="fixed G2 threshold (default: Bonferroni-corrected from --alpha)")
    p.add_argument("--min-log-ratio", type=float, default=settings.MIN_LOG_RATIO)
    p.add_argument("--top", type=int, default=15, help="bars per side in figure 3")
    p.add_argument("--label-top", type=int, default=8, help="labelled lemmas per side in the volcano plot")
    args = p.parse_args()

    rows = load(args.input)
    n = len(rows)
    thr = args.g2_threshold if args.g2_threshold is not None else chi2_isf_df1(args.alpha / n)
    la, lb = args.label_a, args.label_b
    F = settings.FIG_FILES
    T = settings.TITLES_EN
    os.makedirs(args.outdir, exist_ok=True)
    print(f"{n:,} lemmas, G2 threshold = {thr:.1f}")

    cats = [c for c in CAT_ORDER if any(r["category"] == c for r in rows)]
    xs = lambda rs: [max(-CLIP, min(CLIP, r["log_ratio"])) for r in rs]
    reliable = [r for r in rows if r["G2"] >= thr]
    print(f"reliable (G2 >= threshold): {len(reliable):,}")

    # ---- 1. histogram of log_ratio ------------------------------------
    bins = np.arange(-CLIP, CLIP + 0.5, 0.5)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharex=True)
    for ax, subset, title, logy in (
        (axes[0], rows, f"All lemmas (n={n:,})", True),
        (axes[1], reliable, f"Reliable differences only (G2 >= {thr:.1f}, n={len(reliable):,})", False),
    ):
        data = [xs([r for r in subset if r["category"] == c]) for c in cats]
        ax.hist(data, bins=bins, stacked=True, color=[COLORS[c] for c in cats], label=cats)
        if logy:
            ax.set_yscale("log")
        ax.axvline(0, color="black", lw=0.8)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel(f"log2 ratio   (<- more in {lb}  |  more in {la} ->)")
        ax.set_ylabel("number of lemmas")
    axes[0].legend()
    fig.suptitle(T["hist"].format(a=la, b=lb), fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(args.outdir, F["hist"]), dpi=200)
    plt.close(fig)

    # ---- 2. volcano plot ----------------------------------------------
    fig, ax = plt.subplots(figsize=(9, 7))
    for c in cats:
        sub = [r for r in rows if r["category"] == c]
        ax.scatter(xs(sub), [max(r["G2"], 0.1) for r in sub], s=7, alpha=0.45,
                   color=COLORS[c], label=c, linewidths=0)
    ax.set_yscale("log")
    ax.axhline(thr, color="red", ls="--", lw=0.9)
    ax.text(-CLIP + 0.2, thr * 1.15, f"G2 = {thr:.1f}", color="red", fontsize=8)
    for v in (-args.min_log_ratio, args.min_log_ratio):
        ax.axvline(v, color="gray", ls=":", lw=0.9)
    lex = [r for r in rows if r["category"] == "lexical" and abs(r["log_ratio"]) >= args.min_log_ratio]
    for side in (1, -1):
        top = sorted([r for r in lex if r["log_ratio"] * side > 0], key=lambda r: -r["G2"])[: args.label_top]
        for r in top:
            ax.annotate(r["lemma"], (max(-CLIP, min(CLIP, r["log_ratio"])), max(r["G2"], 0.1)),
                        fontsize=8, xytext=(3, 3), textcoords="offset points")
    ax.set_xlim(-CLIP - 0.5, CLIP + 0.5)
    ax.set_xlabel(f"log2 ratio   (<- more in {lb}  |  more in {la} ->)")
    ax.set_ylabel("G2 (log scale)  -- how sure the difference is")
    ax.set_title(T["volcano"].format(a=la, b=lb), fontsize=10)
    ax.legend(markerscale=2)
    fig.tight_layout()
    fig.savefig(os.path.join(args.outdir, F["volcano"]), dpi=200)
    plt.close(fig)

    # ---- 3. top lexical lemmas ----------------------------------------
    cand = [r for r in lex if r["G2"] >= thr]
    side_a = sorted([r for r in cand if r["log_ratio"] > 0], key=lambda r: -r["G2"])[: args.top]
    side_b = sorted([r for r in cand if r["log_ratio"] < 0], key=lambda r: -r["G2"])[: args.top]
    side_a.sort(key=lambda r: r["log_ratio"])          # smallest bar at the bottom
    side_b.sort(key=lambda r: -r["log_ratio"])
    items = side_a + side_b
    if items:
        fig, ax = plt.subplots(figsize=(8, 0.32 * len(items) + 1.8))
        ys = range(len(items))
        ax.barh(list(ys), [max(-CLIP, min(CLIP, r["log_ratio"])) for r in items],
                color=[COLORS["lexical"] if r["log_ratio"] > 0 else "#D55E00" for r in items])
        ax.set_yticks(list(ys))
        ax.set_yticklabels([f'{r["lemma"]} ({r["pos"]})' if r.get("pos") else r["lemma"] for r in items])
        ax.axvline(0, color="black", lw=0.8)
        ax.set_xlabel(f"log2 ratio   (<- more in {lb}  |  more in {la} ->)")
        ax.set_title(f"{T['top_lexical']}\n"
                     f"(G2 >= {thr:.1f}, |log2 ratio| >= {args.min_log_ratio:g}; top {args.top} per side by G2)",
                     fontsize=10)
        fig.tight_layout()
        fig.savefig(os.path.join(args.outdir, F["top_lexical"]), dpi=200)
        plt.close(fig)
    else:
        print("No lexical lemmas passed the thresholds; figure 3 skipped.")

    print(f"Figures saved in {args.outdir}/")


if __name__ == "__main__":
    main()
