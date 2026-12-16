"""
compare_frequencies.py
Compare specific lemmas' relative frequency between two corpora
(e.g. Modern Croatian vs Modern Serbian, or Modern Croatian vs
Yugoslav-era Croatian) using log-likelihood (G2), the standard
significance test for corpus frequency comparison.

Run lemma_frequency.py on each corpus first to produce the two
input CSVs this script expects.

Usage:
    python compare_frequencies.py --a freq_hr.csv --b freq_sr.csv --words kruh,hljeb,vlak

Reading the G2 column (roughly, 2 degrees of freedom not needed --
this is the 1-word-vs-rest-of-corpus form):
    G2 > 3.84   -> significant at p < 0.05
    G2 > 6.63   -> significant at p < 0.01
    G2 > 10.83  -> significant at p < 0.001
"""

import argparse
import csv
import math


def load_freq(path):
    counts = {}
    total = 0
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            n = int(row["raw_count"])
            counts[row["lemma"]] = n
            total += n
    return counts, total


def log_likelihood(a, total_a, b, total_b):
    """Dunning's log-likelihood (G2) for one word's count across two corpora."""
    expected_a = total_a * (a + b) / (total_a + total_b)
    expected_b = total_b * (a + b) / (total_a + total_b)
    g2 = 0.0
    for observed, expected in ((a, expected_a), (b, expected_b)):
        if observed > 0 and expected > 0:
            g2 += 2 * observed * math.log(observed / expected)
    return g2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a", required=True, help="Frequency CSV for corpus A (from lemma_frequency.py)")
    parser.add_argument("--b", required=True, help="Frequency CSV for corpus B (from lemma_frequency.py)")
    parser.add_argument("--words", required=True, help="Comma-separated lemmas to compare")
    args = parser.parse_args()

    counts_a, total_a = load_freq(args.a)
    counts_b, total_b = load_freq(args.b)

    print(f"{'lemma':<15} {'A per-mil':>12} {'B per-mil':>12} {'G2':>10}")
    for lemma in args.words.split(","):
        lemma = lemma.strip()
        a = counts_a.get(lemma, 0)
        b = counts_b.get(lemma, 0)
        pm_a = (a / total_a) * 1_000_000
        pm_b = (b / total_b) * 1_000_000
        g2 = log_likelihood(a, total_a, b, total_b)
        print(f"{lemma:<15} {pm_a:>12.2f} {pm_b:>12.2f} {g2:>10.2f}")


if __name__ == "__main__":
    main()
