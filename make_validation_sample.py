"""
make_validation_sample.py
Manual check of the rule-based categories.

STEP 1 (draw the sample):
    python make_validation_sample.py --input results/hr_and_sr_all.csv
  Draws, with a fixed random seed, up to --per-category lemmas from each
  category among the lemmas that count as "differing" (G2 above the Bonferroni
  threshold AND |log ratio| >= settings.MIN_LOG_RATIO), and writes
  validation_sample.csv with empty columns to fill in:
    judgement      : 正 (category is right) / 誤 (wrong) / 保留 (cannot tell)
    topic_specific : put 1 if the word differs because of a country-specific
                     topic (currency, ethnonym, institution ...), not word choice
    note           : free text

STEP 2 (after filling it in):
    python make_validation_sample.py --summarize validation_sample.csv
  Prints, per category, the precision = 正 / (正 + 誤) with a 95% Wilson
  confidence interval and the number of 保留 and topic_specific, and writes
  validation_summary.csv.
"""

import argparse
import csv
import math
import random

import settings


def chi2_isf_df1(p):
    lo, hi = 0.0, 400.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if math.erfc(math.sqrt(mid / 2)) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def wilson(k, n, z=1.96):
    """95% Wilson score interval for a proportion k/n."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half


def draw(args):
    la, lb = args.label_a, args.label_b
    with open(args.input, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    thr = chi2_isf_df1(args.alpha / len(rows))
    differing = [r for r in rows if float(r["G2"]) >= thr and
                 float(r["abs_log_ratio"]) >= args.min_log_ratio]
    print(f"{len(rows):,} lemmas, G2 threshold {thr:.2f}, differing lemmas {len(differing):,}")
    rng = random.Random(args.seed)
    out = []
    for cat in ("lexical", "pronunciation", "proper_noun", "foreign"):
        pool = sorted((r for r in differing if r["category"] == cat), key=lambda r: r["lemma"])
        picked = rng.sample(pool, min(args.per_category, len(pool)))
        print(f"  {cat:<14} available {len(pool):>6,}  sampled {len(picked):>4}")
        for r in picked:
            out.append({"category": cat, "lemma": r["lemma"], "partner": r["partner"],
                        "pos": r["pos"], f"{la}_count": r[f"{la}_count"],
                        f"{lb}_count": r[f"{lb}_count"], "log_ratio": r["log_ratio"],
                        "G2": r["G2"], "judgement": "", "topic_specific": "", "note": ""})
    if not out:
        raise SystemExit("no lemmas to sample")
    with open(args.output, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(f"Wrote {len(out)} rows to {args.output} (seed {args.seed})")


def summarize(args):
    with open(args.summarize, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    cats = sorted({r["category"] for r in rows})
    result = []
    print(f"{'category':<14}{'n':>5}{'正':>5}{'誤':>5}{'保留':>5}{'topic':>7}{'precision':>11}   95% CI")
    for cat in cats:
        sub = [r for r in rows if r["category"] == cat]
        k = sum(r["judgement"].strip() == "正" for r in sub)
        wrong = sum(r["judgement"].strip() == "誤" for r in sub)
        hold = sum(r["judgement"].strip() == "保留" for r in sub)
        topic = sum(r["topic_specific"].strip() in ("1", "○", "y", "Y") for r in sub)
        n = k + wrong
        prec = k / n if n else float("nan")
        lo, hi = wilson(k, n)
        print(f"{cat:<14}{len(sub):>5}{k:>5}{wrong:>5}{hold:>5}{topic:>7}{prec:>11.3f}   {lo:.3f} - {hi:.3f}")
        result.append({"category": cat, "sampled": len(sub), "correct": k, "wrong": wrong,
                       "undecided": hold, "topic_specific": topic,
                       "precision": round(prec, 4), "ci95_low": round(lo, 4), "ci95_high": round(hi, 4)})
    with open("validation_summary.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(result[0].keys()))
        w.writeheader()
        w.writerows(result)
    print("Wrote validation_summary.csv")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default=f"{settings.FILE_PREFIX}_all.csv")
    ap.add_argument("--output", default="validation_sample.csv")
    ap.add_argument("--per-category", type=int, default=100)
    ap.add_argument("--seed", type=int, default=20261217)
    ap.add_argument("--label-a", default=settings.LABEL_A)
    ap.add_argument("--label-b", default=settings.LABEL_B)
    ap.add_argument("--alpha", type=float, default=settings.ALPHA)
    ap.add_argument("--min-log-ratio", type=float, default=settings.MIN_LOG_RATIO)
    ap.add_argument("--summarize", help="filled-in validation CSV to summarise")
    args = ap.parse_args()
    summarize(args) if args.summarize else draw(args)


if __name__ == "__main__":
    main()
