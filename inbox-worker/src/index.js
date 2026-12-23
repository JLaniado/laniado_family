/* ===================================================================
   The Laniado Family: suggestions inbox (Cloudflare Worker).

   POST /submit       a visitor's suggestion -> an issue in the private inbox repository
   POST /upload       one attached file for that issue (signed link from /submit) -> uploads/<issue>/
   POST /finish       after the uploads: list the files that arrived at the top of the issue
   POST /contact      a message from the footer's contact box -> an issue labelled "contact"
   GET  /config       public settings for the website (the Turnstile site key)
   POST /github-hook  GitHub tells us an issue was labelled "approved" -> start the merge
   GET  /pending      a family suggestion, read back with its edit key, to show on the tree as preliminary
   POST /pending/update  the sender's changes to it, until the editor approves it (see family.js)
   GET  /health       for checking the deployment

   Secrets (set by the deploy workflow): INBOX_TOKEN, TURNSTILE_SECRET, TURNSTILE_SITEKEY, HOOK_SECRET
   Vars (wrangler.toml): INBOX_REPO, SITE_REPO, SITE_URL, ALLOWED_ORIGINS
   =================================================================== */

const TYPES = { correction: "Correction", memory: "Memory", line: "New line", document: "Document" };
// attachments: photos and scans sent with any suggestion, stored in the private inbox under uploads/<issue>/
const FILE_TYPES = { "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/gif": "gif",
  "image/heic": "heic", "image/heif": "heif", "image/tiff": "tif", "application/pdf": "pdf" };
