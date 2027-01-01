# Word・Excelスキル向上道場（Word・Excel 学習サイト）

Word・Excel を、初心者から事務職の実務レベルまで 4 段階で学べる学習サイトです。
Python（Flask）で作成し、Frozen-Flask で静的 HTML に書き出して GitHub Pages で公開します。

## 主な機能

- **学習モード**：Word / Excel それぞれ 4段階のレベルのレッスン（解説・ポイント・ショートカットキー）
  1. まずはここから！基本の知識
  2. 毎日の事務で使う定番の知識
  3. 仕事の効率がぐんと上がる知識
  4. 知っていると一目置かれる知識
- **クイズモード**：レベル別クイズ＋全レベルからランダム 10 問の総合クイズ（解説・復習付き）
- **Microsoft 365 単元**：365 でできること・できないこと、365 の Word / Excel、個人向け・法人向けプランの違い（単元ごとのクイズ付き）
- **ショートカット一覧**：Word / Excel それぞれの一覧表。365・2024・2021・2019・Web版・Mac で使えるかを確認でき、バージョンやキーワードで絞り込める
- **資格一覧／資格詳細**：MOS、日商PC検定などの比較と詳細
- **おすすめ学習サイト**：PowerPoint・Outlook なども含むオフィス系の学習サイト紹介
- 学習済みチェックとクイズの最高記録をブラウザ（localStorage）に保存
- 日本語／英語の切り替え（画面上部のボタン。英語版は /en/ 以下）

## 動かし方

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   / macOS・Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py          # http://127.0.0.1:5000/ で確認
python freeze.py       # build/ に静的サイトを書き出す
```

## フォルダー構成

```
app.py                 Flask アプリ（ページのルーティング）
freeze.py              静的サイト書き出し（GitHub Pages 用）
data/word.json         Word のレッスンとクイズ
data/excel.json        Excel のレッスンとクイズ
data/departments.json  部署別ページ（部署ごとの知識トピックとクイズ）
data/shortcuts.json    ショートカット一覧（バージョン別の対応）
data/m365.json         Microsoft 365 の単元（レッスンとクイズ）
data/certifications.json  資格一覧
data/sites.json        おすすめ学習サイト
data/other_sites.json  サイト下部に表示する、ほかに作成したサイトへのリンク
data/ui.json           画面の文言（日本語・英語）
data/en/               英語版のデータ（data/ 直下の各ファイルの英訳）
static/img/bg.jpg      背景画像
templates/             画面（Jinja2 テンプレート。図解は _figure.html）
static/css/style.css   デザイン
static/js/quiz.js      クイズの動作
static/js/progress.js  学習進捗の保存
.github/workflows/deploy.yml  main へ push すると GitHub Pages に自動公開
```

## コンテンツの追加方法

レッスンやクイズは `data/*.json` を編集するだけで追加できます（プログラムの変更は不要）。

- レッスン：`levels[].lessons[]` に `id`・`title`・`body`・`points`・`shortcuts` を追加
- クイズ：`levels[].quiz[]` に `q`（問題）・`choices`（選択肢）・`answer`（正解の番号、0 始まり）・`explanation`（解説）を追加
- 比較表：Microsoft 365 の単元を含むレッスンに `tables`（`[{"caption": "…", "head": [...], "rows": [[...]]}]`）を追加すると表が表示されます
- 図解：レッスンには `figures`（リスト）、クイズには `figure` を追加すると図が表示されます
  - Excelのシート図：`{"type": "sheet", "formula": "=SUM(B2:B5)", "active": "B6", "range": ["B2:B5"], "highlight": ["C3"], "rows": [["見出し", ...], [...]], "caption": "説明"}`
    （`active`＝太枠のセル、`range`＝色付き範囲、`highlight`＝黄色の強調、`header_row: false` で1行目を見出し扱いしない）
  - 操作手順：`{"type": "steps", "items": ["「挿入」タブ", "「表」", ...]}`
  - 文書レイアウト：`{"type": "doc", "lines": [{"text": "…", "align": "right", "bold": true, "note": "ラベル", "indent": 2, "first": 1}]}`
- サイト下部の「ほかにも作成したサイト」は `data/other_sites.json` で編集できます

## GitHub Pages で公開する

1. このフォルダーを GitHub リポジトリに push する
2. リポジトリの Settings → Pages → Source を「GitHub Actions」にする
3. main ブランチに push するたびに自動でビルド・公開される

## Androidアプリ

`android/` に Android Studio 用のプロジェクトがあります（サイトを同梱したオフライン動作のアプリ）。
開き方・ビルド方法は [android/README.md](android/README.md) を参照してください。
サイトの内容を変えたら `python tools/build_android_assets.py` でアプリ側にも反映します。
