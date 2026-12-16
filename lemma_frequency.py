"""
lemma_frequency.py
Lemma-based frequency counting for Croatian / Serbian corpora using CLASSLA.

Usage:
    python lemma_frequency.py --input corpus.txt --lang hr --output freq_hr.csv
    python lemma_frequency.py --input corpus.txt --lang sr --output freq_sr.csv

Notes:
    - Use --lang hr for Croatian, --lang sr for Serbian.
    - Use --nonstandard only for informal/internet text (social media, forums).
      For formal writing (parliamentary records, literature, news -- including
      Yugoslav-era text), leave it off; the standard model is the right one.
    - The first run for a given language downloads its model automatically
      (a few hundred MB). It is cached locally (~/classla_resources by
      default) so later runs are fast.
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

import classla


def ensure_model(lang: str, nonstandard: bool = False) -> None:
    """Download the CLASSLA model for `lang` if not already present."""
    kwargs = {"type": "nonstandard"} if nonstandard else {}
    classla.download(lang, **kwargs)


def build_pipeline(lang: str, nonstandard: bool = False) -> classla.Pipeline:
    kwargs = {"type": "nonstandard"} if nonstandard else {}
    # tokenize + pos + lemma is enough for frequency counting; skipping
    # ner/depparse makes this noticeably faster on large corpora.
    return classla.Pipeline(lang, processors="tokenize,pos,lemma", **kwargs)


def lemma_counts(nlp: classla.Pipeline, text: str) -> Counter:
    doc = nlp(text)
    counts = Counter()
    for sentence in doc.sentences:
        for word in sentence.words:
            if word.upos == "PUNCT":
                continue
            counts[word.lemma.lower()] += 1
    return counts


def normalize_per_million(counts: Counter) -> dict:
    total = sum(counts.values())
    return {lemma: (n / total) * 1_000_000 for lemma, n in counts.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Path to plain-text corpus file (UTF-8)")
    parser.add_argument("--lang", required=True, choices=["hr", "sr"], help="Language code")
    parser.add_argument("--nonstandard", action="store_true",
                         help="Use the non-standard/internet-text model instead of the standard one")
    parser.add_argument("--output", default="lemma_frequency.csv", help="Output CSV path")
    args = parser.parse_args()

    text = Path(args.input).read_text(encoding="utf-8")

    ensure_model(args.lang, args.nonstandard)
    nlp = build_pipeline(args.lang, args.nonstandard)

    counts = lemma_counts(nlp, text)
    per_million = normalize_per_million(counts)

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["lemma", "raw_count", "per_million"])
        for lemma, raw in counts.most_common():
            writer.writerow([lemma, raw, round(per_million[lemma], 2)])

    print(f"Total tokens (excl. punctuation): {sum(counts.values())}")
    print(f"Unique lemmas: {len(counts)}")
    print(f"Saved frequency table to {args.output}")


if __name__ == "__main__":
    main()
