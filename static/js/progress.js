// 学習の進み具合をブラウザ（localStorage）に保存・表示する
(function () {
  const DONE_KEY = "wel:done";
  const BEST_KEY = "wel:best";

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
      el.textContent = `学習済み：${n} / ${el.dataset.total} レッスン`;
    });
    document.querySelectorAll("[data-course-progress]").forEach((el) => {
      const n = countDone(el.dataset.courseProgress);
      el.textContent = `学習済み：${n} / ${el.dataset.total} レッスン`;
    });
    const best = load(BEST_KEY);
    document.querySelectorAll("[data-best-score]").forEach((el) => {
      const b = best[el.dataset.bestScore];
      el.textContent = b ? `これまでの最高記録：${b.score} / ${b.total} 問正解` : "まだ挑戦していません。全問正解を目指しましょう！";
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
