/* isnady.net — learnapp.js (0.0.65): the pages of Learn (app/learn.php writes them whole) come alive here: the
   plates (learnviz.js), the roads of the hub, the glossary's search and chips, the contents that follow the reading.
   The data of the plates is in the page: window.LEARN_VIZ (app/learn/<lang>.json). */
(function () {
  "use strict";
  const LV = window.LV, D = window.LEARN_VIZ, root = document.querySelector(".lx");
  if (!LV || !D || !root) return;
  LV.termHref = (id) => "/learn/term/" + encodeURIComponent(id) + (D.q || "");
  LV.here = root.dataset.term || null;

  // a term's plate (LV.TERM_PLATE): its place is in the page, the plate itself is learnviz.js's
  root.querySelectorAll("[data-lv-term]").forEach((el) => {
    const p = LV.TERM_PLATE[el.dataset.lvTerm];
    if (p) el.innerHTML = LV.html(p[0], p[1]);
  });

  function draw() {
    const tree = root.querySelector("#lxTree");
    if (tree) LV.tree(tree, D);
    LV.mount(root, D);
  }
  draw();
  // light ↔ dark (site.js): the plates take the colours again
  new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  // the glossary: the terms are in the page, the search and the chips hide the others
  const gloss = root.querySelector("#gloss");
  if (gloss) {
    const input = gloss.querySelector(".lx-search input"), items = [...gloss.querySelectorAll(".lx-term")];
    const none = gloss.querySelector(".lx-empty");
    const fold = (s) => s.toLocaleLowerCase(D.lang).normalize("NFD").replace(/[\u0300-\u036f'’ʿʾ-]/g, "");
    let cat = "";
    const filter = () => {
      const raw = input.value.trim(), q = fold(raw);
      let n = 0;
      for (const a of items) {
        const hit = (!cat || a.dataset.cat === cat) && (!q || fold(a.dataset.find).includes(q) || a.dataset.ar.includes(raw));
        a.hidden = !hit;
        n += hit;
      }
      none.hidden = n > 0;
    };
    input.addEventListener("input", filter);
    gloss.querySelectorAll(".lx-chip[data-cat]").forEach((c) => c.addEventListener("click", () => {
      cat = c.dataset.cat;
      gloss.querySelectorAll(".lx-chip[data-cat]").forEach((o) => o.setAttribute("aria-pressed", String(o === c)));
      filter();
    }));
  }

  // the contents beside an article: the section being read
  const links = [...root.querySelectorAll(".lx-rail a")];
  if (links.length && "IntersectionObserver" in window) {
    const io = new IntersectionObserver((es) => {
      for (const e of es) if (e.isIntersecting) links.forEach((l) => l.classList.toggle("on", l.getAttribute("href") === "#" + e.target.id));
    }, { rootMargin: "-20% 0px -70% 0px" });
    root.querySelectorAll(".lx-s").forEach((s) => io.observe(s));
  }
})();
