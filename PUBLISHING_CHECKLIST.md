# 公開の手順チェックリスト(私用メモ。公開しない)

## A. 公開前にやること

- [ ] 検算: `python verify_calculations.py ...` が ALL CHECKS PASSED(run_pipeline.py が自動実行)
- [ ] 分類の人手検証: `make_validation_sample.py` で抜き取り → 判定 → `--summarize` で適合率
- [ ] 自分の手で3語を手計算し、結果表と一致することを確認
- [ ] 一括実行を1回やり直す(`python run_pipeline.py --hr ... --sr ...`)。これを「公開する正式な実行」とする
- [ ] DATA.md の空欄(SHA-256・トークン数・収集時期)を埋める
- [ ] LICENSE、CITATION.cff、README の氏名・URL・日付を置き換える
- [ ] CITATION.cff を検証する(不正だと Zenodo の公開に失敗する)

## B. ログの用意と個人情報の除去

1. 一括実行のログは `logs/` に自動で出る(環境・各手順の画面出力・要約)
2. ターミナルの記録(今後の作業): `Start-Transcript -Path logs\session_日付.txt -Append` … 作業 … `Stop-Transcript`
3. 過去に打ったコマンドの履歴(出力は残らない)の場所: `(Get-PSReadLineOption).HistorySavePath`
4. VS Code のログフォルダ全体は公開しない(利用者名・パス・拡張機能の情報が混ざる)。端末の記録だけを公開する
5. 公開用のコピーを作る: `python redact_logs.py logs --outdir logs_public --also 自分のユーザー名 自分の氏名`
6. `logs_public` のファイルを、自分の目で最後まで読む。名前・パス・メール・トークンが残っていないか確認する

## C. GitHub

1. GitHub で新しいリポジトリを作る(Public)
2. 追跡するファイル: スクリプト、settings.py、文書(README、DATA、STATISTICS、CHANGELOG、PAPER_STATEMENTS)、LICENSE、CITATION.cff、requirements.txt、results の小さな表(hr_and_sr_*.csv)、figures、logs_public
3. 追跡しないファイル: `.gitignore` が除外する(コーパス、巨大な頻度表、生ログ、.venv、private)
4. 100MB を超えるファイルは GitHub に置けない。頻度表は Zenodo(データセット)に置く
5. `git add` → `git commit` → `git push`。`git status` で除外が効いているか確認

## D. Zenodo(DOI)

方法1(GitHub連携。コードのDOI):
1. Zenodo に GitHub アカウントでログインする
2. 設定の GitHub の画面で、対象リポジトリのスイッチを入れる(リポジトリは Public)
3. GitHub で Release を作る(タグ例: v1.0.0)。Zenodo が自動で保存して DOI を発行する
4. DOI は Release を作る前には分からない。発行後に README のバッジと論文に書く
5. バージョンごとの DOI と、全版をまとめた DOI(コンセプト DOI)ができる。論文には、特定の版を示すなら版のDOI、全版を指すならコンセプト DOI

方法2(手動アップロード。大きなデータのDOI):
1. Zenodo で New upload → 種別を Dataset にする
2. `results/freq_hr_modern.csv`、`freq_sr_modern.csv`、`hr_and_sr_*.csv`、図、ログ、実行環境の記録をまとめてアップロード
3. ライセンスは CC BY-SA 4.0、「Related works」にソフトウェアのDOI(is supplemented by)を入れる
4. Publish すると DOI が発行される。公開後の中身の差し替えはできない(新しい版を作る)

注意: リポジトリに `.zenodo.json` と `CITATION.cff` の両方があると、Zenodo は `.zenodo.json` を優先し、CITATION.cff は無視する。どちらか一方にする(ここでは CITATION.cff のみ)。

## E. 論文

- [ ] 方法節: STATISTICS.md の内容に沿って書く。割合の分母と母集団の定義を明記
- [ ] 図のキャプション・利用可能性の声明・AI支援の開示: PAPER_STATEMENTS.md
- [ ] 限界(基準線・信頼区間が未実施)を明記
- [ ] DOI を本文と参考文献に入れる
