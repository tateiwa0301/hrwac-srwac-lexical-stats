"""
lemma_frequency_vert.py
Count lemma frequency directly from a CLARIN.SI "vertical" format
corpus (hrWaC, srWaC, CLASSLA-web). These corpora are already
lemmatized, so classla is not needed.

hrWaC 2.1 token lines have 4 tab-separated columns:
    0: word form   1: diacritic-restored form   2: LEMMA   3: tag
so the defaults below are --lemma-col 2 --tag-col 3. Check srWaC
separately (open it and look at a few token lines) in case its
column order differs.

WHICH TOKENS ARE COUNTED (the "population" of the later percentages)
  excluded : tokens whose tag starts with Z (punctuation), X (foreign words,
             typos, URLs ...) or Y (abbreviations)   [settings.EXCLUDE_TAG_INITIALS]
  excluded : tokens whose lemma has no letter at all (digits, symbols)
             [settings.REQUIRE_ALPHABETIC_LEMMA]
  counted  : everything else = ordinary words and proper nouns (Np)
The number of excluded tokens per reason is printed and saved in
<output>.log.json, so the population can be reported exactly.

Output CSV columns:
  lemma, raw_count, per_million,
  proper_count : occurrences tagged as proper nouns (tag starts with "Np")
  pos          : most frequent part of speech of the lemma
                 (Nc common noun, Np proper noun, V verb, A adjective,
                  P pronoun, R adverb, S adposition, C conjunction,
                  M numeral, Q particle, I interjection)
  pos_detail   : full distribution, e.g. "Nc:900|V:30"

Usage:
    python lemma_frequency_vert.py --input hrWaC2.1.14.xml --output freq_hr_modern.csv

Optional: --content-only writes only nouns, verbs, adjectives and adverbs
(tags starting with N, V, A, R). per_million is still computed against ALL
counted tokens. Use that file for browsing; run the comparison scripts on
the normal (full) CSV, because they take the corpus total from the CSV itself.
"""

import argparse
import csv
import datetime
import json
import sys
from collections import Counter, defaultdict

import settings

CONTENT = ("N", "V", "A", "R")


def pos_key(tag: str) -> str:
    """Nouns keep their type (Nc/Np); every other category is its first letter."""
    return tag[:2] if tag[:1] == "N" else tag[:1]


def lemma_counts(path, lemma_col, tag_col, exclude_initials, require_alpha, encoding="utf-8"):
    by_key = defaultdict(Counter)   # pos key -> Counter(lemma)
    n_tokens = 0
    excluded = Counter()            # reason -> number of tokens
    with open(path, encoding=encoding, errors="replace") as f:
        for i, line in enumerate(f, start=1):
            if i % 5_000_000 == 0:
                print(f"  ... {i:,} lines read, {n_tokens:,} tokens counted", flush=True)
            line = line.rstrip("\n")
            if not line or line.startswith("<"):
                continue  # structural markup: <p ...>, <s>, </s>, <g/>, etc.
            cols = line.split("\t")
            if len(cols) <= max(lemma_col, tag_col):
                continue
            tag = cols[tag_col]
            if tag[:1] in exclude_initials:
                excluded[f"tag {tag[:1]}"] += 1
                continue
            lemma = cols[lemma_col].strip().lower()
            if not lemma:
                continue
            if require_alpha and not any(ch.isalpha() for ch in lemma):
                excluded["no letter in lemma (digits/symbols)"] += 1
                continue
            by_key[pos_key(tag)][sys.intern(lemma)] += 1
            n_tokens += 1
    return by_key, n_tokens, excluded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Path to the vertical-format corpus file")
    parser.add_argument("--lemma-col", type=int, default=2,
                        help="0-indexed lemma column (default 2, as in hrWaC 2.1)")
    parser.add_argument("--tag-col", type=int, default=3,
                        help="0-indexed tag column (default 3)")
    parser.add_argument("--exclude-tags", default=settings.EXCLUDE_TAG_INITIALS,
                        help=f"first letters of tags to leave out (default {settings.EXCLUDE_TAG_INITIALS})")
    parser.add_argument("--keep-nonalpha", action="store_true",
                        help="also count tokens whose lemma has no letter (digits, symbols)")
    parser.add_argument("--content-only", action="store_true",
                        help="write only nouns/verbs/adjectives/adverbs (for browsing, not for the comparison scripts)")
    parser.add_argument("--output", default="lemma_frequency.csv")
    args = parser.parse_args()

    require_alpha = settings.REQUIRE_ALPHABETIC_LEMMA and not args.keep_nonalpha
    by_key, total, excluded = lemma_counts(args.input, args.lemma_col, args.tag_col,
                                           args.exclude_tags, require_alpha)

    counts = Counter()
    for key, c in by_key.items():
        if args.content_only and key[:1] not in CONTENT:
            continue
        counts.update(c)
    proper = by_key.get("Np", Counter())

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["lemma", "raw_count", "per_million", "proper_count", "pos", "pos_detail"])
        for lemma, raw in counts.most_common():
            dist = sorted(((c[lemma], k) for k, c in by_key.items() if lemma in c), reverse=True)
            detail = "|".join(f"{k}:{n}" for n, k in dist)
            writer.writerow([lemma, raw, round(raw / total * 1_000_000, 2),
                             proper.get(lemma, 0), dist[0][1], detail])

    log = {
        "script": "lemma_frequency_vert.py",
        "run_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "input": args.input,
        "output": args.output,
        "lemma_col": args.lemma_col,
        "tag_col": args.tag_col,
        "excluded_tag_initials": args.exclude_tags,
        "require_alphabetic_lemma": require_alpha,
        "content_only": args.content_only,
        "counted_tokens": total,
        "excluded_tokens": dict(excluded),
        "unique_lemmas": len(counts),
    }
    with open(args.output + ".log.json", "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)

    print(f"Counted tokens (ordinary words and proper nouns): {total:,}")
    for reason, n in sorted(excluded.items()):
        print(f"  excluded - {reason}: {n:,}")
    print(f"Unique lemmas: {len(counts):,}")
    print(f"Saved frequency table to {args.output} (and {args.output}.log.json)")


if __name__ == "__main__":
    main()
