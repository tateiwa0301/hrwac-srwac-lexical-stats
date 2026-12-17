# クロアチア語・セルビア語のlemma頻度比較(hrWaC 2.1 × srWaC 1.1)

English summary: Python scripts and results for comparing lemma frequencies between
Croatian (hrWaC 2.1) and Serbian (srWaC 1.1) web corpora with log ratio and
log-likelihood (G2, Bonferroni-corrected), and for splitting the differences into
lexical differences, regular sound/spelling correspondences and proper nouns.

## 何をするか

1. 縦型形式のコーパス(lemma・品詞タグ付き)からlemma別の頻度表を作る
2. 2つの頻度表を比べ、頻度比(log ratio)と対数尤度(G2)を計算する
3. 差のある語を「語彙の違い」「発音・綴りの規則的な違い」「固有名詞」に分ける
4. 差のある語が頻出語彙に占める割合を、図と表にまとめる

統計処理の定義と理由は [STATISTICS.md](STATISTICS.md)、コーパスの出所は [DATA.md](DATA.md)、
変更履歴は [CHANGELOG.md](CHANGELOG.md) にあります。

## 必要なもの

- Python 3.13(確認済み)
- `pip install -r requirements.txt`(matplotlib など)
- コーパス本体(このリポジトリには含みません): [DATA.md](DATA.md) の手順で取得

## 実行(一括)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run_pipeline.py --hr hrWaC2.1.14.xml --sr srWaC1.1.06.xml
```

`results/` に結果、`logs/` に各手順のログと環境の記録(Pythonとパッケージの版、
スクリプトとコーパスのSHA-256)が出ます。最後に `verify_calculations.py` が
数値を独立に再計算して照合します。

## 主なファイル

| ファイル | 役割 |
|---|---|
| `settings.py` | ファイル名・題名・基準値・母集団の定義の設定 |
| `lemma_frequency_vert.py` | lemma頻度表の作成 |
| `classify_differences.py` | 比較・分類(`hr_and_sr_*.csv`) |
| `plot_differences.py`, `plot_vocab_share.py` | 図(`figures/`) |
| `verify_calculations.py` | 数値の検算 |
| `make_validation_sample.py` | 分類の人手検証用サンプルの作成と集計 |
| `record_environment.py`, `run_pipeline.py` | 環境の記録と一括実行 |
| `redact_logs.py` | ログから個人情報を取り除いた公開用コピーの作成 |

## 結果ファイルの列

`hr_and_sr_all.csv`(`abs_log_ratio` の降順):
`lemma, pos, pos_name, category, partner, hr_count, sr_count, hr_per_million,
sr_per_million, log_ratio, abs_log_ratio, G2, more_frequent_in, pos_detail`

## 限界

- 各言語1バッチのみを使用。コーパス間でジャンル・収集サイトの構成が異なる。
- レンマ・品詞はコーパス付属の自動付与。分類は規則ベース。
- G2はトークンの独立を仮定する。ウェブ文書では過大になりうる。
- 標本のぶれを示す基準線・信頼区間は未算出。結果は記述的な値として扱うこと。

詳しくは [STATISTICS.md](STATISTICS.md) の「未実施・限界」を参照。

## ライセンス・引用

- コード: MIT ライセンス([LICENSE](LICENSE))
- 結果の表・図: CC BY-SA 4.0(元のコーパスのライセンスに合わせる)
- 引用: [CITATION.cff](CITATION.cff) / Zenodo の DOI: [DOI を記入]
- コーパス: hrWaC 2.1、srWaC 1.1(CLARIN.SI)。[DATA.md](DATA.md) を参照

## AI支援の開示

スクリプトと文書の作成にAI(Claude Sonnet 5.5, Anthropic)の支援を受けた。計算は
`verify_calculations.py` による独立した再計算で確認した。
