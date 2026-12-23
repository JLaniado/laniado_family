/* ===================================================================
   The family tree: suggestions shown as preliminary.

   Relatives that a visitor has suggested (contribute.html, "Add your family") are drawn on the
   tree with dashed outlines and marked preliminary, until the editor has checked them:
     - an unsent draft, when the form opens the tree with ?draft=1
     - suggestions sent from this browser, until the editor approves or closes them
     - a suggestion opened with its link: ?pending=<number>&key=<edit key> (the editor gets it too)
   Only the person who has the suggestion sees it; nothing here changes the family's record.
   Living people are shown by name only, as on the rest of the tree.

   This runs before tree.js and adds the people to window.LANIADO_FAMILY; tree.js waits for
   window.LANIADO_PENDING before drawing.
   =================================================================== */
(function () {
  "use strict";
  const F = window.LANIADO_FAMILY;
  if (!F) return;
  const INBOX = ((window.LANIADO_INBOX || {}).url || "").replace(/\/+$/, "");
  const get = (k) => { try { return localStorage.getItem("laniado-ct-" + k) || ""; } catch { return ""; } };
  const set = (k, v) => { try { localStorage.setItem("laniado-ct-" + k, v); } catch { /* private mode */ } };
  const json = (s, d) => { try { return JSON.parse(s) || d; } catch { return d; } };
  const q = new URLSearchParams(location.search);

  const items = [];
  if (q.has("draft")) {
    const d = json(get("family-draft"), null);
    if (d && (d.people || []).length) items.push({ sid: "draft", kind: "draft", payload: d });
  }
  let sent = json(get("family-sent"), []);
  const hidden = new Set(json(get("family-hidden"), []).map(String));
  sent.forEach((x) => { if (!hidden.has(String(x.ref))) items.push({ sid: "s" + x.ref, kind: "sent", ref: x.ref, key: x.key, payload: x.payload, at: x.at }); });
  const shared = q.get("pending"), sharedKey = q.get("key") || "";
  if (shared && /^\d+$/.test(shared) && /^[0-9a-f]{32}$/.test(sharedKey)) {
    const mine = items.find((x) => String(x.ref) === shared);
    if (mine) mine.kind = "sent";
    else items.push({ sid: "s" + shared, kind: "shared", ref: shared, key: sharedKey, payload: null });
  }

  // where each sent suggestion stands, and the editor's version of it if they changed it
  function check(it) {
    if (!INBOX || !it.key) return Promise.resolve();
    return fetch(`${INBOX}/pending?ref=${encodeURIComponent(it.ref)}&key=${encodeURIComponent(it.key)}`)
      .then((r) => r.json().then((o) => ({ r, o })))
      .then(({ r, o }) => {
        if (r.status === 404) { it.state = "gone"; return; }
        if (!o.ok) return;
        it.state = o.state;
        // the inbox's copy shows living people by name only; keep this browser's own copy where it has one
        if (!it.payload || o.edited) it.payload = o.suggestion;
      })
      .catch(() => {});
  }
  const remote = items.filter((x) => x.kind !== "draft");
  const waited = remote.length ? Promise.race([Promise.all(remote.map(check)), new Promise((r) => setTimeout(r, 3500))]) : Promise.resolve();

  window.LANIADO_PENDING = waited.then(() => {
    // forget suggestions that were closed without being added
    const drop = new Set(items.filter((x) => x.state === "declined" || x.state === "closed" || x.state === "gone").map((x) => String(x.ref)));
    if (drop.size) { sent = sent.filter((x) => !drop.has(String(x.ref))); set("family-sent", JSON.stringify(sent)); }
    const shown = items.filter((x) => x.payload && !drop.has(String(x.ref)));
    const info = shown.map(graft);
    F.pending = info;
    if (location.hash === "#pending" || ((q.has("draft") || q.has("pending")) && !location.hash)) {
      const first = info.find((x) => x.focus);
      history.replaceState(null, "", location.pathname + location.search + (first ? "#" + first.focus : ""));
    }
    banner(info);
  });

  /* ------------------------------------------------------------ hanging them on the tree */
  function graft(it) {
    const byId = new Map(), parentOf = new Map();
    (function walk(n, p) { byId.set(n.id, n); if (p) parentOf.set(n.id, p); (n.children || []).forEach((c) => walk(c, n)); })(F.tree, null);
    const p = it.payload;
    const ids = new Map((p.people || []).map((x) => [x.ref, `pending-${it.sid}-${x.ref}`]));
    const nodeOf = (r) => (r.id ? byId.get(r.id) : byId.get(ids.get(r.ref)));
    const state = it.kind === "draft" ? "draft" : it.state === "approved" ? "approved" : "waiting";
    const placed = [], waiting = new Set(p.people || []);
    const make = (x) => {
      const n = { id: ids.get(x.ref), en: x.en, children: [], pending: { sid: it.sid, kind: it.kind, ref: it.ref || "", key: it.key || "", state } };
      if (x.he) n.he = x.he;
      else if (x.heLatin) n.heLatin = x.heLatin;
      if (x.living) n.living = true;
      else {
        const b = x.born && x.born.year, d = x.died && x.died.year;
        const dates = b && d ? `${b}–${d}` : d ? `d. ${d}` : b ? `b. ${b}` : "";
        if (dates) n.dates = dates;
        if (x.note) n.desc = x.note;
      }
      return n;
    };
    const reveal = (n) => { for (let a = n; a; a = parentOf.get(a.id)) delete a.collapsed; };
    let moved = true;
    while (moved && waiting.size) {
      moved = false;
      for (const x of [...waiting]) {
        const par = (x.parents || []).map(nodeOf).find(Boolean);
        const sp = (x.spouses || []).map(nodeOf).find((s) => s && parentOf.get(s.id));
        let n = null;
        if (par) {
          n = make(x);
          n.row = par.row + 1;
          n.branch = par.branch;
          par.children.push(n);
          parentOf.set(n.id, par);
          if ((x.parents || []).some((r) => r.kind && r.kind !== "birth")) n.pending.tie = (x.parents.find((r) => r.kind && r.kind !== "birth") || {}).kind;
        } else if (sp) {
          // beside their husband, wife or partner, as the tree draws those who married into the family
          const up = parentOf.get(sp.id);
          n = make(x);
          n.row = sp.row;
          n.branch = sp.branch;
          n.rel = "in-law";
          n.spouse = sp.id;
          up.children.splice(up.children.indexOf(sp) + 1, 0, n);
          parentOf.set(n.id, up);
        }
        if (n) { byId.set(n.id, n); placed.push(n); waiting.delete(x); reveal(parentOf.get(n.id)); moved = true; }
      }
    }
    // a new parent for someone already on the tree: a dashed line from them to the child
    for (const l of p.links || []) {
      const a = byId.get(ids.get(l.parent.ref)), b = byId.get(l.child);
      if (a && b) (F.extra = F.extra || []).push({ from: a.id, to: b.id, kind: "pending", label: `Suggested parent of ${b.en}`, fromLabel: `Suggested parent of ${b.en}` });
    }
    const why = (x) => {
      if (x.related) {
        const to = x.related.id ? (byId.get(x.related.id) || {}).en || x.related.name : ((p.people || []).find((y) => y.ref === x.related.ref) || {}).en;
        const how = { sibling: "brother or sister", cousin: "cousin", "aunt-uncle": "aunt or uncle", grandparent: "grandparent", grandchild: "grandchild",
          "niece-nephew": "niece or nephew", "in-law": "in-law", other: "relative" }[x.related.how] || "relative";
        return `${how} of ${to || "someone in the list"}`;
      }
      return "the editor will find where they join";
    };
    return { sid: it.sid, kind: it.kind, ref: it.ref, key: it.key, state, at: it.at, focus: placed.length ? placed[0].id : (p.start || ""),
      placed: placed.length, unplaced: [...waiting].map((x) => ({ en: x.en, why: why(x) })) };
  }

  /* ------------------------------------------------------------ what's shown, and the way back to the form */
  function banner(info) {
    const host = document.querySelector(".explorer");
    if (!host || !info.length) return;
    const esc = (s) => String(s || "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    const box = document.createElement("aside");
    box.className = "ex-pending";
    box.setAttribute("aria-label", "Your suggestions, shown as preliminary");
    box.innerHTML = info.map((x) => {
      const head = x.kind === "draft" ? "Your draft, not sent yet"
        : x.state === "approved" ? `Suggestion ${esc(x.ref)}: approved, joining the tree`
        : `Suggestion ${esc(x.ref)}: waiting for the editor`;
      const edit = x.kind === "draft" ? "contribute.html?resume#line"
        : `contribute.html?edit=${encodeURIComponent(x.ref)}${x.kind === "shared" ? `&key=${encodeURIComponent(x.key)}` : ""}#line`;
      return `<div class="xp" data-sid="${esc(x.sid)}">
        <p class="xp-h"><i aria-hidden="true"></i>${head}</p>
        <p class="xp-t">${x.placed ? `${x.placed} ${x.placed === 1 ? "person" : "people"} drawn with dashed outlines.` : ""}
        ${x.unplaced.length ? ` Not drawn yet, for the editor to place: ${x.unplaced.map((u) => `${esc(u.en)} (${esc(u.why)})`).join(", ")}.` : ""}</p>
        <p class="xp-a">${x.focus ? `<a href="#${esc(x.focus)}">Show</a>` : ""}
        ${x.state === "approved" ? "" : `<a href="${esc(edit)}">${x.kind === "draft" ? "Back to the form" : "Change it"}</a>`}
        ${x.kind === "sent" ? `<button type="button" data-hide="${esc(x.ref)}">Hide</button>` : ""}</p></div>`;
    }).join("") + `<button type="button" class="xp-x" aria-label="Close">✕</button>`;
    host.appendChild(box);
    box.addEventListener("click", (e) => {
      const h = e.target.closest("[data-hide]");
      if (h) {
        hidden.add(h.dataset.hide);
        set("family-hidden", JSON.stringify([...hidden]));
        location.reload();
      } else if (e.target.closest(".xp-x")) box.hidden = true;
    });
    const legend = host.querySelector(".ex-legend");
    if (legend) legend.insertAdjacentHTML("beforeend", '<span class="key pend"><svg viewBox="0 0 22 12"><rect x="1" y="1" width="20" height="10" rx="2" fill="none" stroke="#7a1f1f" stroke-width="1.4" stroke-dasharray="3 2"/></svg>preliminary</span>');
  }
})();
