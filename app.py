"""Word・Excel 学習サイト（Flask アプリ）

ローカルで起動:  python app.py  →  http://127.0.0.1:5000/
静的サイト化:    python freeze.py  →  build/ に HTML が出力される
"""
import json
import re
from functools import lru_cache
from pathlib import Path

from flask import Flask, abort, render_template

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

APPS = ("word", "excel")

app = Flask(__name__)
app.config["FREEZER_RELATIVE_URLS"] = True  # GitHub Pages のサブパスでも動くように相対URLで出力
app.config["FREEZER_DESTINATION"] = "build"




# ---------------------------------------------------------------------------
# 図解（figure）の正規化
#   data/*.json の lessons[].figures[] と quiz[].figure に書いた図の定義を、
#   テンプレートと quiz.js がそのまま描画できる形に変換する。
#   type: "sheet"（Excelのシート図） / "steps"（操作手順） / "doc"（文書レイアウト）
# ---------------------------------------------------------------------------
_CELL_RE = re.compile(r"^([A-Z]+)(\d+)$")


def _col_to_num(col: str) -> int:
    n = 0
    for ch in col:
        n = n * 26 + (ord(ch) - 64)
    return n


def _num_to_col(n: int) -> str:
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def _expand(refs):
    """["C3", "B2:B5"] → {(2, 3), (2, 2), ...}（列番号, 行番号）の集合"""
    out = set()
    for ref in refs or []:
        a, _, b = ref.partition(":")
        m1 = _CELL_RE.match(a)
        m2 = _CELL_RE.match(b or a)
        if not (m1 and m2):
            continue
        c1, r1 = _col_to_num(m1.group(1)), int(m1.group(2))
        c2, r2 = _col_to_num(m2.group(1)), int(m2.group(2))
        for c in range(min(c1, c2), max(c1, c2) + 1):
            for r in range(min(r1, r2), max(r1, r2) + 1):
                out.add((c, r))
    return out


def normalize_figure(fig: dict) -> dict:
    if not fig or fig.get("_normalized"):
        return fig
    if fig.get("type") == "sheet":
        start_col = _col_to_num(fig.get("start_col", "A"))
        start_row = fig.get("start_row", 1)
        rows = fig.get("rows", [])
        width = max((len(r) for r in rows), default=0)
        active = _expand([fig["active"]]) if fig.get("active") else set()
        hl = _expand(fig.get("highlight"))
        sel = _expand(fig.get("range"))
        header_row = fig.get("header_row", True)
        grid = []
        for i, row in enumerate(rows):
            r = start_row + i
            cells = []
            for j in range(width):
                c = start_col + j
                v = row[j] if j < len(row) else ""
                cls = []
                if header_row and i == 0:
                    cls.append("th")
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    cls.append("num")
                    v = f"{v:,}" if isinstance(v, int) and abs(v) >= 10000 else str(v)
                if (c, r) in sel:
                    cls.append("sel")
                if (c, r) in hl:
                    cls.append("hl")
                if (c, r) in active:
                    cls.append("active")
                cells.append({"v": v, "cls": " ".join(cls)})
            grid.append({"num": r, "cells": cells})
        fig["cols"] = [_num_to_col(start_col + j) for j in range(width)]
        fig["grid"] = grid
        fig.setdefault("name_box", fig.get("active", ""))
    fig["_normalized"] = True
    return fig


def _normalize_course(course: dict) -> dict:
    for lv in course.get("levels", []):
        for ls in lv.get("lessons", []):
            ls["figures"] = [normalize_figure(f) for f in ls.get("figures", [])]
        for q in lv.get("quiz", []):
            if q.get("figure"):
                q["figure"] = normalize_figure(q["figure"])
    return course


@lru_cache(maxsize=None)
def load_json(name: str) -> dict:
    with open(DATA_DIR / f"{name}.json", encoding="utf-8") as f:
        data = json.load(f)
    if name in APPS:
        _normalize_course(data)
    return data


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
    return {"nav_courses": [load_json(a) for a in APPS], "other_sites": load_json("other_sites")["sites"]}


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
