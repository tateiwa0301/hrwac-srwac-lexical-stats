"""
classify_differences.py
Split the Croatian-vs-Serbian lemma differences into three groups:

  proper_noun   : lemma is mostly tagged as a proper noun (Np...)
  pronunciation : regular sound/spelling correspondence between the two
                  varieties: ijekavian/ekavian (mlijeko/mleko, rješenje/rešenje,
                  dijete/dete, bijel/beo), dio/deo, milijun/milion,
                  europski/evropski, uopće/uopšte, točka/tačka.
                  Found by generating the possible Serbian-side spelling of
                  each lemma and checking whether it also exists in the data.
  foreign       : lemma is mostly tagged X (foreign words, e.g. English "the")
  lexical       : everything else (different words, plus some noise:
                  typos, abbreviations, web boilerplate, country-specific
                  topics such as currency names)

Input: the two frequency CSVs from lemma_frequency_vert.py
(they must contain the pos_detail column -- re-run that script
with the latest version if they do not).

Each output row also carries the part of speech:
  pos        : most frequent POS of the lemma over both corpora
               (Nc common noun, Np proper noun, V, A, P, R, S, C, M, Q, I, Y, X)
  pos_name   : readable name of pos
  pos_detail : combined distribution, e.g. "Nc:1200|V:30"

Output files (with --prefix hr_vs_sr):
  hr_vs_sr_all.csv, hr_vs_sr_proper.csv,
  hr_vs_sr_pronunciation.csv, hr_vs_sr_lexical.csv

Usage:
    python classify_differences.py --a freq_hr_modern.csv --b freq_sr_modern.csv --prefix hr_vs_sr
"""

import argparse
import csv
import math
import re
from collections import Counter


def parse_detail(text):
    out = Counter()
    for item in text.split("|"):
        if ":" in item:
            k, v = item.rsplit(":", 1)
            out[k] += int(v)
    return out


def load_freq(path):
    counts, detail, proper, total = {}, {}, {}, 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        has_detail = "pos_detail" in cols
        has_proper = "proper_count" in cols
        for row in reader:
            lemma = row["lemma"]
            n = int(row["raw_count"])
            counts[lemma] = n
            total += n
            if has_detail:
                detail[lemma] = parse_detail(row["pos_detail"])
            if has_proper:
                proper[lemma] = int(row["proper_count"])
    return counts, detail, proper, total, has_detail, has_proper


POS_NAMES = {
    "Nc": "Common noun", "Np": "Proper noun", "V": "Verb", "A": "Adjective",
    "P": "Pronoun", "R": "Adverb", "S": "Adposition", "C": "Conjunction",
    "M": "Numeral", "Q": "Particle", "I": "Interjection", "Y": "Abbreviation",
    "X": "Residual (foreign/unknown)",
}


def log_likelihood(a, ta, b, tb):
    ea = ta * (a + b) / (ta + tb)
    eb = tb * (a + b) / (ta + tb)
    g2 = 0.0
    for obs, exp in ((a, ea), (b, eb)):
        if obs > 0 and exp > 0:
            g2 += 2 * obs * math.log(obs / exp)
    return g2


def to_ekavian(w):
    """Ijekavian -> ekavian conversion (jat reflexes only)."""
    w = re.sub(r"ijel$", "eo", w)               # bijel -> beo, cijel -> ceo
    w = w.replace("ije", "e")                    # mlijeko -> mleko, vrijeme -> vreme
    # short jat after a consonant, but NOT the word-final -nje/-lje of suffixes
    # (rješenje -> rešenje, not "rešene")
    w = re.sub(r"(?<=[^aeiou])je(?=.)", "e", w)  # pjesma -> pesma, vidjeti -> videti
    return w


def candidates(w):
    """Possible Serbian-side spellings of a Croatian-side lemma."""
    base = to_ekavian(w)
    out = {base}
    for v in (w, base):
        if len(v) >= 4 or v == "dio":        # dio -> deo (not bio -> beo)
            out.add(re.sub(r"io$", "eo", v))
        out.add(v.replace("ijun", "ion"))    # milijun -> milion
        out.add(v.replace("eu", "ev"))       # europski -> evropski, euro -> evro
        out.add(v.replace("ć", "št"))        # uopće -> uopšte, općina -> opština
        out.add(v.replace("toč", "tač"))     # točka -> tačka
    out.discard(w)
    return {c for c in out if len(c) >= 3}


