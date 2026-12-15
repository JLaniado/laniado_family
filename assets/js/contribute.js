/* ===================================================================
   Help build the tree: the contribution forms.
   Correct a person, share a memory, add your line, share a photo, or add
   books and papers to the family archive. Everything is sent to the
   editor's private inbox (window.LANIADO_INBOX.url) and nothing is
   published until it has been checked.
   =================================================================== */
(() => {
  const form = document.getElementById("ct-form");
  if (!form) return;
  const PEOPLE = window.LANIADO_PEOPLE || [];
  const INBOX = ((window.LANIADO_INBOX || {}).url || "").replace(/\/+$/, "");
  const byId = new Map(PEOPLE.map((p) => [p.id, p]));
  const kidsOf = new Map();
  PEOPLE.forEach((p) => (p.parents || []).forEach((q) => { if (!kidsOf.has(q)) kidsOf.set(q, []); kidsOf.get(q).push(p.id); }));
  const t0 = Date.now();
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const label = (p) => (!p ? "" : p.en === "(daughter)" ? "A daughter" : p.en);
  const genText = (p) => (p.g >= 1 ? `Generation ${p.g}` : "Ancestor");
  const norm = (s) => String(s || "").normalize("NFD").replace(/[̀-֑ͯ-ׇ]/g, "").replace(/[’'"״׳`.,()]/g, "").toLowerCase();
  const life = (d) => (d ? [d.year, d.place].filter(Boolean).join(", ") : "");
  const relOf = (p) => {
    if (p.parents && p.parents.length) return "child of " + label(byId.get(p.parents[0]));
    if (p.mc) return "married into the family of " + label(byId.get(p.mc));
    if (p.spouses && p.spouses.length) return "married to " + label(byId.get(p.spouses[0]));
    return "";
  };
  const meta = (p) => [p.title, p.dates, genText(p), relOf(p)].filter(Boolean).join(" · ");
  const store = {
    get(k) { try { return localStorage.getItem("laniado-ct-" + k) || ""; } catch { return ""; } },
    set(k, v) { try { localStorage.setItem("laniado-ct-" + k, v); } catch { /* private mode */ } },
  };
  const lineage = (id) => {
    const out = [];
    for (let p = byId.get(id), guard = 0; p && guard < 60; guard++) {
      out.unshift(p);
      const up = (p.parents && p.parents[0]) || p.mc || (p.spouses || []).find((s) => (byId.get(s) || {}).parents);
      p = up ? byId.get(up) : null;
    }
    return out;
  };

  /* ------------------------------------------- Hebrew names, either script */
  // A Hebrew-name box takes Hebrew or English letters (dir=auto follows what is typed), with an
  // on-screen Hebrew keyboard for people without one.
  const KEYS = "א ב ג ד ה ו ז ח ט י כ ך ל מ ם נ ן ס ע פ ף צ ץ ק ר ש ת ׳ ״".split(" ");
  const heInput = (attrs) => `<span class="ct-he"><input ${attrs} dir="auto" maxlength="160" autocomplete="off">` +
    `<button type="button" class="ct-kb-btn" aria-expanded="false" aria-label="Type in Hebrew letters" title="Hebrew keyboard">א</button></span>`;
  const coarse = matchMedia("(pointer: coarse)").matches;
  form.addEventListener("click", (e) => {
    const t = e.target.closest(".ct-kb-btn, .ct-kb button");
    if (!t) return;
    e.preventDefault();
    if (t.classList.contains("ct-kb-btn")) {
      const wrap = t.closest(".ct-he");
      let kb = wrap.nextElementSibling && wrap.nextElementSibling.classList.contains("ct-kb") ? wrap.nextElementSibling : null;
      if (kb) { kb.remove(); t.setAttribute("aria-expanded", "false"); return; }
      kb = document.createElement("div");
      kb.className = "ct-kb";
      kb.setAttribute("role", "group");
      kb.setAttribute("aria-label", "Hebrew letters");
      kb.innerHTML = KEYS.map((k) => `<button type="button" lang="he" data-k="${k}">${k}</button>`).join("") +
        `<button type="button" class="wide" data-k=" ">space</button><button type="button" class="wide" data-k="back" aria-label="Delete">⌫</button>`;
      wrap.after(kb);
      t.setAttribute("aria-expanded", "true");
      return;
    }
    const input = t.closest(".ct-kb").previousElementSibling.querySelector("input");
    const a = input.selectionStart ?? input.value.length, b = input.selectionEnd ?? a;
    if (t.dataset.k === "back") {
      const from = a === b ? Math.max(0, a - 1) : a;
      input.value = input.value.slice(0, from) + input.value.slice(b);
      input.setSelectionRange(from, from);
    } else {
      input.value = input.value.slice(0, a) + t.dataset.k + input.value.slice(b);
      input.setSelectionRange(a + 1, a + 1);
    }
    input.dispatchEvent(new Event("input", { bubbles: true }));
    if (!coarse) input.focus();
  });

  /* ------------------------------------------------------------ search */
  const index = PEOPLE.map((p) => ({ p, hay: norm([p.en, p.he, p.heLatin, p.title, p.dates, p.id].join(" ")) }));
  function find(q, exclude) {
    const words = norm(q).split(/\s+/).filter(Boolean);
    if (!words.length) return [];
    const hits = [];
    for (const { p, hay } of index) {
      if (exclude && exclude.has(p.id)) continue;
      if (!words.every((w) => hay.includes(w))) continue;
      const nm = norm(p.en + " " + (p.he || ""));
      const score = (nm.startsWith(words[0]) ? 0 : nm.includes(" " + words[0]) ? 1 : 2) + (p.link ? -0.5 : 0);
      hits.push([score, p]);
    }
    return hits.sort((a, b) => a[0] - b[0]).slice(0, 8).map((h) => h[1]);
  }

  // a search box that picks one person on the tree
  let pickerN = 0;
  function picker(host, { placeholder, onPick, exclude, autofocus }) {
    const n = ++pickerN;
    host.innerHTML = `<div class="ct-search" role="combobox" aria-expanded="false" aria-owns="ct-res-${n}" aria-haspopup="listbox">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg>
        <input type="search" autocomplete="off" spellcheck="false" placeholder="${esc(placeholder)}" aria-label="${esc(placeholder)}" aria-autocomplete="list" aria-controls="ct-res-${n}">
      </div>
      <div class="ct-results" id="ct-res-${n}" role="listbox" hidden></div>`;
    const box = $(".ct-search", host), input = $("input", host), list = $(".ct-results", host);
    let items = [], at = 0;
    const draw = () => {
      items = find(input.value, exclude && exclude());
      at = 0;
      list.hidden = !input.value.trim();
      box.setAttribute("aria-expanded", String(!list.hidden));
      list.innerHTML = items.length
        ? items.map((p, i) => `<button type="button" role="option" id="ct-o-${n}-${i}" class="b-${p.b}" data-i="${i}" aria-selected="${i === 0}">
            <i></i><span class="n">${esc(label(p))}${p.he || p.heLatin ? ` <span dir="auto">${esc(p.he || p.heLatin)}</span>` : ""}</span><small>${esc(meta(p))}</small></button>`).join("")
        : `<p class="ct-none">No one on the tree matches “${esc(input.value)}”. Try another spelling, or the Hebrew name.</p>`;
      if (items.length) input.setAttribute("aria-activedescendant", `ct-o-${n}-0`);
    };
    const move = (d) => {
      if (!items.length) return;
      at = (at + d + items.length) % items.length;
      $$("[role=option]", list).forEach((b, i) => b.setAttribute("aria-selected", String(i === at)));
      input.setAttribute("aria-activedescendant", `ct-o-${n}-${at}`);
      $$("[role=option]", list)[at].scrollIntoView({ block: "nearest" });
    };
    const choose = (p) => { input.value = ""; list.hidden = true; box.setAttribute("aria-expanded", "false"); onPick(p); };
    input.addEventListener("input", draw);
    input.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown") { e.preventDefault(); move(1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); move(-1); }
      else if (e.key === "Enter") { e.preventDefault(); if (items[at]) choose(items[at]); }
      else if (e.key === "Escape") { input.value = ""; draw(); }
    });
    list.addEventListener("click", (e) => { const b = e.target.closest("[data-i]"); if (b) choose(items[+b.dataset.i]); });
    document.addEventListener("click", (e) => { if (!host.contains(e.target)) { list.hidden = true; box.setAttribute("aria-expanded", "false"); } });
    if (autofocus) input.focus();
    return input;
  }

  // the chosen person, as a small card
  function card(p, change) {
    const bits = [p.title, p.dates, genText(p), relOf(p)].filter(Boolean).map(esc).join(" · ");
    return `<div class="ct-chosen b-${p.b}">
      <div><p class="ct-cn">${esc(label(p))}${p.he || p.heLatin ? ` <span dir="auto">${esc(p.he || p.heLatin)}</span>` : ""}</p>
      <p class="ct-cm">${bits}${p.living ? " · living" : ""}</p></div>
      <div class="ct-ca"><a href="family-tree.html#${esc(p.id)}" target="_blank" rel="noopener">See in the tree ↗</a>
      ${change ? `<button type="button" data-change>Choose someone else</button>` : ""}</div></div>`;
  }

  /* ------------------------------------------------------------ doors */
  let kind = "";
  const panels = Object.fromEntries($$("[data-panel]").map((el) => [el.dataset.panel, el]));
  const you = $(".ct-you");
  const filesBox = $(".ct-files");
  function open(k, focus) {
    if (!panels[k]) return;
    kind = k;
    $$(".ct-door").forEach((d) => d.setAttribute("aria-selected", String(d.dataset.door === k)));
    Object.entries(panels).forEach(([key, el]) => { el.hidden = key !== k; });
    you.hidden = false;
    filesBox.hidden = k === "archive";   // the archive has its own file list, for large files
    archiveClosed();
    $(".ct-files-hint").firstChild.textContent = k === "document"
      ? "Add the photo or scan here (at least one). "
      : "Optional. Add a photo of a document, a gravestone or a page that supports what you send. ";
    $(".ct-done").hidden = true;
    form.hidden = false;
    clearErr();
    if (focus) { const i = $("input, textarea", panels[k]); if (i) i.focus({ preventScroll: true }); }
  }
  $$(".ct-door").forEach((d) => d.addEventListener("click", (e) => {
    e.preventDefault();
    history.replaceState(null, "", location.pathname + location.search + "#" + d.dataset.door);
    open(d.dataset.door, true);
    panels[d.dataset.door].scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
  }));

  /* ------------------------------------------------------------ correction */
  const C = { p: null, rel: null };
  const cPanel = panels.correct;
  const FIELDS = [
    ["en", "Name", "As it should read on the tree, in English letters."],
    ["he", "Hebrew name", "In Hebrew letters, or as it sounds in English letters (Haim). The א button types Hebrew.", "he"],
    ["title", "Title, or what they were known as", "For example, a rabbinic title or the name of their book."],
    ["dates", "Dates as the tree shows them", "Only if they read wrongly. Otherwise use born and died below."],
    ["born", "Born"],
    ["died", "Died"],
    ["desc", "A line about them", "", "textarea"],
  ];
  function chooseCorrect(p, keepScroll) {
    C.p = p;
    C.rel = { parents: { add: [], remove: new Set() }, spouses: { add: [], remove: new Set() }, children: { add: [], remove: new Set() } };
    $(".ct-pick", cPanel).hidden = true;
    const box = $(".ct-person", cPanel);
    box.hidden = false;
    $(".ct-card", cPanel).innerHTML = card(p, true);
    $(".ct-fields", cPanel).innerHTML = FIELDS.filter(([k]) => !(p.living && ["title", "dates", "desc"].includes(k))).map(([k, l, hint, how]) => {
      if (k === "born" || k === "died") {
        const d = p[k] || {};
        return `<fieldset class="ct-life" data-k="${k}"><legend class="ct-l">${l}</legend>
          <label><span class="visually-hidden">${l}: year</span><input name="c-${k}-year" value="${esc(d.year || "")}" placeholder="Year, or about when" maxlength="40"></label>
          <label><span class="visually-hidden">${l}: place</span><input name="c-${k}-place" value="${esc(d.place || "")}" placeholder="Place" maxlength="160"></label>
          ${p.living ? `<span class="ct-hint">Kept private: the site never shows dates or places of living people.</span>` : ""}
          <span class="ct-was" hidden></span></fieldset>`;
      }
      const v = esc(k === "he" ? p.he || p.heLatin || "" : p[k] || "");
      const ctl = how === "textarea" ? `<textarea name="c-${k}" rows="3" maxlength="2000">${v}</textarea>`
        : how === "he" ? heInput(`name="c-he" value="${v}"`)
        : `<input name="c-${k}" value="${v}" maxlength="160">`;
      return `<label class="ct-field${how === "textarea" ? " wide" : ""}" data-k="${k}"><span class="ct-l">${l}</span>${ctl}${hint ? `<span class="ct-hint">${hint}</span>` : ""}<span class="ct-was" hidden></span></label>`;
    }).join("");
    drawRels();
    if (!keepScroll) $(".ct-card", cPanel).scrollIntoView({ block: "nearest" });
  }
  const lifeOf = (k) => {
    const y = (form.elements[`c-${k}-year`] || {}).value || "", pl = (form.elements[`c-${k}-place`] || {}).value || "";
    const o = {};
    if (y.trim()) o.year = y.trim();
    if (pl.trim()) o.place = pl.trim();
    return Object.keys(o).length ? o : null;
  };
  const same = (a, b) => JSON.stringify(a || null) === JSON.stringify(b || null);
  function changes() {
    const p = C.p, out = {};
    if (!p) return out;
    for (const [k] of FIELDS) {
      if (p.living && ["title", "dates", "desc"].includes(k)) continue;
      if (k === "born" || k === "died") {
        const from = p[k] ? { ...(p[k].year ? { year: p[k].year } : {}), ...(p[k].place ? { place: p[k].place } : {}) } : null;
        const to = lifeOf(k);
        if (!same(from, to)) out[k] = { from, to };
      } else {
        const el = form.elements["c-" + k];
        if (!el) continue;
        const to = el.value.trim(), from = (k === "he" ? p.he || p.heLatin : p[k]) || "";
        if (to !== from) out[k] = { from: from || null, to };
      }
    }
    return out;
  }
  cPanel.addEventListener("input", (e) => {
    const f = e.target.closest("[data-k]");
    if (!f || !C.p) return;
    const k = f.dataset.k, ch = changes()[k], was = $(".ct-was", f);
    f.classList.toggle("changed", !!ch);
    if (ch) {
      const from = k === "born" || k === "died" ? life(ch.from) : ch.from;
      was.innerHTML = `${from ? `Was: ${esc(from)}` : "New"} · <button type="button" data-undo="${k}">undo</button>`;
    }
    was.hidden = !ch;
  });
  cPanel.addEventListener("click", (e) => {
    const u = e.target.closest("[data-undo]");
    if (u) {
      const k = u.dataset.undo, p = C.p;
      if (k === "born" || k === "died") {
        form.elements[`c-${k}-year`].value = (p[k] || {}).year || "";
        form.elements[`c-${k}-place`].value = (p[k] || {}).place || "";
      } else form.elements["c-" + k].value = (k === "he" ? p.he || p.heLatin : p[k]) || "";
      form.elements[k === "born" || k === "died" ? `c-${k}-year` : "c-" + k].dispatchEvent(new Event("input", { bubbles: true }));
      return;
    }
    if (e.target.closest("[data-change]")) {
      if (dirtyCorrect() && !confirm("Choose someone else? The changes you made here will be lost.")) return;
      C.p = null;
      $(".ct-person", cPanel).hidden = true;
      const pk = $(".ct-pick", cPanel);
      pk.hidden = false;
      $("input", pk).focus();
    }
  });
  const dirtyCorrect = () => C.p && (Object.keys(changes()).length || Object.values(C.rel).some((r) => r.add.length || r.remove.size));

  // relationships
  const REL = {
    parents: { h: "Parents", one: "parent", max: 2 },
    spouses: { h: "Husband or wife", one: "husband or wife" },
    children: { h: "Children", one: "child" },
  };
  const currentRel = (k) => {
    const p = C.p;
    if (k === "parents") return p.parents || [];
    if (k === "spouses") return p.spouses || [];
    return kidsOf.get(p.id) || [];
  };
  function drawRels() {
    const p = C.p;
    const host = $(".ct-rels", cPanel);
    const blocks = Object.entries(REL).map(([k, R]) => {
      const st = C.rel[k];
      const now = currentRel(k);
      const chips = now.map((id) => {
        const q = byId.get(id), gone = st.remove.has(id);
        return `<li class="b-${q.b}${gone ? " gone" : ""}"><i></i><span>${esc(label(q))}</span>
          <button type="button" data-rm="${k}:${id}" aria-label="${gone ? "Keep" : "Remove"} ${esc(label(q))}">${gone ? "keep" : "remove"}</button></li>`;
      }).concat(st.add.map((ref, i) => {
        const nm = ref.id ? label(byId.get(ref.id)) : ref.new.en;
        return `<li class="added"><i></i><span>${esc(nm)}${ref.new ? " <em>new</em>" : ""}</span>
          <button type="button" data-undo-add="${k}:${i}" aria-label="Take back ${esc(nm)}">take back</button></li>`;
      }));
      const count = now.length - st.remove.size + st.add.length;
      const full = R.max && count >= R.max;
      const extra = k === "parents" && p.mc && !now.length
        ? `<p class="ct-hint">Joined the family by marriage, to a child of ${esc(label(byId.get(p.mc)))}. Their own parents are not on the tree.</p>` : "";
      return `<div class="ct-rel" data-rel="${k}">
        <p class="ct-l">${R.h}</p>${extra}
        <ul class="ct-chips">${chips.join("") || `<li class="none">None on the tree</li>`}</ul>
        <div class="ct-add">${full ? `<span class="ct-hint">Two parents already. Remove one to choose another.</span>` :
          `<button type="button" data-add="${k}:tree">+ Someone on the tree</button><button type="button" data-add="${k}:new">+ Someone new</button>`}</div>
        <div class="ct-sub"></div></div>`;
    });
    // brothers and sisters, from shared parents
    const sibs = new Set();
    (p.parents || []).forEach((q) => (kidsOf.get(q) || []).forEach((s) => s !== p.id && sibs.add(s)));
    blocks.push(`<div class="ct-rel" data-rel="siblings"><p class="ct-l">Brothers and sisters</p>
      <ul class="ct-chips">${[...sibs].map((id) => { const q = byId.get(id); return `<li class="b-${q.b}"><i></i><span>${esc(label(q))}</span></li>`; }).join("") || `<li class="none">None on the tree</li>`}</ul>
      <div class="ct-add">${(p.parents || []).length
        ? `<button type="button" data-sib>+ Add a brother or sister</button>`
        : `<span class="ct-hint">Add a parent first: brothers and sisters hang from their parents.</span>`}</div></div>`);
    host.innerHTML = blocks.join("");
  }
  function newPersonForm(host, { title, onAdd, spouse }) {
    host.innerHTML = `<div class="ct-new"><p class="ct-l">${esc(title)}</p><div class="ct-grid">
      <label class="ct-field"><span class="ct-l">Name</span><input data-n="en" maxlength="160"></label>
      <label class="ct-field"><span class="ct-l">Hebrew name</span>${heInput('data-n="he"')}<span class="ct-hint">Optional. In Hebrew letters, or as it sounds in English letters (Haim). The א button types Hebrew.</span></label>
      <fieldset class="ct-life"><legend class="ct-l">Born</legend><input data-n="born.year" placeholder="Year" maxlength="40"><input data-n="born.place" placeholder="Place" maxlength="160"></fieldset>
      <fieldset class="ct-life"><legend class="ct-l">Died</legend><input data-n="died.year" placeholder="Year" maxlength="40"><input data-n="died.place" placeholder="Place" maxlength="160"></fieldset>
      ${spouse ? `<label class="ct-field"><span class="ct-l">Married to</span><input data-n="spouse.en" maxlength="160"><span class="ct-hint">Optional. Their husband or wife.</span></label>` : ""}
      <label class="ct-field${spouse ? "" : " wide"}"><span class="ct-l">A note</span><input data-n="note" maxlength="2000"><span class="ct-hint">Optional. Where they lived, their work, a nickname.</span></label>
      </div>
      <label class="ct-check"><input type="checkbox" data-n="living"><span>Alive today. The site shows living people by name only.</span></label>
      <div class="ct-row"><button type="button" class="btn" data-ok>Add</button><button type="button" class="btn ghost" data-cancel>Cancel</button></div></div>`;
    const en = $('[data-n="en"]', host);
    en.focus();
    $("[data-cancel]", host).onclick = () => { host.innerHTML = ""; };
    $("[data-ok]", host).onclick = () => {
      const q = readPerson(host);
      if (!q.en) { en.setAttribute("aria-invalid", "true"); en.focus(); return; }
      host.innerHTML = "";
      onAdd(q);
    };
    host.addEventListener("keydown", (e) => { if (e.key === "Enter" && e.target.matches("input:not([type=checkbox])")) { e.preventDefault(); $("[data-ok]", host).click(); } });
  }
  function readPerson(host) {
    const q = {};
    $$("[data-n]", host).forEach((el) => {
      const v = el.type === "checkbox" ? el.checked : el.value.trim();
      if (!v) return;
      const [a, b] = el.dataset.n.split(".");
      if (b) (q[a] = q[a] || {})[b] = v; else q[a] = v;
    });
    return q;
  }
  cPanel.querySelector(".ct-rels").addEventListener("click", (e) => {
    const t = e.target.closest("button");
    if (!t || !C.p) return;
    if (t.dataset.rm) {
      const [k, id] = t.dataset.rm.split(":");
      const s = C.rel[k].remove;
      s.has(id) ? s.delete(id) : s.add(id);
      drawRels();
    } else if (t.dataset.undoAdd) {
      const [k, i] = t.dataset.undoAdd.split(":");
      C.rel[k].add.splice(+i, 1);
      drawRels();
    } else if (t.dataset.add) {
      const [k, how] = t.dataset.add.split(":");
      const sub = $(`[data-rel="${k}"] .ct-sub`, cPanel);
      const R = REL[k];
      if (how === "new") {
        newPersonForm(sub, { title: `A ${R.one} who is not on the tree yet`, onAdd: (q) => { C.rel[k].add.push({ new: q }); drawRels(); } });
      } else {
        sub.innerHTML = `<div class="ct-new"><p class="ct-l">Find the ${R.one} on the tree</p><div class="ct-subpick"></div>
          <div class="ct-row"><button type="button" class="btn ghost" data-cancel>Cancel</button></div></div>`;
        $("[data-cancel]", sub).onclick = () => { sub.innerHTML = ""; };
        picker($(".ct-subpick", sub), {
          placeholder: `Search for the ${R.one}`,
          autofocus: true,
          exclude: () => new Set([C.p.id, ...currentRel(k), ...C.rel[k].add.map((r) => r.id).filter(Boolean)]),
          onPick: (q) => {
            if (k === "children" && (q.parents || []).length >= 2) {
              alert(`${label(q)} already has two parents on the tree. Open their page in this form to change that.`);
              return;
            }
            C.rel[k].add.push({ id: q.id, name: label(q) });
            drawRels();
          },
        });
      }
    } else if (t.hasAttribute("data-sib")) {
      const parent = byId.get(C.p.parents[0]);
      const me = label(C.p);
      if (dirtyCorrect() && !confirm(`Adding a brother or sister is done on their parent, ${label(parent)}. The changes you made to ${me} will be lost. Go on?`)) return;
      chooseCorrect(parent, true);
      const sub = $('[data-rel="children"] .ct-sub', cPanel);
      newPersonForm(sub, { title: `A child of ${label(parent)}, brother or sister of ${me}`, onAdd: (q) => { C.rel.children.add.push({ new: q }); drawRels(); } });
      sub.scrollIntoView({ block: "center" });
    }
  });
  picker($(".ct-pick", cPanel), { placeholder: "Search for a name, in English or Hebrew", onPick: (p) => chooseCorrect(p) });

  /* ------------------------------------------------------------ memory */
  const M = { p: null };
  const mPanel = panels.memory;
  function chooseMemory(p) {
    M.p = p;
    $(".ct-pick", mPanel).hidden = true;
    $(".ct-person", mPanel).hidden = false;
    $(".ct-card", mPanel).innerHTML = card(p, true);
  }
  mPanel.addEventListener("click", (e) => {
    if (!e.target.closest("[data-change]")) return;
    M.p = null;
    $(".ct-person", mPanel).hidden = true;
    $(".ct-pick", mPanel).hidden = false;
    $("input", $(".ct-pick", mPanel)).focus();
  });
  picker($(".ct-pick", mPanel), { placeholder: "Search for a name, in English or Hebrew", onPick: chooseMemory });

  /* ------------------------------------------------------------ document */
  const D = { p: null };
  const dPanel = panels.document;
  function chooseDocument(p) {
    D.p = p;
    $(".ct-pick", dPanel).hidden = true;
    $(".ct-person", dPanel).hidden = false;
    $(".ct-card", dPanel).innerHTML = card(p, true);
  }
  dPanel.addEventListener("click", (e) => {
    if (!e.target.closest("[data-change]")) return;
    D.p = null;
    $(".ct-person", dPanel).hidden = true;
    $(".ct-pick", dPanel).hidden = false;
  });
  picker($(".ct-pick", dPanel), { placeholder: "Search for a name (optional)", onPick: chooseDocument });

  /* ------------------------------------------------------------ archive */
  // Whole books and albums: the files go as they are (no shrinking, no base64), one at a time,
  // straight to the archive's private incoming store; anything over 50 MB goes in 50 MB parts.
  const A = { people: [], files: [], open: true };
  const aPanel = panels.archive;
  const aChips = $(".ct-chips", aPanel);
  const aList = $(".ct-arch-list");
  const aInput = form.elements["a-files"];
  const A_EXT = /\.(pdf|docx?|odt|rtf|txt|jpe?g|png|webp|gif|hei[cf]|tiff?)$/i;
  const A_MAX_FILES = 20, A_MAX_FILE = 500 * 1024 * 1024, A_MAX_TOTAL = 2 * 1024 * 1024 * 1024;
  const size = (n) => n < 1024 * 1024 ? `${Math.max(1, Math.round(n / 1024))} KB` : `${(n / 1024 / 1024).toFixed(1)} MB`;
  function drawPeople() {
    aChips.innerHTML = A.people.map((q, i) => `<li class="b-${q.b}"><i></i><span>${esc(label(q))}</span>
      <button type="button" data-person-x="${i}" aria-label="Remove ${esc(label(q))}">✕</button></li>`).join("");
  }
  picker($(".ct-pick", aPanel), { placeholder: "Search for a name, in English or Hebrew",
    exclude: () => new Set(A.people.map((q) => q.id)),
    onPick: (q) => { if (A.people.length < 30) { A.people.push(q); drawPeople(); } } });
  aChips.addEventListener("click", (e) => { const b = e.target.closest("[data-person-x]"); if (b) { A.people.splice(+b.dataset.personX, 1); drawPeople(); } });
  function drawArchive(msg) {
    aList.innerHTML = A.files.map((f, i) => `<li data-i="${i}"><span>${esc(f.name)}</span><span class="ct-hint">${size(f.size)}</span>
      <button type="button" data-afile-x="${i}" aria-label="Remove ${esc(f.name)}">remove</button></li>`).join("") +
      (msg ? `<li class="ct-file-err" role="alert">${esc(msg)}</li>` : "");
  }
  aInput.addEventListener("change", () => {
    let msg = "";
    for (const f of [...aInput.files]) {
      if (A.files.length >= A_MAX_FILES) { msg = `Up to ${A_MAX_FILES} files at a time. Please send the rest separately.`; break; }
      if (!A_EXT.test(f.name)) { msg = `“${f.name}” is not a kind of file the archive takes.`; continue; }
      if (!f.size) { msg = `“${f.name}” is empty.`; continue; }
      if (f.size > A_MAX_FILE) { msg = `“${f.name}” is larger than 500 MB. Please write to us and we will find another way.`; continue; }
      if (A.files.reduce((n, x) => n + x.size, 0) + f.size > A_MAX_TOTAL) { msg = "Together the files are over 2 GB. Please send the rest separately."; break; }
      if (A.files.some((x) => x.name === f.name && x.size === f.size)) continue;
      A.files.push(f);
    }
    aInput.value = "";
    drawArchive(msg);
  });
  aList.addEventListener("click", (e) => { const b = e.target.closest("[data-afile-x]"); if (b && !sending) { A.files.splice(+b.dataset.afileX, 1); drawArchive(); } });
  function archiveClosed() {
    const shut = kind === "archive" && !A.open;
    $(".ct-arch-closed").hidden = !shut;
    $(".ct-send .btn").disabled = shut || !INBOX;
  }

  // one request, with progress; resolves with the inbox's answer
  function sendPart(method, path, body, onProgress) {
    return new Promise((resolve) => {
      const x = new XMLHttpRequest();
      x.open(method, INBOX + path);
      x.responseType = "json";
      if (onProgress) x.upload.onprogress = (e) => onProgress(e.loaded);
      x.onload = () => resolve({ ok: x.status >= 200 && x.status < 300 && x.response && x.response.ok, out: x.response || {} });
      x.onerror = x.ontimeout = () => resolve({ ok: false, out: {} });
      x.send(body);
    });
  }
  async function tries(fn, n = 3) {
    let r;
    for (let k = 0; k < n; k++) { r = await fn(); if (r.ok) return r; await new Promise((w) => setTimeout(w, 1500 * (k + 1))); }
    return r;
  }
  async function sendArchiveFile(f, up, onProgress) {
    if (up.put) return (await tries(() => sendPart("PUT", up.put, f, onProgress))).ok;
    const made = await tries(() => sendPart("POST", up.mpu + "&action=create", null));
    if (!made.ok) return false;
    const id = encodeURIComponent(made.out.upload), parts = [];
    for (let n = 1; n <= made.out.parts; n++) {
      const from = (n - 1) * up.part, chunk = f.slice(from, Math.min(f.size, from + up.part));
      const r = await tries(() => sendPart("PUT", `${up.mpu}&action=part&upload=${id}&part=${n}`, chunk, (got) => onProgress(from + got)));
      if (!r.ok) { sendPart("POST", `${up.mpu}&action=abort&upload=${id}`, null); return false; }
      parts.push({ partNumber: n, etag: r.out.etag });
    }
    return (await tries(() => sendPart("POST", `${up.mpu}&action=complete&upload=${id}`, JSON.stringify({ parts })))).ok;
  }
  async function sendArchive(p, btn) {
    const sent = A.files.slice();
    const r = await fetch(INBOX + "/archive/start", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ payload: p, files: sent.map((f) => ({ name: f.name, size: f.size })),
        turnstile: tsToken, website: form.elements.website.value, elapsed: Date.now() - t0 }),
    });
    const out = await r.json().catch(() => ({}));
    if (!r.ok || !out.ok) throw new Error(out.error || "The archive could not take this right now. Please try again in a little while.");
    const missed = [];
    const ups = out.uploads || [];
    $$("[data-afile-x]", aList).forEach((b) => b.remove());
    for (let i = 0; i < ups.length; i++) {
      const f = sent[i], row = $(`li[data-i="${i}"]`, aList);
      const bar = document.createElement("progress");
      bar.max = f.size; bar.value = 0;
      if (row) row.append(bar);
      btn.firstChild.textContent = `Sending file ${i + 1} of ${ups.length}… `;
      const ok = await sendArchiveFile(f, ups[i], (n) => { bar.value = n; });
      if (row) { bar.remove(); row.classList.add(ok ? "done" : "ct-file-err"); row.lastElementChild.textContent = ok ? "sent" : "did not arrive"; }
      if (!ok) missed.push(f.name);
    }
    if (out.finish) await fetch(INBOX + out.finish, { method: "POST" }).catch(() => {});
    return { ref: out.ref, missed, count: sent.length };
  }

  /* ------------------------------------------------------------ attachments */
  const FILE_OK = /^(image\/(jpeg|png|webp|gif|heic|heif|tiff)|application\/pdf)$/;
  const MAX_FILES = 6, MAX_FILE = 10 * 1024 * 1024, MAX_TOTAL = 25 * 1024 * 1024;
  const files = [];           // { name, type, size, data (base64) }
  const fileList = $(".ct-filelist");
  const fileInput = form.elements.files;
  const kb = (n) => n < 1024 * 1024 ? `${Math.round(n / 1024)} KB` : `${(n / 1024 / 1024).toFixed(1)} MB`;
  const typeOf = (f) => f.type || (/\.hei[cf]$/i.test(f.name) ? "image/heic" : "");
  const toB64 = (buf) => { let s = ""; const b = new Uint8Array(buf); for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode.apply(null, b.subarray(i, i + 0x8000)); return btoa(s); };
  // big photos are redrawn at up to 2400 px as JPEG, which keeps a phone photo near 1 MB
  async function shrink(f) {
    if (!/^image\/(jpeg|png|webp)$/.test(f.type) || f.size < 1.5 * 1024 * 1024) return f;
    try {
      const img = await createImageBitmap(f);
      const k = Math.min(1, 2400 / Math.max(img.width, img.height));
      const c = document.createElement("canvas");
      c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      const blob = await new Promise((r) => c.toBlob(r, "image/jpeg", 0.85));
      return blob && blob.size < f.size ? new File([blob], f.name.replace(/\.\w+$/, "") + ".jpg", { type: "image/jpeg" }) : f;
    } catch { return f; }
  }
  function drawFiles(msg) {
    fileList.innerHTML = files.map((f, i) => `<li><span>${esc(f.name)}</span><span class="ct-hint">${kb(f.size)}</span>
      <button type="button" data-file-x="${i}" aria-label="Remove ${esc(f.name)}">remove</button></li>`).join("") +
      (msg ? `<li class="ct-file-err" role="alert">${esc(msg)}</li>` : "");
  }
  fileInput.addEventListener("change", async () => {
    let msg = "";
    for (const raw of [...fileInput.files]) {
      if (files.length >= MAX_FILES) { msg = `Up to ${MAX_FILES} files at a time.`; break; }
      const t = typeOf(raw);
      if (!FILE_OK.test(t)) { msg = `“${raw.name}” is not a photo or PDF.`; continue; }
      const f = await shrink(raw.type ? raw : new File([raw], raw.name, { type: t }));
      if (f.size > MAX_FILE) { msg = `“${raw.name}” is larger than 10 MB. Please send a smaller copy.`; continue; }
      if (files.reduce((n, x) => n + x.size, 0) + f.size > MAX_TOTAL) { msg = "Together the files are over 25 MB. Please send the rest separately."; break; }
      files.push({ name: f.name, type: f.type, size: f.size, data: toB64(await f.arrayBuffer()) });
    }
    fileInput.value = "";
    drawFiles(msg);
  });
  fileList.addEventListener("click", (e) => {
    const b = e.target.closest("[data-file-x]");
    if (b) { files.splice(+b.dataset.fileX, 1); drawFiles(); }
  });

  /* ------------------------------------------------------------ line */
  const L = { anchor: null, gens: [] };
  const lPanel = panels.line;
  const gensEl = $(".ct-gens", lPanel);
  function chooseAnchor(p) {
    L.anchor = p;
    form.elements["l-unknown"].checked = false;
    $(".ct-unknown", lPanel).hidden = true;
    const pk = $(".ct-pick", lPanel);
    pk.hidden = true;
    let c = $(".ct-anchor", lPanel);
    if (!c) { c = document.createElement("div"); c.className = "ct-anchor"; pk.after(c); }
    c.hidden = false;
    const kin = (kidsOf.get(p.id) || []).map((id) => byId.get(id));
    c.innerHTML = card(p, true) + (kin.length ? `<div class="ct-kin"><p>Already on the tree as children of ${esc(label(p))}.
      If your line goes through one of them, start from them instead, so no one is entered twice.</p>
      <div class="ct-add">${kin.map((k) => `<button type="button" data-anchor="${esc(k.id)}">${esc(label(k))}${k.dates ? ` · ${esc(k.dates)}` : ""}</button>`).join("")}</div></div>` : "");
    showLine();
  }
  function showLine() {
    $(".ct-line", lPanel).hidden = false;
    if (!gensEl.children.length) addGen();
    drawChain();
  }
  function addGen() {
    const i = gensEl.children.length;
    if (i >= 40) return;
    const li = document.createElement("li");
    li.className = "ct-gen";
    li.innerHTML = `<div class="ct-gen-h"><span class="ct-gen-n">${i + 1}</span><span class="ct-gen-t"></span>
        <button type="button" class="ct-gen-x" aria-label="Remove this generation">remove</button></div>
      <div class="ct-grid">
        <label class="ct-field"><span class="ct-l">Name</span><input data-n="en" maxlength="160"></label>
        <label class="ct-field"><span class="ct-l">Hebrew name</span>${heInput('data-n="he"')}<span class="ct-hint">Optional. In Hebrew letters, or as it sounds in English letters (Haim). The א button types Hebrew.</span></label>
        <fieldset class="ct-life"><legend class="ct-l">Born</legend><input data-n="born.year" placeholder="Year" maxlength="40" aria-label="Born: year"><input data-n="born.place" placeholder="Place" maxlength="160" aria-label="Born: place"></fieldset>
        <fieldset class="ct-life"><legend class="ct-l">Died</legend><input data-n="died.year" placeholder="Year" maxlength="40" aria-label="Died: year"><input data-n="died.place" placeholder="Place" maxlength="160" aria-label="Died: place"></fieldset>
        <label class="ct-field"><span class="ct-l">Married to</span><input data-n="spouse.en" maxlength="160"><span class="ct-hint">Optional</span></label>
        <label class="ct-field"><span class="ct-l">A note</span><input data-n="note" maxlength="2000"><span class="ct-hint">Optional. Where they lived, their work.</span></label>
      </div>
      <label class="ct-check"><input type="checkbox" data-n="living"><span>Alive today (shown on the site by name only)</span></label>`;
    gensEl.append(li);
    renumber();
    return li;
  }
  function renumber() {
    const lis = [...gensEl.children];
    lis.forEach((li, i) => {
      $(".ct-gen-n", li).textContent = i + 1;
      const prev = i === 0 ? (L.anchor ? label(L.anchor) : "your ancestor") : ($('[data-n="en"]', lis[i - 1]).value.trim() || "the generation above");
      $(".ct-gen-t", li).textContent = `A child of ${prev}`;
      $(".ct-gen-x", li).hidden = lis.length === 1;
    });
    $(".ct-addgen", lPanel).hidden = lis.length >= 40;
  }
  function drawChain() {
    const before = L.anchor ? lineage(L.anchor.id).slice(-3) : [];
    const rows = before.map((p, i) => `<li class="b-${p.b} on${i === before.length - 1 ? " anchor" : ""}">${esc(label(p))}<small>${esc(genText(p))}</small></li>`);
    if (!L.anchor) rows.push(`<li class="on anchor">${esc((form.elements["l-anchor-text"].value || "Your ancestor").slice(0, 60))}<small>to be found by the editor</small></li>`);
    const base = L.anchor ? L.anchor.g : null;
    [...gensEl.children].forEach((li, i) => {
      const q = readPerson(li);
      const g = base != null ? `Generation ${base + i + 1}` : "";
      const sp = q.spouse && q.spouse.en ? ` · married ${q.spouse.en}` : "";
      rows.push(`<li class="new${q.en ? "" : " blank"}">${esc(q.en || "…")}<small>${esc([g, q.living ? "living" : life(q.born) && "b. " + life(q.born)].filter(Boolean).join(" · ") + sp)}</small></li>`);
    });
    $(".ct-chain", lPanel).innerHTML = rows.join("");
  }
  gensEl.addEventListener("input", () => { renumber(); drawChain(); });
  gensEl.addEventListener("change", drawChain);
  gensEl.addEventListener("click", (e) => {
    const x = e.target.closest(".ct-gen-x");
    if (!x) return;
    x.closest(".ct-gen").remove();
    renumber();
    drawChain();
  });
  $(".ct-addgen", lPanel).addEventListener("click", () => {
    const li = addGen();
    drawChain();
    if (li) $('[data-n="en"]', li).focus();
  });
  form.elements["l-unknown"].addEventListener("change", (e) => {
    const on = e.target.checked;
    $(".ct-unknown", lPanel).hidden = !on;
    if (on) {
      L.anchor = null;
      const c = $(".ct-anchor", lPanel);
      if (c) c.hidden = true;
      $(".ct-pick", lPanel).hidden = true;
      showLine();
      form.elements["l-anchor-text"].focus();
    } else if (!L.anchor) {
      $(".ct-pick", lPanel).hidden = false;
      $(".ct-line", lPanel).hidden = true;
    }
    renumber();
  });
  form.elements["l-anchor-text"].addEventListener("input", drawChain);
  lPanel.addEventListener("click", (e) => {
    const a = e.target.closest("[data-anchor]");
    if (a) { chooseAnchor(byId.get(a.dataset.anchor)); renumber(); drawChain(); return; }
    if (!e.target.closest(".ct-anchor [data-change]")) return;
    L.anchor = null;
    $(".ct-anchor", lPanel).hidden = true;
    $(".ct-pick", lPanel).hidden = false;
    $("input", $(".ct-pick", lPanel)).focus();
    renumber();
    drawChain();
  });
  picker($(".ct-pick", lPanel), { placeholder: "Search for your ancestor's name", onPick: (p) => { chooseAnchor(p); renumber(); } });

  /* ------------------------------------------------------------ sending */
  const errEl = $(".ct-err");
  const clearErr = () => { errEl.textContent = ""; $$("[aria-invalid]", form).forEach((el) => el.removeAttribute("aria-invalid")); };
  function fail(msg, el) {
    errEl.textContent = msg;
    if (el) { el.setAttribute("aria-invalid", "true"); el.focus(); el.scrollIntoView({ block: "center" }); }
    else errEl.scrollIntoView({ block: "center" });
    return null;
  }
  const v = (name) => (form.elements[name] ? form.elements[name].value.trim() : "");

  function payload() {
    const from = { name: v("f-name"), email: v("f-email"), relation: v("f-relation"), source: v("f-source"), consent: form.elements["f-consent"].checked };
    let p;
    if (kind === "correct") {
      if (!C.p) return fail("Please choose the person this is about.", $(".ct-pick input", cPanel));
      const relations = {};
      for (const k of Object.keys(REL)) {
        const st = C.rel[k];
        if (!st.add.length && !st.remove.size) continue;
        relations[k] = {};
        if (st.add.length) relations[k].add = st.add;
        if (st.remove.size) {
          relations[k].remove = [...st.remove];
          relations[k].names = Object.fromEntries([...st.remove].map((id) => [id, label(byId.get(id))]));
        }
      }
      p = { v: 1, type: "correction", person: C.p.id, personName: label(C.p), changes: changes(), relations, note: v("c-note") };
      if (!Object.keys(p.changes).length && !Object.keys(relations).length && !p.note) {
        return fail("Nothing has been changed yet. Change a field, a relationship, or write a note for the editor.");
      }
      if (p.changes.en && !p.changes.en.to) return fail("A name is needed.", form.elements["c-en"]);
    } else if (kind === "memory") {
      if (!M.p) return fail("Please choose the person this is about.", $(".ct-pick input", mPanel));
      const text = v("m-text");
      if (text.length < 10) return fail("Please write the memory or comment (a sentence or more).", form.elements["m-text"]);
      p = { v: 1, type: "memory", person: M.p.id, personName: label(M.p), memory: { text, showName: form.elements["m-show"].checked } };
    } else if (kind === "line") {
      const anchorText = v("l-anchor-text");
      if (!L.anchor && !anchorText) {
        return fail("Please choose the ancestor your line comes from, or tell the editor about them.",
          form.elements["l-unknown"].checked ? form.elements["l-anchor-text"] : $(".ct-pick input", lPanel));
      }
      const people = [...gensEl.children].map(readPerson);
      const blank = people.findIndex((q) => !q.en);
      if (blank >= 0) return fail(`Please give a name for generation ${blank + 1}, or remove it.`, $('[data-n="en"]', gensEl.children[blank]));
      p = { v: 1, type: "line", line: { anchor: L.anchor ? L.anchor.id : "", anchorName: L.anchor ? label(L.anchor) : "", anchorText, people }, note: v("l-note") };
    } else if (kind === "document") {
      const text = v("d-text");
      if (!files.length) return fail("Please add the photo or document.", fileInput);
      if (text.length < 10) return fail("Please tell the editor what it is (a sentence or more).", form.elements["d-text"]);
      p = { v: 1, type: "document", person: D.p ? D.p.id : "", personName: D.p ? label(D.p) : "",
            document: { title: v("d-title"), date: v("d-date"), place: v("d-place"), text, publish: form.elements["d-publish"].checked } };
    } else if (kind === "archive") {
      const k = v("a-kind"), text = v("a-text");
      if (!k) return fail("Please choose what kind of item this is.", form.elements["a-kind"]);
      if (!A.files.length) return fail("Please choose the files to send.", aInput);
      if (text.length < 10) return fail("Please tell us about it (a sentence or more).", form.elements["a-text"]);
      p = { v: 1, type: "archive", archive: { kind: k, title: v("a-title"), date: v("a-date"), place: v("a-place"), language: v("a-language"),
        rights: v("a-rights") || "unsure", people: A.people.map((q) => ({ id: q.id, name: label(q) })), peopleText: v("a-people"), text,
        publish: form.elements["a-publish"].checked } };
    } else return fail("Choose what you would like to send.");
    if (!from.name) return fail("Please tell us your name.", form.elements["f-name"]);
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(from.email)) return fail("Please give an email address, so the editor can reply.", form.elements["f-email"]);
    if (!from.consent) return fail("Please tick the box agreeing to how suggestions are reviewed.", form.elements["f-consent"]);
    if (!p.note) delete p.note;
    p.from = from;
    return p;
  }

  // Turnstile, the check that a person is sending, if the inbox has it turned on
  let tsToken = "", tsWidget = null;
  async function setupInbox() {
    if (!INBOX) {
      $(".ct-closed").hidden = false;
      $(".ct-send .btn").disabled = true;
      return;
    }
    try {
      const r = await fetch(INBOX + "/config");
      const cfg = await r.json();
      A.open = cfg.archive !== false;
      archiveClosed();
      if (!cfg.turnstile) return;
      window.ctTurnstileReady = () => {
        tsWidget = window.turnstile.render($(".ct-turnstile"), {
          sitekey: cfg.turnstile, theme: "light", action: "contribute",
          callback: (t) => { tsToken = t; }, "expired-callback": () => { tsToken = ""; },
        });
      };
      const s = document.createElement("script");
      s.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=ctTurnstileReady";
      s.async = true;
      document.head.append(s);
    } catch { /* the inbox will say so when the form is sent */ }
  }

  let sending = false;
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (sending) return;
    clearErr();
    const p = payload();
    if (!p) return;
    if (!INBOX) return fail("The inbox is not open yet. Please come back soon.");
    store.set("name", p.from.name);
    store.set("email", p.from.email);
    store.set("relation", p.from.relation);
    const btn = $(".ct-send .btn");
    sending = true;
    btn.disabled = true;
    btn.firstChild.textContent = "Sending… ";
    try {
      if (p.type === "archive") {
        const a = await sendArchive(p, btn);
        done(p, a.ref, a.missed, a.count);
        A.files.length = 0;
        A.people.length = 0;
        drawArchive();
        drawPeople();
        return;
      }
      const sent = files.slice();
      const r = await fetch(INBOX + "/submit", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ payload: p, files: sent.map(({ name, type, size }) => ({ name, type, size })),
          turnstile: tsToken, website: form.elements.website.value, elapsed: Date.now() - t0 }),
      });
      const out = await r.json().catch(() => ({}));
      if (!r.ok || !out.ok) throw new Error(out.error || "The inbox could not take this right now. Please try again in a little while.");
      // the suggestion is in; now each file on its own, so the inbox never has to take them all at once
      const missed = [];
      const ups = out.uploads || [];
      for (let i = 0; i < ups.length; i++) {
        btn.firstChild.textContent = `Sending file ${i + 1} of ${ups.length}… `;
        try {
          const u = await fetch(INBOX + ups[i].url, { method: "POST", headers: { "Content-Type": "text/plain" }, body: sent[i].data });
          const o = await u.json().catch(() => ({}));
          if (!u.ok || !o.ok) missed.push(sent[i].name);
        } catch { missed.push(sent[i].name); }
      }
      if (out.finish) await fetch(INBOX + out.finish, { method: "POST" }).catch(() => {});
      done(p, out.ref, missed);
      files.length = 0;
      drawFiles();
    } catch (err) {
      fail(err.message === "Failed to fetch" ? "Could not reach the inbox. Check your connection and try again." : err.message);
      if (tsWidget != null && window.turnstile) { window.turnstile.reset(tsWidget); tsToken = ""; }
    } finally {
      sending = false;
      btn.disabled = false;
      btn.firstChild.textContent = "Send to the editor ";
    }
  });

  function done(p, ref, missed = [], count = 0) {
    if (p.type === "archive") return doneArchive(p, ref, missed, count);
    const what = p.type === "correction" ? `your correction to ${p.personName}`
      : p.type === "memory" ? `your memory of ${p.personName}`
      : p.type === "document" ? `your ${files.length === 1 ? "file" : "files"}${p.personName ? ` about ${p.personName}` : ""}`
      : `your line${p.line.anchorName ? ` from ${p.line.anchorName}` : ""}`;
    const back = p.person ? `family-tree.html#${p.person}` : p.line && p.line.anchor ? `family-tree.html#${p.line.anchor}` : "family-tree.html";
    const box = $(".ct-done");
    box.innerHTML = `<p class="ct-seal big" lang="he" aria-hidden="true">תודה</p>
      <h2>Thank you. The editor has ${esc(what)}.</h2>
      <p>${ref ? `It is suggestion number ${esc(ref)}. ` : ""}Every suggestion is read and checked. If something needs
      asking, the editor will write to you at <strong>${esc(p.from.email)}</strong>. Once it is accepted it appears on the
      site within a few minutes.</p>
      ${missed.length ? `<p class="ct-missed" role="alert"><strong>${missed.length === 1 ? "One file" : `${missed.length} files`} did not come through:</strong>
      ${esc(missed.join(", "))}. Please send ${missed.length === 1 ? "it" : "them"} again with “Share a photo or document”${ref ? `, and mention suggestion number ${esc(ref)}` : ""}.</p>` : ""}
      <div class="ct-row"><button type="button" class="btn" data-again>Send something else</button>
      <a class="btn ghost" href="${esc(back)}">Back to the tree <span class="arr">→</span></a></div>`;
    form.hidden = true;
    $(".ct-doors").hidden = true;
    box.hidden = false;
    box.focus();
    box.scrollIntoView({ block: "center" });
    $("[data-again]", box).onclick = () => location.assign(location.pathname + "#" + (p.type === "correction" ? "correct" : p.type));
  }

  function doneArchive(p, ref, missed, count) {
    const box = $(".ct-done");
    const got = count - missed.length;
    box.innerHTML = `<p class="ct-seal big" lang="he" aria-hidden="true">תודה</p>
      <h2>${got ? `Thank you. ${got === 1 ? "Your file has" : `Your ${got} files have`} reached the archive.` : "The files did not come through."}</h2>
      ${got ? `<p>${ref ? `It is archive item number ${esc(ref)}. ` : ""}Each file is now checked, described and labelled before it joins
      the family archive. If something needs asking, the editor will write to you at <strong>${esc(p.from.email)}</strong>.</p>` : ""}
      ${missed.length ? `<p class="ct-missed" role="alert"><strong>${missed.length === 1 ? "One file" : `${missed.length} files`} did not come through:</strong>
      ${esc(missed.join(", "))}. Please send ${missed.length === 1 ? "it" : "them"} again with “Add to the family archive”${ref ? `, and mention item number ${esc(ref)}` : ""}.</p>` : ""}
      <div class="ct-row"><button type="button" class="btn" data-again>Send something else</button>
      <a class="btn ghost" href="index.html">Back to the home page <span class="arr">→</span></a></div>`;
    form.hidden = true;
    $(".ct-doors").hidden = true;
    box.hidden = false;
    box.focus();
    box.scrollIntoView({ block: "center" });
    $("[data-again]", box).onclick = () => location.assign(location.pathname + "#archive");
  }

  /* ------------------------------------------------------------ start */
  ["name", "email", "relation"].forEach((k) => { const el = form.elements["f-" + k]; if (el && !el.value) el.value = store.get(k); });
  const q = new URLSearchParams(location.search);
  const start = (location.hash || "").slice(1);
  const who = byId.get(q.get("person") || "");
  const anc = byId.get(q.get("anchor") || "");
  if (start === "line" || anc) { open("line"); if (anc) { chooseAnchor(anc); renumber(); } }
  else if (start === "memory") { open("memory"); if (who) chooseMemory(who); }
  else if (start === "document") { open("document"); if (who) chooseDocument(who); }
  else if (start === "archive") { open("archive"); if (who) { A.people.push(who); drawPeople(); } }
  else if (start === "correct" || who) { open("correct"); if (who) chooseCorrect(who, true); }
  window.addEventListener("hashchange", () => { const k = location.hash.slice(1); if (panels[k]) open(k); });
  setupInbox();
})();
