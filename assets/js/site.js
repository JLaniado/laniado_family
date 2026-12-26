/* ===================================================================
   The Laniado Family: shared behaviour for every page.
   Header state, the site index, quick search, scroll reveals,
   reading progress, image lightbox, hover previews, view transitions.
   No dependencies.
   =================================================================== */
(function () {
  "use strict";
  const root = document.body.dataset.root || "";
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));

  window.Laniado = { root, reduced, $, $$ };

  /* ------------------------------------------------ header + progress */
  const header = $(".site-header");
  const bar = $(".progress span");
  let ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      ticking = false;
      const y = window.scrollY;
      if (header) header.classList.toggle("scrolled", y > 8);
      if (bar) {
        const h = document.documentElement.scrollHeight - window.innerHeight;
        bar.style.setProperty("--p", h > 0 ? Math.min(1, y / h).toFixed(4) : 0);
      }
    });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ------------------------------------------------------ site index */
  const menuBtn = $(".menu-btn");
  const index = $("#site-index");
  function setIndex(open) {
    document.documentElement.classList.toggle("index-open", open);
    menuBtn.setAttribute("aria-expanded", String(open));
    const label = $(".label", menuBtn);
    if (label) label.textContent = open ? "Close" : "Index";
    if (open) {
      index.removeAttribute("inert");
      setTimeout(() => { const a = $(".si-list a", index); if (a) a.focus({ preventScroll: true }); }, 80);
    } else {
      index.setAttribute("inert", "");
    }
  }
  if (menuBtn && index) {
    index.setAttribute("inert", "");
    menuBtn.addEventListener("click", () => setIndex(!document.documentElement.classList.contains("index-open")));
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && document.documentElement.classList.contains("index-open")) { setIndex(false); menuBtn.focus(); }
    });
    const imgs = $$(".si-preview img", index);
    const cap = $(".si-preview figcaption", index);
    const show = (a) => {
      const key = a.dataset.img;
      imgs.forEach((im) => im.classList.toggle("on", im.dataset.key === key));
      if (cap) cap.textContent = a.dataset.cap || "";
    };
    $$(".si-list a", index).forEach((a) => {
      a.addEventListener("mouseenter", () => show(a));
      a.addEventListener("focus", () => show(a));
    });
  }

  /* ---------------------------------------------------------- search */
  const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg>';
  let dlg, input, list, items = [], sel = 0, data = null;

  const fold = (s) => (s || "").toLowerCase().normalize("NFD").replace(/[̀-֑ͯ-ׇ]/g, "")
    .replace(/[’'"“”״׳`.,;:()]/g, "").replace(/\s+/g, " ").trim();
  // transliteration-tolerant skeleton: chacham ~ hacham ~ haham, dovid ~ david, avraham ~ abraham
  const skel = (s) => fold(s).replace(/ch|kh/g, "h").replace(/tz|ts/g, "z").replace(/ph/g, "f").replace(/v/g, "b")
    .replace(/k/g, "c").replace(/(\w)[aeiouy]+/g, "$1").replace(/(.)\1+/g, "$1");

  function prep() {
    if (data) return data;
    data = (window.LANIADO_SEARCH || []).map((r) => ({
      ...r, ft: fold(r.t), fh: r.h || "", fd: fold(r.d), st: skel(r.t), sd: skel(r.d)
    }));
    return data;
  }
  function score(r, q, qs, tokens) {
    let s = 0;
    if (!q) return 0;
    if (r.ft.startsWith(q)) s += 120;
    else if ((" " + r.ft).includes(" " + q)) s += 80;
    else if (r.ft.includes(q)) s += 50;
    if (r.fh && r.fh.includes(q)) s += 90;
    let all = true;
    for (const t of tokens) {
      if (r.ft.includes(t)) s += 12;
      else if (r.fh.includes(t)) s += 12;
      else if (r.fd.includes(t)) s += 4;
      else if (skel(t) && r.st.includes(skel(t))) s += 8;
      else if (skel(t) && r.sd.includes(skel(t))) s += 2;
      else all = false;
    }
    if (!all) return s > 60 ? s : 0;
    if (qs && r.st.includes(qs)) s += 20;
    return s + (r.w || 0);
  }
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  function mark(text, q) {
    const f = fold(text), i = q ? f.indexOf(q) : -1;
    if (i < 0 || f.length !== text.length) return esc(text);
    return esc(text.slice(0, i)) + "<mark>" + esc(text.slice(i, i + q.length)) + "</mark>" + esc(text.slice(i + q.length));
  }
  const ORDER = ["Person", "Page", "Book", "Story", "Place", "Record", "Section"];
  const GROUP = { Person: "People", Page: "Pages", Book: "Sefarim", Story: "Stories", Place: "Places", Record: "Records", Section: "Sections" };

  function render() {
    const q = fold(input.value);
    const tokens = q.split(" ").filter(Boolean);
    const qs = skel(input.value);
    let rows;
    if (!q) {
      rows = prep().filter((r) => r.k === "Page");
    } else {
      rows = prep().map((r) => [score(r, q, qs, tokens), r]).filter((x) => x[0] > 0)
        .sort((a, b) => b[0] - a[0]).slice(0, 40).map((x) => x[1]);
    }
    const groups = {};
    rows.forEach((r) => (groups[r.k] = groups[r.k] || []).push(r));
    const ks = ORDER.filter((k) => groups[k]);
    if (q) ks.sort((a, b) => rows.indexOf(groups[a][0]) - rows.indexOf(groups[b][0]));
    items = [];
    let html = "";
    ks.forEach((k) => {
      html += `<div class="sd-group" role="presentation">${GROUP[k]}</div>`;
      groups[k].slice(0, k === "Person" ? 10 : 6).forEach((r) => {
        const i = items.length;
        items.push(r);
        html += `<a class="sd-item" role="option" id="sd-${i}" href="${root}${r.u}" aria-selected="false">` +
          `<span class="t">${mark(r.t, q)}</span>${r.h ? `<span class="h" lang="he">${esc(r.h)}</span>` : "<span></span>"}` +
          (r.d ? `<span class="d">${esc(r.d)}</span>` : "") + `</a>`;
      });
    });
    list.innerHTML = html || `<div class="sd-empty">Nothing found for “${esc(input.value)}”. Try a Hebrew name, a city or a sefer.</div>`;
    sel = 0;
    highlight();
  }
  function highlight() {
    $$(".sd-item", list).forEach((el, i) => el.setAttribute("aria-selected", String(i === sel)));
    const cur = $("#sd-" + sel, list);
    if (cur) { cur.scrollIntoView({ block: "nearest" }); input.setAttribute("aria-activedescendant", cur.id); }
  }
  function buildSearch() {
    dlg = document.createElement("dialog");
    dlg.className = "search-dialog";
    dlg.setAttribute("aria-label", "Search the site");
    dlg.innerHTML = `<div class="sd-field">${ICON}<input class="sd-input" type="search" placeholder="Search people, sefarim, places, stories…" role="combobox" aria-expanded="true" aria-controls="sd-list" aria-autocomplete="list" autocomplete="off" spellcheck="false"><button class="sd-esc" type="button">Esc</button></div>` +
      `<div class="sd-results" id="sd-list" role="listbox"></div>` +
      `<div class="sd-foot"><span><kbd>↑</kbd> <kbd>↓</kbd> to move</span><span><kbd>Enter</kbd> to open</span><span>Hebrew and English both work</span></div>`;
    document.body.appendChild(dlg);
    input = $(".sd-input", dlg);
    list = $(".sd-results", dlg);
    input.addEventListener("input", render);
    $(".sd-esc", dlg).addEventListener("click", () => dlg.close());
    dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
    input.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown") { e.preventDefault(); sel = Math.min(items.length - 1, sel + 1); highlight(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); sel = Math.max(0, sel - 1); highlight(); }
      else if (e.key === "Enter") {
        const cur = $("#sd-" + sel, list);
        if (cur) { e.preventDefault(); cur.click(); dlg.close(); }
      }
    });
  }
  function openSearch(prefill) {
    if (!dlg) buildSearch();
    if (document.documentElement.classList.contains("index-open")) setIndex(false);
    dlg.showModal();
    input.value = prefill || "";
    render();
    input.focus();
  }
  window.Laniado.openSearch = openSearch;
  $$("[data-open-search]").forEach((b) => b.addEventListener("click", () => openSearch()));
  document.addEventListener("keydown", (e) => {
    const t = e.target;
    const typing = t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.isContentEditable);
    if ((e.key === "k" && (e.metaKey || e.ctrlKey)) || (e.key === "/" && !typing)) {
      e.preventDefault();
      openSearch();
    }
  });

  /* -------------------------------------------------- scroll reveals */
  const auto = [
    "main .section-title", "main figure.plate", "main figure.portrait:not(.float)", "main .toc > li",
    "main .works-list > li", "main .people > .row", ".codex > li", ".band-head", "main .two-col > *",
    "main .data-table", "main .succession-nav", "main .source-note", "main .placeholder-note", "main .story"
  ];
  if (!reduced && "IntersectionObserver" in window) {
    const els = new Set($$(auto.join(",")).concat($$("[data-rv]")));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.06 });
    // A long table on a phone, or one wider than its scroll box, never shows 6% of itself at once,
    // so it would stay invisible. Those reveal as soon as any part of them comes into view.
    const ioTall = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) { en.target.classList.add("in"); ioTall.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0 });
    els.forEach((el) => {
      if (el.closest(".explorer")) return;
      const r = el.getBoundingClientRect();
      if (r.top < window.innerHeight * 0.92 && r.bottom > 0) return;   // already on screen: leave it be
      if (!el.classList.contains("rv-fade")) el.classList.add("rv");
      const sib = el.parentElement ? Array.from(el.parentElement.children).filter((c) => els.has(c)) : [];
      const i = sib.indexOf(el);
      if (sib.length > 1 && i > 0) el.style.setProperty("--d", Math.min(i % 8, 7) * 55 + "ms");
      (r.height > window.innerHeight || el.closest(".table-scroll") ? ioTall : io).observe(el);
    });
    // section rules draw even when they start on screen
    $$("main .section-title").forEach((h) => { if (!h.classList.contains("rv")) { h.classList.add("rv"); requestAnimationFrame(() => requestAnimationFrame(() => h.classList.add("in"))); } });
    window.Laniado.reveal = (el, cls = "in") => {
      const o = new IntersectionObserver((en) => en.forEach((x) => { if (x.isIntersecting) { el.classList.add(cls); o.disconnect(); } }), { threshold: 0.15 });
      o.observe(el);
    };
  } else {
    window.Laniado.reveal = (el, cls = "in") => el.classList.add(cls);
  }
  $$("[data-reveal-once]").forEach((el) => window.Laniado.reveal(el));

  /* ------------------------------------------------------- lightbox */
  function openLightbox(img) {
    const fig = img.closest("figure");
    const cap = fig ? $("figcaption", fig) : null;
    const box = document.createElement("div");
    box.className = "lightbox";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-modal", "true");
    box.setAttribute("aria-label", img.alt || "Image");
    box.tabIndex = -1;
    const big = new Image();
    big.src = img.currentSrc || img.src;
    big.alt = img.alt;
    box.appendChild(big);
    if (cap) { const c = document.createElement("div"); c.className = "lb-cap"; c.innerHTML = cap.innerHTML; box.appendChild(c); }
    document.body.appendChild(box);
    const from = img.getBoundingClientRect();
    const flip = () => {
      const to = big.getBoundingClientRect();
      if (!to.width || reduced) { box.classList.add("on"); return; }
      const dx = from.left - to.left, dy = from.top - to.top, s = from.width / to.width;
      big.animate([{ transform: `translate(${dx}px,${dy}px) scale(${s})` }, { transform: "none" }],
        { duration: 520, easing: "cubic-bezier(0.22,1,0.36,1)" });
      box.classList.add("on");
    };
    big.decode ? big.decode().then(flip, flip) : (big.onload = flip);
    const close = () => {
      const to = img.getBoundingClientRect(), now = big.getBoundingClientRect();
      box.classList.remove("on");
      if (!reduced && now.width) {
        const a = big.animate([{ transform: "none" }, { transform: `translate(${to.left - now.left}px,${to.top - now.top}px) scale(${to.width / now.width})` }],
          { duration: 380, easing: "cubic-bezier(0.65,0,0.35,1)", fill: "forwards" });
        a.onfinish = () => box.remove();
      } else box.remove();
      document.removeEventListener("keydown", key);
      img.focus({ preventScroll: true });
    };
    const key = (e) => { if (e.key === "Escape") close(); };
    box.addEventListener("click", close);
    document.addEventListener("keydown", key);
    box.focus();
  }
  $$("main figure.plate img, main figure.portrait img").forEach((img) => {
    if (img.closest("a")) return;
    img.setAttribute("data-zoom", "");
    img.tabIndex = 0;
    img.setAttribute("role", "button");
    img.setAttribute("aria-label", "Enlarge: " + (img.alt || "image"));
    img.addEventListener("click", () => openLightbox(img));
    img.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openLightbox(img); } });
  });

  /* --------------------------------------------- hover image preview */
  const peekers = $$("[data-peek]");
  if (peekers.length && window.matchMedia("(hover: hover)").matches) {
    const peek = document.createElement("div");
    peek.className = "peek";
    peek.setAttribute("aria-hidden", "true");
    peek.innerHTML = "<img alt=''>";
    document.body.appendChild(peek);
    const im = $("img", peek);
    let x = 0, y = 0, tx = 0, ty = 0, raf = 0;
    const loop = () => {
      x += (tx - x) * 0.18; y += (ty - y) * 0.18;
      peek.style.left = x + "px"; peek.style.top = y + "px";
      raf = Math.abs(tx - x) + Math.abs(ty - y) > 0.5 ? requestAnimationFrame(loop) : 0;
    };
    peekers.forEach((a) => {
      a.addEventListener("mouseenter", (e) => { im.src = a.dataset.peek; x = tx = e.clientX + 150; y = ty = e.clientY; peek.classList.add("on"); });
      a.addEventListener("mousemove", (e) => { tx = Math.min(e.clientX + 170, window.innerWidth - 140); ty = e.clientY; if (!raf) raf = requestAnimationFrame(loop); });
      a.addEventListener("mouseleave", () => peek.classList.remove("on"));
    });
  }

  /* ------------------------------------------ shared-name transitions */
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[href]");
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    const he = a.querySelector("[data-vt-name]") || (a.matches(".toc a") ? a.querySelector(".t-name .heb") : null);
    if (he) he.style.viewTransitionName = "person";
  });

  /* -------------------------------------------- on-this-page highlight */
  document.addEventListener("DOMContentLoaded", () => {
    const links = $$(".spine ol.here a");
    if (!links.length || !window.Laniado.spy) return;
    const heads = links.map((a) => document.getElementById(a.getAttribute("href").slice(1))).filter(Boolean);
    window.Laniado.spy(heads, (h) => links.forEach((a) => a.classList.toggle("on", a.getAttribute("href") === "#" + h.id)));
  });

  /* --------------------------------------------------------- scrollspy */
  window.Laniado.spy = function (targets, onChange, opts = {}) {
    let current = null;
    const line = opts.line || 0.35;
    const check = () => {
      let best = null;
      const y = window.innerHeight * line;
      for (const t of targets) {
        const r = t.getBoundingClientRect();
        if (r.top <= y) best = t; else break;
      }
      if (!best) best = targets[0];
      if (best !== current) { current = best; onChange(best); }
    };
    let pending = false;
    window.addEventListener("scroll", () => { if (!pending) { pending = true; requestAnimationFrame(() => { pending = false; check(); }); } }, { passive: true });
    window.addEventListener("resize", check);
    check();
    return check;
  };
})();