def find_pairs(totals, pair_min):
    pairs = {}
    for lemma, n in totals.items():
        if n < pair_min or len(lemma) < 3:
            continue
        found = [c for c in candidates(lemma) if totals.get(c, 0) >= pair_min]
        if found:
            best = max(found, key=lambda c: totals[c])
            pairs[lemma] = best
            pairs.setdefault(best, lemma)
    return pairs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--a", required=True, help="Frequency CSV for corpus A (Croatian)")
    p.add_argument("--b", required=True, help="Frequency CSV for corpus B (Serbian)")
    p.add_argument("--label-a", default="hr")
    p.add_argument("--label-b", default="sr")
    p.add_argument("--min-count", type=int, default=100,
                   help="Drop lemmas whose combined count is below this (default 100)")
    p.add_argument("--pair-min", type=int, default=10,
                   help="Minimum count for each member of a pronunciation pair (default 10)")
    p.add_argument("--proper-threshold", type=float, default=0.5,
                   help="Share of proper-noun tags needed to call a lemma a proper noun (default 0.5)")
    p.add_argument("--prefix", default="comparison")
    args = p.parse_args()

    ca, da, pa, ta, hda, hpa = load_freq(args.a)
    cb, db, pb, tb, hdb, hpb = load_freq(args.b)
    la, lb = args.label_a, args.label_b
    use_detail = hda and hdb
    use_proper = use_detail or (hpa and hpb)
    if not use_detail:
        print("WARNING: pos_detail column missing in one or both files -> no POS columns. "
              "Re-run lemma_frequency_vert.py (latest version).")
    if not use_proper:
        print("WARNING: no POS/proper-noun information -> proper nouns cannot be separated.")

    totals = Counter()
    for lemma, n in ca.items():
        totals[lemma] += n
    for lemma, n in cb.items():
        totals[lemma] += n
    pairs = find_pairs(totals, args.pair_min)

    rows = []
    for lemma, tot in totals.items():
        if tot < args.min_count:
            continue
        a, b = ca.get(lemma, 0), cb.get(lemma, 0)
        pm_a, pm_b = a / ta * 1e6, b / tb * 1e6
        ra = (a if a else 0.5) / ta * 1e6
        rb = (b if b else 0.5) / tb * 1e6

        comb = Counter()
        if use_detail:
            comb.update(da.get(lemma, {}))
            comb.update(db.get(lemma, {}))
        if use_detail:
            n_proper, n_all = comb.get("Np", 0), sum(comb.values()) or 1
        elif use_proper:
            n_proper, n_all = pa.get(lemma, 0) + pb.get(lemma, 0), tot
        else:
            n_proper, n_all = 0, 1
        pos = comb.most_common(1)[0][0] if comb else ""

        category, partner = "lexical", ""
        if use_proper and n_proper / n_all >= args.proper_threshold:
            category = "proper_noun"
        elif pos == "X":
            category = "foreign"
        elif lemma in pairs:
            category, partner = "pronunciation", pairs[lemma]

        rows.append({
            "lemma": lemma,
            "pos": pos,
            "pos_name": POS_NAMES.get(pos, ""),
            "category": category,
            "partner": partner,
            f"{la}_count": a,
            f"{lb}_count": b,
            f"{la}_per_million": round(pm_a, 2),
            f"{lb}_per_million": round(pm_b, 2),
            "log_ratio": round(math.log2(ra / rb), 3),
            "G2": round(log_likelihood(a, ta, b, tb), 2),
            "more_frequent_in": la if pm_a > pm_b else lb,
            "pos_detail": "|".join(f"{k}:{v}" for k, v in comb.most_common(4)),
        })

    rows.sort(key=lambda r: r["G2"], reverse=True)

    def write(path, subset):
        if not subset:
            print(f"(no rows for {path})")
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(subset[0].keys()))
            w.writeheader()
            w.writerows(subset)

    write(f"{args.prefix}_all.csv", rows)
    names = {"proper_noun": "proper", "pronunciation": "pronunciation",
             "foreign": "foreign", "lexical": "lexical"}
    for cat, short in names.items():
        write(f"{args.prefix}_{short}.csv", [r for r in rows if r["category"] == cat])

    top = rows[:500]
    print(f"{la}: {ta:,} tokens   {lb}: {tb:,} tokens   lemmas compared: {len(rows):,}")
    print(f"{'category':<15}{'all lemmas':>12}{'top 500 by G2':>16}")
    for cat in names:
        n_all = sum(r["category"] == cat for r in rows)
        n_top = sum(r["category"] == cat for r in top)
        print(f"{cat:<15}{n_all:>12,}{n_top:>16,}")


if __name__ == "__main__":
    main()
