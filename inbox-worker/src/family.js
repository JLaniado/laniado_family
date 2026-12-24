/* ===================================================================
   The Laniado Family inbox: family suggestions and their preliminary view.

   A "family" suggestion is a small piece of the tree: new people, each tied to someone already on
   the tree or to another new person as a child, parent, brother or sister, husband, wife or partner.
   Relatives whose exact link the sender doesn't know (a cousin "through my mother's side") are kept
   as a loose link for the editor to place.

     { v: 1, type: "family", start: "<tree id>" | "", startText: "",
       people: [ { ref: "n1", en, he, born: {year, place}, died: {year, place}, living, note,
                   parents: [ { id | ref, kind? } ],          at most two; kind: adopted, step, foster
                   spouses: [ { id | ref, kind? } ],          kind: partner, former
                   related: { id | ref, how, text } } ],      only when nothing above places them
       links: [ { child: "<tree id>", parent: { ref }, kind? } ],   a new parent for someone on the tree
       note, from }

   Each one gets an edit key when it is filed. With it, the sender's browser can read the suggestion
   back (GET /pending) to show it on the tree as preliminary, and change it (POST /pending/update)
   until the editor approves it. The key is kept in the private issue, and the editor gets a link to
   the same preliminary view.
   =================================================================== */

const isStr = (v, max) => typeof v === "string" && v.length <= max;
const optStr = (v, max) => v === undefined || v === null || isStr(v, max);
const ID = /^[a-z0-9][a-z0-9-]{0,80}$/;
const REF = /^n[0-9]{1,3}$/;
const KEY = /^[0-9a-f]{32}$/;
const PARENT_KINDS = ["", "birth", "adopted", "step", "foster"];
const SPOUSE_KINDS = ["", "married", "partner", "former"];
const HOW = { sibling: "brother or sister", cousin: "cousin", "aunt-uncle": "aunt or uncle", grandparent: "grandparent",
  grandchild: "grandchild", "niece-nephew": "niece or nephew", child: "child", parent: "parent", spouse: "husband, wife or partner",
  "in-law": "in-law", other: "relative" };
export const MAX_PEOPLE = 60;

/* ------------------------------------------------------------ checking */

function checkLife(d) {
  return d === undefined || d === null || (typeof d === "object" && optStr(d.year, 40) && optStr(d.place, 160));
}

function refOk(r, refs) {
  if (!r || typeof r !== "object") return false;
  if (!optStr(r.name, 160)) return false;
  if (r.id !== undefined) return isStr(r.id, 90) && ID.test(r.id) && r.ref === undefined;
  return isStr(r.ref, 4) && refs.has(r.ref);
}

