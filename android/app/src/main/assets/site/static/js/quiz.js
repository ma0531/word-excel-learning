// クイズモード：問題をシャッフルして1問ずつ出題し、解説と結果を表示する
(function () {
  const root = document.getElementById("quiz");
  const all = JSON.parse(document.getElementById("quiz-data").textContent);
  const quizKey = root.dataset.quizKey;
  const count = Math.min(Number(root.dataset.count) || all.length, all.length);

  let questions, index, score, wrong;
  // 画面の文言（data/ui.json の js_ で始まるキー。base.html で window.I18N に埋め込み）
  function tr(key, vars = {}) {
    const s = (window.I18N && window.I18N[key]) || key;
    return s.replace(/\{(\w+)\}/g, (_, k) => (k in vars ? vars[k] : `{${k}}`));
  }

  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function el(tag, attrs = {}, text) {
    const e = document.createElement(tag);
    Object.entries(attrs).forEach(([k, v]) => (k === "class" ? (e.className = v) : e.setAttribute(k, v)));
    if (text !== undefined) e.textContent = text;
    return e;
  }

  // 図解の描画（templates/_figure.html と同じHTML構造）
  function renderFigure(fig) {
    const f = el("figure", { class: `fig fig-${fig.type}` });
    if (fig.type === "sheet") {
      const xl = el("div", { class: "xl" });
      const bar = el("div", { class: "xl-bar" });
      bar.append(el("span", { class: "xl-name" }, fig.name_box || ""), el("span", { class: "xl-fx" }, "fx"), el("span", { class: "xl-formula" }, fig.formula || ""));
      const scroll = el("div", { class: "xl-scroll" });
      const table = el("table", { class: "xl-grid" });
      const hr = el("tr");
      hr.append(el("th", { class: "xl-corner" }));
      fig.cols.forEach((c) => hr.append(el("th", {}, c)));
      const thead = el("thead");
      thead.append(hr);
      const tbody = el("tbody");
      fig.grid.forEach((row) => {
        const tr = el("tr");
        tr.append(el("th", {}, String(row.num)));
        row.cells.forEach((cell) => tr.append(el("td", { class: cell.cls }, String(cell.v))));
        tbody.append(tr);
      });
      table.append(thead, tbody);
      scroll.append(table);
      xl.append(bar, scroll);
      f.append(xl);
    } else if (fig.type === "steps") {
      const ol = el("ol", { class: "steps" });
      fig.items.forEach((it, i) => {
        const li = el("li");
        li.append(el("span", { class: "step-no" }, String(i + 1)), el("span", { class: "step-text" }, it));
        ol.append(li);
      });
      f.append(ol);
    } else if (fig.type === "doc") {
      const paper = el("div", { class: "paper" });
      fig.lines.forEach((ln) => {
        const cls = ["pl", `pl-${ln.align || "left"}`];
        if (ln.bold) cls.push("pl-bold");
        if (ln.size) cls.push(`pl-${ln.size}`);
        if (ln.dim) cls.push("pl-dim");
        const d = el("div", { class: cls.join(" ") });
        if (ln.indent) d.style.paddingLeft = `${ln.indent}em`;
        if (ln.first !== undefined) d.style.textIndent = `${ln.first}em`;
        d.append(el("span", { class: "pl-text" }, ln.text));
        if (ln.note) d.append(el("span", { class: "pl-note" }, ln.note));
        paper.append(d);
      });
      f.append(paper);
    }
    if (fig.caption) f.append(el("figcaption", {}, fig.caption));
    return f;
  }

  function start() {
    // 選択肢の順番もシャッフルし、正解の位置を付け直す
    questions = shuffle(all).slice(0, count).map((q) => {
      const order = shuffle(q.choices.map((_, i) => i));
      return { ...q, choices: order.map((i) => q.choices[i]), answer: order.indexOf(q.answer) };
    });
    index = 0;
    score = 0;
    wrong = [];
    showQuestion();
  }

  function showQuestion() {
    const q = questions[index];
    root.innerHTML = "";
    const head = el("div", { class: "quiz-head" });
    head.append(el("span", { class: "quiz-count" }, tr("js_question_count", { n: index + 1, total: questions.length })));
    head.append(el("span", { class: `lv-badge lv-${q.level}` }, `Lv.${q.level}`));
    root.append(head);

    const bar = el("div", { class: "quiz-bar" });
    const fill = el("div", { class: "quiz-bar-fill" });
    fill.style.width = `${(index / questions.length) * 100}%`;
    bar.append(fill);
    root.append(bar);

    root.append(el("p", { class: "quiz-q" }, q.q));
    if (q.figure) root.append(renderFigure(q.figure));
    const list = el("div", { class: "choices" });
    q.choices.forEach((c, i) => {
      const b = el("button", { class: "choice", type: "button" }, c);
      b.addEventListener("click", () => answer(i, list));
      list.append(b);
    });
    root.append(list);
  }

  function answer(choice, list) {
    const q = questions[index];
    const correct = choice === q.answer;
    if (correct) score++; else wrong.push(q);

    [...list.children].forEach((b, i) => {
      b.disabled = true;
      if (i === q.answer) b.classList.add("is-correct");
      else if (i === choice) b.classList.add("is-wrong");
    });

    const fb = el("div", { class: `feedback ${correct ? "ok" : "ng"}` });
    fb.append(el("p", { class: "feedback-title" }, correct ? tr("js_correct") : tr("js_wrong")));
    fb.append(el("p", {}, q.explanation));
    const next = el("button", { class: "btn", type: "button" }, index + 1 < questions.length ? tr("js_next") : tr("js_result"));
    next.addEventListener("click", () => {
      index++;
      index < questions.length ? showQuestion() : showResult();
    });
    fb.append(next);
    root.append(fb);
    next.focus();
  }

  function showResult() {
    const total = questions.length;
    const rate = Math.round((score / total) * 100);
    window.WelProgress?.saveBest(quizKey, score, total);

    root.innerHTML = "";
    const box = el("div", { class: "result" });
    box.append(el("p", { class: "result-score" }, tr("js_score", { score, total, rate })));
    const msg = rate === 100 ? tr("js_msg_perfect")
      : rate >= 70 ? tr("js_msg_good")
      : tr("js_msg_retry");
    box.append(el("p", {}, msg));

    if (wrong.length) {
      box.append(el("h2", {}, tr("js_review")));
      const ul = el("ul", { class: "review" });
      wrong.forEach((q) => {
        const li = el("li");
        li.append(el("p", { class: "review-q" }, q.q));
        li.append(el("p", { class: "review-a" }, tr("js_answer", { answer: q.choices[q.answer] })));
        li.append(el("p", {}, q.explanation));
        ul.append(li);
      });
      box.append(ul);
    }
    const retry = el("button", { class: "btn", type: "button" }, tr("js_retry"));
    retry.addEventListener("click", start);
    box.append(retry);
    root.append(box);
  }

  start();
})();
