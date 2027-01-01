"""Flask アプリを静的 HTML に書き出す（GitHub Pages 公開用）。

使い方:  python freeze.py
出力先:  build/   （日本語はルート、英語は build/en/ 以下）
"""
from flask_frozen import Freezer

from app import APPS, LANGS, app, load_json

freezer = Freezer(app)


def _langs():
    for lang in LANGS:
        yield {"lang": lang}


@freezer.register_generator
def index():
    yield from _langs()


@freezer.register_generator
def course():
    for v in _langs():
        for app_id in APPS:
            yield dict(v, app_id=app_id)


@freezer.register_generator
def lesson():
    for v in _langs():
        for app_id in APPS:
            for lv in load_json(app_id, v["lang"])["levels"]:
                yield dict(v, app_id=app_id, level=lv["level"])


@freezer.register_generator
def level_quiz():
    yield from lesson()


@freezer.register_generator
def mixed_quiz():
    yield from course()


@freezer.register_generator
def shortcuts():
    yield from course()


@freezer.register_generator
def m365():
    yield from _langs()


@freezer.register_generator
def m365_unit():
    for v in _langs():
        for unit in load_json("m365", v["lang"])["units"]:
            yield dict(v, unit_id=unit["id"])


@freezer.register_generator
def m365_quiz():
    yield from m365_unit()


@freezer.register_generator
def certifications():
    yield from _langs()


@freezer.register_generator
def certification_detail():
    for v in _langs():
        for c in load_json("certifications", v["lang"])["items"]:
            yield dict(v, cert_id=c["id"])


@freezer.register_generator
def departments():
    yield from _langs()


@freezer.register_generator
def department():
    for v in _langs():
        for g in load_json("departments", v["lang"])["groups"]:
            for d in g["departments"]:
                yield dict(v, dept_id=d["id"])


@freezer.register_generator
def department_quiz():
    yield from department()


@freezer.register_generator
def sites():
    yield from _langs()


if __name__ == "__main__":
    freezer.freeze()
    print("build/ に静的サイトを書き出しました。")
