/* ===================================================================
   The family archive: books, photos and documents sent for the archive.

   POST /archive/start   the form (what it is, who sent it, the list of files) -> an inbox issue labelled
                         "archive", and a signed link for each file
   PUT  /archive/put     one file of up to 50 MB, streamed straight into the incoming bucket
   POST/PUT /archive/mpu a larger file (up to 500 MB) in 50 MB parts: action=create, part, complete, abort
   POST /archive/finish  after the files: list what arrived on the issue and label it "archive-received",
                         which starts the review (in the private inbox repository)

   The files go to a private R2 bucket (binding INCOMING, bucket laniado-archive-incoming) under
   incoming/<issue>/. Nothing here is public: the review decides what is copied to the public archive.
   If the deploy could not attach the bucket (R2 not turned on yet), INCOMING is missing and these
   routes answer that the archive is not open yet; the rest of the inbox works as before.

   The Worker never reads the files themselves: it hands the request's stream to R2, so a 500 MB book
   costs it no more work than a postcard (the free plan gives a request 10 ms of work).
   =================================================================== */

import { json, gh, turnstile, isStr, optStr, ID, clean, one, signQuery, readSigned, checkFrom, SEP } from "./common.js";

// what the archive takes, by file extension (browsers often send no type for HEIC, Word or TIFF files)
export const ARCHIVE_EXT = { jpg: "image/jpeg", jpeg: "image/jpeg", png: "image/png", webp: "image/webp", gif: "image/gif",
  heic: "image/heic", heif: "image/heif", tif: "image/tiff", tiff: "image/tiff", pdf: "application/pdf",
  doc: "application/msword", docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  odt: "application/vnd.oasis.opendocument.text", rtf: "application/rtf", txt: "text/plain" };
const SAME = { jpeg: "jpg", tiff: "tif" };
export const KINDS = { book: "Book", photo: "Photo", document: "Document", letter: "Letter", research: "Research or tree", other: "Other" };
const RIGHTS = { family: "Made by the family or belongs to it", published: "A published book or someone else's work", unsure: "Not sure" };
export const ARCHIVE_MAX_FILES = 20;
export const ARCHIVE_MAX_FILE = 500 * 1024 * 1024;
export const ARCHIVE_MAX_TOTAL = 2 * 1024 * 1024 * 1024;
export const PART = 50 * 1024 * 1024;           // files above this go in parts (a request may carry 100 MB)
const ARCHIVE_TIME = 12 * 60 * 60 * 1000;       // upload links stay good for 12 hours: books on slow connections
const MAX_FORM = 60000;
const MB = (n) => (n >= 1024 * 1024 ? `${(n / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1024))} KB`);

export async function archiveRoute(request, env, url, okOrigin, cors) {
  if (!okOrigin) return json({ ok: false, error: "The archive only accepts files from the family website." }, 403, cors);
  if (!env.INCOMING) return json({ ok: false, error: "The family archive is not open for uploads yet. Please try again soon." }, 503, cors);
  const m = request.method;
  if (url.pathname === "/archive/start" && m === "POST") return start(request, env, cors);
  if (url.pathname === "/archive/put" && m === "PUT") return putOne(request, env, url, cors);
  if (url.pathname === "/archive/mpu" && (m === "POST" || m === "PUT")) return multipart(request, env, url, cors);
  if (url.pathname === "/archive/finish" && m === "POST") return finish(env, url, cors);
  return json({ ok: false, error: "Not found" }, 404, cors);
}

/* ------------------------------------------------------------ the form */

export function checkArchive(p) {
  if (!p || typeof p !== "object" || p.v !== 1 || p.type !== "archive") return "The form is out of date. Please reload the page.";
  const who = checkFrom(p);
  if (who) return who;
  const a = p.archive || {};
  if (!KINDS[a.kind]) return "Please choose what kind of item this is.";
  if (!isStr(a.text, 8000) || a.text.trim().length < 10) return "Please say what it is (a sentence or more).";
  if (!optStr(a.title, 200) || !optStr(a.date, 80) || !optStr(a.place, 160) || !optStr(a.language, 80) || !optStr(a.peopleText, 1000)) {
    return "Some answers are too long.";
  }
  if (a.rights !== undefined && a.rights !== null && !RIGHTS[a.rights]) return "Please choose who the item belongs to.";
  if (a.people !== undefined && a.people !== null) {
    if (!Array.isArray(a.people) || a.people.length > 30) return "Please choose at most 30 people.";
    for (const q of a.people) if (!q || !ID.test(q.id || "") || !optStr(q.name, 160)) return "A person is not readable.";
  }
  if (typeof a.publish !== "boolean") return "Please say whether it may be shown in the archive.";
  return null;
}

