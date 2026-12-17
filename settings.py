"""
settings.py
設定を1か所で管理するファイル。
ファイル名・図の題名・日本語ラベル・集計の基準値は、ここを書き換えると
全スクリプトに反映される(コマンドの引数で一時的に上書きすることもできる)。
変更したら CHANGELOG.md に1行記録しておくこと。
"""

# ---- 1. 比較する2つのコーパスの短い名前 ------------------------------------
LABEL_A = "hr"   # クロアチア語(log ratio が正 = こちらで多い)
LABEL_B = "sr"   # セルビア語(log ratio が負 = こちらで多い)
LANGUAGE_NAMES_JA = {"hr": "クロアチア語", "sr": "セルビア語"}

# ---- 2. 出力ファイル名 ------------------------------------------------------
# 比較結果: <FILE_PREFIX>_all.csv / _proper.csv / _pronunciation.csv /
#           _foreign.csv / _lexical.csv
FILE_PREFIX = "hr_and_sr"

# 図のファイル名(plot_*.py が --outdir のフォルダに書き出す)
FIG_FILES = {
    "hist": "1_hist_log_ratio.png",
    "volcano": "2_volcano.png",
    "top_lexical": "3_top_lexical.png",
    "share_bars": "4_share_bars.png",
    "threshold_curve": "5_threshold_curve.png",
    "share_by_pos": "6_share_by_pos.png",
    "share_bars_jp": "7_share_bars_jp.png",
}
SHARE_SUMMARY_FILE = "share_summary.csv"

# ---- 3. 母集団(数える語)の定義 --------------------------------------------
# タグの1文字目がここに含まれるトークンは数えない(lemma_frequency_vert.py)。
#   Z = 句読点,  X = 外国語・誤字・URL など(Residual),  Y = 略語
EXCLUDE_TAG_INITIALS = "ZXY"
# True なら、レンマに文字が1つもないトークン(数字だけ・記号だけ)も数えない
REQUIRE_ALPHABETIC_LEMMA = True

# ---- 4. 比較・分類・集計の基準値 -------------------------------------------
MIN_COUNT = 100          # 2コーパス合計がこの回数未満のレンマは比較しない
PAIR_MIN = 10            # 発音・綴りの対応語の最小頻度(各語)
PROPER_THRESHOLD = 0.5   # Np タグの割合がこれ以上なら固有名詞
ALPHA = 0.05             # 有意水準(ボンフェローニ補正前)
MIN_LOG_RATIO = 1.0      # 差ありとみなす log ratio の絶対値(1 = 2倍)
SHARE_THRESHOLDS = [1.0, 3.0]   # 割合を出す閾値(1 = 2倍, 3 = 8倍)
POS_THRESHOLD = 1.0      # 品詞別の図で使う閾値
MIN_POS_LEMMAS = 200     # 品詞別の図に出す品詞の最小レンマ数

# ---- 5. カテゴリの名前 ------------------------------------------------------
CATEGORY_LABELS = {
    "en": {"lexical": "lexical difference",
           "pronunciation": "sound difference",
           "proper_noun": "proper noun",
           "foreign": "foreign word (X)",
           "none": "no clear difference"},
    "ja": {"lexical": "語彙の差異",
           "pronunciation": "発音の差異",
           "proper_noun": "固有名詞",
           "foreign": "外国語",
           "none": "明確な差なし"},
}

# ---- 6. 図の題名(疑問形にしない)-------------------------------------------
# {a} {b} は LABEL_A / LABEL_B(日本語版は LANGUAGE_NAMES_JA)に置き換わる
TITLES_EN = {
    "hist": "Distribution of frequency differences between {a} and {b}",
    "volcano": "Volcano plot of lemma frequency differences between {a} and {b} (labels = top lexical lemmas)",
    "top_lexical": "Lexical lemmas with the most reliable differences",
    "threshold_curve": "Share of vocabulary with a difference of at least the given size ({a} and {b})",
    "share_by_pos": "Share of lemmas with a reliable difference, by part of speech ({a} and {b})",
}

# 4_share_bars(英語)と 7_share_bars_jp(日本語)の文言
SHARE_BARS_TEXT = {
    "en": {
        "title": "Share of the frequent vocabulary that differs between {a} and {b}",
        "subtitle": "{n:,} lemmas (combined count >= {min_total}), {n_tok:,} tokens; reliable = G2 >= {thr:.1f}",
        "xlabel": "% of compared vocabulary",
        "lemmas": "lemmas",
        "tokens": "tokens",
        "fold": "(>= {fold:g}x difference)",
    },
    "ja": {
        "title": "頻出語彙に占める、{a}と{b}で頻度差のある語の割合",
        "subtitle": "比較したlemmas {n:,}語(合計で{min_total}回以上)、tokens {n_tok:,}、有意の基準 G2 ≥ {thr:.1f}",
        "xlabel": "比較した語彙に占める割合(%)",
        "lemmas": "lemmas",
        "tokens": "tokens",
        "fold": "({fold:g}倍以上の差)",
    },
}

# ---- 7. 色 ------------------------------------------------------------------
COLORS = {"lexical": "#0072B2", "pronunciation": "#E69F00",
          "proper_noun": "#8C8C8C", "foreign": "#CC79A7"}
NONE_COLOR = "#E6E6E6"

# ---- 8. 日本語フォントの候補(先頭から順に、入っているものを使う)---------
JA_FONT_CANDIDATES = [
    "Yu Gothic", "Meiryo", "MS Gothic",                      # Windows
    "Hiragino Sans", "Hiragino Kaku Gothic ProN",            # macOS
    "Noto Sans CJK JP", "Noto Sans JP", "IPAexGothic", "IPAGothic", "TakaoGothic",  # Linux / Colab
]
