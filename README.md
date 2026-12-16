# Lexical Comparison of Croatian and Serbian Corpora

This repository contains the Python scripts, processed frequency datasets, and visualization code used for the quantitative comparison of Croatian (`hr`) and Serbian (`sr`) vocabulary.

## Overview
Using large-scale web corpora, this project extracts lemma-level frequency distributions, computes relative frequency ratios (`log_ratio`) and statistical significance/reliability scores (Dunning's Log-Likelihood $G^2$), and classifies vocabulary differences between Croatian and Serbian into distinct linguistic categories (proper nouns, regular phonological/orthographic correspondences, foreign words, and lexical differences).

## Data Sources
The frequency data in this repository are derived from the following corpora provided via the CLARIN.SI repository:
* **Croatian:** Croatian web corpus `hrWaC 2.1.14`
* **Serbian:** Serbian web corpus `srWaC 1.1.06`

*Note: Due to corpus licensing restrictions, the original raw text files are not redistributed in this repository. Only aggregated frequency lists and classification results are provided.*

## Repository Structure

### Scripts
* `lemma_frequency_vert.py`: Extracts and aggregates lemma and POS frequencies directly from vertical-format (`hrWaC` / `srWaC`) corpus files, excluding punctuation (`Z` tags).
* `lemma_frequency.py`: Alternative frequency counter for plain-text corpora using `CLASSLA` (included for supplementary/non-vertical texts).
* `compare_all.py`: Aligns Croatian and Serbian frequency lists across all lemmas (above `--min-count`, default `100`) and computes `log_ratio` and Dunning's $G^2$.
* `compare_frequencies.py`: Compares relative frequencies and $G^2$ scores for a specified list of target lemmas.
* `classify_differences.py`: Merges the frequency tables, calculates relative frequency ratios and $G^2$ reliability scores, and classifies lemmas into categories based on POS distributions and orthographic/phonological correspondence rules.
* `plot_differences.py` / `plot_vocab_share.py`: Generates summary plots saved in the `figures/` directory.

### Datasets (`.csv`)
All CSV datasets contain Croatian and Serbian raw/per-million frequencies alongside their relative frequency ratio (`log_ratio` = $\log_2(\text{hr\_per\_million} / \text{sr\_per\_million})$) and statistical reliability/significance score (`G2`, Dunning's log-likelihood):
* `hr_vs_sr_all.csv`: Complete merged dataset of all compared lemmas (`combined count >= 100`), sorted by $G^2$.
* `hr_vs_sr_proper.csv`: Subset of proper nouns (lemmas where `Np` tags account for $\ge 50\%$ of occurrences).
* `hr_vs_sr_pronunciation.csv`: Subset of items exhibiting regular phonological/orthographic correspondences between Croatian and Serbian (e.g., Ijekavian/Ekavian *ije/je* $\leftrightarrow$ *e*, *-io* $\leftrightarrow$ *-eo*, *-ijun* $\leftrightarrow$ *-ion*, *eu* $\leftrightarrow$ *ev*, *ć* $\leftrightarrow$ *št*, *toč-* $\leftrightarrow$ *tač-*), paired with their counterpart (`partner`).
* `hr_vs_sr_foreign.csv`: Subset of foreign/residual items (most frequent POS tag `X`).
* `hr_vs_sr_lexical.csv`: Subset of remaining items representing lexical differences between the two varieties.

### Output
* `figures/`: Figures illustrating category distributions and frequency comparisons.

## Preprocessing & Methodology Notes
1. **Token Filtering & Normalization (`lemma_frequency_vert.py`):** Structural XML markup lines and punctuation tokens (MULTEXT-East tags starting with `Z`) are excluded prior to counting so they do not inflate total token counts. All lemmas are lowercased and aggregated across part-of-speech (POS) tags.
2. **Frequency Filtering & Statistical Metrics (`compare_all.py` / `classify_differences.py`):** Lemmas with a combined raw frequency below `100` (`--min-count 100`) across both corpora are excluded to avoid unreliable frequency ratios. Relative frequencies are normalized per million tokens (IPM). To keep `log_ratio` finite when a lemma has zero occurrences in one corpus, zero counts are smoothed with `0.5` prior to computing $\log_2(\text{IPM}_{\text{hr}} / \text{IPM}_{\text{sr}})$. Statistical reliability/significance is evaluated using Dunning's log-likelihood ($G^2$).
3. **Hierarchical Classification (`classify_differences.py`):** Each lemma is assigned to a single category in the following priority order:
   * **Proper nouns (`proper_noun`):** Lemmas where proper noun tags (`Np`) account for at least 50% (`--proper-threshold 0.5`) of combined occurrences.
   * **Foreign/Residual (`foreign`):** Remaining lemmas whose most frequent combined POS tag is `X`.
   * **Phonological/Orthographic correspondences (`pronunciation`):** Remaining lemmas (length $\ge 3$, minimum count $\ge 10$ per variant) that match a counterpart in the data via rule-based transformations (Ijekavian/Ekavian *ije/je* $\to$ *e*, *-io* $\to$ *-eo*, *-ijun* $\to$ *-ion*, *eu* $\to$ *ev*, *ć* $\to$ *št*, *toč* $\to$ *tač*).
   * **Lexical differences (`lexical`):** All remaining lemmas.
4. **Code Development Note:** The Python scripts in this repository were developed with the assistance of Claude (Sonnet 5.5) through iterative ("vibe coding") prompting; all classification rules, statistical formulas, and outputs were verified by the author.

## Requirements
* Python 3.13 (core extraction, comparison, and classification scripts use only the Python standard library; `matplotlib 3.11.2` is used for plotting scripts).

## Citation
If you use these scripts or datasets in your research, please cite:
> [Your Name]. (2026). *Lexical Comparison of Croatian and Serbian Corpora* [Data set / Software]. Zenodo. https://doi.org/10.5281/zenodo.xxxxxxx