export function checkFamily(p) {
  if (!optStr(p.start, 90) || (p.start && !ID.test(p.start))) return "The person you started from is not readable.";
  if (!optStr(p.startText, 2000)) return "The description of your relative is too long.";
  const people = p.people;
  if (!Array.isArray(people) || !people.length) return "Please add at least one relative.";
  if (people.length > MAX_PEOPLE) return `That is a lot of people for one form (${people.length}). Please send them in two parts.`;
  const refs = new Set();
  for (const q of people) {
    if (!q || typeof q !== "object" || !isStr(q.ref, 4) || !REF.test(q.ref) || refs.has(q.ref)) return "A person in the form is not readable.";
    refs.add(q.ref);
  }
  for (const q of people) {
    const who = (q.en || "").trim() || "Someone";
    if (!isStr(q.en, 160) || !q.en.trim()) return "Every relative needs a name.";
    if (!optStr(q.he, 160) || !optStr(q.heLatin, 160) || !optStr(q.note, 2000)) return `${who}: some answers are too long.`;
    if (!checkLife(q.born) || !checkLife(q.died)) return `${who}: the dates are not readable.`;
    if (q.living !== undefined && typeof q.living !== "boolean") return `${who}: "alive today" is not readable.`;
    const ps = q.parents || [], ss = q.spouses || [];
    if (!Array.isArray(ps) || !Array.isArray(ss)) return `${who}: the relationships are not readable.`;
    if (ps.length > 2) return `${who}: a person can have at most two parents on the tree.`;
    if (ss.length > 6) return `${who}: too many husbands, wives or partners.`;
    for (const r of ps) {
      if (!refOk(r, refs) || !PARENT_KINDS.includes(r.kind || "")) return `${who}: a parent is not readable.`;
      if (r.ref === q.ref) return `${who} cannot be their own parent.`;
    }
    for (const r of ss) {
      if (!refOk(r, refs) || !SPOUSE_KINDS.includes(r.kind || "")) return `${who}: a husband, wife or partner is not readable.`;
      if (r.ref === q.ref) return `${who} cannot be married to themselves.`;
    }
    if (q.related !== undefined && q.related !== null) {
      const r = q.related;
      if (!refOk(r, refs) || !HOW[r.how] || !optStr(r.text, 500)) return `${who}: how they are related is not readable.`;
    }
    const tied = ps.length || ss.length || q.related || (p.links || []).some((l) => l && l.parent && l.parent.ref === q.ref) ||
      people.some((o) => o && [...(o.parents || []), ...(o.spouses || [])].some((r) => r && r.ref === q.ref));
    // with no one on the tree to start from, the sender describes the family and the editor places them
    if (!tied && (p.start || !(p.startText || "").trim())) return `${who} is not connected to anyone yet. Say how they are related.`;
  }
  const links = p.links || [];
  if (!Array.isArray(links) || links.length > 20) return "The relationships are not readable.";
  for (const l of links) {
    if (!l || !isStr(l.child, 90) || !ID.test(l.child) || !optStr(l.childName, 160) || !l.parent || !refs.has(l.parent.ref) || !PARENT_KINDS.includes(l.kind || "")) {
      return "A new parent for someone on the tree is not readable.";
    }
  }
  // no one may be their own ancestor among the new people
  const byRef = new Map(people.map((q) => [q.ref, q]));
  const up = (ref, seen) => {
    for (const r of byRef.get(ref).parents || []) {
      if (!r.ref) continue;
      if (seen.has(r.ref)) return true;
      if (up(r.ref, new Set([...seen, r.ref]))) return true;
    }
    return false;
  };
  for (const q of people) if (up(q.ref, new Set([q.ref]))) return `${q.en} is listed as their own ancestor. Please check the parents.`;
  return null;
}

/* ------------------------------------------------------------ the issue */

