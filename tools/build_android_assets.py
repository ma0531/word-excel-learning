"""サイトを静的書き出しして Android アプリの assets にコピーする。

使い方（リポジトリのルートで）:
    python tools/build_android_assets.py

data/*.json などサイトの内容を変えたら、このスクリプトを実行してから
Android Studio でアプリをビルドし直してください。
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
DEST = ROOT / "android" / "app" / "src" / "main" / "assets" / "site"


def main() -> None:
    # アプリはオフライン動作なので GA4 タグは入れない
    env = dict(os.environ, WEL_NO_ANALYTICS="1")
    subprocess.run([sys.executable, "freeze.py"], cwd=ROOT, check=True, env=env)
    if not (BUILD / "index.html").exists():
        sys.exit("build/index.html が見つかりません。freeze.py の出力を確認してください。")
    if DEST.exists():
        shutil.rmtree(DEST)
    shutil.copytree(BUILD, DEST)
    files = sum(1 for p in DEST.rglob("*") if p.is_file())
    print(f"{files} ファイルを {DEST.relative_to(ROOT)} にコピーしました。")


if __name__ == "__main__":
    main()
