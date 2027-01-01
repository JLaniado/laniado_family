/* ===================================================================
   The family archive: search and filters over window.LANIADO_ARCHIVE
   (built from data/archive by _build/archive.py). Each item opens in
   place; family-archive.html#<id> opens that item.
   =================================================================== */
(() => {
  const ITEMS = window.LANIADO_ARCHIVE || [];
  const grid = document.querySelector(".ar-grid");
  if (!grid) return;
  const form = document.querySelector(".ar-filters");
  const count = document.querySelector(".ar-count");
  const empty = document.querySelector(".ar-empty");
  const KIND = { book: "Book", photo: "Photos", document: "Document", letter: "Letters", research: "Research", other: "Other" };
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const norm = (s) => String(s || "").normalize("NFD").replace(/[̀-֑ͯ-ׇ]/g, "").toLowerCase();
  const size = (n) => !n ? "" : n < 1024 * 1024 ? `${Math.max(1, Math.round(n / 1024))} KB` : `${(n / 1024 / 1024).toFixed(1)} MB`;
  const safe = (u) => (/^https:\/\//.test(u || "") ? u : "");

  const el = (name) => form.querySelector(`[name="${name}"]`);
  if (!ITEMS.length) { empty.hidden = false; return; }
  form.hidden = false;

  // the choices each filter offers come from what the archive holds
  const fill = (name, values) => {
    const sel = el(name);
    sel.insertAdjacentHTML("beforeend", values.map(([v, t]) => `<option value="${esc(v)}">${esc(t)}</option>`).join(""));
  };
  const people = new Map();
  ITEMS.forEach((i) => (i.people || []).forEach((p) => people.set(p.id, p.en)));
  fill("person", [...people].sort((a, b) => a[1].localeCompare(b[1])));
  fill("decade", [...new Set(ITEMS.map((i) => i.decade).filter(Boolean))].sort((a, b) => a - b).map((d) => [d, `${d}s`]));
  fill("language", [...new Set(ITEMS.map((i) => i.language).filter(Boolean))].sort().map((l) => [l, l]));
  [...el("kind").options].forEach((o) => { if (o.value && !ITEMS.some((i) => i.kind === o.value)) o.remove(); });

  const hay = new Map(ITEMS.map((i) => [i.id, norm([i.title, i.he, i.date, i.place, i.language, i.peopleText, i.description,
    ...(i.people || []).map((p) => p.en), ...(i.files || []).map((f) => f.name)].join(" "))]));

  function card(i) {
    const meta = [i.date, i.place, i.language].filter(Boolean).map(esc).join(" · ");
    const who = (i.people || []).map((p) => `<li class="b-${esc(p.b)}"><i></i><a href="family-tree.html#${esc(p.id)}">${esc(p.en)}</a></li>`).join("");
    const files = (i.files || []).filter((f) => safe(f.url)).map((f) => `<li><a href="${esc(safe(f.url))}" target="_blank" rel="noopener">${esc(f.name)}</a>
      <span class="ct-hint">${[f.pages ? `${f.pages} pages` : "", size(f.size)].filter(Boolean).join(" · ")}</span></li>`).join("");
    const thumb = safe(i.thumb) ? `<img src="${esc(i.thumb)}" alt="" loading="lazy" decoding="async">` : `<span class="ar-ph" lang="he" aria-hidden="true">${KIND[i.kind] === "Book" ? "ספר" : "ארכיון"}</span>`;
    return `<li class="ar-item" id="${esc(i.id)}">
      <details>
        <summary><span class="ar-thumb">${thumb}</span>
          <span class="ar-body"><span class="ar-kind">${esc(KIND[i.kind] || "")}</span>
          <span class="ar-title">${esc(i.title)}${i.he ? ` <span lang="he" dir="rtl">${esc(i.he)}</span>` : ""}</span>
          <span class="ar-meta">${meta}</span></span></summary>
        <div class="ar-more">
          <p>${esc(i.description)}</p>
          ${who ? `<p class="ct-l">People on the tree</p><ul class="ct-chips">${who}</ul>` : ""}
          ${i.peopleText ? `<p class="ar-also">Also in it: ${esc(i.peopleText)}</p>` : ""}
          ${files ? `<p class="ct-l">Files</p><ul class="ar-files">${files}</ul>`
            : i.catalogOnly ? `<p class="ar-also">This book is still under copyright, so the archive lists it without the full text.</p>`
            : i.note ? `<p class="ar-also">${esc(i.note)}</p>` : ""}
          ${i.credit ? `<p class="ar-also">${esc(i.credit)}</p>` : ""}
        </div>
      </details></li>`;
  }

  function draw() {
    const q = norm(el("q").value).split(/\s+/).filter(Boolean);
    const k = el("kind").value, p = el("person").value, d = el("decade").value, l = el("language").value;
    const shown = ITEMS.filter((i) => (!k || i.kind === k) && (!p || (i.people || []).some((x) => x.id === p))
      && (!d || String(i.decade) === d) && (!l || i.language === l) && q.every((w) => hay.get(i.id).includes(w)));
    grid.innerHTML = shown.map(card).join("");
    count.textContent = shown.length === ITEMS.length ? `${ITEMS.length} ${ITEMS.length === 1 ? "item" : "items"} in the archive`
      : `${shown.length} of ${ITEMS.length} items`;
  }
  form.addEventListener("input", draw);
  form.addEventListener("submit", (e) => e.preventDefault());
  draw();

  // family-archive.html#<id> opens that item
  const openHash = () => {
    const item = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (item && item.classList.contains("ar-item")) { item.querySelector("details").open = true; item.scrollIntoView({ block: "center" }); }
  };
  window.addEventListener("hashchange", openHash);
  openHash();
})();
