# 論文・公開用の文言集

`[ ]` の部分は実際の値・URL・氏名に置き換えてください。

## 1. 図のキャプション(7_share_bars_jp.png 用)

> 図X 頻出語彙に占める、クロアチア語(hrWaC 2.1)とセルビア語(srWaC 1.1)で頻度差のある語の割合。
> 比較対象は、2コーパス合計で100回以上出現した39,116レンマ(トークン数 124,574,287。2コーパスの出現数の合算)。
> 差のある語は、対数尤度比 G2 がボンフェローニ補正後の基準(G2 ≥ 23.5、α = 0.05)を超え、かつ頻度比が2倍以上(または8倍以上)の語とした。
> トークンの割合は、差のある語の出現数(2コーパス合算)を、比較対象のトークン数で割った値。
> 母集団は、句読点・外国語・略語・数字記号を除く、一般の語と固有名詞。
> 標本のぶれ(基準線・信頼区間)は算出していない。

## 2. 結果の文の型(数値は share_summary.csv の値を使う)

> 比較対象39,116レンマのうち、2倍以上の頻度差を確かに示した語は[ ]%(語彙の違い 29%、発音・綴りの規則的な違い 7%、固有名詞 15%)であった。トークンでは[ ]%(語彙の違い 11%、発音・綴りの違い 6%、固有名詞 [ ]%)であった。8倍以上では、レンマの[ ]%、トークンの[ ]%であった。

数値の出典は `figures/share_summary.csv`。図の割合は四捨五入のため、合計が100にならないことがあります。

## 3. データ・コードの利用可能性

日本語:
> 解析に用いたコーパス(hrWaC 2.1、srWaC 1.1)は CLARIN.SI で公開されている(hdl.handle.net/11356/1064、hdl.handle.net/11356/1063。CC BY-SA 4.0)。解析コード、結果の表と図、実行ログ、統計処理の記録は、Zenodo([ソフトウェアの DOI])および GitHub([URL])で公開している。レンマ頻度表(大容量)は Zenodo([データセットの DOI])で公開している。

English:
> The corpora analysed (hrWaC 2.1 and srWaC 1.1) are available from CLARIN.SI (hdl.handle.net/11356/1064 and hdl.handle.net/11356/1063; CC BY-SA 4.0). The analysis code, result tables and figures, run logs and a record of all statistical procedures are available on Zenodo ([software DOI]) and GitHub ([URL]). The lemma frequency tables are available on Zenodo ([dataset DOI]).

## 4. AI支援の開示(投稿先の方針に合わせて調整)

日本語:
> 解析スクリプトおよび手順書の作成に、生成AI(Claude, Anthropic)の支援を受けた。出力は著者が確認し、計算結果は別の実装による再計算(verify_calculations.py)と手計算で照合した。分類規則と解釈の責任は著者にある。

English:
> Generative AI (Claude, Anthropic) assisted in writing the analysis scripts and documentation. The author reviewed all outputs, checked the calculations against an independent re-implementation (verify_calculations.py) and by hand, and is responsible for the classification rules and interpretation.

## 5. 限界の記述例

> 本分析は各言語1バッチのコーパスに基づく記述的な比較である。ウェブ由来のコーパスは収集サイトの構成が異なり、G2 はトークンの独立を仮定するため有意性は過大になりうる。標本のぶれを示す基準線と信頼区間は算出していない。レンマと品詞はコーパス付属の自動付与で、分類は規則ベースである。したがって割合は、言語間の差の上限に近い目安として扱う。

(「上限に近い目安」とする理由: 方法Aは差のある語の全トークンを数え、標本のぶれによる差も含むため、過大になる方向の偏りがあります。)

## 6. 引用候補(書誌は原典で確認すること)

- Ljubešić, N. & Klubička, F. (2014). {bs,hr,sr}WaC – Web corpora of Bosnian, Croatian and Serbian. WaC-9.
- Dunning, T. (1993). Accurate methods for the statistics of surprise and coincidence. Computational Linguistics, 19(1).
- Rayson, P. & Garside, R. (2000). Comparing corpora using frequency profiling. Workshop on Comparing Corpora (ACL).
- Hardie, A. (2014). Log Ratio – an informal introduction. CASS ブログ.
- Erjavec, T. (2012). MULTEXT-East: morphosyntactic resources for Central and Eastern European languages. Language Resources and Evaluation, 46(1).
- Kilgarriff, A. (2001). Comparing corpora. International Journal of Corpus Linguistics, 6(1).
