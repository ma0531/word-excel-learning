// 学習の進み具合をブラウザ（localStorage）に保存・表示する
(function () {
  const DONE_KEY = "wel:done";
  const BEST_KEY = "wel:best";
  // 画面の文言（data/ui.json の js_ で始まるキー。base.html で window.I18N に埋め込み）
  function tr(key, vars = {}) {
    const s = (window.I18N && window.I18N[key]) || key;
    return s.replace(/\{(\w+)\}/g, (_, k) => (k in vars ? vars[k] : `{${k}}`));
  }

  function load(key) {
    try { return JSON.parse(localStorage.getItem(key)) || {}; } catch (e) { return {}; }
  }
  function save(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* 保存できない環境では無視 */ }
  }

  function countDone(prefix) {
    const done = load(DONE_KEY);
    return Object.keys(done).filter((k) => done[k] && k.startsWith(prefix + "-")).length;
  }

  function render() {
    document.querySelectorAll("[data-level-progress]").forEach((el) => {
      const n = countDone(el.dataset.levelProgress);
      el.textContent = tr("js_progress", { n, total: el.dataset.total });
    });
    document.querySelectorAll("[data-course-progress]").forEach((el) => {
      const n = countDone(el.dataset.courseProgress);
      el.textContent = tr("js_progress", { n, total: el.dataset.total });
    });
    const best = load(BEST_KEY);
    document.querySelectorAll("[data-best-score]").forEach((el) => {
      const b = best[el.dataset.bestScore];
      el.textContent = b ? tr("js_best", { score: b.score, total: b.total }) : tr("js_not_tried");
    });
  }

  document.querySelectorAll("[data-lesson-key]").forEach((cb) => {
    const done = load(DONE_KEY);
    cb.checked = !!done[cb.dataset.lessonKey];
    cb.closest(".lesson")?.classList.toggle("is-done", cb.checked);
    cb.addEventListener("change", () => {
      const d = load(DONE_KEY);
      if (cb.checked) d[cb.dataset.lessonKey] = true; else delete d[cb.dataset.lessonKey];
      save(DONE_KEY, d);
      cb.closest(".lesson")?.classList.toggle("is-done", cb.checked);
      render();
    });
  });

  window.WelProgress = {
    saveBest(quizKey, score, total) {
      const best = load(BEST_KEY);
      if (!best[quizKey] || score > best[quizKey].score) {
        best[quizKey] = { score, total };
        save(BEST_KEY, best);
      }
      render();
    },
  };

  render();
})();
