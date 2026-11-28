"""Word・Excel 学習サイト（Flask アプリ）

ローカルで起動:  python app.py  →  http://127.0.0.1:5000/
静的サイト化:    python freeze.py  →  build/ に HTML が出力される
"""
import json
from functools import lru_cache
from pathlib import Path

from flask import Flask, abort, render_template

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

APPS = ("word", "excel")

app = Flask(__name__)
app.config["FREEZER_RELATIVE_URLS"] = True  # GitHub Pages のサブパスでも動くように相対URLで出力
app.config["FREEZER_DESTINATION"] = "build"


@lru_cache(maxsize=None)
def load_json(name: str) -> dict:
    with open(DATA_DIR / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def get_course(app_id: str) -> dict:
    if app_id not in APPS:
        abort(404)
    return load_json(app_id)


def get_level(course: dict, level: int) -> dict:
    for lv in course["levels"]:
        if lv["level"] == level:
            return lv
    abort(404)


@app.context_processor
def inject_globals():
    return {"nav_courses": [load_json(a) for a in APPS]}


@app.route("/")
def index():
    courses = [load_json(a) for a in APPS]
    return render_template("index.html", courses=courses)


@app.route("/<app_id>/")
def course(app_id):
    return render_template("course.html", course=get_course(app_id))


@app.route("/<app_id>/level/<int:level>/")
def lesson(app_id, level):
    c = get_course(app_id)
    return render_template("lesson.html", course=c, lv=get_level(c, level))


@app.route("/<app_id>/level/<int:level>/quiz/")
def level_quiz(app_id, level):
    c = get_course(app_id)
    lv = get_level(c, level)
    questions = [dict(q, level=lv["level"]) for q in lv["quiz"]]
    return render_template(
        "quiz.html",
        course=c,
        lv=lv,
        title=f"{c['name']} レベル{lv['level']}「{lv['title']}」クイズ",
        questions=questions,
        quiz_key=f"{c['id']}-{lv['level']}",
        count=len(questions),
    )


@app.route("/<app_id>/quiz/")
def mixed_quiz(app_id):
    c = get_course(app_id)
    questions = [dict(q, level=lv["level"]) for lv in c["levels"] for q in lv["quiz"]]
    return render_template(
        "quiz.html",
        course=c,
        lv=None,
        title=f"{c['name']} 総合クイズ（全レベルからランダム10問）",
        questions=questions,
        quiz_key=f"{c['id']}-all",
        count=10,
    )


@app.route("/certifications/")
def certifications():
    return render_template("certifications.html", data=load_json("certifications"))


@app.route("/certifications/<cert_id>/")
def certification_detail(cert_id):
    data = load_json("certifications")
    cert = next((c for c in data["items"] if c["id"] == cert_id), None)
    if cert is None:
        abort(404)
    return render_template("certification_detail.html", cert=cert, note=data["note"])


@app.route("/sites/")
def sites():
    return render_template("sites.html", data=load_json("sites"))


if __name__ == "__main__":
    app.run(debug=True)
