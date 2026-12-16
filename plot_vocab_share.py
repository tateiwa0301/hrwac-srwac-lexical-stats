"""
plot_vocab_share.py
How much of the vocabulary differs between the two corpora?

Reads hr_vs_sr_all.csv (made by classify_differences.py) and draws:

  4_share_bars.png     : 100% stacked bars -- share of lemmas (types) and of
                         running tokens that show a reliable difference of at
                         least a given size, split by category
  5_threshold_curve.png: the same shares as a function of the difference
                         threshold (so the answer does not depend on one
                         arbitrary cut-off)
  6_share_by_pos.png   : share of lemmas with a reliable difference, per
                         part of speech
  share_summary.csv    : the numbers behind figures 4 and 5

A lemma "differs" when BOTH hold:
  * G2 >= threshold (Bonferroni-corrected by default, see plot_differences.py)
  * |log2 ratio| >= t   (t=1 means at least 2x, t=3 means at least 8x)

Only lemmas that were compared (combined count >= --min-count in
classify_differences.py) are in the denominator, i.e. this is
"share of the frequent vocabulary", not of every word form ever seen.

Usage:
    python plot_vocab_share.py --input hr_vs_sr_all.csv --outdir figures
"""

import argparse
import csv
import math
import os

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    raise SystemExit("matplotlib is required:  pip install matplotlib")

CATS = ["lexical", "pronunciation", "proper_noun", "foreign"]
LABELS = {"lexical": "lexical difference", "pronunciation": "regular sound/spelling difference",
          "proper_noun": "proper noun", "foreign": "foreign word (X)"}
COLORS = {"lexical": "#0072B2", "pronunciation": "#E69F00", "proper_noun": "#8C8C8C",
          "foreign": "#CC79A7"}
NONE_COLOR = "#E6E6E6"


