/* ===================================================================
   The Laniado Family: family tree explorer.
   Pan and zoom, collapsible branches, search, a detail drawer with the
   line of descent back to Spain, branch highlighting, a minimap,
   generation bands, keyboard and touch. Data: family-data.js.
   =================================================================== */
// pending.js may first add the relatives a visitor has suggested, drawn as preliminary
(window.LANIADO_PENDING || Promise.resolve()).catch(() => {}).then(function () {
  "use strict";
  const F = window.LANIADO_FAMILY;
  const host = document.querySelector(".explorer");
  if (!F || !host) return;

  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const NS = "http://www.w3.org/2000/svg";
  const W = 212, H = 86, HG = 24, VG = 150, RG = 18, GRID = 7, PAD = 12;
  // Hebrew numerals 1 to 99, as generations are counted: א׳ … י״ד, ט״ו, ט״ז … כ׳
  const HEB = (() => {
    const ones = ["", "א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט"], tens = ["", "י", "כ", "ל", "מ", "נ", "ס", "ע", "פ", "צ"];
    return Array.from({ length: 100 }, (_, n) => {
      if (!n) return "";
      const s = n === 15 ? "טו" : n === 16 ? "טז" : tens[Math.floor(n / 10)] + ones[n % 10];
      return s.length === 1 ? s + "׳" : s.slice(0, -1) + "״" + s.slice(-1);
    });
  })();
  const ease = (t) => 1 - Math.pow(1 - t, 3);
  const easeIO = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const el = (tag, attrs = {}, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };
  const esc = (s) => String(s || "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  /* ------------------------------------------------------------ data */
  const byId = new Map();
  (function index(n, p) {
    n.parent = p || null;
    n.children = n.children || [];
    byId.set(n.id, n);
    n.children.forEach((c) => index(c, n));
  })(F.tree, null);
  const ROOT = F.tree;
  const collapsed = new Set([...byId.values()].filter((n) => n.collapsed).map((n) => n.id));
  const countDesc = (n) => n.children.reduce((s, c) => s + 1 + countDesc(c), 0);
  const lineage = (n) => { const out = []; for (let x = n; x; x = x.parent) out.unshift(x); return out; };
  const visKids = (n) => (collapsed.has(n.id) ? [] : n.children);
  const label = (n) => (n.en === "(daughter)" ? "A daughter" : n.en);
  const genText = (n) => (n.row < 2 ? "Ancestor" : "Generation " + (n.row - 1));

  /* ------------------------------------------------------------ DOM */
  const canvas = host.querySelector(".ex-canvas");
  const svg = el("svg", { "aria-hidden": "true" }, canvas);
  const defs = el("defs", {}, svg);
  defs.innerHTML = '<filter id="tn-soft" x="-10%" y="-10%" width="130%" height="140%"><feGaussianBlur stdDeviation="4"/></filter>';
  const world = el("g", {}, svg);
  const gBands = el("g", {}, world);
  const gGroups = el("g", {}, world);
  const gLinks = el("g", {}, world);
  const gExtra = el("g", {}, world);
  const gNodes = el("g", {}, world);
  const axis = host.querySelector(".ex-axis");
  const drawer = host.querySelector(".ex-drawer");
  const drBody = drawer.querySelector(".dr-body");
  const drFoot = drawer.querySelector(".dr-foot");
  const live = host.querySelector(".ex-live");
  const hint = host.querySelector(".ex-hint");
  const mini = host.querySelector(".ex-mini");
  const miniSvg = el("svg", { preserveAspectRatio: "xMidYMid meet" }, mini);
  const miniNodes = el("g", {}, miniSvg);
  const miniVp = el("rect", { class: "vp", rx: 6 }, miniSvg);

  let vw = canvas.clientWidth, vh = canvas.clientHeight;
  const cam = { x: 0, y: 0, k: 0.8 };
  let bbox = { x0: 0, y0: 0, x1: 1, y1: 1 };
  let selected = null, hovered = null, branchOn = null;

  /* --------------------------------------------------------- layout */
  function lay(n) {
    const kids = visKids(n);
    const cont = new Map([[n.row, [-W / 2, W / 2]]]);
    n._grid = null;
    if (!kids.length) return cont;
    if (kids.length > GRID && kids.every((c) => !visKids(c).length)) {
      const cols = Math.ceil(Math.sqrt(kids.length));
      const rows = Math.ceil(kids.length / cols);
      const width = cols * W + (cols - 1) * HG;
      kids.forEach((c, i) => { c._dx = -width / 2 + W / 2 + (i % cols) * (W + HG); c._gr = Math.floor(i / cols); });
      n._grid = { cols, rows, width };
      const h = rows * (H + RG) - RG;
      const extra = Math.max(0, Math.ceil((h - H) / VG));
      for (let d = n.row + 1; d <= n.row + 1 + extra; d++) cont.set(d, [-width / 2 - PAD - 6, width / 2 + PAD + 6]);
      return cont;
    }
    let acc = null;
    const shifts = [];
    kids.forEach((c) => {
      c._gr = 0;
      const cc = lay(c);
      let s = 0;
      if (acc) {
        s = -Infinity;
        for (const [d, [l]] of cc) if (acc.has(d)) s = Math.max(s, acc.get(d)[1] - l + HG);
        if (s === -Infinity) s = 0;
      }
      shifts.push(s);
      if (!acc) acc = new Map();
      for (const [d, [l, r]] of cc) {
        const a = acc.get(d);
        acc.set(d, a ? [Math.min(a[0], l + s), Math.max(a[1], r + s)] : [l + s, r + s]);
      }
    });
    const mid = (shifts[0] + shifts[shifts.length - 1]) / 2;
    kids.forEach((c, i) => (c._dx = shifts[i] - mid));
    for (const [d, [l, r]] of acc) cont.set(d, [l - mid, r - mid]);
    return cont;
  }
  function place(n, x) {
    n.tx = x;
    n.ty = n.row * VG + (n._gr || 0) * (H + RG);
    visKids(n).forEach((c) => place(c, x + c._dx));
  }
  function visible() {
    const out = [];
    (function w(n) { out.push(n); visKids(n).forEach(w); })(ROOT);
    return out;
  }
  function layout() {
    lay(ROOT);
    place(ROOT, 0);
    const vis = visible();
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    vis.forEach((n) => { x0 = Math.min(x0, n.tx - W / 2); x1 = Math.max(x1, n.tx + W / 2); y0 = Math.min(y0, n.ty); y1 = Math.max(y1, n.ty + H); });
    bbox = { x0: x0 - PAD, y0: y0 - PAD, x1: x1 + PAD, y1: y1 + PAD };
    return vis;
  }

  /* ---------------------------------------------------------- nodes */
  function fit(t, str, max) {
    t.textContent = str;
    if (!str || t.getComputedTextLength() <= max) return;
    let lo = 0, hi = str.length;
    while (lo < hi) {
      const m = (lo + hi + 1) >> 1;
      t.textContent = str.slice(0, m) + "…";
      if (t.getComputedTextLength() <= max) lo = m; else hi = m - 1;
    }
    t.textContent = str.slice(0, lo).trimEnd() + "…";
  }
  function makeNode(n) {
    const cls = ["tn", "b-" + n.branch];
    if (n.founder) cls.push("founder");
    if (n.chief) cls.push("chief");
    if (n.pending) cls.push("pending");
    const g = el("g", { class: cls.join(" "), "data-id": n.id });
    const inner = el("g", { class: "tn-in" }, g);
    el("rect", { class: "shadow", x: 2, y: 6, width: W, height: H, rx: 6, filter: "url(#tn-soft)" }, inner);
    el("rect", { class: "bg", width: W, height: H, rx: 4 }, inner);
    el("rect", { class: "bar", x: 0, y: 0, width: 4, height: H, rx: 1.5 }, inner);
    if (n.gen) {
      el("circle", { class: "seal", cx: 22, cy: 21, r: 11 }, inner);
      const st = el("text", { class: "seal-t", x: 22, y: 25 }, inner);
      st.textContent = HEB[n.gen];
    }
    const hasHe = !!(n.he || n.heLatin);
    if (n.he) fit(el("text", { class: "he", x: W - 12, y: 26, "text-anchor": "end" }, inner), n.he, n.gen ? W - 52 : W - 26);
    else if (n.heLatin) fit(el("text", { class: "hel", x: W - 12, y: 26, "text-anchor": "end" }, inner), n.heLatin, n.gen ? W - 52 : W - 26);
    fit(el("text", { class: "en", x: 14, y: hasHe ? 49 : 36 }, inner), label(n), W - 26);
    if (n.title) fit(el("text", { class: "ti", x: 14, y: hasHe ? 65 : 52 }, inner), n.title, W - 26);
    if (n.dates) fit(el("text", { class: "dt", x: 14, y: H - 10 }, inner), n.dates, n.link || n.pending ? W - 96 : W - 26);
    if (n.link) { const p = el("text", { class: "prof", x: W - 12, y: H - 10, "text-anchor": "end" }, inner); p.textContent = "Profile →"; }
    if (n.pending) { const p = el("text", { class: "pend", x: W - 12, y: H - 10, "text-anchor": "end" }, inner); p.textContent = "preliminary"; }
    if (n.children.length) {
      const pill = el("g", { class: "pill", transform: `translate(${W / 2},${H})`, "data-toggle": n.id }, inner);
      el("rect", { x: -20, y: -9, width: 40, height: 18, rx: 9 }, pill);
      el("text", { y: 3.8 }, pill);
    }
    return g;
  }
  function updatePill(n) {
    const v = nodes.get(n.id);
    if (!v) return;
    const pill = v.g.querySelector(".pill");
    if (!pill) return;
    const c = collapsed.has(n.id);
    pill.classList.toggle("open", !c);
    pill.querySelector("text").textContent = c ? "+" + countDesc(n) : "−";
  }

  // per-node render state
  const nodes = new Map();     // id -> {g, x, y, o, from, to}
  const links = new Map();     // child id -> path
  const groups = new Map();    // parent id -> rect
  let anim = null;

  function bandsDraw() {
    gBands.innerHTML = "";
    const maxRow = Math.ceil((bbox.y1) / VG);
    for (let r = 0; r <= maxRow; r++) {
      el("rect", { class: "tband" + (r % 2 ? " odd" : ""), x: bbox.x0 - 3000, y: r * VG - (VG - H) / 2, width: bbox.x1 - bbox.x0 + 6000, height: VG }, gBands);
    }
  }

  function sync(animate) {
    const vis = layout();
    const visSet = new Set(vis.map((n) => n.id));
    const start = performance.now();
    // nodes entering / leaving
    vis.forEach((n) => {
      let v = nodes.get(n.id);
      if (!v) {
        const g = makeNode(n);
        gNodes.appendChild(g);
        const p = n.parent && nodes.get(n.parent.id);
        const sx = p ? p.x : n.tx, sy = p ? p.y : n.ty;
        v = { g, x: sx, y: sy, o: animate ? 0 : 1 };
        nodes.set(n.id, v);
      }
      v.leaving = false;
      v.from = { x: v.x, y: v.y, o: v.o };
      v.to = { x: n.tx, y: n.ty, o: 1 };
      updatePill(n);
    });
    nodes.forEach((v, id) => {
      if (visSet.has(id)) return;
      let p = byId.get(id).parent;
      while (p && !visSet.has(p.id)) p = p.parent;
      v.leaving = true;
      v.from = { x: v.x, y: v.y, o: v.o };
      v.to = { x: p ? p.tx : v.x, y: p ? p.ty : v.y, o: 0 };
    });
    // links
    vis.forEach((n) => {
      if (!n.parent) return;
      if (!links.has(n.id)) {
        const cls = ["tl", "b-" + n.branch];
        if (n.uncertain) cls.push("uncertain");
        if (n.rel === "in-law") cls.push("inlaw");
        if (n.pending) cls.push("pending");
        const path = el("path", { class: cls.join(" ") }, gLinks);
        links.set(n.id, path);
      }
    });
    // groups (grids of leaf children)
    groups.forEach((r, id) => { if (!byId.get(id)._grid || !visSet.has(id)) { r.remove(); groups.delete(id); } });
    vis.forEach((n) => {
      if (n._grid && !groups.has(n.id)) groups.set(n.id, el("rect", { class: "tgroup b-" + n.branch, rx: 10 }, gGroups));
    });
    bandsDraw();
    drawMini(vis);
    const dur = animate && !reduced ? 620 : 0;
    anim = { start, dur };
    tick();
  }

  function frame(t) {
    nodes.forEach((v, id) => {
      v.x = v.from.x + (v.to.x - v.from.x) * t;
      v.y = v.from.y + (v.to.y - v.from.y) * t;
      v.o = v.from.o + (v.to.o - v.from.o) * t;
      v.g.setAttribute("transform", `translate(${(v.x - W / 2).toFixed(1)},${v.y.toFixed(1)})`);
      v.g.style.opacity = v.o < 0.999 ? v.o.toFixed(3) : "";
    });
    links.forEach((path, id) => {
      const n = byId.get(id), c = nodes.get(id), p = n.parent && nodes.get(n.parent.id);
      if (!c || !p) { path.remove(); links.delete(id); return; }
      const spouse = n.spouse && nodes.get(n.spouse);
      if (n.parent._grid) {
        const gy = p.y + H, cy = Math.min(...n.parent.children.map((k) => (nodes.get(k.id) || c).y)) - PAD;
        path.setAttribute("d", `M${p.x},${gy}V${cy}`);
      } else if (spouse && !spouse.leaving && Math.abs(spouse.y - c.y) < 2) {
        const a = spouse.x < c.x ? spouse : c, b = spouse.x < c.x ? c : spouse;
        const x1 = a.x + W / 2, x2 = b.x - W / 2, y = c.y + H / 2;
        path.setAttribute("d", `M${x1},${y - 3}H${x2}M${x1},${y + 3}H${x2}`);
        path.classList.add("marriage");
        path.classList.remove("inlaw");
      } else {
        const x1 = p.x, y1 = p.y + H, x2 = c.x, y2 = c.y, my = y1 + (y2 - y1) * 0.5;
        path.setAttribute("d", `M${x1},${y1}C${x1},${my} ${x2},${my} ${x2},${y2}`);
      }
      path.style.opacity = c.o < 0.999 ? (c.o * 0.55).toFixed(3) : "";
    });
    groups.forEach((r, id) => {
      const kids = byId.get(id).children.map((k) => nodes.get(k.id)).filter(Boolean);
      if (!kids.length) return;
      const x0 = Math.min(...kids.map((k) => k.x)) - W / 2 - PAD, x1 = Math.max(...kids.map((k) => k.x)) + W / 2 + PAD;
      const y0 = Math.min(...kids.map((k) => k.y)) - PAD, y1 = Math.max(...kids.map((k) => k.y)) + H + PAD;
      r.setAttribute("x", x0); r.setAttribute("y", y0); r.setAttribute("width", Math.max(0, x1 - x0)); r.setAttribute("height", Math.max(0, y1 - y0));
      r.style.opacity = Math.min(...kids.map((k) => k.o)).toFixed(3);
    });
    drawExtras();
  }
  function tick() {
    if (!anim) return;
    const t = anim.dur ? Math.min(1, (performance.now() - anim.start) / anim.dur) : 1;
    frame(easeIO(t));
    if (t < 1) requestAnimationFrame(tick);
    else {
      nodes.forEach((v, id) => { if (v.leaving) { v.g.remove(); nodes.delete(id); } });
      anim = null;
      frame(1);
      applyLight();
    }
  }

  // links that are not parent-child: marriage across branches, uncertain descent
  const extras = (F.extra || []).map((e) => ({ ...e, path: el("path", { class: `tl extra ${e.kind} b-${byId.get(e.to).branch}` }, gExtra) }));
  function drawExtras() {
    extras.forEach((e) => {
      const a = nodes.get(e.from), b = nodes.get(e.to);
      if (!a || !b || a.leaving || b.leaving) { e.path.setAttribute("d", ""); return; }
      const x1 = a.x, y1 = a.y + H, x2 = b.x, y2 = b.y, dy = Math.max(60, (y2 - y1) * 0.4);
      e.path.setAttribute("d", `M${x1},${y1}C${x1},${y1 + dy} ${x2},${y2 - dy} ${x2},${y2}`);
    });
  }

  /* --------------------------------------------------------- camera */
  function applyCam() {
    world.setAttribute("transform", `translate(${cam.x.toFixed(2)},${cam.y.toFixed(2)}) scale(${cam.k.toFixed(4)})`);
    svg.classList.toggle("lod", cam.k < 0.42);
    gNodes.classList.toggle("lod", cam.k < 0.42);
    drawAxis();
    drawMiniVp();
  }
  function clampCam(c) {
    const m = 90;
    const minX = m - bbox.x1 * c.k, maxX = vw - m - bbox.x0 * c.k;
    const minY = m - bbox.y1 * c.k, maxY = vh - m - bbox.y0 * c.k;
    return { k: c.k, x: Math.min(maxX, Math.max(minX, c.x)), y: Math.min(maxY, Math.max(minY, c.y)) };
  }
  let camAnim = 0;
  function flyTo(target, dur = 700) {
    target = clampCam(target);
    cancelAnimationFrame(camAnim);
    if (reduced || !dur) { Object.assign(cam, target); applyCam(); return; }
    const c0 = { x: (vw / 2 - cam.x) / cam.k, y: (vh / 2 - cam.y) / cam.k }, k0 = cam.k;
    const c1 = { x: (vw / 2 - target.x) / target.k, y: (vh / 2 - target.y) / target.k }, k1 = target.k;
    const t0 = performance.now();
    const step = (now) => {
      const t = Math.min(1, (now - t0) / dur), e = easeIO(t);
      const k = Math.exp(Math.log(k0) + (Math.log(k1) - Math.log(k0)) * e);
      const cx = c0.x + (c1.x - c0.x) * e, cy = c0.y + (c1.y - c0.y) * e;
      cam.k = k; cam.x = vw / 2 - cx * k; cam.y = vh / 2 - cy * k;
      applyCam();
      if (t < 1) camAnim = requestAnimationFrame(step);
    };
    camAnim = requestAnimationFrame(step);
  }
  function camFor(x0, y0, x1, y1, maxK = 1.1, pad = 60) {
    const drawerW = drawer.classList.contains("on") && vw > 760 ? 400 : 0;
    const availW = vw - drawerW - pad * 2, availH = vh - pad * 2 - 90;
    const k = Math.max(0.12, Math.min(maxK, availW / (x1 - x0), availH / (y1 - y0)));
    return { k, x: (vw - drawerW) / 2 - ((x0 + x1) / 2) * k, y: (vh + 50) / 2 - ((y0 + y1) / 2) * k };
  }
  const fitAll = (dur) => flyTo(camFor(bbox.x0, bbox.y0, bbox.x1, bbox.y1, 1), dur);
  function centerOn(n, k = Math.max(cam.k, 0.95), dur = 800) {
    const drawerW = drawer.classList.contains("on") && vw > 760 ? 400 : 0;
    const mobileDrawer = drawer.classList.contains("on") && vw <= 760 ? vh * 0.34 : 0;
    flyTo({ k, x: (vw - drawerW) / 2 - n.tx * k, y: (vh - mobileDrawer) / 2 - (n.ty + H / 2) * k }, dur);
  }
  function zoomAt(f, sx = vw / 2, sy = vh / 2, dur = 0) {
    const k = Math.min(2.2, Math.max(0.12, cam.k * f));
    const wx = (sx - cam.x) / cam.k, wy = (sy - cam.y) / cam.k;
    const t = { k, x: sx - wx * k, y: sy - wy * k };
    if (dur) flyTo(t, dur); else { Object.assign(cam, clampCam(t)); applyCam(); }
  }

  /* ----------------------------------------------- axis and minimap */
  const axisRows = [];
  function drawAxis() {
    let maxRow = 0;
    nodes.forEach((v, id) => { if (!v.leaving) maxRow = Math.max(maxRow, byId.get(id).row); });
    while (axisRows.length <= maxRow) {
      const r = axisRows.length, d = document.createElement("div");
      d.innerHTML = r < 2 ? `<b lang="he">שורש</b>Ancestor` : `<b lang="he">דור ${HEB[r - 1]}</b>Gen. ${r - 1}`;
      axis.appendChild(d);
      axisRows.push(d);
    }
    axisRows.forEach((d, r) => {
      const y = (r * VG + H / 2) * cam.k + cam.y;
      const show = r <= maxRow && y > 60 && y < vh - 10 && cam.k > 0.22;
      d.style.display = show ? "" : "none";
      if (show) d.style.top = y.toFixed(1) + "px";
    });
  }
  function drawMini(vis) {
    const w = bbox.x1 - bbox.x0, h = bbox.y1 - bbox.y0;
    miniSvg.setAttribute("viewBox", `${bbox.x0 - 40} ${bbox.y0 - 40} ${w + 80} ${h + 80}`);
    miniNodes.innerHTML = "";
    vis.forEach((n) => el("rect", { x: n.tx - W / 2, y: n.ty, width: W, height: H, rx: 12, fill: `var(--${{ root: "umber", aleppo: "oxblood", jerusalem: "indigo", malchi: "verdigris", magen: "ochre" }[n.branch]})`, opacity: 0.75 }, miniNodes));
  }
  function drawMiniVp() {
    const x = -cam.x / cam.k, y = -cam.y / cam.k;
    miniVp.setAttribute("x", x); miniVp.setAttribute("y", y);
    miniVp.setAttribute("width", vw / cam.k); miniVp.setAttribute("height", vh / cam.k);
  }
  function miniTo(e, dur) {
    const r = mini.getBoundingClientRect();
    const vb = miniSvg.viewBox.baseVal;
    const s = Math.max(vb.width / r.width, vb.height / r.height);
    const ox = (r.width - vb.width / s) / 2, oy = (r.height - vb.height / s) / 2;
    const wx = vb.x + (e.clientX - r.left - ox) * s, wy = vb.y + (e.clientY - r.top - oy) * s;
    flyTo({ k: cam.k, x: vw / 2 - wx * cam.k, y: vh / 2 - wy * cam.k }, dur);
  }
  let miniDrag = false;
  mini.addEventListener("pointerdown", (e) => { miniDrag = true; mini.setPointerCapture(e.pointerId); miniTo(e, 360); });
  mini.addEventListener("pointermove", (e) => { if (miniDrag) miniTo(e, 0); });
  mini.addEventListener("pointerup", () => (miniDrag = false));

  /* ----------------------------------------------------- highlight */
  function litSet(n) {
    const ids = new Set();
    for (let x = n; x; x = x.parent) ids.add(x.id);
    (function d(x) { ids.add(x.id); x.children.forEach(d); })(n);
    return ids;
  }
  function applyLight() {
    let ids = null, ex = new Set();
    const focus = hovered || selected;
    if (focus) {
      ids = litSet(focus);
      extras.forEach((e) => { if (e.from === focus.id || e.to === focus.id) { ex.add(e); ids.add(e.from); ids.add(e.to); } });
    } else if (branchOn) {
      ids = new Set([...byId.values()].filter((n) => n.branch === branchOn).map((n) => n.id));
    }
    gNodes.parentNode.classList.toggle("dimming", !!ids);
    nodes.forEach((v, id) => {
      v.g.classList.toggle("lit", !!ids && ids.has(id));
      v.g.classList.toggle("sel", !!selected && selected.id === id);
    });
    links.forEach((p, id) => {
      const n = byId.get(id);
      p.classList.toggle("lit", !!ids && ids.has(id) && ids.has(n.parent.id) && (!focus || lineageHas(focus, n) || isDesc(focus, n) || branchOn));
    });
    extras.forEach((e) => e.path.classList.toggle("lit", ex.has(e)));
  }
  const lineageHas = (focus, n) => { for (let x = focus; x; x = x.parent) if (x === n) return true; return false; };
  const isDesc = (focus, n) => { for (let x = n.parent; x; x = x.parent) if (x === focus) return true; return false; };

  /* --------------------------------------------------------- drawer */
  function openDrawer(n) {
    const B = F.branches[n.branch];
    drawer.className = "ex-drawer on b-" + n.branch;
    const chain = lineage(n);
    const ex = extras.filter((e) => e.from === n.id || e.to === n.id);
    const notes = [];
    // husbands and wives: someone who married in is drawn beside the person they married, and both
    // drawers name the other, so each can be reached from the other
    const married = (n.married || (n.spouse ? [n.spouse] : [])).map((id) => byId.get(id)).filter(Boolean);
    if (n.rel === "in-law" && !n.pending && !married.length) notes.push("Joined the family by marriage.");
    if (n.uncertain) notes.push("The sources are not certain of this link, so it is drawn dashed.");
    ex.forEach((e) => notes.push(e.from === n.id ? e.fromLabel || e.label : e.label));
    const kids = n.children;
    const mems = (F.memories || {})[n.id] || [];
    drBody.innerHTML = `
      <p class="dr-folio">${n.row >= 2 ? `<span class="heb" lang="he">דור ${HEB[n.row - 1]}</span>` : `<span class="heb" lang="he">שורש</span>`}<span>${genText(n)}</span><span class="br"><i></i>${esc(B.en)}</span></p>
      ${n.he ? `<p class="dr-he" lang="he" dir="rtl" data-vt-name>${esc(n.he)}</p>` : ""}
      ${n.heLatin ? `<p class="dr-hel"><em>${esc(n.heLatin)}</em> · Hebrew name</p>` : ""}
      <h2 class="dr-en">${esc(label(n))}</h2>
      ${n.title ? `<p class="dr-title">${esc(n.title)}</p>` : ""}
      ${n.dates ? `<p class="dr-dates">${esc(n.dates)}</p>` : ""}
      ${n.desc ? `<p class="dr-desc">${esc(n.desc)}</p>` : ""}
      ${married.length ? `<p class="dr-h">${n.rel === "in-law" ? "Joined the family by marriage to" : "Married to"}</p><div class="dr-kids dr-married">${married.map((m) => `<button type="button" class="b-${m.branch}" data-go="${m.id}"><i></i>${esc(label(m))}</button>`).join("")}</div>` : ""}
      ${n.pending ? pendingNote(n) : ""}
      ${notes.length ? `<p class="dr-note">${notes.map(esc).join(" ")}</p>` : ""}
      ${n.link ? `<a class="btn dr-btn" href="${esc(n.link)}">Read the full profile <span class="arr">→</span></a>` : ""}
      ${(n.stories || []).length ? `<p class="dr-h">Family stories · ${n.stories.length}</p><ul class="dr-stories">${n.stories.map((t) => `<li><a href="${esc(t.u)}">${esc(t.t)} <span class="arr">→</span></a>${t.r ? `<span>${esc(t.r)}</span>` : ""}</li>`).join("")}</ul>` : ""}
      ${mems.length ? `<p class="dr-h">From the family · ${mems.length}</p>${mems.map((m) => `<blockquote class="dr-mem"><p>${esc(m.text)}</p><footer>${esc(m.by || "A family member")}${m.date ? `, ${esc(m.date)}` : ""}</footer></blockquote>`).join("")}` : ""}
      ${chain.length > 1 ? `<p class="dr-h">Line of descent, from Spain</p><ol class="dr-chain">${chain.map((x) => `<li class="b-${x.branch}${x === n ? " me" : ""}">${x === n ? `<strong>${esc(label(x))}</strong>` : `<button type="button" data-go="${x.id}">${esc(label(x))}</button>`}${x.title && x !== n ? ` <span class="t">${esc(x.title.split(" · ")[0])}</span>` : ""}${x.rel === "in-law" ? "<em>by marriage</em>" : ""}${x.uncertain ? "<em>link uncertain</em>" : ""}</li>`).join("")}</ol>` : ""}
      ${kids.length ? `<p class="dr-h">${kids.length === 1 ? "Child" : "Children"}${kids.some((k) => k.rel === "in-law") ? (kids.some((k) => k.rel === "in-law" && k.spouse) ? " and their husbands and wives" : " and sons-in-law") : ""} · ${kids.length}</p><div class="dr-kids">${kids.map((k) => `<button type="button" class="b-${k.branch}" data-go="${k.id}"><i></i>${esc(label(k))}</button>`).join("")}</div>` : ""}
    `;
    const q = encodeURIComponent(n.id);
    if (n.pending) { drFoot.innerHTML = ""; drBody.scrollTop = 0; live.textContent = `${label(n)}, suggested, preliminary.`; return; }
    drFoot.innerHTML = `
      <p class="df-h">Know this family? <span>Help build the tree</span></p>
      <a class="df-line" href="contribute.html?anchor=${q}#line"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 3v6a4 4 0 0 0 4 4h4M6 3v14M14 13l-2.5-2.5M14 13l-2.5 2.5"/></svg>Add relatives of ${esc(label(n))}<span class="arr">→</span></a>
      <div class="df-row">
        <a href="contribute.html?person=${q}#correct"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M13.5 3.5l3 3L7 16H4v-3z"/></svg>Suggest a correction</a>
        <a href="contribute.html?person=${q}#memory"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 5h12v8H9l-4 3v-3H4z"/></svg>Share a memory</a>
      </div>`;
    drBody.scrollTop = 0;
    live.textContent = `${label(n)}${n.title ? ", " + n.title : ""}. ${genText(n)}. ${n.desc || ""}`;
  }
  function pendingNote(n) {
    const p = n.pending;
    const tie = { adopted: "Adopted.", step: "A stepchild.", foster: "A foster child." }[p.tie] || "";
    const what = p.kind === "draft" ? "In your draft, not sent yet."
      : p.state === "approved" ? `Suggestion ${esc(p.ref)}. The editor has approved it, and it joins the family's record shortly.`
      : `Suggestion ${esc(p.ref)}, waiting for the editor's review.`;
    const edit = p.kind === "draft" ? "contribute.html?resume#line"
      : `contribute.html?edit=${encodeURIComponent(p.ref)}${p.kind === "shared" ? `&key=${encodeURIComponent(p.key)}` : ""}#line`;
    return `<div class="dr-pend"><p><strong>Preliminary.</strong> ${what} It isn't part of the family's record yet,
      and only people with the suggestion see it. ${tie}${n.rel === "in-law" ? " Joins the family by marriage." : ""}</p>
      ${p.state === "approved" ? "" : `<a class="btn dr-btn" href="${edit}">${p.kind === "draft" ? "Back to your draft" : "Change this suggestion"} <span class="arr">→</span></a>`}</div>`;
  }
  function closeDrawer() {
    drawer.classList.remove("on");
    selected = null;
    applyLight();
    history.replaceState(null, "", location.pathname + location.search);
  }
  drawer.querySelector(".dr-x").addEventListener("click", closeDrawer);
  drBody.addEventListener("click", (e) => {
    const b = e.target.closest("[data-go]");
    if (b) select(byId.get(b.dataset.go), true);
  });

  function reveal(n) {
    let changed = false;
    for (let x = n.parent; x; x = x.parent) if (collapsed.delete(x.id)) changed = true;
    if (changed) sync(true);
    return changed;
  }
  function select(n, fly = true) {
    if (!n) return;
    const changed = reveal(n);
    selected = n;
    openDrawer(n);
    applyLight();
    if (fly) setTimeout(() => centerOn(n), changed ? 120 : 0);
    history.replaceState(null, "", "#" + n.id);
    dismissHint();
  }
  function toggle(n) {
    if (!n.children.length) return;
    if (collapsed.has(n.id)) collapsed.delete(n.id); else collapsed.add(n.id);
    if (selected && collapsed.has(n.id) && isDesc(n, selected)) { selected = n; openDrawer(n); }
    sync(true);
    if (!collapsed.has(n.id)) {
      setTimeout(() => {
        const ks = n.children;
        const xs = ks.map((k) => k.tx), ys = ks.map((k) => k.ty);
        const box = [Math.min(n.tx, ...xs) - W / 2, n.ty, Math.max(n.tx, ...xs) + W / 2, Math.max(...ys) + H];
        const t = camFor(box[0], box[1], box[2], box[3], Math.max(cam.k, 0.75));
        if (t.k < cam.k * 0.98 || box[2] * cam.k + cam.x > vw || box[3] * cam.k + cam.y > vh) flyTo(t, 700);
      }, 80);
    }
  }

  /* ----------------------------------------------------- interaction */
  const pointers = new Map();
  let drag = null, pinch = null;
  canvas.addEventListener("pointerdown", (e) => {
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    cancelAnimationFrame(camAnim);
    if (pointers.size === 1) drag = { x: e.clientX, y: e.clientY, cx: cam.x, cy: cam.y, moved: false, target: e.target };
    if (pointers.size === 2) {
      const [a, b] = [...pointers.values()];
      pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), k: cam.k, mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2, cx: cam.x, cy: cam.y };
      drag = null;
    }
    dismissHint();
  });
  canvas.addEventListener("pointermove", (e) => {
    if (!pointers.has(e.pointerId)) {
      const g = e.target.closest && e.target.closest(".tn");
      const n = g ? byId.get(g.dataset.id) : null;
      if (n !== hovered && e.pointerType === "mouse") { hovered = n; applyLight(); }
      return;
    }
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    const r = canvas.getBoundingClientRect();
    if (pinch && pointers.size === 2) {
      const [a, b] = [...pointers.values()];
      const d = Math.hypot(a.x - b.x, a.y - b.y);
      const k = Math.min(2.2, Math.max(0.12, pinch.k * d / pinch.d));
      const mx = (a.x + b.x) / 2 - r.left, my = (a.y + b.y) / 2 - r.top;
      const wx = (pinch.mx - r.left - pinch.cx) / pinch.k, wy = (pinch.my - r.top - pinch.cy) / pinch.k;
      Object.assign(cam, clampCam({ k, x: mx - wx * k, y: my - wy * k }));
      applyCam();
    } else if (drag) {
      const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (!drag.moved && Math.hypot(dx, dy) > 5) { drag.moved = true; canvas.classList.add("dragging"); }
      if (drag.moved) { Object.assign(cam, clampCam({ k: cam.k, x: drag.cx + dx, y: drag.cy + dy })); applyCam(); }
    }
  });
  const end = (e) => {
    pointers.delete(e.pointerId);
    if (drag && !drag.moved && e.type === "pointerup") {
      const t = drag.target;
      const pill = t.closest && t.closest("[data-toggle]");
      const g = t.closest && t.closest(".tn");
      if (pill) toggle(byId.get(pill.dataset.toggle));
      else if (g) select(byId.get(g.dataset.id));
      else if (selected) closeDrawer();
    }
    if (pointers.size < 2) pinch = null;
    if (!pointers.size) { drag = null; canvas.classList.remove("dragging"); }
  };
  canvas.addEventListener("pointerup", end);
  canvas.addEventListener("pointercancel", end);
  canvas.addEventListener("pointerleave", () => { if (hovered) { hovered = null; applyLight(); } });
  canvas.addEventListener("dblclick", (e) => {
    const g = e.target.closest(".tn");
    if (g) toggle(byId.get(g.dataset.id));
    else { const r = canvas.getBoundingClientRect(); zoomAt(1.6, e.clientX - r.left, e.clientY - r.top, 400); }
  });
  canvas.addEventListener("wheel", (e) => {
    const r = canvas.getBoundingClientRect();
    cancelAnimationFrame(camAnim);
    if (e.ctrlKey || e.metaKey) {
      e.preventDefault();
      zoomAt(Math.exp(-e.deltaY * (e.deltaMode ? 0.05 : 0.0035)), e.clientX - r.left, e.clientY - r.top);
    } else {
      const dx = e.shiftKey && !e.deltaX ? e.deltaY : e.deltaX, dy = e.shiftKey && !e.deltaX ? 0 : e.deltaY;
      const m = e.deltaMode ? 30 : 1;
      const next = clampCam({ k: cam.k, x: cam.x - dx * m, y: cam.y - dy * m });
      if (Math.abs(next.x - cam.x) + Math.abs(next.y - cam.y) < 0.5) return; // at the edge: let the page scroll
      e.preventDefault();
      Object.assign(cam, next);
      applyCam();
    }
    dismissHint();
  }, { passive: false });

  canvas.addEventListener("keydown", (e) => {
    const s = selected;
    const go = (n) => { if (n) { e.preventDefault(); select(n); } };
    if (e.key === "+" || e.key === "=") { e.preventDefault(); zoomAt(1.3, vw / 2, vh / 2, 260); }
    else if (e.key === "-" || e.key === "_") { e.preventDefault(); zoomAt(1 / 1.3, vw / 2, vh / 2, 260); }
    else if (e.key === "0") { e.preventDefault(); fitAll(600); }
    else if (e.key === "Escape" && s) { e.preventDefault(); closeDrawer(); }
    else if (!s && e.key.startsWith("Arrow")) {
      e.preventDefault();
      const d = 80, m = { ArrowLeft: [d, 0], ArrowRight: [-d, 0], ArrowUp: [0, d], ArrowDown: [0, -d] }[e.key];
      flyTo({ k: cam.k, x: cam.x + m[0], y: cam.y + m[1] }, 200);
    } else if (s) {
      const sibs = s.parent ? visKids(s.parent) : [s];
      const i = sibs.indexOf(s);
      if (e.key === "ArrowUp") go(s.parent);
      else if (e.key === "ArrowDown") { if (collapsed.has(s.id)) toggle(s); go(s.children[0]); }
      else if (e.key === "ArrowLeft") go(sibs[i - 1]);
      else if (e.key === "ArrowRight") go(sibs[i + 1]);
      else if (e.key === " ") { e.preventDefault(); toggle(s); }
      else if (e.key === "Enter" && s.link) location.href = s.link;
    } else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); select(ROOT); }
  });

  host.querySelectorAll("[data-zoom]").forEach((b) => b.addEventListener("click", () => {
    const z = b.dataset.zoom;
    if (z === "in") zoomAt(1.4, vw / 2, vh / 2, 320);
    else if (z === "out") zoomAt(1 / 1.4, vw / 2, vh / 2, 320);
    else if (z === "fit") fitAll(700);
    else if (z === "home") { closeDrawer(); flyTo(homeCam(), 800); }
  }));

  host.querySelectorAll("[data-branch]").forEach((b) => b.addEventListener("click", () => {
    const k = b.dataset.branch;
    branchOn = branchOn === k ? null : k;
    host.querySelectorAll("[data-branch]").forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.branch === branchOn)));
    if (selected) { drawer.classList.remove("on"); selected = null; }
    applyLight();
    if (branchOn) {
      const ns = [...byId.values()].filter((n) => n.branch === branchOn && nodes.has(n.id));
      if (ns.length) flyTo(camFor(Math.min(...ns.map((n) => n.tx)) - W / 2, Math.min(...ns.map((n) => n.ty)), Math.max(...ns.map((n) => n.tx)) + W / 2, Math.max(...ns.map((n) => n.ty)) + H, 1), 800);
    }
  }));

  /* --------------------------------------------------------- search */
  const sInput = host.querySelector(".ex-search input");
  const sList = host.querySelector(".ex-results");
  const fold = (s) => (s || "").toLowerCase().normalize("NFD").replace(/[̀-֑ͯ-ׇ’'"“”״׳().]/g, "");
  const skel = (s) => fold(s).replace(/ch|kh/g, "h").replace(/tz|ts/g, "z").replace(/v/g, "b").replace(/k/g, "c").replace(/(\w)[aeiouy]+/g, "$1");
  const people = [...byId.values()].map((n) => ({ n, t: fold(`${label(n)} ${n.title || ""} ${n.heLatin || ""}`), h: n.he || "", d: fold(n.desc), s: skel(`${label(n)} ${n.title || ""}`) }));
  let sItems = [], sSel = 0;
  function sRender() {
    const q = fold(sInput.value.trim());
    if (!q) { sList.classList.remove("on"); return; }
    const qs = skel(q), toks = q.split(/\s+/);
    sItems = people.map((p) => {
      let s = 0;
      if (p.t.startsWith(q)) s += 100; else if (p.t.includes(q)) s += 60;
      if (p.h.includes(q)) s += 80;
      if (toks.every((t) => p.t.includes(t) || p.h.includes(t) || p.d.includes(t))) s += 30;
      if (qs.length > 1 && p.s.includes(qs)) s += 25;
      if (p.n.link) s += 3;
      return [s, p.n];
    }).filter((x) => x[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, 12).map((x) => x[1]);
    sSel = 0;
    sList.innerHTML = sItems.length ? sItems.map((n, i) => `<button type="button" role="option" class="b-${n.branch}" data-i="${i}" aria-selected="${i === 0}"><i></i><span>${esc(label(n))}</span><span class="h" lang="he">${esc(n.he || n.heLatin)}</span><small>${esc([n.title, n.dates, genText(n)].filter(Boolean).join(" · "))}</small></button>`).join("")
      : `<p class="note" style="padding:8px 10px;margin:0">No one by that name in the tree. The <a href="records.html">records</a> list more Laniados.</p>`;
    sList.classList.add("on");
  }
  function sHi() { sList.querySelectorAll("button").forEach((b, i) => b.setAttribute("aria-selected", String(i === sSel))); }
  function sPick(i) { const n = sItems[i]; if (!n) return; sList.classList.remove("on"); sInput.value = label(n); sInput.blur(); select(n); }
  sInput.addEventListener("input", sRender);
  sInput.addEventListener("focus", () => { if (sInput.value) sRender(); });
  sInput.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") { e.preventDefault(); sSel = Math.min(sItems.length - 1, sSel + 1); sHi(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); sSel = Math.max(0, sSel - 1); sHi(); }
    else if (e.key === "Enter") { e.preventDefault(); sPick(sSel); }
    else if (e.key === "Escape") { sList.classList.remove("on"); sInput.blur(); }
  });
  sList.addEventListener("click", (e) => { const b = e.target.closest("button[data-i]"); if (b) sPick(+b.dataset.i); });
  document.addEventListener("pointerdown", (e) => { if (!e.target.closest(".ex-search")) sList.classList.remove("on"); });

  /* ------------------------------------------------------------ misc */
  let hintGone = false;
  function dismissHint() { if (!hintGone && hint) { hintGone = true; hint.classList.add("off"); } }
  setTimeout(dismissHint, 7000);

  function homeCam() {
    const top = [...nodes.keys()].map((id) => byId.get(id)).filter((n) => n.row <= 5);
    const xs = top.map((n) => n.tx);
    const narrow = vw < 760;
    const x0 = Math.min(...xs) - W / 2, x1 = Math.max(...xs) + W / 2;
    if (narrow) return { k: 0.62, x: vw / 2 - ROOT.tx * 0.62, y: 150 - ROOT.ty * 0.62 };
    return camFor(x0, -20, x1, 5 * VG + H, 0.95, 40);
  }

  new ResizeObserver(() => {
    const ow = vw, oh = vh;
    vw = canvas.clientWidth; vh = canvas.clientHeight;
    cam.x += (vw - ow) / 2; cam.y += (vh - oh) / 2;
    applyCam();
  }).observe(canvas);

  window.addEventListener("hashchange", () => { const n = byId.get(location.hash.slice(1)); if (n) select(n); });

  const start = () => {
    sync(false);
    const target = byId.get(decodeURIComponent(location.hash.slice(1)));
    if (target) reveal(target);
    // open on the whole tree, then settle on its first generations (or the linked person)
    Object.assign(cam, camFor(bbox.x0, bbox.y0, bbox.x1, bbox.y1, 1));
    applyCam();
    gNodes.parentNode.classList.add("enter");
    if (!reduced) {
      nodes.forEach((v, id) => {
        const n = byId.get(id);
        v.g.firstChild.animate([{ opacity: 0, transform: "translateY(14px)" }, { opacity: 1, transform: "none" }],
          { duration: 700, delay: 120 + n.row * 70, easing: "cubic-bezier(0.22,1,0.36,1)", fill: "backwards" });
      });
      gLinks.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 1200, delay: 300, fill: "backwards" });
    }
    setTimeout(() => { if (target) select(target); else flyTo(homeCam(), 1600); }, reduced ? 0 : 1300);
  };
  // card text is measured to fit, so wait for the faces (Hebrew subset included) first
  const faces = document.fonts ? Promise.all([
    document.fonts.load('16px "Frank Ruhl Libre"', "שמואל לניאדו"),
    document.fonts.load('500 14.5px Newsreader', "Laniado"),
    document.fonts.load('italic 12px Newsreader', "HaKelim"),
    document.fonts.load('10.5px "Instrument Sans"', "1604")
  ]).catch(() => {}) : Promise.resolve();
  Promise.race([faces, new Promise((r) => setTimeout(r, 2500))]).then(start);
});
