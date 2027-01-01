"""Word・Excel 学習サイト（Flask アプリ）

ローカルで起動:  python app.py  →  http://127.0.0.1:5000/
静的サイト化:    python freeze.py  →  build/ に HTML が出力される
"""
import json
import os
import re
from functools import lru_cache
from pathlib import Path

from flask import Flask, abort, render_template, request, url_for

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


def _normalize_m365(data: dict) -> dict:
    for unit in data["units"]:
        _normalize_course({"levels": [unit]})
    return data


def _normalize_course(course: dict) -> dict:
    for lv in course.get("levels", []):
        for ls in lv.get("lessons", []):
            ls["figures"] = [normalize_figure(f) for f in ls.get("figures", [])]
        for q in lv.get("quiz", []):
            if q.get("figure"):
                q["figure"] = normalize_figure(q["figure"])
    return course


LANGS = ("ja", "en")
DEFAULT_LANG = "ja"


@lru_cache(maxsize=None)
def load_json(name: str, lang: str = DEFAULT_LANG) -> dict:
    """data/<name>.json（日本語）または data/en/<name>.json（英語）を読み込む"""
    path = DATA_DIR / f"{name}.json" if lang == DEFAULT_LANG else DATA_DIR / lang / f"{name}.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if name in APPS:
        _normalize_course(data)
    elif name == "departments":
        for g in data["groups"]:
            for d in g["departments"]:
                for tp in d.get("topics", []):
                    tp["figures"] = [normalize_figure(f) for f in tp.get("figures", [])]
                for q in d.get("quiz", []):
                    if q.get("figure"):
                        q["figure"] = normalize_figure(q["figure"])
    elif name == "m365":
        _normalize_m365(data)
    return data


@lru_cache(maxsize=None)
def load_ui() -> dict:
    with open(DATA_DIR / "ui.json", encoding="utf-8") as f:
        return json.load(f)


def current_lang() -> str:
    return (request.view_args or {}).get("lang", DEFAULT_LANG)


def t(key: str, **kwargs) -> str:
    """画面の文言（data/ui.json）を現在の言語で返す"""
    text = load_ui()[key][current_lang()]
    return text.format(**kwargs) if kwargs else text


def _url_for(endpoint: str, **values) -> str:
    # Frozen-Flask（FREEZER_RELATIVE_URLS）が差し替えたテンプレート用 url_for を使い、相対URLにする
    return app.jinja_env.globals.get("url_for", url_for)(endpoint, **values)


def lurl(endpoint: str, **values) -> str:
    """現在の言語を引き継いだ url_for"""
    values.setdefault("lang", current_lang())
    return _url_for(endpoint, **values)


def switch_lang_url(lang: str) -> str:
    """表示中のページの、別の言語版のURL"""
    if not request.endpoint or request.endpoint == "static":
        return _url_for("index", lang=lang)
    values = dict(request.view_args or {})
    values["lang"] = lang
    return _url_for(request.endpoint, **values)


def get_course(app_id: str, lang: str) -> dict:
    if app_id not in APPS:
        abort(404)
    return load_json(app_id, lang)


def get_level(course: dict, level: int) -> dict:
    for lv in course["levels"]:
        if lv["level"] == level:
            return lv
    abort(404)


@app.context_processor
def inject_globals():
    lang = current_lang()
    return {
        "lang": lang,
        "t": t,
        "lurl": lurl,
        "switch_lang_url": switch_lang_url,
        "other_sites": load_json("other_sites", lang)["sites"],
        "js_i18n": {k: v[lang] for k, v in load_ui().items() if k.startswith("js_")},
        "ga4_id": "" if os.environ.get("WEL_NO_ANALYTICS") else load_json("site").get("ga4_measurement_id", "").strip(),
    }


def route(rule: str):
    """日本語（/...）と英語（/en/...）の両方のURLを登録するデコレーター"""
    def decorator(view):
        app.add_url_rule(rule, view.__name__, view, defaults={"lang": DEFAULT_LANG})
        app.add_url_rule("/<any(en):lang>" + rule, view.__name__, view)
        return view
    return decorator


@route("/")
def index(lang):
    courses = [load_json(a, lang) for a in APPS]
    return render_template("index.html", courses=courses, m365=load_json("m365", lang))


@route("/<any(word,excel):app_id>/")
def course(lang, app_id):
    return render_template("course.html", course=get_course(app_id, lang))


