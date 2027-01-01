# CLAUDE.md

Word・Excel 学習サイト（Flask + Frozen-Flask、GitHub Pages で公開）。

- 返答・コメントは日本語。コンテンツは日本語と英語の両方を用意する（下記）。
- コンテンツ（レッスン・クイズ・資格・サイト）は `data/*.json` に置き、テンプレートやPythonにハードコードしない。将来のアプリ化でもJSONを再利用する想定。
- レベルは4段階で固定：1 まずはここから！基本の知識 / 2 毎日の事務で使う定番の知識 / 3 仕事の効率がぐんと上がる知識 / 4 知っていると一目置かれる知識。
- クイズの `answer` は `choices` の0始まりの番号。表示時に選択肢はシャッフルされる。
- GitHub Pages のサブパスで動くよう、リンクは必ず `lurl()`（言語付き url_for）か `url_for()` を使う（FREEZER_RELATIVE_URLS=True）。
- 新しいルートを追加したら `freeze.py` にジェネレーターを追加し、`python freeze.py` でエラーが出ないことを確認する。
- 受験料・試験日はユーザーの要望で資格詳細に掲載（`fee` / `schedule` / `fee_url`、確認日は `checked_at`）。公式サイトで確認できた情報だけを載せ、確認日と「最新情報は公式で確認」の注記を必ず付ける。更新時は確認日も直す。
- 図解は `templates/_figure.html`（レッスン用）と `static/js/quiz.js` の `renderFigure()`（クイズ用）の2か所で描画している。図の種類や見た目を変えるときは両方をそろえる。図の正規化は `app.py` の `normalize_figure()`。
- 背景画像は `static/img/bg.jpg`。カードは半透明の白にして、背景の上でも文字が読めるようにしている。
- 日本語と英語の2言語対応。日本語はルート（/word/...）、英語は /en/ 以下（/en/word/...）。データは日本語が `data/*.json`、英語が `data/en/*.json`。画面の文言は `data/ui.json`（ja/en）に置き、テンプレートでは `t('キー')`、リンクは `lurl()` を使う。
- 日本語のレッスン・クイズを追加・変更したら、`data/en/` の同じ位置にも英訳を追加する（レッスンの id、クイズの順番と `answer` をそろえる）。
- Microsoft 365 の単元は `data/m365.json`（英語は `data/en/m365.json`）。`units[]` ごとに `lessons` と `quiz`（各問題に `level` を付ける）を持つ。プラン内容や対応機能は変わりやすいので、変更時は公式情報で確認し、`note` の確認時期も更新する。
- ショートカット一覧は `data/shortcuts.json`（英語は `data/en/shortcuts.json`）。`no` は使えない版、`unknown` は未確認の版で、書かなければ使える扱い。`web`・`mac` はキーを書き、公式の一覧に記載がなければ `null`。レッスン側の `shortcuts` と食い違わないようにする。
- Androidアプリは `android/`（Kotlin + WebView、サイトを `assets/site/` に同梱）。`data/` やテンプレートを変えたら `python tools/build_android_assets.py` を実行して同梱サイトも更新する。`assets/site/` は自動生成なので直接編集しない。
- GA4 の測定IDは `data/site.json` の `ga4_measurement_id` に入れる（空なら計測タグは出ない）。Androidアプリ用の書き出しではタグを入れない。