const MAX_FILES = 6, MAX_FILE = 10 * 1024 * 1024, MAX_FILES_TOTAL = 25 * 1024 * 1024;
const FIELDS = { en: "Name", he: "Hebrew name", title: "Title", dates: "Dates as shown", born: "Born", died: "Died", desc: "Description" };
const MAX_BODY = 120000;
const UPLOAD_TIME = 30 * 60 * 1000;   // how long the upload links from /submit stay good
const SEP = "\n\n---\n\n";

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";
    const allowed = (env.ALLOWED_ORIGINS || "").split(",").map((s) => s.trim()).filter(Boolean);
    const okOrigin = allowed.includes(origin);
    const cors = okOrigin
      ? { "Access-Control-Allow-Origin": origin, Vary: "Origin", "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
          "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Max-Age": "86400" }
      : {};

    if (request.method === "OPTIONS") return new Response(null, { status: okOrigin ? 204 : 403, headers: cors });
    if (url.pathname === "/health") return json({ ok: true, inbox: env.INBOX_REPO || null }, 200, cors);
    if (url.pathname === "/config" && request.method === "GET") {
      return json({ ok: true, turnstile: env.TURNSTILE_SITEKEY || "" }, 200, { ...cors, "Cache-Control": "public, max-age=300" });
    }
    if (url.pathname === "/github-hook" && request.method === "POST") return githubHook(request, env);
    if (url.pathname === "/contact" && request.method === "POST") return contact(request, env, okOrigin, cors);
    if (url.pathname === "/upload" && request.method === "POST") return upload(request, env, url, okOrigin, cors);
    if (url.pathname === "/finish" && request.method === "POST") return finish(env, url, okOrigin, cors);
    if (url.pathname === "/pending" || url.pathname === "/pending/update") return pendingRoute(request, env, url, okOrigin, cors, { json, gh, check, render });
    if (url.pathname !== "/submit" || request.method !== "POST") return json({ ok: false, error: "Not found" }, 404, cors);
    if (!okOrigin) return json({ ok: false, error: "This inbox only accepts suggestions from the family website." }, 403, cors);

    const raw = await request.text();
    if (raw.length > MAX_BODY) return json({ ok: false, error: "That is too long to send in one go." }, 413, cors);
    let body;
    try { body = JSON.parse(raw); } catch { return json({ ok: false, error: "Could not read the form." }, 400, cors); }

    // quiet traps for robots: a hidden field people never fill in, and a form sent impossibly fast
    if (body.website) return json({ ok: true, ref: 0 }, 200, cors);
    if (typeof body.elapsed === "number" && body.elapsed < 3000) {
      return json({ ok: false, error: "That was very fast. Please check the form and send it again." }, 400, cors);
    }

    if (env.TURNSTILE_SECRET) {
      const ok = await turnstile(env.TURNSTILE_SECRET, body.turnstile, request.headers.get("CF-Connecting-IP"));
      if (!ok) return json({ ok: false, error: "The check that you are not a robot did not pass. Please try again." }, 400, cors);
    }

    const problem = check(body.payload);
    if (problem) return json({ ok: false, error: problem }, 400, cors);
    const files = readFiles(body.files);
    if (typeof files === "string") return json({ ok: false, error: files }, 400, cors);
    if (body.payload.type === "document" && !files.length) {
      return json({ ok: false, error: "Please attach the photo or document." }, 400, cors);
    }

    // a family suggestion gets an edit key: the sender's browser uses it to show the suggestion on the
    // tree as preliminary, and to change it until the editor approves it
    const key = body.payload.type === "family" ? newKey() : "";
    const attached = (b) => (files.length ? `**Attachments** (${files.length}): on their way to \`uploads/\` in this inbox.${SEP}${b}` : b);
    const issue = render(body.payload, env, { key });
    issue.body = attached(issue.body);
    const res = await gh(env, `/repos/${env.INBOX_REPO}/issues`, { method: "POST", body: JSON.stringify(issue) });
    if (!res.ok) {
      console.log("GitHub refused the issue", res.status, await res.text());
      return json({ ok: false, error: "The inbox could not take this right now. Please try again later." }, 502, cors);
    }
    const created = await res.json();
    const extra = key ? { key } : {};
    if (key) {
      // now that it has a number, add the editor's link to the preliminary view
      const linked = render(body.payload, env, { key, ref: created.number });
      await gh(env, `/repos/${env.INBOX_REPO}/issues/${created.number}`, { method: "PATCH", body: JSON.stringify({ body: attached(linked.body) }) });
    }
    if (!files.length) return json({ ok: true, ref: created.number, ...extra }, 200, cors);
    // The files follow one by one, each on its own request (see upload below), so that no request
    // makes the Worker handle more than one file: Cloudflare's free plan gives a request 10 ms of work.
    const exp = Date.now() + UPLOAD_TIME;
    const uploads = [];
    for (let i = 0; i < files.length; i++) {
      const f = files[i];
      uploads.push({ name: f.name, url: "/upload?" + await signQuery(env, "upload", { ref: created.number, i: i + 1, base: f.base, ext: f.ext, size: f.size, exp }) });
    }
    const done = "/finish?" + await signQuery(env, "finish", { ref: created.number, count: files.length, exp });
    return json({ ok: true, ref: created.number, uploads, finish: done, ...extra }, 200, cors);
  },
};

function json(data, status, headers) {
  return new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json; charset=utf-8", ...headers } });
}