const clean = (s) => String(s || "").replace(/@/g, "@\u200b").replace(/</g, "&lt;").replace(/`{3,}/g, "``").replace(/\r/g, "").trim();
const one = (s) => clean(s).replace(/\s*\n\s*/g, " ").replace(/\|/g, "\\|");
const life = (d) => (d && (d.year || d.place) ? [d.year, d.place].filter(Boolean).map(one).join(", ") : "");

export function describe(p, site) {
  const byRef = new Map((p.people || []).map((q) => [q.ref, q]));
  const name = (r) => (r.id ? `[${one(r.name || r.id)}](${site}/family-tree.html#${r.id}) (\`${r.id}\`)` : `**${one((byRef.get(r.ref) || {}).en || r.ref)}**`);
  const kindOf = (k) => (k && !["birth", "married", "partner"].includes(k) ? ` (${k})` : "");
  const lines = [];
  for (const q of p.people) {
    const bits = [`**${one(q.en)}**${q.he ? ` (${one(q.he)})` : ""}`];
    if (q.parents && q.parents.length) bits.push(`child of ${q.parents.map((r) => name(r) + kindOf(r.kind)).join(" and ")}`);
    if (q.spouses && q.spouses.length) bits.push(`${q.spouses.some((r) => r.kind === "partner") ? "partner of" : "married to"} ${q.spouses.map((r) => name(r) + kindOf(r.kind)).join(" and ")}`);
    for (const l of p.links || []) if (l.parent.ref === q.ref) bits.push(`parent of ${name({ id: l.child, name: l.childName })}${kindOf(l.kind)}`);
    if (q.related) bits.push(`${HOW[q.related.how]} of ${name(q.related)}${q.related.text ? ` (“${one(q.related.text)}”)` : ""}: **the editor places them**`);
    const b = life(q.born), d = life(q.died);
    if (b) bits.push(`b. ${b}`);
    if (d) bits.push(`d. ${d}`);
    if (q.living) bits.push("living");
    if (q.note) bits.push(one(q.note));
    lines.push(`1. ${bits.join(" · ")}`);
  }
  return lines;
}

export function renderFamily(p, env, key, ref) {
  const site = env.SITE_URL || "";
  const n = p.people.length;
  const from = p.start ? one(p.startName || p.start) : "an ancestor not yet found";
  const title = `Family: ${n} ${n === 1 ? "relative" : "relatives"} of ${from}`;
  const L = [];
  L.push(p.start ? `### Relatives joining the tree near [${one(p.startName || p.start)}](${site}/family-tree.html#${p.start}) (\`${p.start}\`)`
    : "### Relatives whose place on the tree needs finding", "");
  if (!p.start && p.startText) L.push(`**Their description of where they join:** ${one(p.startText)}`, "");
  L.push(...describe(p, site), "");
  if (p.people.some((q) => q.related)) {
    L.push("_Some relatives have only a loose link (marked above). Before approving, give each a parent or a husband or wife in the data below, or remove them._", "");
  }
  if (ref) L.push(`**See it on the tree, as the sender sees it (preliminary):** ${site}/family-tree.html?pending=${ref}&key=${key}`, "");
  L.push("_The sender can change this suggestion from the site until it is approved. Each change is noted in a comment._", "");
  return { title: title.slice(0, 200), lines: L, labels: ["suggestion", "family"] };
}

/* ------------------------------------------------------------ edit keys */

export function newKey() {
  const b = new Uint8Array(16);
  crypto.getRandomValues(b);
  return [...b].map((x) => x.toString(16).padStart(2, "0")).join("");
}
export const keyMark = (key) => `<!-- edit-key: ${key} -->`;
const keyOf = (body) => ((body || "").match(/<!-- edit-key: ([0-9a-f]{32}) -->/) || [])[1] || "";

function same(a, b) {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

function payloadOf(body) {
  const blocks = [...(body || "").matchAll(/`{3,}json\s*\n([\s\S]*?)\n`{3,}/g)];
  if (!blocks.length) return null;
  try { return JSON.parse(blocks[blocks.length - 1][1]); } catch { return null; }
}

function stateOf(issue) {
  const labels = (issue.labels || []).map((l) => (typeof l === "string" ? l : l.name));
  if (labels.includes("merged")) return "approved";
  if (labels.includes("rejected") || (issue.state === "closed" && issue.state_reason === "not_planned")) return "declined";
  if (issue.state === "closed") return "closed";
  if (labels.includes("approved")) return "approved";
  if (labels.includes("needs-info")) return "needs-info";
  return "waiting";
}

// what the site may show of a suggestion: the same as the public tree shows (living people by name only)
export function publicView(p) {
  const people = (p.people || []).map((q) => {
    const o = { ref: q.ref, en: q.en };
    for (const k of ["he", "heLatin"]) if (q[k]) o[k] = q[k];
    if (q.living) o.living = true;
    else {
      if (q.born) o.born = q.born;
      if (q.died) o.died = q.died;
      if (q.note) o.note = q.note;
    }
    for (const k of ["parents", "spouses"]) if (q[k] && q[k].length) o[k] = q[k];
    if (q.related) o.related = q.related;
    return o;
  });
  const out = { v: 1, type: "family", start: p.start || "", people, links: p.links || [] };
  if (p.startName) out.startName = p.startName;
  return out;
}

/* ------------------------------------------------------------ routes */

// GET  /pending?ref=12&key=…         the suggestion, as the site may show it, and where it stands
// POST /pending/update?ref=12&key=…  the sender's changed suggestion, while it waits for the editor
export async function pendingRoute(request, env, url, okOrigin, cors, h) {
  const { json, gh, check, render } = h;
  if (!okOrigin) return json({ ok: false, error: "Only the family website can open suggestions." }, 403, cors);
  const ref = url.searchParams.get("ref") || "", key = url.searchParams.get("key") || "";
  if (!/^\d{1,7}$/.test(ref) || !KEY.test(key)) return json({ ok: false, error: "This link is not complete." }, 400, cors);
  const r = await gh(env, `/repos/${env.INBOX_REPO}/issues/${ref}`);
  if (!r.ok) return json({ ok: false, error: "That suggestion was not found." }, 404, cors);
  const issue = await r.json();
  const stored = keyOf(issue.body);
  if (!stored || !same(stored, key)) return json({ ok: false, error: "That suggestion was not found." }, 404, cors);
  const state = stateOf(issue);
  const old = payloadOf(issue.body);

  if (url.pathname === "/pending" && request.method === "GET") {
    if (!old) return json({ ok: false, error: "The suggestion could not be read." }, 500, cors);
    return json({ ok: true, ref: +ref, state, edited: (issue.body || "").includes("_Edited by the reviewer"), suggestion: publicView(old) }, 200,
      { ...cors, "Cache-Control": "no-store" });
  }
  if (url.pathname !== "/pending/update" || request.method !== "POST") return json({ ok: false, error: "Not found" }, 404, cors);
  if (state !== "waiting" && state !== "needs-info") {
    return json({ ok: false, state, error: state === "approved" ? "The editor has already approved this suggestion, so it can't be changed here. Send a new one for anything else."
      : "This suggestion is closed. Please send a new one." }, 409, cors);
  }
  const raw = await request.text();
  if (raw.length > 120000) return json({ ok: false, error: "That is too long to send in one go." }, 413, cors);
  let body;
  try { body = JSON.parse(raw); } catch { return json({ ok: false, error: "Could not read the form." }, 400, cors); }
  if (body.website) return json({ ok: true, ref: +ref }, 200, cors);
  const p = body.payload;
  if (!p || p.type !== "family" || !old || old.type !== "family") return json({ ok: false, error: "Only family suggestions can be changed here." }, 400, cors);
  // changed from another device, the form had only what the site shows: living people's dates and notes
  // left empty there are kept as they were
  if (body.partial === true) {
    const was = new Map((old.people || []).map((q) => [q.ref, q]));
    for (const q of p.people || []) {
      const o = q && was.get(q.ref);
      if (o && o.living && q.living) for (const k of ["born", "died", "note"]) if (q[k] === undefined && o[k] !== undefined) q[k] = o[k];
    }
  }
  // the sender's own details stay as first sent, apart from what they may add
  p.from ={ ...(old.from || {}), ...(p.from || {}), email: (old.from || {}).email, consent: true };
  const problem = check(p);
  if (problem) return json({ ok: false, error: problem }, 400, cors);
  const fresh = render(p, env, { key, ref });
  let text = issue.body || "";
  const SEP = "\n\n---\n\n";
  const head = text.startsWith("**Attachments**") && text.includes(SEP) ? text.slice(0, text.indexOf(SEP) + SEP.length) : "";
  const u = await gh(env, `/repos/${env.INBOX_REPO}/issues/${ref}`, { method: "PATCH", body: JSON.stringify({ title: fresh.title, body: head + fresh.body }) });
  if (!u.ok) return json({ ok: false, error: "The inbox could not take the change right now. Please try again later." }, 502, cors);
  const was = JSON.stringify(old, null, 2).replace(/`{3,}/g, "``");
  await gh(env, `/repos/${env.INBOX_REPO}/issues/${ref}/comments`, { method: "POST", body: JSON.stringify({
    body: `The sender changed this suggestion on the site. The summary and data above are the new version.\n\n<details><summary>The version before</summary>\n\n\`\`\`\`json\n${was}\n\`\`\`\`\n\n</details>` }) });
  return json({ ok: true, ref: +ref, key, changed: true, state }, 200, cors);
}
