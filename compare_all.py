"""
compare_all.py
Compare ALL lemmas between two frequency tables (made by
lemma_frequency_vert.py or lemma_frequency.py) and write one CSV.

Columns:
  lemma, hr_count, sr_count, hr_per_million, sr_per_million,
  log_ratio, G2, more_frequent_in

  log_ratio = log2(hr_per_million / sr_per_million)
              +1 = twice as frequent in A, -1 = twice as frequent in B.
              (a count of 0 is replaced by 0.5 so the ratio stays finite)
  G2        = Dunning's log-likelihood; >3.84 p<.05, >6.63 p<.01, >10.83 p<.001

Rows are sorted by G2 (largest differences first). Lemmas whose combined
count is below --min-count are dropped, because very rare words give
unreliable ratios.

Usage:
    python compare_all.py --a freq_hr_modern.csv --b freq_sr_modern.csv --output hr_vs_sr.csv
"""

import argparse
import csv
import math


def load_freq(path):
    counts, total = {}, 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            n = int(row["raw_count"])
            counts[row["lemma"]] = n
            total += n
    return counts, total


def log_likelihood(a, total_a, b, total_b):
    ea = total_a * (a + b) / (total_a + total_b)
    eb = total_b * (a + b) / (total_a + total_b)
    g2 = 0.0
    for obs, exp in ((a, ea), (b, eb)):
        if obs > 0 and exp > 0:
            g2 += 2 * obs * math.log(obs / exp)
    return g2


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--a", required=True, help="Frequency CSV for corpus A (e.g. Croatian)")
    p.add_argument("--b", required=True, help="Frequency CSV for corpus B (e.g. Serbian)")
    p.add_argument("--label-a", default="hr", help="Short label for A (default hr)")
    p.add_argument("--label-b", default="sr", help="Short label for B (default sr)")
    p.add_argument("--min-count", type=int, default=100,
                   help="Drop lemmas whose combined count is below this (default 100)")
    p.add_argument("--output", default="comparison.csv")
    args = p.parse_args()

    ca, ta = load_freq(args.a)
    cb, tb = load_freq(args.b)
    la, lb = args.label_a, args.label_b

    rows = []
    for lemma in set(ca) | set(cb):
        a, b = ca.get(lemma, 0), cb.get(lemma, 0)
        if a + b < args.min_count:
            continue
        pm_a = a / ta * 1_000_000
        pm_b = b / tb * 1_000_000
        ra = (a if a else 0.5) / ta * 1_000_000
        rb = (b if b else 0.5) / tb * 1_000_000
        rows.append({
            "lemma": lemma,
            f"{la}_count": a,
            f"{lb}_count": b,
            f"{la}_per_million": round(pm_a, 2),
            f"{lb}_per_million": round(pm_b, 2),
            "log_ratio": round(math.log2(ra / rb), 3),
            "G2": round(log_likelihood(a, ta, b, tb), 2),
            "more_frequent_in": la if pm_a > pm_b else lb,
        })

    rows.sort(key=lambda r: r["G2"], reverse=True)

    # utf-8-sig so Excel on Windows shows č, ć, š, ž, đ correctly
    with open(args.output, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"{la}: {ta:,} tokens   {lb}: {tb:,} tokens")
    print(f"Wrote {len(rows):,} lemmas to {args.output}")


if __name__ == "__main__":
    main()
