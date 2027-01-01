// ショートカット一覧：バージョンとキーワードで絞り込む
(function () {
  const form = document.getElementById("sc-filter");
  const version = document.getElementById("sc-version");
  const search = document.getElementById("sc-search");
  const count = document.getElementById("sc-count");
  const rows = [...document.querySelectorAll(".sc-table tbody tr")];

  // 全角・半角、大文字・小文字、空白の違いを無視して比べる
  const normalize = (s) => s.normalize("NFKC").toLowerCase().replace(/\s+/g, "");
  const texts = rows.map((r) => normalize(r.textContent));

  function apply() {
    const v = version.value;
    const word = normalize(search.value);
    let n = 0;
    rows.forEach((row, i) => {
      const show = (!v || row.dataset.avail.split(" ").includes(v)) && texts[i].includes(word);
      row.hidden = !show;
      if (show) n++;
    });
    // 該当する行がない分類は見出しごと隠す
    document.querySelectorAll(".sc-cat").forEach((cat) => {
      cat.hidden = !cat.querySelector("tbody tr:not([hidden])");
    });
    count.textContent = window.I18N.js_sc_count.replace("{n}", n).replace("{total}", rows.length);
  }

  form.hidden = false;
  form.addEventListener("submit", (e) => e.preventDefault());
  version.addEventListener("change", apply);
  search.addEventListener("input", apply);
  apply();
})();