function gh(env, path, init = {}) {
  return fetch("https://api.github.com" + path, {
    ...init,
    headers: {
      Authorization: `Bearer ${env.INBOX_TOKEN}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "laniado-family-inbox",
      "Content-Type": "application/json",
      ...(init.headers || {}),
    },
  });
}

async function turnstile(secret, token, ip) {
  if (!token) return false;
  const form = new FormData();
  form.append("secret", secret);
  form.append("response", token);
  if (ip) form.append("remoteip", ip);
  const r = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body: form });
  const out = await r.json().catch(() => ({}));
  return !!out.success;
}

/* ------------------------------------------------------------ checking */

const isStr = (v, max) => typeof v === "string" && v.length <= max;
const optStr = (v, max) => v === undefined || v === null || isStr(v, max);
const ID = /^[a-z0-9][a-z0-9-]{0,80}$/;

function checkPerson(p, where) {
  if (!p || typeof p !== "object") return `${where}: missing`;
  if (!isStr(p.en, 160) || !p.en.trim()) return `${where}: a name is needed`;
  if (!optStr(p.he, 160) || !optStr(p.note, 2000)) return `${where}: too long`;
  for (const k of ["born", "died"]) {
    const d = p[k];
    if (d !== undefined && d !== null && (typeof d !== "object" || !optStr(d.year, 40) || !optStr(d.place, 160))) return `${where}: ${k} is not readable`;
  }
  if (p.spouse !== undefined && p.spouse !== null) {
    if (typeof p.spouse !== "object" || !optStr(p.spouse.en, 160) || !optStr(p.spouse.he, 160)) return `${where}: spouse is not readable`;
  }
  return null;
}

function check(p) {
  if (!p || typeof p !== "object" || p.v !== 1) return "The form is out of date. Please reload the page.";
  if (!TYPES[p.type]) return "Unknown kind of suggestion.";
  const f = p.from || {};
  if (!isStr(f.name, 120) || !f.name.trim()) return "Please tell us your name.";
  if (!isStr(f.email, 200) || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.email)) return "Please give an email address, so the editor can reply.";
  if (!optStr(f.relation, 300) || !optStr(f.source, 2000) || !optStr(p.note, 4000)) return "Some answers are too long.";
  if (f.consent !== true) return "Please tick the box agreeing to how suggestions are reviewed and published.";

  if (p.type === "correction" || p.type === "memory") {
    if (!isStr(p.person, 90) || !ID.test(p.person)) return "Please choose the person this is about.";
  }
  if (p.type === "correction") {
    const ch = p.changes || {};
    if (typeof ch !== "object") return "The changes are not readable.";
    for (const k of Object.keys(ch)) if (!FIELDS[k]) return `Unknown field: ${k}`;
    const rel = p.relations || {};
    let n = Object.keys(ch).length;
    for (const kind of ["parents", "spouses", "children"]) {
      const r = rel[kind];
      if (!r) continue;
      for (const id of r.remove || []) { if (!ID.test(id)) return "A relationship is not readable."; n++; }
      for (const ref of r.add || []) {
        n++;
        if (ref.id) { if (!ID.test(ref.id)) return "A relationship is not readable."; }
        else { const e = checkPerson(ref.new, `New ${kind.slice(0, -1)}`); if (e) return e; }
      }
    }
    if (!n && !(p.note || "").trim()) return "Nothing has been changed yet.";
  }
  if (p.type === "memory") {
    const m = p.memory || {};
    if (!isStr(m.text, 8000) || m.text.trim().length < 10) return "Please write the memory or comment (a sentence or more).";
  }
  if (p.type === "document") {
    const d = p.document || {};
    if (!optStr(p.person, 90) || (p.person && !ID.test(p.person))) return "The person is not readable.";
    if (!isStr(d.text, 8000) || d.text.trim().length < 10) return "Please say what the photo or document is (a sentence or more).";
    if (!optStr(d.title, 200) || !optStr(d.date, 80) || !optStr(d.place, 160)) return "Some answers are too long.";
  }
  if (p.type === "family") {
    const e = checkFamily(p);
    if (e) return e;
  }
  if (p.type === "line") {
    const l = p.line || {};
    if (!optStr(l.anchor, 90) || (l.anchor && !ID.test(l.anchor))) return "The ancestor is not readable.";
    if (!optStr(l.anchorText, 2000)) return "The description of your ancestor is too long.";
    if (!l.anchor && !(l.anchorText || "").trim()) return "Please choose the ancestor your line comes from, or describe them.";
    if (!Array.isArray(l.people) || !l.people.length) return "Please add at least one generation.";
    if (l.people.length > 40) return "That is a lot of generations for one form. Please send it in two parts.";
    for (let i = 0; i < l.people.length; i++) { const e = checkPerson(l.people[i], `Generation ${i + 1}`); if (e) return e; }
  }
  return null;
}

/* ------------------------------------------------------------ the issue */

// visitor text is shown as plain text: no @mentions, no HTML, no breaking out of the data block
const clean = (s) => String(s || "").replace(/@/g, "@​").replace(/</g, "&lt;").replace(/`{3,}/g, "``").replace(/\r/g, "").trim();
const one = (s) => clean(s).replace(/\s*\n\s*/g, " ").replace(/\|/g, "\\|");
const life = (d) => (d && (d.year || d.place) ? [d.year, d.place].filter(Boolean).map(one).join(", ") : "—");
const val = (k, v) => (k === "born" || k === "died" ? life(v) : v ? one(v) : "—");

function personLine(p) {
  const bits = [`**${one(p.en)}**${p.he ? ` (${one(p.he)})` : ""}`];
  const b = life(p.born), d = life(p.died);
  if (b !== "—") bits.push(`b. ${b}`);
  if (d !== "—") bits.push(`d. ${d}`);
  if (p.living) bits.push("living");
  if (p.spouse && p.spouse.en) bits.push(`married ${one(p.spouse.en)}${p.spouse.he ? ` (${one(p.spouse.he)})` : ""}`);
  if (p.note) bits.push(one(p.note));
  return bits.join(" · ");
}

function render(p, env, opts = {}) {
  const site = env.SITE_URL || "";
  const who = (id, name) => `[${one(name || id)}](${site}/family-tree.html#${id}) (\`${id}\`)`;
  const L = [];
  let title;
  const labels = ["suggestion", p.type === "line" ? "new-line" : p.type];

  if (p.type === "correction") {
    title = `Correction: ${one(p.personName || p.person)}`;
    L.push(`### Correction to ${who(p.person, p.personName)}`, "");
    const ch = p.changes || {};
    if (Object.keys(ch).length) {
      L.push("| Field | Now | Suggested |", "|---|---|---|");
      for (const [k, c] of Object.entries(ch)) L.push(`| ${FIELDS[k]} | ${val(k, c.from)} | **${val(k, c.to)}** |`);
      L.push("");
    }
    const rel = p.relations || {};
    const lines = [];
    for (const kind of ["parents", "spouses", "children"]) {
      const r = rel[kind] || {};
      const noun = kind === "children" ? "child" : kind.slice(0, -1);
      for (const ref of r.add || []) lines.push(`- **Add ${noun}:** ${ref.id ? who(ref.id, ref.name) : personLine(ref.new) + " *(new to the tree)*"}`);
      for (const id of r.remove || []) lines.push(`- **Remove ${noun}:** ${who(id, (r.names || {})[id])}`);
    }
    if (lines.length) L.push("**Relationships**", ...lines, "");
  } else if (p.type === "memory") {
    title = `Memory: ${one(p.personName || p.person)}`;
    L.push(`### A memory of ${who(p.person, p.personName)}`, "", ...clean(p.memory.text).split("\n").map((s) => "> " + s), "");
    L.push(p.memory.showName ? "_May be shown with the sender's name._" : "_To be shown as from “a family member.”_", "");
  } else if (p.type === "document") {
    const d = p.document;
    title = `Document: ${one(d.title || (p.person ? p.personName || p.person : "untitled"))}`;
    L.push(p.person ? `### A photo or document about ${who(p.person, p.personName)}` : "### A photo or document", "");
    if (d.title) L.push(`**What it is:** ${one(d.title)}`);
    if (d.date || d.place) L.push(`**When and where:** ${[d.date, d.place].filter(Boolean).map(one).join(", ")}`);
    L.push("", ...clean(d.text).split("\n").map((s) => "> " + s), "");
    L.push(d.publish ? "_The sender agrees it may be shown on the site._" : "_For the editors' reference only: not to be shown on the site._", "");
    L.push("_Documents are added to the site by hand: approving this issue does not change the tree._", "");
  } else if (p.type === "family") {
    const fam = renderFamily(p, env, opts.key, opts.ref);
    title = fam.title;
    labels.splice(0, labels.length, ...fam.labels);
    L.push(...fam.lines);
  } else {
    const l = p.line;
    const n = l.people.length;
    title = `New line: ${n} generation${n === 1 ? "" : "s"} from ${one(l.anchorName || l.anchor || "an ancestor not yet chosen")}`;
    L.push(l.anchor ? `### A line descending from ${who(l.anchor, l.anchorName)}` : "### A line whose ancestor needs finding", "");
    if (!l.anchor) L.push(`**Their description of the ancestor:** ${one(l.anchorText)}`, "", "_Before approving, put that person's tree id in `\"anchor\"` in the data below._", "");
    l.people.forEach((q, i) => L.push(`${i + 1}. ${personLine(q)}`));
    L.push("");
  }

  const f = p.from;
  if (f.source) L.push(`**Source:** ${one(f.source)}`);
  if (p.note) L.push(`**Note:** ${one(p.note)}`);
  L.push(`**From:** ${one(f.name)} · ${one(f.email)}${f.relation ? ` · ${one(f.relation)}` : ""}`, "");
  L.push("---", "**To publish:** check the data below (edit this issue to change it), then add the label `approved`.",
    "**To ask for more:** add `needs-info` and reply by email. **To decline:** add `rejected` and close.", "");
  const data = JSON.stringify(p, null, 2).replace(/`{3,}/g, "``");
  L.push("<details><summary>Data for the merge</summary>", "", "````json", data, "````", "", "</details>");
  if (opts.key) L.push("", keyMark(opts.key));
  return { title: title.slice(0, 200), body: L.join("\n"), labels };
}

/* ------------------------------------------------------- family suggestions (family.js) */

import { checkFamily, renderFamily, pendingRoute, newKey, keyMark } from "./family.js";
TYPES.family = "Family";

/* ------------------------------------------------------- approval hook */

// GitHub calls this when an inbox issue changes. The call must carry GitHub's signature (made with
// HOOK_SECRET, which the deploy workflow shares with the webhook), and even then we look the issue
// up ourselves: only if it really is open and labelled "approved" do we start the merge run.
async function githubHook(request, env) {
  const raw = await request.text();
  if (env.HOOK_SECRET && !(await signed(env.HOOK_SECRET, raw, request.headers.get("X-Hub-Signature-256")))) {
    return json({ ok: false, error: "Bad signature" }, 401, {});
  }
  const event = request.headers.get("X-GitHub-Event");
  if (event === "ping") return json({ ok: true }, 200, {});
  let body;
  try { body = JSON.parse(raw); } catch { return json({ ok: false }, 400, {}); }
  if (event !== "issues" || body.action !== "labeled" || (body.label || {}).name !== "approved") return json({ ok: true, skipped: true }, 200, {});
  const num = body.issue && body.issue.number;
  if (!Number.isInteger(num)) return json({ ok: false }, 400, {});
  const r = await gh(env, `/repos/${env.INBOX_REPO}/issues/${num}`);
  if (!r.ok) return json({ ok: false }, 502, {});
  const issue = await r.json();
  const approved = issue.state === "open" && (issue.labels || []).some((l) => l.name === "approved");
  if (!approved) return json({ ok: true, skipped: true }, 200, {});
  const d = await gh(env, `/repos/${env.SITE_REPO}/actions/workflows/inbox-merge.yml/dispatches`, {
    method: "POST", body: JSON.stringify({ ref: "main" }),
  });
  return json({ ok: d.ok, started: d.ok }, d.ok ? 200 : 502, {});
}

async function signed(secret, raw, header) {
  if (!header || !header.startsWith("sha256=")) return false;
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", enc.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const mac = new Uint8Array(await crypto.subtle.sign("HMAC", key, enc.encode(raw)));
  const want = [...mac].map((b) => b.toString(16).padStart(2, "0")).join("");
  const got = header.slice(7);
  if (got.length !== want.length) return false;
  let diff = 0;
  for (let i = 0; i < want.length; i++) diff |= want.charCodeAt(i) ^ got.charCodeAt(i);
  return diff === 0;
}

export { check, render };

/* A message from the contact box in the site footer. It becomes an issue in the private inbox,
   labelled "contact", so it reaches everyone who watches that repository by GitHub's own email,
   and neither the sender's address nor the editors' addresses are ever shown on the public site. */
async function contact(request, env, okOrigin, cors) {
  if (!okOrigin) return json({ ok: false, error: "Messages are only accepted from the family website." }, 403, cors);
  const raw = await request.text();
  if (raw.length > 20000) return json({ ok: false, error: "That message is too long." }, 413, cors);
  let b;
  try { b = JSON.parse(raw); } catch { return json({ ok: false, error: "Could not read the form." }, 400, cors); }
  if (b.website) return json({ ok: true, ref: 0 }, 200, cors);
  if (typeof b.elapsed === "number" && b.elapsed < 3000) {
    return json({ ok: false, error: "That was very fast. Please check the form and send it again." }, 400, cors);
  }
  if (env.TURNSTILE_SECRET) {
    const ok = await turnstile(env.TURNSTILE_SECRET, b.turnstile, request.headers.get("CF-Connecting-IP"));
    if (!ok) return json({ ok: false, error: "The check that you are not a robot did not pass. Please try again." }, 400, cors);
  }
  const name = String(b.name || "").trim(), email = String(b.email || "").trim(), msg = String(b.message || "").trim();
  if (!name || name.length > 200) return json({ ok: false, error: "Please give your name." }, 400, cors);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || email.length > 254) {
    return json({ ok: false, error: "Please give an email address we can reply to." }, 400, cors);
  }
  if (msg.length < 2 || msg.length > 10000) return json({ ok: false, error: "Please write a message." }, 400, cors);
  const quote = (t) => t.split("\n").map((l) => "> " + l).join("\n");
  const issue = {
    title: `Contact: ${name.slice(0, 80)}`,
    labels: ["contact"],
    body: `**From:** ${name}\n**Reply to:** ${email}\n**Page:** ${String(b.page || "").slice(0, 300)}\n\n${quote(msg)}\n`,
  };
  const res = await gh(env, `/repos/${env.INBOX_REPO}/issues`, { method: "POST", body: JSON.stringify(issue) });
  if (!res.ok) {
    console.log("GitHub refused the contact message", res.status, await res.text());
    return json({ ok: false, error: "The message could not be sent right now. Please try again later." }, 502, cors);
  }
  return json({ ok: true }, 200, cors);
}

/* ------------------------------------------------------- attachments */

// the form sends each file's name, type and size first; the files themselves come to /upload
function readFiles(list) {
  if (list === undefined || list === null) return [];
  if (!Array.isArray(list)) return "The attachments could not be read.";
  if (list.length > MAX_FILES) return `Please send at most ${MAX_FILES} files at a time.`;
  const out = [];
  let total = 0;
  for (const f of list) {
    if (!f || typeof f !== "object" || !isStr(f.name, 200) || !Number.isInteger(f.size) || f.size < 1) return "An attachment could not be read.";
    const ext = FILE_TYPES[f.type];
    if (!ext) return `“${f.name}” is not a photo or PDF. Please send JPG, PNG, HEIC, TIFF, WebP or PDF files.`;
    if (f.size > MAX_FILE) return `“${f.name}” is larger than 10 MB. Please send a smaller copy.`;
    total += f.size;
    if (total > MAX_FILES_TOTAL) return "The attachments add up to more than 25 MB. Please send them in two parts.";
    const base = f.name.replace(/\.[^.]*$/, "").normalize("NFKD").replace(/[^A-Za-z0-9-]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 60) || "file";
    out.push({ name: f.name, size: f.size, ext, base });
  }
  return out;
}

// One file, as base64 text, for an issue that /submit just made. The link is signed, so it only takes
// the file /submit agreed to (its issue, number, name, type and size) and only for half an hour.
// The text is passed to GitHub as it came, wrapped in the JSON GitHub wants without being read or copied
// here: decoding or checking 10 MB in the Worker would take far more than the free plan's 10 ms.
// GitHub checks that it is base64. The fields after the content are written last, so they hold
// even if someone sends text that tries to add its own.
async function upload(request, env, url, okOrigin, cors) {
  if (!okOrigin) return json({ ok: false, error: "This inbox only accepts files from the family website." }, 403, cors);
  const q = await readSigned(env, "upload", url, ["ref", "i", "base", "ext", "size", "exp"]);
  if (!q) return json({ ok: false, error: "This upload link is not valid any more. Please send the form again." }, 403, cors);
  if (!/^\d+$/.test(q.ref) || !/^[1-9]$/.test(q.i) || !/^[A-Za-z0-9-]{1,60}$/.test(q.base) || !Object.values(FILE_TYPES).includes(q.ext)) {
    return json({ ok: false, error: "This upload link is not valid." }, 400, cors);
  }
  const want = Math.ceil(+q.size / 3) * 4;
  const said = request.headers.get("Content-Length");
  if (said !== null && +said !== want) return json({ ok: false, error: "The file did not arrive whole. Please try again." }, 400, cors);
  const data = await request.arrayBuffer();
  if (data.byteLength !== want) return json({ ok: false, error: "The file did not arrive whole. Please try again." }, 400, cors);
  const path = `uploads/${q.ref}/${q.i}-${q.base}.${q.ext}`;
  const body = new Blob([`{"content":"`, data, `","message":"Attachment for #${q.ref}","branch":"main"}`]);
  const res = await gh(env, `/repos/${env.INBOX_REPO}/contents/${path}`, { method: "PUT", body });
  if (!res.ok) {
    console.log("could not store", path, res.status, await res.text());
    return json({ ok: false, error: "The inbox could not keep this file." }, 502, cors);
  }
  return json({ ok: true }, 200, cors);
}

// After the uploads, list what arrived (from the folder itself) at the top of the issue.
async function finish(env, url, okOrigin, cors) {
  if (!okOrigin) return json({ ok: false }, 403, cors);
  const q = await readSigned(env, "finish", url, ["ref", "count", "exp"]);
  if (!q || !/^\d+$/.test(q.ref) || !/^[1-9]$/.test(q.count)) return json({ ok: false }, 403, cors);
  const n = +q.count;
  const dir = await gh(env, `/repos/${env.INBOX_REPO}/contents/uploads/${q.ref}`);
  const listed = dir.ok ? await dir.json() : [];
  const got = (Array.isArray(listed) ? listed : []).filter((f) => f.type === "file")
    .sort((a, b) => parseInt(a.name, 10) - parseInt(b.name, 10));
  const lines = got.map((f) => {
    const link = `https://github.com/${env.INBOX_REPO}/blob/main/${f.path}`;
    return `- [${one(f.name)}](${link}) (${Math.round(f.size / 1024)} KB)` + (/\.(jpg|png|webp|gif)$/.test(f.name) ? `\n\n  <img src="${link}?raw=true" width="420">` : "");
  });
  if (got.length < n) lines.push(`- **${n - got.length} of the ${n} files did not arrive.** The sender was told and asked to send them again.`);
  const is = await gh(env, `/repos/${env.INBOX_REPO}/issues/${q.ref}`);
  if (!is.ok) return json({ ok: false }, 502, cors);
  let text = (await is.json()).body || "";
  if (text.startsWith("**Attachments**") && text.includes(SEP)) text = text.slice(text.indexOf(SEP) + SEP.length);
  const head = `**Attachments** (${got.length} of ${n}), kept in this private inbox under \`uploads/${q.ref}/\`:\n\n${lines.join("\n")}`;
  const p = await gh(env, `/repos/${env.INBOX_REPO}/issues/${q.ref}`, { method: "PATCH", body: JSON.stringify({ body: head + SEP + text }) });
  return json({ ok: p.ok, files: got.length }, p.ok ? 200 : 502, cors);
}

// signed links: the HMAC key comes from the inbox token, which only the Worker holds
async function mac(env, text) {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", enc.encode("uploads:" + (env.INBOX_TOKEN || "")), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return [...new Uint8Array(await crypto.subtle.sign("HMAC", key, enc.encode(text)))].map((b) => b.toString(16).padStart(2, "0")).join("");
}
async function signQuery(env, kind, fields) {
  const q = new URLSearchParams();
  for (const [k, v] of Object.entries(fields)) q.set(k, String(v));
  q.set("sig", await mac(env, kind + "?" + q.toString()));
  return q.toString();
}
async function readSigned(env, kind, url, keys) {
  const q = new URLSearchParams();
  for (const k of keys) {
    const v = url.searchParams.get(k);
    if (v === null) return null;
    q.set(k, v);
  }
  const want = await mac(env, kind + "?" + q.toString());
  const sig = url.searchParams.get("sig") || "";
  let diff = sig.length ^ want.length;
  for (let i = 0; i < want.length; i++) diff |= want.charCodeAt(i) ^ (sig.charCodeAt(i) || 0);
  if (diff || !(+q.get("exp") > Date.now())) return null;
  return Object.fromEntries(q);
}