@route("/<any(word,excel):app_id>/level/<int:level>/")
def lesson(lang, app_id, level):
    c = get_course(app_id, lang)
    return render_template("lesson.html", course=c, lv=get_level(c, level))


@route("/<any(word,excel):app_id>/level/<int:level>/quiz/")
def level_quiz(lang, app_id, level):
    c = get_course(app_id, lang)
    lv = get_level(c, level)
    questions = [dict(q, level=lv["level"]) for q in lv["quiz"]]
    return render_template(
        "quiz.html",
        course=c,
        lv=lv,
        title=t("quiz_level_title", app=c["name"], level=lv["level"], title=lv["title"]),
        questions=questions,
        quiz_key=f"{c['id']}-{lv['level']}",
        count=len(questions),
    )


@route("/<any(word,excel):app_id>/quiz/")
def mixed_quiz(lang, app_id):
    c = get_course(app_id, lang)
    questions = [dict(q, level=lv["level"]) for lv in c["levels"] for q in lv["quiz"]]
    return render_template(
        "quiz.html",
        course=c,
        lv=None,
        title=t("quiz_mixed_title", app=c["name"]),
        questions=questions,
        quiz_key=f"{c['id']}-all",
        count=10,
    )


def get_m365_unit(data: dict, unit_id: str) -> int:
    """単元の位置（0始まり）を返す"""
    for i, unit in enumerate(data["units"]):
        if unit["id"] == unit_id:
            return i
    abort(404)


@route("/microsoft365/")
def m365(lang):
    return render_template("m365.html", data=load_json("m365", lang))


@route("/microsoft365/<unit_id>/")
def m365_unit(lang, unit_id):
    data = load_json("m365", lang)
    i = get_m365_unit(data, unit_id)
    units = data["units"]
    return render_template(
        "m365_unit.html",
        data=data,
        unit=units[i],
        no=i + 1,
        next_unit=units[i + 1] if i + 1 < len(units) else None,
    )


@route("/microsoft365/<unit_id>/quiz/")
def m365_quiz(lang, unit_id):
    """Microsoft 365 単元のクイズ。各問題は自分の level を持つ"""
    data = load_json("m365", lang)
    unit = data["units"][get_m365_unit(data, unit_id)]
    return render_template(
        "m365_quiz.html",
        data=data,
        unit=unit,
        title=t("m365_quiz_title", title=unit["title"]),
        questions=unit["quiz"],
        quiz_key=f"m365-{unit['id']}",
        count=len(unit["quiz"]),
    )


@route("/<any(word,excel):app_id>/shortcuts/")
def shortcuts(lang, app_id):
    """ショートカット一覧（バージョン別の対応表）"""
    data = load_json("shortcuts", lang)
    other_id = next(a for a in APPS if a != app_id)
    return render_template(
        "shortcuts.html",
        course=get_course(app_id, lang),
        other=get_course(other_id, lang),
        data=data,
        sc=data["apps"][app_id],
    )


@route("/certifications/")
def certifications(lang):
    return render_template("certifications.html", data=load_json("certifications", lang))


@route("/certifications/<cert_id>/")
def certification_detail(lang, cert_id):
    data = load_json("certifications", lang)
    cert = next((c for c in data["items"] if c["id"] == cert_id), None)
    if cert is None:
        abort(404)
    return render_template("certification_detail.html", cert=cert, note=data["note"], checked_at=data.get("checked_at"))


def get_department(dept_id: str, lang: str):
    """部署別データ（data/departments.json）から (グループ, 部署) を返す"""
    for g in load_json("departments", lang)["groups"]:
        for d in g["departments"]:
            if d["id"] == dept_id:
                return g, d
    abort(404)


@route("/departments/")
def departments(lang):
    return render_template("departments.html", data=load_json("departments", lang))


@route("/departments/<dept_id>/")
def department(lang, dept_id):
    group, dept = get_department(dept_id, lang)
    return render_template("department.html", group=group, dept=dept)


@route("/departments/<dept_id>/quiz/")
def department_quiz(lang, dept_id):
    group, dept = get_department(dept_id, lang)
    return render_template(
        "department_quiz.html",
        group=group,
        dept=dept,
        title=t("dept_quiz_title", app=group["name"], dept=dept["name"]),
        questions=dept["quiz"],
        quiz_key=f"dept-{dept['id']}",
        count=len(dept["quiz"]),
    )


@route("/sites/")
def sites(lang):
    return render_template("sites.html", data=load_json("sites", lang))


if __name__ == "__main__":
    app.run(debug=True)