export function readArchiveFiles(list) {
  if (!Array.isArray(list) || !list.length) return "Please choose the files to send.";
  if (list.length > ARCHIVE_MAX_FILES) return `Please send at most ${ARCHIVE_MAX_FILES} files at a time.`;
  const out = [];
  let total = 0;
  for (const f of list) {
    if (!f || typeof f !== "object" || !isStr(f.name, 200) || !Number.isInteger(f.size) || f.size < 1) return "A file could not be read.";
    const m = /\.([A-Za-z0-9]{1,5})$/.exec(f.name);
    const ext = m && m[1].toLowerCase();
    if (!ext || !ARCHIVE_EXT[ext]) return `“${f.name}” is not a kind of file the archive takes. Please send PDF, Word, text, JPG, PNG, HEIC, TIFF or WebP files.`;
    if (f.size > ARCHIVE_MAX_FILE) return `“${f.name}” is larger than 500 MB. Please write to us and we will find another way.`;
    total += f.size;
    if (total > ARCHIVE_MAX_TOTAL) return "The files add up to more than 2 GB. Please send them in two parts.";
    const base = f.name.replace(/\.[^.]*$/, "").normalize("NFKD").replace(/[^A-Za-z0-9-]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 60) || "file";
    out.push({ name: f.name, size: f.size, ext: SAME[ext] || ext, base });
  }
  return out;
}

