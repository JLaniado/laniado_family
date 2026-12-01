/* ===================================================================
   The Laniado Family: ink maps.
   A portolan-style chart drawn from Natural Earth coastlines (built
   into map-data.js), with rhumb lines, engraved water lines, places
   in English and Hebrew, and routes drawn in the branch inks.
   Used by the home journey, the Places atlas and the Diaspora map.
   =================================================================== */
(function () {
  "use strict";
  const M = window.LANIADO_MAP;
  if (!M) return;
  const NS = "http://www.w3.org/2000/svg";
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const el = (tag, attrs = {}, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };
  const clamp01 = (t) => Math.max(0, Math.min(1, t));
  const remap = (t, a, b) => clamp01((t - a) / (b - a));
  const smooth = (t) => t * t * (3 - 2 * t);
  const easeIO = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const INK = { root: "#4b3a28", aleppo: "#7a1f1f", jerusalem: "#2b3f6e", malchi: "#3a5a40", magen: "#86570f" };

  // smooth zoom-and-pan between two views (van Wijk and Nuij, as in d3-interpolate)
  function interpZoom(p0, p1) {
    const rho = Math.SQRT2, rho2 = 2, rho4 = 4;
    const [ux0, uy0, w0] = p0, [ux1, uy1, w1] = p1;
    const dx = ux1 - ux0, dy = uy1 - uy0, d2 = dx * dx + dy * dy;
    if (d2 < 1e-9) {
      const S = Math.log(w1 / w0) / rho;
      return (t) => [ux0 + t * dx, uy0 + t * dy, w0 * Math.exp(rho * t * S)];
    }
    const d1 = Math.sqrt(d2);
    const b0 = (w1 * w1 - w0 * w0 + rho4 * d2) / (2 * w0 * rho2 * d1);
    const b1 = (w1 * w1 - w0 * w0 - rho4 * d2) / (2 * w1 * rho2 * d1);
    const r0 = Math.log(Math.sqrt(b0 * b0 + 1) - b0), r1 = Math.log(Math.sqrt(b1 * b1 + 1) - b1);
    const S = (r1 - r0) / rho;
    return (t) => {
      const s = t * S, c0 = Math.cosh(r0);
      const u = (w0 / (rho2 * d1)) * (c0 * Math.tanh(rho * s + r0) - Math.sinh(r0));
      return [ux0 + u * dx, uy0 + u * dy, (w0 * c0) / Math.cosh(rho * s + r0)];
    };
  }

  class InkMap {
    constructor(host, opts = {}) {
      this.host = host;
      this.opts = opts;
      host.classList.add("inkmap");
      this.vw = host.clientWidth || 800;
      this.vh = host.clientHeight || 600;
      this.view = [1000, 700, 600];   // centre x, centre y, width in world units
      // the chart itself is painted on a canvas (fast to redraw while the camera moves)
      this.canvas = document.createElement("canvas");
      this.canvas.className = "im-base";
      this.canvas.setAttribute("aria-hidden", "true");
      host.appendChild(this.canvas);
      this.ctx = this.canvas.getContext("2d");
      this.landP = new Path2D(M.land);
      this.gratP = new Path2D(M.grat);
      this.rhumbP = [new Path2D(), new Path2D()];
      this.roseP = new Path2D();
      [[1104, 793, 0], [830, 760, 1], [620, 820, 0]].forEach(([cx, cy, g]) => this.rhumbs(cx, cy, g));
      this.over = el("svg", { class: "im-over", "aria-hidden": "true" }, host);
      this.labels = document.createElement("div");
      this.labels.className = "im-labels";
      host.appendChild(this.labels);
      this.pins = new Map();
      this.routes = new Map();
      new ResizeObserver(() => { this.vw = host.clientWidth; this.vh = host.clientHeight; this.render(); if (this.onResize) this.onResize(); }).observe(host);
    }
    rhumbs(cx, cy, g) {
      const P = this.rhumbP[g];
      for (let i = 0; i < 32; i++) {
        const a = (i / 32) * Math.PI * 2, L = 1400;
        P.moveTo(cx, cy); P.lineTo(cx + Math.cos(a) * L, cy + Math.sin(a) * L);
      }
      const R = this.roseP;
      for (let i = 0; i < 16; i++) {
        const a = (i / 16) * Math.PI * 2 - Math.PI / 2, r = i % 4 === 0 ? 16 : i % 2 === 0 ? 10 : 6.5, a1 = a - Math.PI / 16, a2 = a + Math.PI / 16;
        R.moveTo(cx + Math.cos(a1) * 2.6, cy + Math.sin(a1) * 2.6); R.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); R.lineTo(cx + Math.cos(a2) * 2.6, cy + Math.sin(a2) * 2.6);
      }
      R.moveTo(cx + 12, cy); R.arc(cx, cy, 12, 0, Math.PI * 2);
    }
    paint() {
      const c = this.canvas, ctx = this.ctx, dpr = Math.min(2, window.devicePixelRatio || 1);
      const W = Math.round(this.vw * dpr), Hh = Math.round(this.vh * dpr);
      if (c.width !== W || c.height !== Hh) { c.width = W; c.height = Hh; }
      const [cx, cy, w] = this.view, k = this.vw / w;
      const tx = this.vw / 2 - cx * k, ty = this.vh / 2 - cy * k;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.fillStyle = "#efe7d6";
      ctx.fillRect(0, 0, this.vw, this.vh);
      ctx.setTransform(dpr * k, 0, 0, dpr * k, dpr * tx, dpr * ty);
      ctx.lineJoin = "round";
      ctx.lineWidth = 0.6 / k;
      ctx.strokeStyle = "rgba(29,24,19,.07)"; ctx.stroke(this.gratP);
      ctx.strokeStyle = "rgba(122,31,31,.14)"; ctx.stroke(this.rhumbP[0]);
      ctx.strokeStyle = "rgba(58,90,64,.14)"; ctx.stroke(this.rhumbP[1]);
      ctx.lineWidth = 0.9 / k; ctx.strokeStyle = "rgba(122,31,31,.4)"; ctx.stroke(this.roseP);
      // engraved water lines: two rings outside the coast
      ctx.lineWidth = 22 / k; ctx.strokeStyle = "rgba(43,63,110,.045)"; ctx.stroke(this.landP);
      ctx.lineWidth = 9 / k; ctx.strokeStyle = "rgba(43,63,110,.14)"; ctx.stroke(this.landP);
      ctx.lineWidth = 7 / k; ctx.strokeStyle = "#ede5d3"; ctx.stroke(this.landP);
      ctx.fillStyle = "#f8f3e8"; ctx.fill(this.landP);
      ctx.lineWidth = 0.85 / k; ctx.strokeStyle = "rgba(29,24,19,.62)"; ctx.stroke(this.landP);
    }
    // a box [x0, y0, x1, y1] in world units -> view, fitted into the free part of the screen
    fit(box, free) {
      free = free || this.free();
      const [x0, y0, x1, y1] = box;
      const k = Math.min(free.w / (x1 - x0), free.h / (y1 - y0));
      const fx = free.x + free.w / 2, fy = free.y + free.h / 2;
      const cx = (x0 + x1) / 2 - (fx - this.vw / 2) / k, cy = (y0 + y1) / 2 - (fy - this.vh / 2) / k;
      return [cx, cy, this.vw / k];
    }
    free() { return this.opts.free ? this.opts.free(this.vw, this.vh) : { x: 24, y: 24, w: this.vw - 48, h: this.vh - 48 }; }
    boxAround(keys, padDeg = 1.4, minW = 14) {
      const ps = keys.map((k) => M.places[k]).filter(Boolean);
      let x0 = Math.min(...ps.map((p) => p.x)), x1 = Math.max(...ps.map((p) => p.x));
      let y0 = Math.min(...ps.map((p) => p.y)), y1 = Math.max(...ps.map((p) => p.y));
      const pad = padDeg * 5.55;
      x0 -= pad; x1 += pad; y0 -= pad; y1 += pad;
      if (x1 - x0 < minW) { const c = (x0 + x1) / 2; x0 = c - minW / 2; x1 = c + minW / 2; }
      if (y1 - y0 < minW * 0.6) { const c = (y0 + y1) / 2; y0 = c - minW * 0.3; y1 = c + minW * 0.3; }
      return [x0, y0, x1, y1];
    }
    set(view) { this.view = view; this.render(); }
    toScreen(x, y) {
      const k = this.vw / this.view[2];
      return [(x - this.view[0]) * k + this.vw / 2, (y - this.view[1]) * k + this.vh / 2];
    }
    render() {
      const k = this.vw / this.view[2];
      this.paint();
      const small = k < (this.opts.labelK || 3.2);
      this.pins.forEach((p) => {
        const [sx, sy] = this.toScreen(p.x, p.y);
        p.el.style.transform = `translate(${sx.toFixed(1)}px,${sy.toFixed(1)}px) translate(${p.left ? "-100%" : "0"},-50%)`;
        p.el.classList.toggle("nolbl", small && !p.focus && !p.major);
      });
      this.routes.forEach((r) => this.drawRoute(r));
    }
    flyTo(view, dur = 1400) {
      cancelAnimationFrame(this._raf);
      if (reduced || !dur) return this.set(view);
      const f = interpZoom(this.view, view), t0 = performance.now();
      const step = (now) => {
        const t = Math.min(1, (now - t0) / dur);
        this.set(f(easeIO(t)));
        if (t < 1) this._raf = requestAnimationFrame(step);
      };
      this._raf = requestAnimationFrame(step);
    }
    pin(key, opts = {}) {
      const p = M.places[key];
      if (!p || this.pins.has(key)) return this.pins.get(key);
      const d = document.createElement("div");
      d.className = "im-pin" + (opts.left ? " left" : "") + (opts.cls ? " " + opts.cls : "");
      d.innerHTML = `<span class="dot"></span><span class="lbl">${opts.label || p.en}${opts.count ? `<span class="count">${opts.count}</span>` : ""}<span class="he" lang="he">${p.he}</span></span>`;
      if (opts.onClick) {
        d.classList.add("clickable");
        d.setAttribute("role", "button");
        d.tabIndex = 0;
        d.setAttribute("aria-label", opts.aria || p.en);
        d.addEventListener("click", () => opts.onClick(key));
        d.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); opts.onClick(key); } });
      }
      this.labels.appendChild(d);
      const rec = { el: d, x: p.x, y: p.y, major: !!opts.major, left: !!opts.left };
      this.pins.set(key, rec);
      this.render();
      return rec;
    }
    route(id, from, to, opts = {}) {
      const a = M.places[from], b = M.places[to];
      const path = el("path", { class: "im-route" + (opts.ghost ? " ghost" : ""), pathLength: 1, stroke: INK[opts.branch || "aleppo"] }, this.over);
      const head = el("circle", { class: "im-head", r: 3.5, fill: INK[opts.branch || "aleppo"] }, this.over);
      const r = { id, a, b, bend: opts.bend == null ? 0.2 : opts.bend, path, head, t: opts.t == null ? 0 : opts.t, ghost: opts.ghost };
      this.routes.set(id, r);
      this.drawRoute(r);
      return r;
    }
    drawRoute(r) {
      const [x1, y1] = this.toScreen(r.a.x, r.a.y), [x2, y2] = this.toScreen(r.b.x, r.b.y);
      const mx = (x1 + x2) / 2, my = (y1 + y2) / 2, dx = x2 - x1, dy = y2 - y1;
      const qx = mx - dy * r.bend, qy = my + dx * r.bend;
      r.path.setAttribute("d", `M${x1.toFixed(1)},${y1.toFixed(1)}Q${qx.toFixed(1)},${qy.toFixed(1)} ${x2.toFixed(1)},${y2.toFixed(1)}`);
      const t = r.t;
      if (r.ghost) {
        r.path.style.opacity = t > 0 ? Math.min(1, t * 1.5) * 0.5 : 0;
        r.path.style.strokeDasharray = "";
      } else {
        r.path.style.strokeDasharray = t >= 1 ? "none" : `${t} 2`;
        r.path.style.opacity = t > 0 ? "" : 0;
      }
      const showHead = t > 0.001 && t < 0.999 && !r.ghost;
      r.head.style.opacity = showHead ? 1 : 0;
      if (showHead) {
        const u = 1 - t, hx = u * u * x1 + 2 * u * t * qx + t * t * x2, hy = u * u * y1 + 2 * u * t * qy + t * t * y2;
        r.head.setAttribute("cx", hx.toFixed(1)); r.head.setAttribute("cy", hy.toFixed(1));
      }
    }
    setRoute(id, t) { const r = this.routes.get(id); if (r && Math.abs(r.t - t) > 0.0005) { r.t = t; this.drawRoute(r); } }
    light(keys, branch, labelKeys) {
      const on = new Set(keys), lab = new Set(labelKeys || keys);
      this.pins.forEach((p, k) => {
        p.focus = lab.has(k);
        p.el.classList.toggle("lit", on.has(k));
        if (branch && on.has(k)) p.el.style.setProperty("--b", INK[branch]);
      });
      this.render();
    }
  }
  window.InkMap = InkMap;

  /* ======================================================== journey */
  const J = document.querySelector("[data-journey]");
  if (J) {
    const mapHost = J.querySelector(".journey-map .im-host");
    const steps = Array.from(J.querySelectorAll(".step"));
    const year = J.querySelector(".j-year");
    const dots = J.querySelector(".j-dots");
    const map = new InkMap(mapHost, {
      labelK: 2.6,
      free: (w, h) => (w > 760 ? { x: Math.min(520, w * 0.42), y: 40, w: w - Math.min(520, w * 0.42) - 60, h: h - 100 } : { x: 16, y: 70, w: w - 32, h: h * 0.42 })
    });
    const ROUTES = {
      r1: ["castile", "adrianople", "root", -0.16], r2: ["adrianople", "aleppo", "root", 0.18], r3: ["aleppo", "tzefat", "root", 0.32],
      r4: ["tzefat", "aleppo", "aleppo", 0.32], r5: ["aleppo", "venice", "aleppo", -0.18], r5b: ["venice", "prague", "aleppo", 0.2],
      r6a: ["aleppo", "alexandria", "aleppo", 0.22], r6b: ["aleppo", "baghdad", "aleppo", -0.2], r6c: ["aleppo", "damascus", "aleppo", 0.3],
      r7: ["aleppo", "constantinople", "aleppo", -0.18], r8: ["aleppo", "jerusalem", "jerusalem", 0.22],
      r9a: ["aleppo", "jerusalem", "malchi", -0.22], r9b: ["jerusalem", "hebron", "malchi", 0.5],
      r10a: ["jerusalem", "boston", "malchi", -0.16], r10b: ["boston", "newyork", "malchi", 0.4], r10c: ["newyork", "buenosaires", "malchi", 0.18],
      r11a: ["jerusalem", "mexico", "malchi", -0.14, true], r11b: ["jerusalem", "saopaulo", "malchi", 0.14], r11c: ["jerusalem", "italy", "malchi", -0.2],
      r11d: ["italy", "deal", "malchi", -0.14]
    };
    const LEFT = new Set(["tzefat", "hebron", "damascus", "alexandria", "castile", "mexico", "buenosaires", "boston"]);
    const MAJOR = new Set(["aleppo", "jerusalem", "venice", "castile", "newyork", "buenosaires", "mexico", "saopaulo"]);
    const cfg = steps.map((s) => ({
      el: s,
      box: s.dataset.box,
      focus: (s.dataset.focus || "").split(" ").filter(Boolean),
      routes: (s.dataset.routes || "").split(" ").filter(Boolean),
      branch: s.dataset.branch || "aleppo",
      year: s.dataset.year || ""
    }));
    const seen = [];
    cfg.forEach((c) => c.focus.forEach((k) => { if (!seen.includes(k)) seen.push(k); }));
    Object.values(ROUTES).forEach(([a, b]) => [a, b].forEach((k) => { if (!seen.includes(k)) seen.push(k); }));
    seen.forEach((k) => map.pin(k, { left: LEFT.has(k), major: MAJOR.has(k), cls: "hide" }));
    Object.entries(ROUTES).forEach(([id, [a, b, br, bend, ghost]]) => map.route(id, a, b, { branch: br, bend, ghost }));

    let views = [];
    const computeViews = () => {
      views = cfg.map((c) => map.fit(c.box && M.box[c.box] ? M.box[c.box] : map.boxAround(c.focus.concat(...c.routes.map((r) => ROUTES[r].slice(0, 2))), 1.6)));
      interps = views.slice(1).map((v, i) => interpZoom(views[i], v));
    };
    let interps = [];
    computeViews();
    map.onResize = () => { computeViews(); update(); };

    if (dots) {
      cfg.forEach((c, i) => {
        const b = document.createElement("button");
        b.type = "button";
        b.setAttribute("aria-label", "Go to: " + (c.el.querySelector("h3") || {}).textContent);
        b.addEventListener("click", () => c.el.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "center" }));
        dots.appendChild(b);
      });
    }
    let active = -1;
    function setActive(i) {
      if (i === active) return;
      active = i;
      steps.forEach((s, j) => s.classList.toggle("active", j === i));
      if (dots) Array.from(dots.children).forEach((b, j) => b.classList.toggle("on", j === i));
      if (year) {
        year.textContent = cfg[i].year;
      }
      // pins: everything visited so far stays, the current focus is lit
      const visited = new Set();
      cfg.slice(0, i + 1).forEach((c) => {
        c.focus.forEach((k) => visited.add(k));
        c.routes.forEach((r) => { visited.add(ROUTES[r][0]); visited.add(ROUTES[r][1]); });
      });
      map.pins.forEach((p, k) => {
        p.el.classList.toggle("hide", !visited.has(k));
        p.el.classList.toggle("dim", visited.has(k) && !cfg[i].focus.includes(k) && i < cfg.length - 1);
      });
      map.light(i === cfg.length - 1 ? [...visited] : cfg[i].focus, cfg[i].branch, cfg[i].focus);
      cfg.forEach((c, j) => c.routes.forEach((r) => map.routes.get(r).path.classList.toggle("past", j < i && i < cfg.length - 1)));
    }
    function update() {
      const centers = steps.map((s) => { const r = s.getBoundingClientRect(); return r.top + r.height / 2; });
      const v = window.innerHeight / 2;
      let i = 0;
      while (i < centers.length - 1 && centers[i + 1] <= v) i++;
      let t = 0;
      if (i < centers.length - 1 && centers[i] <= v) t = (v - centers[i]) / (centers[i + 1] - centers[i]);
      if (centers[0] > v) { i = 0; t = 0; }
      const camT = reduced ? (t > 0.5 ? 1 : 0) : smooth(remap(t, 0.28, 0.78));
      map.set(i < interps.length ? interps[i](camT) : views[views.length - 1]);
      // routes: steps up to i are drawn; step i+1 draws as we travel towards it
      cfg.forEach((c, j) => {
        const p = j <= i ? 1 : j === i + 1 ? (reduced ? (t > 0.5 ? 1 : 0) : remap(t, 0.3, 0.92)) : 0;
        c.routes.forEach((r) => map.setRoute(r, p));
      });
      setActive(t > 0.55 && i < cfg.length - 1 ? i + 1 : i);
    }
    let pending = false;
    window.addEventListener("scroll", () => { if (!pending) { pending = true; requestAnimationFrame(() => { pending = false; update(); }); } }, { passive: true });
    update();
  }

  /* ========================================================= places */
  const A = document.querySelector("[data-atlas]");
  if (A) {
    const host = A.querySelector(".im-host");
    const map = new InkMap(host, { labelK: 2.2 });
    const secs = Array.from(document.querySelectorAll(".atlas-text [data-place]"));
    const all = new Set();
    secs.forEach((s) => s.dataset.place.split(" ").forEach((k) => all.add(k)));
    const LEFT = new Set(["tzefat", "hebron", "damascus", "alexandria", "tedef"]);
    all.forEach((k) => map.pin(k, { left: LEFT.has(k), major: ["aleppo", "venice", "jerusalem", "newyork", "buenosaires"].includes(k) }));
    const cap = A.querySelector(".im-cap");
    let first = true, curBox = null;
    map.onResize = () => { if (curBox) map.set(map.fit(curBox)); };
    const init = () => window.Laniado.spy(secs, (s) => {
      const keys = s.dataset.place.split(" ");
      const box = s.dataset.box && M.box[s.dataset.box] ? M.box[s.dataset.box] : map.boxAround(keys, 1.6, 10);
      curBox = box;
      map.flyTo(map.fit(box), first ? 0 : 1500);
      first = false;
      map.light(keys, s.dataset.branch || "aleppo");
      if (cap) cap.textContent = s.dataset.cap || s.textContent.trim();
    }, { line: 0.4 });
    if (window.Laniado && window.Laniado.spy) init(); else document.addEventListener("DOMContentLoaded", init);
  }

  /* ======================================================= diaspora */
  const D = document.querySelector("[data-diaspora]");
  if (D) {
    const host = D.querySelector(".im-host");
    const map = new InkMap(host, { labelK: 2.4 });
    const rows = Array.from(document.querySelectorAll(".people .row[data-city]"));
    const counts = {};
    rows.forEach((r) => r.dataset.city.split(" ").forEach((c) => (counts[c] = (counts[c] || 0) + 1)));
    const filterBtns = Array.from(document.querySelectorAll(".map-filter button"));
    const setFilter = (key) => {
      filterBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.city === (key || ""))));
      rows.forEach((r) => r.classList.toggle("out", !!key && !r.dataset.city.split(" ").includes(key)));
      map.light(key ? [key] : [], "malchi");
      if (key) {
        const first = rows.find((r) => r.dataset.city.split(" ").includes(key));
        if (first) {
          first.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "center" });
          rows.filter((r) => r.dataset.city.split(" ").includes(key)).forEach((r) => { r.classList.add("flash"); setTimeout(() => r.classList.remove("flash"), 1400); });
        }
      }
    };
    const LEFT = new Set(["mexico", "buenosaires", "boston", "telaviv", "ashdod"]);
    const MAJ = new Set(["jerusalem", "newyork", "buenosaires", "mexico", "saopaulo", "italy", "aleppo"]);
    Object.keys(counts).forEach((k) => map.pin(k, { left: LEFT.has(k), major: MAJ.has(k), count: counts[k], onClick: setFilter, aria: `Show the family in ${M.places[k] ? M.places[k].en : k}` }));
    map.pin("aleppo", { major: true });
    const R = [["aleppo", "jerusalem", -0.25], ["jerusalem", "boston", -0.16], ["boston", "newyork", 0.4], ["newyork", "buenosaires", 0.18], ["jerusalem", "mexico", -0.14, true],
      ["jerusalem", "saopaulo", 0.14], ["jerusalem", "italy", -0.2], ["italy", "deal", -0.14], ["jerusalem", "telaviv", 0.3], ["jerusalem", "ashdod", -0.3]];
    R.forEach(([a, b, bend, ghost], i) => map.route("d" + i, a, b, { branch: "malchi", bend, ghost }));
    const fitIt = () => map.set(map.fit(M.box.world));
    map.onResize = fitIt;
    fitIt();
    let drawn = false;
    const draw = () => {
      if (drawn) return; drawn = true;
      if (reduced) { R.forEach((_, i) => map.setRoute("d" + i, 1)); return; }
      const t0 = performance.now();
      const step = (now) => {
        R.forEach((_, i) => map.setRoute("d" + i, easeIO(remap((now - t0) / 1000, i * 0.18, i * 0.18 + 1.6))));
        if (now - t0 < 4000) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    new IntersectionObserver((en, o) => { if (en[0].isIntersecting) { draw(); o.disconnect(); } }, { threshold: 0.3 }).observe(D);
    filterBtns.forEach((b) => b.addEventListener("click", () => setFilter(b.dataset.city)));
  }
})();