def chi2_isf_df1(p):
    lo, hi = 0.0, 400.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if math.erfc(math.sqrt(mid / 2)) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def shares(rows, t, thr, weight):
    """-> {category or 'none': share in %}, using weight(row) as the unit."""
    total = sum(weight(r) for r in rows)
    out = {c: 0.0 for c in CATS + ["none"]}
    for r in rows:
        w = weight(r)
        if r["G2"] >= thr and abs(r["log_ratio"]) >= t and r["category"] in CATS:
            out[r["category"]] += w
        else:
            out["none"] += w
    return {k: 100 * v / total for k, v in out.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--outdir", default="figures")
    ap.add_argument("--label-a", default="hr")
    ap.add_argument("--label-b", default="sr")
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--g2-threshold", type=float, default=None)
    ap.add_argument("--thresholds", type=float, nargs="+", default=[1.0, 3.0],
                    help="log2-ratio thresholds for figure 4 (default 1 and 3 = 2x and 8x)")
    ap.add_argument("--pos-threshold", type=float, default=1.0,
                    help="log2-ratio threshold used in figure 6 (default 1)")
    ap.add_argument("--min-pos-lemmas", type=int, default=200,
                    help="show a part of speech in figure 6 only if it has this many lemmas")
    args = ap.parse_args()
    la, lb = args.label_a, args.label_b

    rows = []
    with open(args.input, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            r["log_ratio"] = float(r["log_ratio"])
            r["G2"] = float(r["G2"])
            r["tokens"] = int(r[f"{la}_count"]) + int(r[f"{lb}_count"])
            rows.append(r)
    n = len(rows)
    thr = args.g2_threshold if args.g2_threshold is not None else chi2_isf_df1(args.alpha / n)
    n_tok = sum(r["tokens"] for r in rows)
    os.makedirs(args.outdir, exist_ok=True)
    print(f"{n:,} lemmas, {n_tok:,} tokens, G2 threshold = {thr:.1f}")

    by_type = lambda r: 1
    by_token = lambda r: r["tokens"]
    present = [c for c in CATS if any(r["category"] == c for r in rows)]

    # ---- 4. stacked share bars ----------------------------------------
    bars, names, summary = [], [], []
    for t in args.thresholds:
        for unit, wf in (("lemmas", by_type), ("tokens", by_token)):
            sh = shares(rows, t, thr, wf)
            bars.append(sh)
            names.append(f"{unit}\n(>= {2 ** t:g}x difference)")
            summary.append({"threshold_log2": t, "fold": round(2 ** t, 2), "unit": unit,
                            **{k: round(v, 2) for k, v in sh.items()}})
    fig, ax = plt.subplots(figsize=(11, 1.0 * len(bars) + 2.2))
    ys = np.arange(len(bars))[::-1]
    for y, sh in zip(ys, bars):
        left = 0.0
        for c in present + ["none"]:
            v = sh[c]
            ax.barh(y, v, left=left, color=COLORS.get(c, NONE_COLOR), edgecolor="white",
                    label=LABELS.get(c, "no clear difference") if y == ys[0] else None)
            if v >= 3:
                ax.text(left + v / 2, y, f"{v:.0f}%", ha="center", va="center", fontsize=9,
                        color="white" if c != "none" else "#555555")
            left += v
    ax.set_yticks(ys)
    ax.set_yticklabels(names)
    ax.set_xlim(0, 100)
    ax.set_xlabel("% of compared vocabulary")
    ax.set_title(f"How much of the frequent vocabulary differs between {la} and {lb}?\n"
                 f"({n:,} lemmas with enough occurrences, {n_tok:,} tokens; reliable = G2 >= {thr:.1f})",
                 fontsize=10)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(args.outdir, "4_share_bars.png"), dpi=200)
    plt.close(fig)

    # ---- 5. share vs threshold ----------------------------------------
    grid = np.arange(0, 8.01, 0.25)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    for ax, (unit, wf) in zip(axes, (("lemmas (types)", by_type), ("running tokens", by_token))):
        series = {c: [] for c in present}
        for t in grid:
            sh = shares(rows, t, thr, wf)
            for c in present:
                series[c].append(sh[c])
        ax.stackplot(grid, [series[c] for c in present], colors=[COLORS[c] for c in present],
                     labels=[LABELS[c] for c in present])
        ax.axvline(1, color="black", ls=":", lw=0.8)
        ax.text(1.05, ax.get_ylim()[1] * 0.97, "2x", fontsize=8, va="top")
        ax.set_xlabel("minimum difference  |log2 ratio|   (1 = 2x, 2 = 4x, 3 = 8x)")
        ax.set_title(unit, fontsize=10)
    axes[0].set_ylabel("% of compared vocabulary that differs reliably")
    axes[0].legend(loc="upper right", fontsize=8)
    fig.suptitle(f"Share of vocabulary with a difference of at least the given size ({la} vs {lb})")
    fig.tight_layout()
    fig.savefig(os.path.join(args.outdir, "5_threshold_curve.png"), dpi=200)
    plt.close(fig)

    # ---- 6. share by part of speech -----------------------------------
    pos_names = {}
    for r in rows:
        pos_names.setdefault(r.get("pos", ""), r.get("pos_name", ""))
    counts = {}
    for r in rows:
        counts[r.get("pos", "")] = counts.get(r.get("pos", ""), 0) + 1
    keep = [p for p, k in sorted(counts.items(), key=lambda kv: -kv[1])
            if p and p not in ("Np", "X") and k >= args.min_pos_lemmas]
    if keep:
        fig, ax = plt.subplots(figsize=(10, 0.6 * len(keep) + 2.2))
        ys = np.arange(len(keep))[::-1]
        for y, pos in zip(ys, keep):
            sub = [r for r in rows if r.get("pos") == pos]
            sh = shares(sub, args.pos_threshold, thr, by_type)
            left = 0.0
            for c in present + ["none"]:
                v = sh[c]
                ax.barh(y, v, left=left, color=COLORS.get(c, NONE_COLOR), edgecolor="white",
                        label=LABELS.get(c, "no clear difference") if y == ys[0] else None)
                if v >= 4:
                    ax.text(left + v / 2, y, f"{v:.0f}%", ha="center", va="center", fontsize=8,
                            color="white" if c != "none" else "#555555")
                left += v
        ax.set_yticks(ys)
        ax.set_yticklabels([f"{pos_names.get(p, p)} ({p}, n={counts[p]:,})" for p in keep])
        ax.set_xlim(0, 100)
        ax.set_xlabel(f"% of lemmas of that part of speech (difference >= {2 ** args.pos_threshold:g}x, reliable)")
        ax.set_title(f"Which parts of speech differ most? ({la} vs {lb})", fontsize=10)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False, fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(args.outdir, "6_share_by_pos.png"), dpi=200)
        plt.close(fig)

    with open(os.path.join(args.outdir, "share_summary.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)

    print("\nShare of compared vocabulary with a reliable difference (%):")
    for s in summary:
        diff = sum(s[c] for c in present)
        print(f"  >= {s['fold']:g}x  {s['unit']:<7}  total {diff:5.1f}   " +
              "  ".join(f"{c}={s[c]:.1f}" for c in present))
    print(f"\nFigures and share_summary.csv saved in {args.outdir}/")


if __name__ == "__main__":
    main()
