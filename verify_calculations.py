"""
verify_calculations.py
Independent re-calculation of the numbers in the comparison table, to catch
mistakes in the main scripts.

For a random sample of lemmas (plus the 3 largest differences) it recomputes,
straight from the two frequency tables:
  * per-million frequencies
  * log ratio (0 counts -> 0.5)
  * G2 with the 2-term formula used in the paper
  * G2 from the full 2x2 table (shown for comparison: close for rare words,
    it can differ for very frequent words, see STATISTICS.md)
and compares them with hr_and_sr_all.csv. It also checks that the token totals
match the run logs and prints the p-value at the G2 threshold.
Exit code 1 if anything does not match.

Usage:
    python verify_calculations.py --freq-a results/freq_hr_modern.csv --freq-b results/freq_sr_modern.csv --table results/hr_and_sr_all.csv
"""

import argparse
import csv
import json
import math
import os
import random
import sys

import settings


def load_freq(path):
    counts, total = {}, 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            n = int(row["raw_count"])
            counts[row["lemma"]] = n
            total += n
    return counts, total


def g2_two_term(a, b, na, nb):
    ea = na * (a + b) / (na + nb)
    eb = nb * (a + b) / (na + nb)
    return 2 * sum(o * math.log(o / e) for o, e in ((a, ea), (b, eb)) if o > 0)


def g2_full(a, b, na, nb):
    n = na + nb
    tot_in, tot_out = a + b, n - a - b
    cells = [(a, na * tot_in / n), (na - a, na * tot_out / n),
             (b, nb * tot_in / n), (nb - b, nb * tot_out / n)]
    return 2 * sum(o * math.log(o / e) for o, e in cells if o > 0)


def threshold(p):
    lo, hi = 0.0, 400.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if math.erfc(math.sqrt(mid / 2)) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--freq-a", required=True)
    ap.add_argument("--freq-b", required=True)
    ap.add_argument("--table", required=True, help="hr_and_sr_all.csv")
    ap.add_argument("--label-a", default=settings.LABEL_A)
    ap.add_argument("--label-b", default=settings.LABEL_B)
    ap.add_argument("--n", type=int, default=10, help="random lemmas to check")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--alpha", type=float, default=settings.ALPHA)
    args = ap.parse_args()
    la, lb = args.label_a, args.label_b

    ca, na = load_freq(args.freq_a)
    cb, nb = load_freq(args.freq_b)
    with open(args.table, encoding="utf-8-sig", newline="") as f:
        table = list(csv.DictReader(f))
    ok = True

    # token totals vs run logs
    for path, total in ((args.freq_a, na), (args.freq_b, nb)):
        log = path + ".log.json"
        if os.path.exists(log):
            logged = json.load(open(log, encoding="utf-8"))["counted_tokens"]
            same = logged == total
            ok &= same
            print(f"token total {os.path.basename(path)}: table sum {total:,} vs log {logged:,} -> {'OK' if same else 'MISMATCH'}")

    rng = random.Random(args.seed)
    picks = table[:3] + rng.sample(table, min(args.n, len(table)))
    print(f"\n{'lemma':<16}{'a':>9}{'b':>9}{'pm_a':>10}{'pm_b':>10}{'log_ratio':>10}{'G2(2-term)':>12}{'G2(2x2)':>10}  check")
    for r in picks:
        lemma = r["lemma"]
        a, b = ca.get(lemma, 0), cb.get(lemma, 0)
        pm_a, pm_b = a / na * 1e6, b / nb * 1e6
        lr = math.log2(((a or 0.5) / na) / ((b or 0.5) / nb))
        g2 = g2_two_term(a, b, na, nb)
        good = (int(r[f"{la}_count"]) == a and int(r[f"{lb}_count"]) == b
                and abs(float(r[f"{la}_per_million"]) - pm_a) <= 0.011
                and abs(float(r[f"{lb}_per_million"]) - pm_b) <= 0.011
                and abs(float(r["log_ratio"]) - lr) <= 0.0006
                and abs(float(r["abs_log_ratio"]) - abs(lr)) <= 0.0006
                and abs(float(r["G2"]) - g2) <= 0.011)
        ok &= good
        print(f"{lemma:<16}{a:>9,}{b:>9,}{pm_a:>10.2f}{pm_b:>10.2f}{lr:>10.3f}{g2:>12.2f}{g2_full(a, b, na, nb):>10.2f}  {'OK' if good else 'MISMATCH'}")

    m = len(table)
    thr = threshold(args.alpha / m)
    print(f"\nBonferroni: alpha {args.alpha} / m {m:,} = {args.alpha / m:.3e}; "
          f"G2 threshold {thr:.2f}; p-value at threshold {math.erfc(math.sqrt(thr / 2)):.3e}")
    order = [float(r["abs_log_ratio"]) for r in table]
    sorted_ok = order == sorted(order, reverse=True)
    ok &= sorted_ok
    print(f"table sorted by abs_log_ratio (descending): {'OK' if sorted_ok else 'NOT SORTED'}")
    print("\nRESULT:", "ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
