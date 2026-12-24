/* ===================================================================
   Help build the tree: "Add your family", the relatives builder.

   Start from someone already on the tree, then add relatives around them one at a time:
   children, brothers and sisters, husbands, wives and partners, parents, grandparents,
   grandchildren, aunts and uncles, nieces and nephews, cousins, by birth, adoption or marriage.
   Every person added can have relatives of their own. Where the exact link isn't known
   ("a cousin, through my mother's side") the editor places them.

   The draft is kept in this browser as it grows, so it can be seen on the tree as preliminary
   (family-tree.html?draft=1) before it is sent, and changed after it is sent until the editor
   approves it. contribute.js creates the builder and sends what it makes (type "family").
   =================================================================== */
window.LaniadoFamilyBuilder = function (ctx) {
  const { panel, form, byId, kidsOf, esc, label, picker, heInput, readPerson, store, card, onChange } = ctx;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const host = $(".fb", panel);
  const DRAFT = "family-draft", SENT = "family-sent";
  const S = { start: null, people: [], links: [], extra: [], seq: 0, editing: null };

  /* ------------------------------------------------------------ the family graph: the tree and the draft together */
  // a person is "t:<tree id>" or "n:<ref>"
  const isNew = (k) => k.startsWith("n:");
  const tid = (k) => k.slice(2);
  const keyOf = (r) => (r.id ? "t:" + r.id : "n:" + r.ref);
  const newP = (k) => S.people.find((q) => q.ref === tid(k));
  const refTo = (k) => (isNew(k) ? { ref: tid(k) } : { id: tid(k), name: label(byId.get(tid(k))) });
  const nameOf = (k) => (isNew(k) ? (newP(k) || {}).en || "…" : label(byId.get(tid(k))));
  function parentsOf(k) {
    if (isNew(k)) return ((newP(k) || {}).parents || []).map(keyOf);
    const t = byId.get(tid(k));
    return ((t && t.parents) || []).map((id) => "t:" + id).concat(S.links.filter((l) => l.child === tid(k)).map((l) => "n:" + l.parent.ref));
  }
  function spousesOf(k) {
    const out = new Set();
    if (isNew(k)) ((newP(k) || {}).spouses || []).forEach((r) => out.add(keyOf(r)));
    else ((byId.get(tid(k)) || {}).spouses || []).forEach((id) => out.add("t:" + id));
    S.people.forEach((q) => (q.spouses || []).forEach((r) => { if (keyOf(r) === k) out.add("n:" + q.ref); }));
    out.delete(k);
    return [...out];
  }
  function childrenOf(k) {
    const out = new Set();
    if (!isNew(k)) (kidsOf.get(tid(k)) || []).forEach((id) => out.add("t:" + id));
    S.people.forEach((q) => (q.parents || []).forEach((r) => { if (keyOf(r) === k) out.add("n:" + q.ref); }));
    S.links.forEach((l) => { if ("n:" + l.parent.ref === k) out.add("t:" + l.child); });
    return [...out];
  }
  const siblingsOf = (k) => [...new Set(parentsOf(k).flatMap(childrenOf))].filter((x) => x !== k);
  const auntsUnclesOf = (k) => [...new Set(parentsOf(k).flatMap(siblingsOf))];

  /* ------------------------------------------------------------ words */
  const REL = [
    ["child", "Son or daughter"], ["sibling", "Brother or sister"], ["spouse", "Husband, wife or partner"],
    ["parent", "Father or mother"], ["grandparent", "Grandparent"], ["grandchild", "Grandchild"],
    ["aunt-uncle", "Aunt or uncle"], ["niece-nephew", "Niece or nephew"], ["cousin", "Cousin"],
    ["other", "Another relative, by blood or by marriage"],
  ];
  const HOW = { sibling: "brother or sister", cousin: "cousin", "aunt-uncle": "aunt or uncle", grandparent: "grandparent",
    grandchild: "grandchild", "niece-nephew": "niece or nephew", child: "child", parent: "parent",
    spouse: "husband, wife or partner", "in-law": "in-law", other: "relative" };
  const TIE = { adopted: "adopted", step: "stepchild", foster: "foster child" };
  const names = (ks) => ks.map(nameOf).join(" and ");
  function describe(q) {
    const k = "n:" + q.ref, bits = [];
    const ps = q.parents || [];
    if (ps.length) {
      const tie = ps.map((r) => r.kind).find((x) => TIE[x]);
      bits.push(`${tie ? TIE[tie][0].toUpperCase() + TIE[tie].slice(1) + " of" : "Child of"} ${names(ps.map(keyOf))}`);
    }
    const ss = spousesOf(k);
    if (ss.length) {
      const kinds = (q.spouses || []).map((r) => r.kind)
        .concat(S.people.flatMap((o) => (o.spouses || []).filter((r) => r.ref === q.ref).map((r) => r.kind)));
      bits.push(`${kinds.includes("partner") ? "Partner of" : kinds.includes("former") ? "Formerly married to" : "Married to"} ${names(ss)}`);
    }
    const kids = S.links.filter((l) => l.parent.ref === q.ref).map((l) => "t:" + l.child);
    if (kids.length) bits.push(`Parent of ${names(kids)}`);
    if (q.related) bits.push(`${HOW[q.related.how][0].toUpperCase() + HOW[q.related.how].slice(1)} of ${nameOf(keyOf(q.related))}: the editor will find the exact link`);
    if (!bits.length && !S.start) bits.push("The editor will find where they join");
    return bits.join(" · ");
  }
  const lifeText = (q) => (q.living ? "living" : [q.born && q.born.year ? "b. " + q.born.year : "", q.died && q.died.year ? "d. " + q.died.year : ""].filter(Boolean).join(" · "));

  /* ------------------------------------------------------------ keeping it */
  const blank = () => !S.start && !S.people.length && !(form.elements["l-anchor-text"].value || "").trim();
  function snapshot() {
    return { start: S.start, startText: (form.elements["l-anchor-text"].value || "").trim(), people: S.people, links: S.links,
      extra: S.extra, seq: S.seq, note: (form.elements["l-note"].value || "").trim(), at: Date.now() };
  }
  function save() {
    if (!S.editing) blank() ? store.set(DRAFT, "") : store.set(DRAFT, JSON.stringify(snapshot()));
    else store.set(DRAFT + "-edit-" + S.editing.ref, JSON.stringify(snapshot()));
    if (onChange) onChange();
  }
  const sentList = () => { try { return JSON.parse(store.get(SENT) || "[]"); } catch { return []; } };
  function remember(ref, key, p) {
    const list = sentList().filter((x) => x.ref !== ref);
    list.unshift({ ref, key, at: Date.now(), payload: { ...p, from: undefined } });
    store.set(SENT, JSON.stringify(list.slice(0, 20)));
    store.set(DRAFT, "");
    store.set(DRAFT + "-edit-" + ref, "");
  }

  /* ------------------------------------------------------------ drawing */
  function draw() {
    const order = [];
    if (S.start) order.push("t:" + S.start);
    S.extra.forEach((id) => order.push("t:" + id));
    S.people.forEach((q) => order.push("n:" + q.ref));
    host.hidden = !(S.start || form.elements["l-unknown"].checked);
    if (S.start) chosen.innerHTML = card(byId.get(S.start), !S.people.length);
    $(".fb-list", host).innerHTML = order.map((k) => {
      if (!isNew(k)) {
        const p = byId.get(tid(k));
        return `<li class="fb-card fb-tree b-${p.b}" data-key="${k}"><i></i><div class="fb-who">
          <p class="fb-n">${esc(label(p))}${p.he || p.heLatin ? ` <span dir="auto">${esc(p.he || p.heLatin)}</span>` : ""}</p>
          <p class="fb-m">On the tree${p.dates ? " · " + esc(p.dates) : ""}${p.living ? " · living" : ""}</p></div>
          <div class="fb-act"><button type="button" class="fb-plus" data-fb-add="${k}">+ Add a relative of ${esc(label(p))}</button>
          ${tid(k) !== S.start ? `<button type="button" data-fb-drop="${k}">remove from the list</button>` : ""}</div><div class="fb-sub"></div></li>`;
      }
      const q = newP(k);
      return `<li class="fb-card fb-new" data-key="${k}"><i></i><div class="fb-who">
        <p class="fb-n">${esc(q.en)}${q.he || q.heLatin ? ` <span dir="auto">${esc(q.he || q.heLatin)}</span>` : ""} <em>new</em></p>
        <p class="fb-m">${esc(describe(q))}${lifeText(q) ? " · " + esc(lifeText(q)) : ""}</p></div>
        <div class="fb-act"><button type="button" class="fb-plus" data-fb-add="${k}">+ Add a relative of ${esc(q.en)}</button>
        <button type="button" data-fb-edit="${k}">edit</button><button type="button" data-fb-x="${k}">remove</button></div><div class="fb-sub"></div></li>`;
    }).join("");
    const n = S.people.length;
    $(".fb-count", host).textContent = n ? `${n} ${n === 1 ? "relative" : "relatives"} so far.` : "No one added yet.";
    $(".fb-see", host).hidden = !n;
    save();
  }

  /* ------------------------------------------------------------ the person form */
  const KINDS = {
    child: [["", "By birth"], ["adopted", "Adopted"], ["step", "Stepchild (a child of their husband or wife)"], ["foster", "Foster child"]],
    parent: [["", "By birth"], ["adopted", "Adoptive parent"], ["step", "Stepparent"], ["foster", "Foster parent"]],
    spouse: [["married", "Married"], ["partner", "Partners, not married"], ["former", "Formerly married"]],
  };
  const sel = (f, label, opts, hint = "") => `<label class="ct-field"><span class="ct-l">${label}</span><select data-f="${f}">${opts.map(([v, t, dis]) =>
    `<option value="${esc(v)}"${dis ? " disabled" : ""}>${esc(t)}</option>`).join("")}</select>${hint ? `<span class="ct-hint">${hint}</span>` : ""}</label>`;
  const textField = (hint, placeholder) => `<label class="ct-field wide"><span class="ct-l">How are they related?</span>
    <input data-f="text" maxlength="500" placeholder="${esc(placeholder)}"><span class="ct-hint">${hint}</span></label>`;
  const personFields = (q = {}) => `<div class="ct-grid">
      <label class="ct-field"><span class="ct-l">Name</span><input data-n="en" maxlength="160" value="${esc(q.en || "")}" autocomplete="off"></label>
      <label class="ct-field"><span class="ct-l">Hebrew name</span>${heInput(`data-n="he" value="${esc(q.he || q.heLatin || "")}"`)}<span class="ct-hint">Optional. In Hebrew letters, or as it sounds (Haim).</span></label>
      <fieldset class="ct-life"><legend class="ct-l">Born</legend><input data-n="born.year" placeholder="Year" maxlength="40" aria-label="Born: year" value="${esc((q.born || {}).year || "")}"><input data-n="born.place" placeholder="Place" maxlength="160" aria-label="Born: place" value="${esc((q.born || {}).place || "")}"></fieldset>
      <fieldset class="ct-life"><legend class="ct-l">Died</legend><input data-n="died.year" placeholder="Year" maxlength="40" aria-label="Died: year" value="${esc((q.died || {}).year || "")}"><input data-n="died.place" placeholder="Place" maxlength="160" aria-label="Died: place" value="${esc((q.died || {}).place || "")}"></fieldset>
      <label class="ct-field wide"><span class="ct-l">A note</span><input data-n="note" maxlength="2000" value="${esc(q.note || "")}"><span class="ct-hint">Optional. Where they lived, their work, a nickname.</span></label>
    </div>
    <label class="ct-check"><input type="checkbox" data-n="living"${q.living ? " checked" : ""}><span>Alive today. The site shows living people by name only; their dates and notes stay private with the editor.</span></label>`;

  // the extra questions each kind of relative needs, to know exactly where they hang
  function howFields(k, rel) {
    const X = esc(nameOf(k));
    const through = (list, what, none) => sel("via", `${what}`, list.map((x) => [x, nameOf(x)]).concat([["", none]]),
      list.length ? "" : "No one in the list fits yet. They can still be added: the editor will find the exact link.") +
      textField("Optional. Anything that helps the editor place them.", "For example: my father's sister's son");
    if (rel === "child") {
      const sp = spousesOf(k);
      return sel("other", "Their other parent", sp.map((x) => [x, nameOf(x)]).concat([["", sp.length ? "Someone else, or not known" : "Not on the tree, or not known"]]),
        sp.length ? "" : `To name them, add ${X}'s husband, wife or partner first, then add the child from their card.`) + sel("kind", "Their tie", KINDS.child);
    }
    if (rel === "sibling") {
      const ps = parentsOf(k);
      if (!ps.length) return `<p class="ct-hint fb-loose">${X}'s parents aren't on the tree or in your list, so the editor will connect them as brother or sister.
        If you know a parent, add them first from ${X}'s card, then add the brother or sister there.</p>` + textField("Optional. Anything that helps the editor.", "For example: same mother, different father");
      const opts = ps.length === 2 ? [["both", `Both: ${nameOf(ps[0])} and ${nameOf(ps[1])}`], [ps[0], `Only ${nameOf(ps[0])} (a half brother or sister)`], [ps[1], `Only ${nameOf(ps[1])} (a half brother or sister)`]]
        : [["both", `${nameOf(ps[0])}`]];
      return sel("shared", "Their parents", opts);
    }
    if (rel === "spouse") return sel("kind", "Together as", KINDS.spouse);
    if (rel === "parent") {
      const ps = parentsOf(k);
      if (ps.length >= 2) return `<p class="ct-err">${X} already has two parents: ${esc(names(ps))}.</p>`;
      return (ps.length ? sel("kind2", `Together with ${esc(nameOf(ps[0]))} as`, KINDS.spouse) : "") + sel("kind", "Their tie", KINDS.parent) +
        (ps.length ? "" : `<p class="ct-hint">If they were married to someone on the tree, add that from their card afterwards, so the editor can place them.</p>`);
    }
    if (rel === "grandparent") return through(parentsOf(k), `Whose parent? (${X}'s father or mother)`, "Not in the list: the editor will find the link");
    if (rel === "grandchild") return through(childrenOf(k), `Whose child? (${X}'s son or daughter)`, "Not in the list: the editor will find the link");
    if (rel === "aunt-uncle") return through(parentsOf(k), `Brother or sister of`, "Not in the list: the editor will find the link");
    if (rel === "niece-nephew") return through(siblingsOf(k), `Child of (${X}'s brother or sister)`, "Not in the list: the editor will find the link");
    if (rel === "cousin") return through(auntsUnclesOf(k), `Child of (${X}'s aunt or uncle)`, "Not in the list: the editor will find the link");
    return sel("how", "Related as", [["other", "A relative"], ["in-law", "An in-law (related by marriage)"]]) +
      textField("Required. The more exact, the easier it is to place them.", "For example: my mother's cousin, or my husband's brother");
  }
  function looseText(f) {
    const v = $('[data-f="via"]', f);
    return !v || !v.value;
  }

  function openForm(k, editRef) {
    $$(".fb-sub").forEach((s) => { s.innerHTML = ""; });
    $(".fb-other-host", host).innerHTML = "";
    const li = $(`.fb-card[data-key="${k}"]`, host);
    const sub = $(".fb-sub", li);
    const q = editRef ? newP("n:" + editRef) : null;
    sub.innerHTML = `<div class="ct-new fb-form">
      <p class="ct-l">${q ? `Change ${esc(q.en)}` : `A relative of ${esc(nameOf(k))}`}</p>
      ${q ? "" : `<div class="ct-grid fb-rel">${sel("rel", `Who are they to ${esc(nameOf(k))}?`, [["", "Choose"]].concat(REL))}<div class="fb-how"></div></div>`}
      <div class="fb-person"${q ? "" : " hidden"}>${personFields(q || {})}</div>
      <p class="ct-err fb-err" role="alert"></p>
      <div class="ct-row"><button type="button" class="btn" data-ok${q ? "" : " hidden"}>${q ? "Save" : "Add"}</button><button type="button" class="btn ghost" data-cancel>Cancel</button></div></div>`;
    const f = $(".fb-form", sub);
    const relSel = $('[data-f="rel"]', f);
    if (relSel) {
      relSel.focus();
      relSel.addEventListener("change", () => {
        const rel = relSel.value;
        $(".fb-how", f).innerHTML = rel ? howFields(k, rel) : "";
        $(".fb-person", f).hidden = !rel;
        $("[data-ok]", f).hidden = !rel;
        $(".fb-err", f).textContent = "";
        if (rel) $('[data-n="en"]', f).focus();
      });
    } else $('[data-n="en"]', f).focus();
    $("[data-cancel]", f).onclick = () => { sub.innerHTML = ""; };
    $("[data-ok]", f).onclick = () => {
      const err = q ? saveEdit(q, f) : add(k, relSel.value, f);
      if (err) { $(".fb-err", f).textContent = err; return; }
      sub.innerHTML = "";
      draw();
      const at = $(`.fb-card[data-key="n:${q ? q.ref : S.people[S.people.length - 1].ref}"]`, host);
      if (at) { at.classList.add("fb-flash"); at.scrollIntoView({ block: "nearest" }); }
    };
    f.addEventListener("keydown", (e) => { if (e.key === "Enter" && e.target.matches("input:not([type=checkbox])")) { e.preventDefault(); $("[data-ok]", f).click(); } });
  }

  function readQ(f) {
    const q = readPerson($(".fb-person", f));
    for (const k of ["born", "died"]) if (q[k] && !Object.keys(q[k]).length) delete q[k];
    return q;
  }
  function saveEdit(q, f) {
    const n = readQ(f);
    if (!n.en) return "Please give a name.";
    for (const k of ["en", "he", "heLatin", "born", "died", "note", "living"]) delete q[k];
    Object.assign(q, n);
    return null;
  }

  // turn "a cousin of X, through Y" into parents and spouses where the form knows enough
  function add(k, rel, f) {
    if (!rel) return "Choose how they are related.";
    const q = readQ(f);
    if (!q.en) return "Please give a name.";
    const v = (name) => { const el = $(`[data-f="${name}"]`, f); return el ? el.value : ""; };
    const text = v("text").trim();
    const ref = "n" + ++S.seq;
    q.ref = ref;
    const loose = (how) => { q.related = { ...refTo(k), how, ...(text ? { text } : {}) }; };
    const childOf = (pk, other, kind) => {
      q.parents = [{ ...refTo(pk), ...(kind ? { kind } : {}) }];
      if (other) q.parents.push({ ...refTo(other), ...(kind && kind !== "step" ? { kind } : {}) });
    };
    const parentOf = (ck, kind, withOther) => {
      if (parentsOf(ck).length >= 2) return `${nameOf(ck)} already has two parents.`;
      const r = { ref, ...(kind ? { kind } : {}) };
      if (isNew(ck)) newP(ck).parents = (newP(ck).parents || []).concat([r]);
      else S.links.push({ child: tid(ck), childName: nameOf(ck), parent: { ref }, ...(kind ? { kind } : {}) });
      const ps = parentsOf(ck).filter((x) => x !== "n:" + ref);
      if (ps.length) q.spouses = [{ ...refTo(ps[0]), kind: withOther || "married" }];
      return null;
    };
    if (rel === "child") childOf(k, v("other"), v("kind"));
    else if (rel === "sibling") {
      const ps = parentsOf(k);
      if (!ps.length) loose("sibling");
      else childOf(v("shared") === "both" || !v("shared") ? ps[0] : v("shared"), v("shared") === "both" ? ps[1] : null);
    } else if (rel === "spouse") q.spouses = [{ ...refTo(k), kind: v("kind") || "married" }];
    else if (rel === "parent") {
      const e = parentOf(k, v("kind"), v("kind2"));
      if (e) { S.seq--; return e; }
    } else if (rel === "grandparent") {
      if (looseText(f)) loose("grandparent");
      else { const e = parentOf(v("via"), "", "married"); if (e) { S.seq--; return e; } }
    } else if (rel === "aunt-uncle") {
      if (looseText(f)) loose("aunt-uncle");
      else {
        const gp = parentsOf(v("via"));
        if (gp.length) childOf(gp[0], gp[1]);
        else { q.related = { ...refTo(v("via")), how: "sibling" }; }
      }
    } else if (["grandchild", "niece-nephew", "cousin"].includes(rel)) {
      if (looseText(f)) loose(rel);
      else childOf(v("via"));
    } else {
      if (!text) { S.seq--; return "Please say how they are related."; }
      q.related = { ...refTo(k), how: v("how") || "other", text };
    }
    S.people.push(q);
    return null;
  }

  // removing someone also removes the people who were only connected through them
  function removeKey(k) {
    const gone = new Set([k]);
    let grew = true;
    while (grew) {
      grew = false;
      for (const q of S.people) {
        const me = "n:" + q.ref;
        if (gone.has(me)) continue;
        const ties = [...(q.parents || []), ...(q.spouses || []), ...(q.related ? [q.related] : [])].map(keyOf)
          .concat(S.links.filter((l) => l.parent.ref === q.ref).map((l) => "t:" + l.child));
        if (ties.length && ties.every((t) => gone.has(t))) { gone.add(me); grew = true; }
      }
    }
    const strip = (list) => (list || []).filter((r) => !gone.has(keyOf(r)));
    S.people = S.people.filter((q) => !gone.has("n:" + q.ref));
    S.people.forEach((q) => {
      q.parents = strip(q.parents); if (!q.parents.length) delete q.parents;
      q.spouses = strip(q.spouses); if (!q.spouses.length) delete q.spouses;
      if (q.related && gone.has(keyOf(q.related))) delete q.related;
    });
    S.links = S.links.filter((l) => !gone.has("n:" + l.parent.ref) && !gone.has("t:" + l.child));
    if (!isNew(k)) S.extra = S.extra.filter((id) => id !== tid(k));
    return gone.size - 1;
  }

  host.addEventListener("click", (e) => {
    const t = e.target.closest("button");
    if (!t) return;
    if (t.dataset.fbAdd) openForm(t.dataset.fbAdd);
    else if (t.dataset.fbEdit) openForm(t.dataset.fbEdit, tid(t.dataset.fbEdit));
    else if (t.dataset.fbX || t.dataset.fbDrop) {
      const k = t.dataset.fbX || t.dataset.fbDrop;
      const deps = S.people.filter((q) => [...(q.parents || []), ...(q.spouses || []), ...(q.related ? [q.related] : [])].some((r) => keyOf(r) === k)).length;
      if (deps && !confirm(`Remove ${nameOf(k)}? People you added through them are removed too, unless they are also connected to someone else.`)) return;
      removeKey(k);
      draw();
    } else if (t.hasAttribute("data-fb-other")) {
      const sub = $(".fb-other-host", host);
      sub.innerHTML = `<div class="ct-new"><p class="ct-l">Find them on the tree</p><div class="ct-subpick"></div>
        <div class="ct-row"><button type="button" class="btn ghost" data-cancel>Cancel</button></div></div>`;
      $("[data-cancel]", sub).onclick = () => { sub.innerHTML = ""; };
      picker($(".ct-subpick", sub), {
        placeholder: "Search for a name on the tree", autofocus: true,
        exclude: () => new Set([S.start, ...S.extra].filter(Boolean)),
        onPick: (p) => { sub.innerHTML = ""; S.extra.push(p.id); draw(); openForm("t:" + p.id); },
      });
    }
  });

  /* ------------------------------------------------------------ the start */
  const pick = $(".ct-pick", panel);
  const chosen = $(".fb-start", panel);
  function setStart(p) {
    S.start = p ? p.id : null;
    form.elements["l-unknown"].checked = false;
    $(".ct-unknown", panel).hidden = true;
    pick.hidden = !!p;
    chosen.hidden = !p;
    chosen.innerHTML = p ? card(p, !S.people.length) : "";
    draw();
  }
  chosen.addEventListener("click", (e) => {
    if (!e.target.closest("[data-change]")) return;
    S.start = null;
    chosen.hidden = true;
    pick.hidden = false;
    draw();
    $("input", pick).focus();
  });
  picker(pick, { placeholder: "Search for a name: yours, a parent's or a grandparent's", onPick: (p) => { setStart(p); openForm("t:" + p.id); } });
  form.elements["l-unknown"].addEventListener("change", (e) => {
    const on = e.target.checked;
    $(".ct-unknown", panel).hidden = !on;
    if (on) { S.start = null; chosen.hidden = true; pick.hidden = true; form.elements["l-anchor-text"].focus(); }
    else if (!S.start) pick.hidden = false;
    draw();
    if (on && !S.people.length) openNoStart();
  });
  form.elements["l-anchor-text"].addEventListener("input", save);
  form.elements["l-note"].addEventListener("input", save);
  // with no one on the tree to start from, the first relative is added on their own, for the editor to place
  function openNoStart() {
    const sub = $(".fb-other-host", host);
    sub.innerHTML = `<div class="ct-new fb-form"><p class="ct-l">The first relative, for the editor to place</p>
      <div class="fb-person">${personFields()}</div><p class="ct-err fb-err" role="alert"></p>
      <div class="ct-row"><button type="button" class="btn" data-ok>Add</button><button type="button" class="btn ghost" data-cancel>Cancel</button></div></div>`;
    const f = $(".fb-form", sub);
    $("[data-cancel]", f).onclick = () => { sub.innerHTML = ""; };
    $("[data-ok]", f).onclick = () => {
      const q = readQ(f);
      if (!q.en) { $(".fb-err", f).textContent = "Please give a name."; return; }
      q.ref = "n" + ++S.seq;
      S.people.push(q);
      sub.innerHTML = "";
      draw();
    };
  }

  /* ------------------------------------------------------------ in and out */
  function load(d) {
    S.start = d.start && byId.get(d.start) ? d.start : null;
    S.people = (d.people || []).map((q) => ({ ...q }));
    S.links = d.links || [];
    // everyone on the tree that the relatives hang from gets a card, so more can be added to them
    const used = new Set(d.extra || []);
    S.people.forEach((q) => [...(q.parents || []), ...(q.spouses || []), ...(q.related ? [q.related] : [])].forEach((r) => { if (r.id) used.add(r.id); }));
    S.links.forEach((l) => used.add(l.child));
    S.extra = [...used].filter((id) => id !== d.start && byId.get(id));
    S.seq = d.seq || S.people.reduce((m, q) => Math.max(m, +q.ref.slice(1) || 0), 0);
    form.elements["l-anchor-text"].value = d.startText || "";
    form.elements["l-note"].value = d.note || "";
    if (S.start) setStart(byId.get(S.start));
    else if (d.startText) { form.elements["l-unknown"].checked = true; $(".ct-unknown", panel).hidden = false; pick.hidden = true; draw(); }
    else draw();
  }
  function payload(fail) {
    const startText = (form.elements["l-anchor-text"].value || "").trim();
    if (!S.start && !startText) {
      return fail("Please choose someone on the tree to start from, or tell the editor about your family.",
        form.elements["l-unknown"].checked ? form.elements["l-anchor-text"] : $("input", pick));
    }
    if (!S.people.length) return fail("Please add at least one relative.", $(".fb-plus", host) || $("input", pick));
    const p = { v: 1, type: "family", start: S.start || "", people: S.people.map((q) => ({ ...q })), links: S.links };
    if (S.start) p.startName = label(byId.get(S.start));
    if (startText) p.startText = startText;
    if (!p.links.length) delete p.links;
    const note = (form.elements["l-note"].value || "").trim();
    if (note) p.note = note;
    return p;
  }

  function begin({ anchor, edit, resume } = {}) {
    const sent = edit ? sentList().find((x) => String(x.ref) === String(edit.ref)) : null;
    if (edit) {
      S.editing = { ref: edit.ref, key: (sent && sent.key) || edit.key, partial: !sent };
      let d = null;
      try { d = JSON.parse(store.get(DRAFT + "-edit-" + edit.ref) || "null"); } catch { /* none */ }
      load(d || (sent && sent.payload) || edit.payload || {});
      return S.editing;
    }
    let d = null;
    try { d = JSON.parse(store.get(DRAFT) || "null"); } catch { /* none */ }
    if (d && (resume || !anchor || d.start === anchor.id) && (d.people || []).length) { load(d); return null; }
    if (anchor) { setStart(anchor); openForm("t:" + anchor.id); }
    return null;
  }

  const n = () => S.people.length;
  return { begin, payload, remember, describe, n, editing: () => S.editing, sentList, clear: () => { store.set(DRAFT, ""); } };
};
