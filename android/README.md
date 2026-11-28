# Word・Excel道場（Androidアプリ）

Webサイト「Word、Excelスキル向上道場」の内容をそのまま同梱した Android アプリです（Kotlin + WebView）。

- サイトのHTML/CSS/JSを `app/src/main/assets/site/` に同梱しているので、**オフラインで動作**します（INTERNET権限なし）。
- `WebViewAssetLoader` で `https://appassets.androidplatform.net/assets/site/` として読み込むため、学習の進み具合（localStorage）も保存されます。
- 端末の言語が日本語なら日本語、それ以外は英語ページで起動します（画面上部のボタンでいつでも切替可）。
- 外部サイトへのリンク（資格の公式サイトなど）はブラウザで開きます。端末の「戻る」でページを戻ります。

## Android Studio で開く

1. Android Studio（Ladybug 以降推奨）で **File > Open** → このリポジトリの `android` フォルダを選ぶ。
2. 初回は Gradle 同期で Android Gradle Plugin などが自動ダウンロードされます（数分かかります）。
3. エミュレーターか実機を選んで **Run ▶** で起動。

## 配布用ファイルを作る

- **Build > Generate Signed App Bundle / APK** から、Google Play 用は AAB、直接配る場合は APK を作成します。
- キーストア（.jks）は紛失するとアップデートできなくなるので、リポジトリには入れず安全な場所に保管してください（`.gitignore` で除外済み）。

## サイトの内容を更新したとき

レッスンやクイズ（`data/*.json`）を変更したら、リポジトリのルートで次を実行してからアプリをビルドし直します。

```bash
python tools/build_android_assets.py
```

`freeze.py` でサイトを書き出し、`android/app/src/main/assets/site/` を最新の内容に置き換えます。
公開時は `app/build.gradle.kts` の `versionCode`（整数）と `versionName` も上げてください。

## 構成

| ファイル | 内容 |
| --- | --- |
| `app/src/main/java/.../MainActivity.kt` | WebView の設定、戻るボタン、外部リンクの処理 |
| `app/src/main/assets/site/` | 同梱したサイト（自動生成。直接編集しない） |
| `app/src/main/res/` | アプリ名（日/英）、アイコン、テーマ |

## うまくいかないとき

- **Incompatible Gradle JVM version** と出る場合：Gradle 9.1 は Java 17〜25 で動きます。それ以外のJavaが選ばれているときは
  **Settings > Build, Execution, Deployment > Build Tools > Gradle > Gradle JDK** で
  「jbr-21（Android Studio 同梱のJava）」などを選んでから、**File > Sync Project with Gradle Files** を実行してください。
