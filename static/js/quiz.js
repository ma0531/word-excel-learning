// クイズモード：問題をシャッフルして1問ずつ出題し、解説と結果を表示する
(function () {
  const root = document.getElementById("quiz");
  const all = JSON.parse(document.getElementById("quiz-data").textContent);
  const quizKey = root.dataset.quizKey;
  const count = Math.min(Number(root.dataset.count) || all.length, all.length);

  let questions, index, score, wrong;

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
    head.append(el("span", { class: "quiz-count" }, `第 ${index + 1} 問 / 全 ${questions.length} 問`));
    head.append(el("span", { class: `lv-badge lv-${q.level}` }, `Lv.${q.level}`));
    root.append(head);

    const bar = el("div", { class: "quiz-bar" });
    const fill = el("div", { class: "quiz-bar-fill" });
    fill.style.width = `${(index / questions.length) * 100}%`;
    bar.append(fill);
    root.append(bar);

    root.append(el("p", { class: "quiz-q" }, q.q));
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
    fb.append(el("p", { class: "feedback-title" }, correct ? "⭕ 正解！" : "❌ 不正解…"));
    fb.append(el("p", {}, q.explanation));
    const next = el("button", { class: "btn", type: "button" }, index + 1 < questions.length ? "次の問題へ" : "結果を見る");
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
    box.append(el("p", { class: "result-score" }, `${score} / ${total} 問正解（${rate}%）`));
    const msg = rate === 100 ? "全問正解！素晴らしいです。次のレベルにも挑戦しましょう。"
      : rate >= 70 ? "よくできました！間違えた問題を復習して全問正解を目指しましょう。"
      : "もう一度学習モードで復習してから挑戦してみましょう。";
    box.append(el("p", {}, msg));

    if (wrong.length) {
      box.append(el("h2", {}, "間違えた問題の復習"));
      const ul = el("ul", { class: "review" });
      wrong.forEach((q) => {
        const li = el("li");
        li.append(el("p", { class: "review-q" }, q.q));
        li.append(el("p", { class: "review-a" }, `正解：${q.choices[q.answer]}`));
        li.append(el("p", {}, q.explanation));
        ul.append(li);
      });
      box.append(ul);
    }
    const retry = el("button", { class: "btn", type: "button" }, "もう一度挑戦する");
    retry.addEventListener("click", start);
    box.append(retry);
    root.append(box);
  }

  start();
})();