export function renderArchive(p, files, env) {
  const a = p.archive;
  const site = env.SITE_URL || "";
  const L = [];
  const what = one(a.title) || KINDS[a.kind];
  L.push(`### For the archive: ${what}`, "");
  L.push(`**Kind:** ${KINDS[a.kind]}`);
  if (a.date || a.place) L.push(`**When and where:** ${[a.date, a.place].filter(Boolean).map(one).join(", ")}`);
  if (a.language) L.push(`**Language:** ${one(a.language)}`);
  const people = (a.people || []).map((q) => `[${one(q.name || q.id)}](${site}/family-tree.html#${q.id}) (\`${q.id}\`)`);
  if (people.length) L.push(`**People:** ${people.join(", ")}`);
  if (a.peopleText) L.push(`**Also mentioned:** ${one(a.peopleText)}`);
  if (a.rights) L.push(`**Belongs to:** ${RIGHTS[a.rights]}`);
  L.push("", ...clean(a.text).split("\n").map((s) => "> " + s), "");
  L.push(a.publish ? "_The sender agrees it may be shown in the family archive._" : "_For the editors only: not to be shown in the archive._", "");
  const f = p.from;
  if (f.source) L.push(`**Source:** ${one(f.source)}`);
  if (p.note) L.push(`**Note:** ${one(p.note)}`);
  L.push(`**From:** ${one(f.name)} · ${one(f.email)}${f.relation ? ` · ${one(f.relation)}` : ""}`, "");
  L.push("---", "The review checks the files once they arrive and writes what it found here.", "");
  const data = JSON.stringify({ ...p, files: files.map((x) => ({ name: x.name, size: x.size })) }, null, 2).replace(/`{3,}/g, "``");
  L.push("<details><summary>Data for the review</summary>", "", "````json", data, "````", "", "</details>");
  const n = files.length;
  return {
    title: `Archive: ${what} (${n} file${n === 1 ? "" : "s"})`.slice(0, 200),
    body: `**Files** (${n}): on their way to the private incoming store.${SEP}${L.join("\n")}`,
    labels: ["archive"],
  };
}

async function start(request, env, cors) {
  const raw = await request.text();
  if (raw.length > MAX_FORM) return json({ ok: false, error: "That is too long to send in one go." }, 413, cors);
  let body;
  try { body = JSON.parse(raw); } catch { return json({ ok: false, error: "Could not read the form." }, 400, cors); }
  if (body.website) return json({ ok: true, ref: 0, uploads: [] }, 200, cors);
  if (typeof body.elapsed === "number" && body.elapsed < 3000) {
    return json({ ok: false, error: "That was very fast. Please check the form and send it again." }, 400, cors);
  }
  if (env.TURNSTILE_SECRET) {
    const ok = await turnstile(env.TURNSTILE_SECRET, body.turnstile, request.headers.get("CF-Connecting-IP"));
    if (!ok) return json({ ok: false, error: "The check that you are not a robot did not pass. Please try again." }, 400, cors);
  }
  const problem = checkArchive(body.payload);
  if (problem) return json({ ok: false, error: problem }, 400, cors);
  const files = readArchiveFiles(body.files);
  if (typeof files === "string") return json({ ok: false, error: files }, 400, cors);

  const issue = renderArchive(body.payload, files, env);
  const res = await gh(env, `/repos/${env.INBOX_REPO}/issues`, { method: "POST", body: JSON.stringify(issue) });
  if (!res.ok) {
    console.log("GitHub refused the archive issue", res.status, await res.text());
    return json({ ok: false, error: "The archive could not take this right now. Please try again later." }, 502, cors);
  }
  const ref = (await res.json()).number;
  const exp = Date.now() + ARCHIVE_TIME;
  const uploads = [];
  for (let i = 0; i < files.length; i++) {
    const f = files[i];
    const fields = { ref, i: i + 1, base: f.base, ext: f.ext, size: f.size, exp };
    if (f.size <= PART) uploads.push({ name: f.name, put: "/archive/put?" + await signQuery(env, "archive-put", fields) });
    else uploads.push({ name: f.name, part: PART, mpu: "/archive/mpu?" + await signQuery(env, "archive-mpu", fields) });
  }
  const done = "/archive/finish?" + await signQuery(env, "archive-finish", { ref, count: files.length, exp });
  return json({ ok: true, ref, uploads, finish: done }, 200, cors);
}

/* ------------------------------------------------------------ the files */

const FILE_KEYS = ["ref", "i", "base", "ext", "size", "exp"];
async function fileLink(env, kind, url) {
  const q = await readSigned(env, kind, url, FILE_KEYS);
  if (!q) return null;
  if (!/^\d+$/.test(q.ref) || !/^\d{1,2}$/.test(q.i) || +q.i < 1 || +q.i > ARCHIVE_MAX_FILES || !/^[A-Za-z0-9-]{1,60}$/.test(q.base)
    || !ARCHIVE_EXT[q.ext] || SAME[q.ext] || !/^\d+$/.test(q.size) || +q.size < 1 || +q.size > ARCHIVE_MAX_FILE) return null;
  return { ...q, size: +q.size, key: `incoming/${q.ref}/${q.i}-${q.base}.${q.ext}`, type: ARCHIVE_EXT[q.ext] };
}
const meta = (q) => ({ httpMetadata: { contentType: q.type }, customMetadata: { issue: q.ref } });
const length = (request) => {
  const n = request.headers.get("Content-Length");
  return n !== null && /^\d+$/.test(n) ? +n : null;
};
const badLink = (cors) => json({ ok: false, error: "This upload link is not valid any more. Please send the form again." }, 403, cors);
const notWhole = (cors) => json({ ok: false, error: "The file did not arrive whole. Please try again." }, 400, cors);

// a file of up to 50 MB, in one request
async function putOne(request, env, url, cors) {
  const q = await fileLink(env, "archive-put", url);
  if (!q || q.size > PART) return badLink(cors);
  if (length(request) !== q.size || !request.body) return notWhole(cors);
  try {
    const obj = await env.INCOMING.put(q.key, request.body, meta(q));
    if (!obj || obj.size !== q.size) { await env.INCOMING.delete(q.key); return notWhole(cors); }
  } catch (e) {
    console.log("could not store", q.key, String(e));
    return json({ ok: false, error: "The archive could not keep this file. Please try again." }, 502, cors);
  }
  return json({ ok: true }, 200, cors);
}

// a larger file, in parts of 50 MB (the last one smaller): create, then each part, then complete
async function multipart(request, env, url, cors) {
  const q = await fileLink(env, "archive-mpu", url);
  if (!q || q.size <= PART) return badLink(cors);
  const action = url.searchParams.get("action");
  const parts = Math.ceil(q.size / PART);
  try {
    if (action === "create" && request.method === "POST") {
      const up = await env.INCOMING.createMultipartUpload(q.key, meta(q));
      return json({ ok: true, upload: up.uploadId, parts }, 200, cors);
    }
    const id = url.searchParams.get("upload") || "";
    if (!id || id.length > 1024) return json({ ok: false, error: "The upload was not started." }, 400, cors);
    const up = env.INCOMING.resumeMultipartUpload(q.key, id);
    if (action === "part" && request.method === "PUT") {
      const n = Number(url.searchParams.get("part"));
      if (!Number.isInteger(n) || n < 1 || n > parts) return json({ ok: false, error: "That part is not part of this file." }, 400, cors);
      const want = n < parts ? PART : q.size - PART * (parts - 1);
      if (length(request) !== want || !request.body) return notWhole(cors);
      const done = await up.uploadPart(n, request.body);
      return json({ ok: true, part: done.partNumber, etag: done.etag }, 200, cors);
    }
    if (action === "complete" && request.method === "POST") {
      const b = await request.json().catch(() => null);
      const list = b && Array.isArray(b.parts) ? b.parts : null;
      if (!list || list.length !== parts || list.some((p, k) => !p || p.partNumber !== k + 1 || !isStr(p.etag, 200))) {
        return json({ ok: false, error: "Some parts of the file are missing. Please try again." }, 400, cors);
      }
      const obj = await up.complete(list.map((p) => ({ partNumber: p.partNumber, etag: p.etag })));
      if (!obj || obj.size !== q.size) { await env.INCOMING.delete(q.key); return notWhole(cors); }
      return json({ ok: true }, 200, cors);
    }
    if (action === "abort" && request.method === "POST") {
      await up.abort();
      return json({ ok: true }, 200, cors);
    }
  } catch (e) {
    console.log("multipart", action, q.key, String(e));
    return json({ ok: false, error: "The archive could not keep this file. Please try again." }, 502, cors);
  }
  return json({ ok: false, error: "Not found" }, 404, cors);
}

// After the files: list what arrived (from the bucket itself) at the top of the issue, then label it
// "archive-received" so the review starts. If nothing arrived, the issue says so and is not reviewed.
async function finish(env, url, cors) {
  const q = await readSigned(env, "archive-finish", url, ["ref", "count", "exp"]);
  if (!q || !/^\d+$/.test(q.ref) || !/^\d{1,2}$/.test(q.count) || +q.count < 1 || +q.count > ARCHIVE_MAX_FILES) return badLink(cors);
  const n = +q.count;
  const listed = await env.INCOMING.list({ prefix: `incoming/${q.ref}/`, limit: 100 });
  const got = (listed.objects || []).sort((a, b) => parseInt(a.key.split("/")[2], 10) - parseInt(b.key.split("/")[2], 10));
  const lines = got.map((o) => `- \`${o.key.split("/").pop()}\` (${MB(o.size)})`);
  if (got.length < n) lines.push(`- **${n - got.length} of the ${n} files did not arrive.** The sender was told and asked to send them again.`);
  const is = await gh(env, `/repos/${env.INBOX_REPO}/issues/${q.ref}`);
  if (!is.ok) return json({ ok: false }, 502, cors);
  let text = (await is.json()).body || "";
  if (text.startsWith("**Files**") && text.includes(SEP)) text = text.slice(text.indexOf(SEP) + SEP.length);
  const head = `**Files** (${got.length} of ${n}), kept in the private incoming store under \`incoming/${q.ref}/\`:\n\n${lines.join("\n")}`;
  const p = await gh(env, `/repos/${env.INBOX_REPO}/issues/${q.ref}`, { method: "PATCH", body: JSON.stringify({ body: head + SEP + text }) });
  if (!p.ok) return json({ ok: false }, 502, cors);
  if (got.length) {
    const l = await gh(env, `/repos/${env.INBOX_REPO}/issues/${q.ref}/labels`, { method: "POST", body: JSON.stringify({ labels: ["archive-received"] }) });
    if (!l.ok) console.log("could not label", q.ref, l.status);
  }
  return json({ ok: true, files: got.length }, 200, cors);
}
