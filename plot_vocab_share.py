"""
plot_vocab_share.py
How much of the vocabulary differs between the two corpora?

Reads hr_and_sr_all.csv (made by classify_differences.py) and draws:

  4_share_bars.png     : 100% stacked bars -- share of lemmas (types) and of
                         running tokens that show a reliable difference of at
                         least a given size, split by category (English)
  7_share_bars_jp.png  : the same figure as 4, with Japanese text
  5_threshold_curve.png: the same shares as a function of the difference
                         threshold (so the answer does not depend on one
                         arbitrary cut-off)
  6_share_by_pos.png   : share of lemmas with a reliable difference, per
                         part of speech
  share_summary.csv    : the numbers behind figures 4, 5 and 7

A lemma "differs" when BOTH hold:
  * G2 >= threshold (Bonferroni-corrected by default)
  * |log2 ratio| >= t   (t=1 means at least 2x, t=3 means at least 8x)

Only lemmas that were compared (combined count >= --min-count in
classify_differences.py) are in the denominator, i.e. this is
"share of the frequent vocabulary", not of every word ever seen.
The token share adds the counts of both corpora (a + b).

File names, titles, labels and default thresholds live in settings.py.

Usage:
    python plot_vocab_share.py --input hr_and_sr_all.csv --outdir figures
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
    from matplotlib import font_manager
    import numpy as np
except ImportError:
    raise SystemExit("matplotlib is required:  pip install matplotlib")

CATS = ["lexical", "pronunciation", "proper_noun", "foreign"]
COLORS = settings.COLORS
NONE_COLOR = settings.NONE_COLOR


def chi2_isf_df1(p):
    lo, hi = 0.0, 400.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if math.erfc(math.sqrt(mid / 2)) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def japanese_font():
    """First installed font from settings.JA_FONT_CANDIDATES, or None."""
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in settings.JA_FONT_CANDIDATES:
        if name in installed:
            return name
    return None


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


def draw_share_bars(path, bars, units, thresholds, present, lang, a_name, b_name,
                    n, n_tok, min_total, thr, font=None):
    """100% stacked bars; lang is 'en' or 'ja' (texts come from settings.py)."""
    text = settings.SHARE_BARS_TEXT[lang]
    labels = settings.CATEGORY_LABELS[lang]
    rc = {"axes.unicode_minus": False}
    if font:
        rc["font.family"] = font
    with plt.rc_context(rc):
        fig, ax = plt.subplots(figsize=(11, 1.0 * len(bars) + 2.4))
        ys = np.arange(len(bars))[::-1]
        for y, sh in zip(ys, bars):
            left = 0.0
            for c in present + ["none"]:
                v = sh[c]
                ax.barh(y, v, left=left, color=COLORS.get(c, NONE_COLOR), edgecolor="white",
                        label=labels[c] if y == ys[0] else None)
                if v >= 3:
                    ax.text(left + v / 2, y, f"{v:.0f}%", ha="center", va="center", fontsize=9,
                            color="white" if c != "none" else "#555555")
                left += v
        names = [f"{text[u]}\n{text['fold'].format(fold=2 ** t)}"
                 for t in thresholds for u in units]
        ax.set_yticks(ys)
        ax.set_yticklabels(names)
        ax.set_xlim(0, 100)
        ax.set_xlabel(text["xlabel"])
        title = text["title"].format(a=a_name, b=b_name)
        sub = text["subtitle"].format(n=n, n_tok=n_tok, min_total=min_total, thr=thr)
        ax.set_title(f"{title}\n{sub}", fontsize=10)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, frameon=False, fontsize=9)
        fig.tight_layout()
        fig.savefig(path, dpi=200)
        plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--outdir", default="figures")
    ap.add_argument("--label-a", default=settings.LABEL_A)
    ap.add_argument("--label-b", default=settings.LABEL_B)
    ap.add_argument("--alpha", type=float, default=settings.ALPHA)
    ap.add_argument("--g2-threshold", type=float, default=None)
    ap.add_argument("--thresholds", type=float, nargs="+", default=settings.SHARE_THRESHOLDS,
                    help="log2-ratio thresholds for figures 4/7 (1 = 2x, 3 = 8x)")
    ap.add_argument("--pos-threshold", type=float, default=settings.POS_THRESHOLD)
    ap.add_argument("--min-pos-lemmas", type=int, default=settings.MIN_POS_LEMMAS)
    args = ap.parse_args()
    la, lb = args.label_a, args.label_b
    F = settings.FIG_FILES
    L_EN = settings.CATEGORY_LABELS["en"]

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
    min_total = min(r["tokens"] for r in rows)
    os.makedirs(args.outdir, exist_ok=True)
    print(f"{n:,} lemmas, {n_tok:,} tokens, G2 threshold = {thr:.1f}")

    by_type = lambda r: 1
    by_token = lambda r: r["tokens"]
    present = [c for c in CATS if any(r["category"] == c for r in rows)]

    # ---- 4 and 7. stacked share bars (English / Japanese) -------------------
    units = ["lemmas", "tokens"]
    bars, summary = [], []
    for t in args.thresholds:
        for unit, wf in (("lemmas", by_type), ("tokens", by_token)):
            sh = shares(rows, t, thr, wf)
            bars.append(sh)
            summary.append({"threshold_log2": t, "fold": round(2 ** t, 2), "unit": unit,
                            **{k: round(v, 2) for k, v in sh.items()}})

    draw_share_bars(os.path.join(args.outdir, F["share_bars"]), bars, units, args.thresholds,
                    present, "en", la, lb, n, n_tok, min_total, thr)

    ja_font = japanese_font()
    if ja_font is None:
        print("WARNING: no Japanese font found (see JA_FONT_CANDIDATES in settings.py); "
              "Japanese text in the _jp figure may appear as empty boxes.")
    ja = settings.LANGUAGE_NAMES_JA
    draw_share_bars(os.path.join(args.outdir, F["share_bars_jp"]), bars, units, args.thresholds,
                    present, "ja", ja.get(la, la), ja.get(lb, lb), n, n_tok, min_total, thr,
                    font=ja_font)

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
                     labels=[L_EN[c] for c in present])
        ax.axvline(1, color="black", ls=":", lw=0.8)
        ax.text(1.05, ax.get_ylim()[1] * 0.97, "2x", fontsize=8, va="top")
        ax.set_xlabel("minimum difference  |log2 ratio|   (1 = 2x, 2 = 4x, 3 = 8x)")
        ax.set_title(unit, fontsize=10)
    axes[0].set_ylabel("% of compared vocabulary that differs reliably")
    axes[0].legend(loc="upper right", fontsize=8)
    fig.suptitle(settings.TITLES_EN["threshold_curve"].format(a=la, b=lb))
    fig.tight_layout()
    fig.savefig(os.path.join(args.outdir, F["threshold_curve"]), dpi=200)
    plt.close(fig)

    # ---- 6. share by part of speech -----------------------------------
    pos_names = {}
    counts = {}
    for r in rows:
        pos_names.setdefault(r.get("pos", ""), r.get("pos_name", ""))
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
                        label=L_EN[c] if y == ys[0] else None)
                if v >= 4:
                    ax.text(left + v / 2, y, f"{v:.0f}%", ha="center", va="center", fontsize=8,
                            color="white" if c != "none" else "#555555")
                left += v
        ax.set_yticks(ys)
        ax.set_yticklabels([f"{pos_names.get(p, p)} ({p}, n={counts[p]:,})" for p in keep])
        ax.set_xlim(0, 100)
        ax.set_xlabel(f"% of lemmas of that part of speech (difference >= {2 ** args.pos_threshold:g}x, reliable)")
        ax.set_title(settings.TITLES_EN["share_by_pos"].format(a=la, b=lb), fontsize=10)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False, fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(args.outdir, F["share_by_pos"]), dpi=200)
        plt.close(fig)

    with open(os.path.join(args.outdir, settings.SHARE_SUMMARY_FILE), "w", newline="",
              encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)

    print("\nShare of compared vocabulary with a reliable difference (%):")
    for s in summary:
        diff = sum(s[c] for c in present)
        print(f"  >= {s['fold']:g}x  {s['unit']:<7}  total {diff:5.1f}   " +
              "  ".join(f"{c}={s[c]:.1f}" for c in present))
    print(f"\nFigures and {settings.SHARE_SUMMARY_FILE} saved in {args.outdir}/")


if __name__ == "__main__":
    main()
