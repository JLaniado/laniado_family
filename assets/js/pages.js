/* ===================================================================
   The Laniado Family: page-specific behaviour.
   Home opening and the twelve-generation ladder; the story index;
   the bookshelf; the records chart and table.
   =================================================================== */
(function () {
  "use strict";
  const L = window.Laniado || {};
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const onScroll = (fn) => {
    let p = false;
    window.addEventListener("scroll", () => { if (!p) { p = true; requestAnimationFrame(() => { p = false; fn(); }); } }, { passive: true });
    window.addEventListener("resize", fn);
    fn();
  };

  /* ------------------------------------------------------------ home */
  const opening = $(".opening");
  if (opening) {
    const go = () => opening.classList.add("go");
    if (reduced) go();
    else Promise.race([document.fonts ? document.fonts.ready : Promise.resolve(), new Promise((r) => setTimeout(r, 1800))]).then(() => requestAnimationFrame(go));
  }
  const ladder = $("[data-ladder]");
  if (ladder) {
    const lis = $$("li", ladder);
    onScroll(() => {
      const r = ladder.getBoundingClientRect();
      const mark = window.innerHeight * 0.6;
      const p = Math.max(0, Math.min(1, (mark - r.top) / r.height));
      ladder.style.setProperty("--lp", reduced ? 1 : p.toFixed(4));
      lis.forEach((li) => li.classList.toggle("on", reduced || li.getBoundingClientRect().top + 22 < mark));
    });
  }

  /* --------------------------------------------------------- stories */
  const sIndex = $(".story-index");
  if (sIndex && L.spy) {
    const links = $$("a", sIndex);
    const stories = links.map((a) => document.getElementById(a.getAttribute("href").slice(1))).filter(Boolean);
    L.spy(stories, (s) => {
      links.forEach((a) => a.classList.toggle("on", a.getAttribute("href") === "#" + s.id));
      const on = links.find((a) => a.classList.contains("on"));
      if (on && sIndex.scrollHeight > sIndex.clientHeight) {
        const r = on.getBoundingClientRect(), b = sIndex.getBoundingClientRect();
        if (r.top < b.top || r.bottom > b.bottom) sIndex.scrollTop += r.top - b.top - b.height / 2;
      }
    });
  }

  /* -------------------------------------------------------- bookshelf */
  const dlg = $(".book-dialog");
  if (dlg) {
    const books = $$(".book");
    const pgL = $(".pg-l", dlg), h2 = $(".pg-r h2", dlg), en = $(".bk-en", dlg), dl = $(".pg-r dl", dlg), kick = $(".bk-k", dlg);
    let cur = 0, opener = null;
    const esc = (s) => String(s || "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    const fill = (b) => {
      const d = b.dataset;
      cur = books.indexOf(b);
      const lost = !!d.lost;
      kick.textContent = lost ? "Lost or never printed" : `Sefer ${books.filter((x) => !x.dataset.lost).indexOf(b) + 1} of ${books.filter((x) => !x.dataset.lost).length}`;
      h2.textContent = d.he;
      en.textContent = d.en;
      const root = L.root || "";
      pgL.innerHTML = d.img
        ? `<img src="${root}assets/images/${d.img}" alt="Title page of ${esc(d.en)}">`
        : `<div class="tp${lost ? " lost" : ""}"><span class="tp-he" lang="he" dir="rtl">${esc(d.he)}</span><span class="tp-rule"></span><span class="tp-by">${esc(d.who)}</span><span class="tp-yr">${lost ? "lost" : esc(d.printed)}</span></div>`;
      const rows = lost
        ? [["Author", esc(d.who)], ["What is known", esc(d.note)]]
        : [["Author", d.href ? `<a href="${esc(d.href)}">${esc(d.who)}</a>` : esc(d.who)], ["Subject", esc(d.subj)], ["Written", esc(d.written)], ["Printed", esc(d.printed)],
           ["Read it", d.read ? `<a class="read-pdf" href="${esc(root + d.read)}" target="_blank" rel="noopener">The ${esc(d.readEd)} printing${d.read2 ? ", part 1" : ""}</a>${d.read2 ? ` · <a class="read-pdf" href="${esc(root + d.read2)}" target="_blank" rel="noopener">part 2</a>` : ""} <span class="read-ed">PDF, ${esc(d.readPp)} pages, ${esc(d.readMb)} MB</span>` : ""]];
      dl.innerHTML = rows.filter((r) => r[1] && r[1] !== "—").map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("");
      history.replaceState(null, "", "#" + b.id);
    };
    const open = (b) => {
      opener = b;
      fill(b);
      if (!dlg.open) dlg.showModal();
      $(".bk-x", dlg).focus();
    };
    books.forEach((b) => b.addEventListener("click", () => open(b)));
    $(".bk-x", dlg).addEventListener("click", () => dlg.close());
    dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("close", () => { history.replaceState(null, "", location.pathname); if (opener) opener.focus({ preventScroll: true }); });
    $$("[data-step]", dlg).forEach((btn) => btn.addEventListener("click", () => {
      const b = books[(cur + +btn.dataset.step + books.length) % books.length];
      fill(b);
      const sp = $(".spread", dlg);
      if (!reduced) sp.animate([{ opacity: 0.4, transform: `translateX(${btn.dataset.step * 18}px)` }, { opacity: 1, transform: "none" }], { duration: 380, easing: "cubic-bezier(0.22,1,0.36,1)" });
    }));
    dlg.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight") $('[data-step="1"]', dlg).click();
      if (e.key === "ArrowLeft") $('[data-step="-1"]', dlg).click();
    });
    const hb = location.hash && document.getElementById(location.hash.slice(1));
    if (hb && hb.classList.contains("book")) setTimeout(() => { hb.scrollIntoView({ block: "center" }); open(hb); }, 300);
  }

  /* ------------------------------------------------------- name index */
  const ni = $("#ni-filter");
  if (ni) {
    const items = $$(".ni-list li"), groups = $$(".ni-group");
    ni.addEventListener("input", () => {
      const q = ni.value.trim().toLowerCase();
      items.forEach((li) => li.classList.toggle("out", !!q && !li.dataset.n.includes(q)));
      groups.forEach((g) => g.classList.toggle("out", !$$("li:not(.out)", g).length));
    });
  }

  /* ---------------------------------------------------------- records */
  const table = $("#records-table");
  if (table) {
    const tbody = table.tBodies[0];
    const input = $("#filter-input");
    const count = $(".table-controls .count");
    const rows = Array.from(tbody.rows);
    const state = {};
    const showCount = () => {
      const n = rows.filter((r) => r.style.display !== "none").length;
      if (count) count.textContent = n === rows.length ? `${n} records` : `${n} of ${rows.length} records`;
    };
    $$("[data-sort]", table).forEach((btn) => btn.addEventListener("click", () => {
      const col = +btn.dataset.sort, asc = !state[col];
      Object.keys(state).forEach((k) => delete state[k]);
      state[col] = asc;
      $$("[data-sort] .arrow", table).forEach((a) => (a.textContent = "↕"));
      $(".arrow", btn).textContent = asc ? "↑" : "↓";
      rows.sort((a, b) => {
        const x = a.cells[col].innerText.trim(), y = b.cells[col].innerText.trim();
        if (col === 1) return asc ? parseInt(x, 10) - parseInt(y, 10) : parseInt(y, 10) - parseInt(x, 10);
        return asc ? x.localeCompare(y, "he") : y.localeCompare(x, "he");
      });
      rows.forEach((r) => tbody.appendChild(r));
    }));
    if (input) input.addEventListener("input", () => {
      const q = input.value.trim().toLowerCase();
      rows.forEach((r) => (r.style.display = r.innerText.toLowerCase().includes(q) ? "" : "none"));
      $$(".rc-dot").forEach((d) => {
        const r = document.getElementById("rec-" + d.dataset.rec);
        d.style.opacity = r && r.style.display === "none" ? 0.18 : "";
      });
      showCount();
    });
    showCount();
    const chart = $("[data-recchart]");
    if (chart) {
      const tip = $(".rec-tip", chart);
      const show = (d) => {
        const r = d.getBoundingClientRect(), c = chart.getBoundingClientRect();
        tip.innerHTML = `<span class="heb" lang="he">${d.dataset.he}</span>${d.dataset.tip}`;
        tip.style.left = r.left - c.left + r.width / 2 + "px";
        tip.style.top = r.top - c.top + "px";
        tip.classList.add("on");
        rows.forEach((x) => x.classList.toggle("hl", x.id === "rec-" + d.dataset.rec));
      };
      const hide = () => { tip.classList.remove("on"); };
      $$(".rc-dot", chart).forEach((d) => {
        d.addEventListener("mouseenter", () => show(d));
        d.addEventListener("focus", () => show(d));
        d.addEventListener("mouseleave", hide);
        d.addEventListener("blur", hide);
        d.addEventListener("click", () => {
          const r = document.getElementById("rec-" + d.dataset.rec);
          if (!r) return;
          if (input && input.value) { input.value = ""; input.dispatchEvent(new Event("input")); }
          r.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "center" });
          rows.forEach((x) => x.classList.toggle("hl", x === r));
        });
      });
    }
    const h = location.hash && document.getElementById(location.hash.slice(1));
    if (h && h.tagName === "TR") h.classList.add("hl");
  }
})();
