"""Flask アプリを静的 HTML に書き出す（GitHub Pages 公開用）。

使い方:  python freeze.py
出力先:  build/
"""
from flask_frozen import Freezer

from app import APPS, app, load_json

freezer = Freezer(app)


@freezer.register_generator
def course():
    for app_id in APPS:
        yield {"app_id": app_id}


@freezer.register_generator
def lesson():
    for app_id in APPS:
        for lv in load_json(app_id)["levels"]:
            yield {"app_id": app_id, "level": lv["level"]}


@freezer.register_generator
def level_quiz():
    yield from lesson()


@freezer.register_generator
def mixed_quiz():
    yield from course()


@freezer.register_generator
def certification_detail():
    for c in load_json("certifications")["items"]:
        yield {"cert_id": c["id"]}


if __name__ == "__main__":
    freezer.freeze()
    print("build/ に静的サイトを書き出しました。")
