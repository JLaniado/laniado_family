// Local test of the inbox worker: GitHub and Turnstile are mocked, nothing leaves this machine.
// Usage: node inbox-worker/test/run.mjs [out.json]  (writes the issues it would have filed)
import assert from "node:assert/strict";
import { writeFileSync } from "node:fs";
import worker from "../src/index.js";

const filed = [];
let dispatched = 0;
const stored = [], patched = [];
globalThis.fetch = async (url, init = {}) => {
  url = String(url);
  if (url.includes("turnstile")) return new Response(JSON.stringify({ success: true }));
  if (url.endsWith("/issues") && init.method === "POST") {
    const issue = JSON.parse(init.body);
    assert.match(init.headers.Authorization, /^Bearer test-token$/);
    const n = 100 + filed.length;
    filed.push({ number: n, title: issue.title, body: issue.body, labels: issue.labels, created_at: "2026-12-08T10:00:00Z" });
    return new Response(JSON.stringify({ number: n }), { status: 201 });
  }
  if (url.includes("/contents/uploads/") && init.method === "PUT") {
    const sent = JSON.parse(await init.body.text());   // the Worker hands GitHub a Blob it never read
    const path = url.split("/contents/")[1];
    stored.push({ path, content: sent.content, branch: sent.branch, message: sent.message });
    return new Response("{}", { status: 201 });
  }
  if (/\/contents\/uploads\/\d+$/.test(url)) return new Response(JSON.stringify(stored.map((f) => ({ type: "file",
    name: f.path.split("/").pop(), path: f.path, size: f.content.length }))));
  if (/\/issues\/\d+$/.test(url) && init.method === "PATCH") { patched.push(JSON.parse(init.body).body); return new Response("{}"); }
  if (/\/issues\/103$/.test(url)) return new Response(JSON.stringify({ body: filed[3].body }));
  if (/\/issues\/\d+$/.test(url)) return new Response(JSON.stringify({ state: "open", labels: [{ name: "approved" }] }));
  if (url.includes("/dispatches")) { dispatched++; return new Response(null, { status: 204 }); }
  throw new Error("unexpected fetch " + url);
};

const env = { INBOX_TOKEN: "test-token", INBOX_REPO: "JLaniado/laniado_family-inbox", SITE_REPO: "JLaniado/laniado_family",
  SITE_URL: "https://jlaniado.github.io/laniado_family", ALLOWED_ORIGINS: "https://jlaniado.github.io", TURNSTILE_SECRET: "x" };
const ORIGIN = "https://jlaniado.github.io";
const from = { name: "Ana Laniado", email: "ana@example.com", relation: "his granddaughter", source: "my grandmother's papers", consent: true };
const post = (payload, extra = {}, origin = ORIGIN) => worker.fetch(new Request("https://inbox.test/submit", {
  method: "POST", headers: { Origin: origin, "Content-Type": "application/json" },
  body: JSON.stringify({ payload, turnstile: "tok", website: "", elapsed: 9000, ...extra }) }), env);

// a correction: a date, a new spouse, a new child
let r = await post({ v: 1, type: "correction", person: "y3", personName: "Jacobo Laniado",
  changes: { born: { from: null, to: { year: "1903", place: "Jerusalem" } } },
  relations: { spouses: { add: [{ new: { en: "Maria Azrak", born: { year: "1910" }, died: { year: "1990", place: "Mexico City" } } }] },
               children: { add: [{ new: { en: "Alberto Laniado", born: { year: "1938", place: "Mexico City" }, living: true } }] } },
  from });
assert.equal(r.status, 200, await r.clone().text());
assert.equal((await r.json()).ok, true);

// a memory, with an @mention and a code fence to make sure they are neutralised
r = await post({ v: 1, type: "memory", person: "dovid-zion", personName: "Dovid Zion Laniado",
  memory: { text: "He kept the books bound in leather. @someone ```json {}``` <b>bold</b>", showName: true }, from });
assert.equal(r.status, 200);

// a line of three generations under Isaac, son of Jacobo
r = await post({ v: 1, type: "line", line: { anchor: "y3-1", anchorName: "Isaac", people: [
  { en: "Jacobo Laniado", born: { year: "1932", place: "Mexico City" }, died: { year: "2001" }, spouse: { en: "Sara Cohen" } },
  { en: "Isaac Laniado", born: { year: "1960", place: "Mexico City" } },
  { en: "Daniel Laniado", born: { year: "1992", place: "Miami" } }] }, from });
assert.equal(r.status, 200);

// a photo with a document type, about a person, with two attachments: the form sends their names and
// sizes, gets a signed link for each, sends each file on its own, then asks for the list on the issue
const png = Buffer.from("89504e470d0a1a0a", "hex").toString("base64");
const pdf = Buffer.from("%PDF-1.4 a small letter").toString("base64");
r = await post({ v: 1, type: "document", person: "meir-hasofer", personName: "Meir Laniado",
  document: { title: "Wedding photograph", date: "c. 1900", place: "Jerusalem", text: "Rabbi Meir with his sons, from my aunt's album.", publish: true }, from },
  { files: [{ name: "Wedding photo.png", type: "image/png", size: 8 }, { name: "letter.pdf", type: "application/pdf", size: 23 }] });
assert.equal(r.status, 200, await r.clone().text());
const sub = await r.json();
assert.equal(sub.uploads.length, 2);
assert.match(filed[3].body, /^\*\*Attachments\*\* \(2\): on their way/);
const send = (path, body, origin = ORIGIN) => worker.fetch(new Request("https://inbox.test" + path, {
  method: "POST", headers: { Origin: origin, "Content-Type": "text/plain" }, body }), env);
r = await send(sub.uploads[0].url, png);
assert.equal(r.status, 200, await r.clone().text());
r = await send(sub.uploads[1].url, png);
assert.equal(r.status, 400, "a file of another size than agreed is refused");
r = await send(sub.uploads[1].url.replace("ext=pdf", "ext=png"), pdf);
assert.equal(r.status, 403, "a changed link is refused");
r = await send(sub.uploads[1].url, pdf, "https://evil.example");
assert.equal(r.status, 403, "uploads come only from the site");
r = await send(sub.uploads[1].url, pdf);
assert.equal(r.status, 200);
assert.deepEqual(stored.map((f) => f.path), ["uploads/103/1-Wedding-photo.png", "uploads/103/2-letter.pdf"]);
assert.equal(stored[1].content, pdf, "the file reaches GitHub exactly as sent");
// text that tries to add its own fields cannot move the file to another branch
const sneaky = (pdf.slice(0, 17) + '","branch":"x').padEnd(pdf.length, "A");
r = await send(sub.uploads[1].url, sneaky);
assert.equal(stored[2].branch, "main");
stored.pop();
r = await send(sub.finish, "");
assert.equal(r.status, 200, await r.clone().text());
assert.match(patched[0], /^\*\*Attachments\*\* \(2 of 2\)/);
assert.match(patched[0], /<img src="[^"]+1-Wedding-photo\.png\?raw=true"/);
assert.ok(!patched[0].includes("on their way"), "the placeholder line is replaced");
assert.ok(patched[0].includes("Rabbi Meir with his sons"), "the suggestion itself is kept");
const expired = new URL("https://inbox.test" + sub.finish);
expired.searchParams.set("exp", "1");
r = await send(expired.pathname + expired.search, "");
assert.equal(r.status, 403, "an expired or altered link is refused");
// a document with no file, and a file of the wrong kind
r = await post({ v: 1, type: "document", document: { text: "A photo I forgot to attach." }, from });
assert.equal(r.status, 400);
r = await post({ v: 1, type: "memory", person: "dovid-zion", memory: { text: "A long enough memory" }, from },
  { files: [{ name: "run.exe", type: "application/x-msdownload", size: 8 }] });
assert.equal(r.status, 400);
r = await post({ v: 1, type: "memory", person: "dovid-zion", memory: { text: "A long enough memory" }, from },
  { files: [{ name: "huge.pdf", type: "application/pdf", size: 11 * 1024 * 1024 }] });
assert.equal(r.status, 400);

// refusals
r = await post({ v: 1, type: "memory", person: "dovid-zion", memory: { text: "Hi" }, from });
assert.equal(r.status, 400);
r = await post({ v: 1, type: "memory", person: "dovid-zion", memory: { text: "A long enough memory" }, from: { ...from, consent: false } });
assert.equal(r.status, 400);
r = await post({ v: 1, type: "memory", person: "dovid-zion", memory: { text: "A long enough memory" }, from }, {}, "https://evil.example");
assert.equal(r.status, 403);
r = await post({ v: 1, type: "memory", person: "dovid-zion", memory: { text: "A long enough memory" }, from }, { website: "spam" });
assert.equal((await r.json()).ref, 0, "honeypot answers quietly and files nothing");
r = await post({ v: 1, type: "memory", person: "dovid-zion", memory: { text: "A long enough memory" }, from }, { elapsed: 500 });
assert.equal(r.status, 400);
r = await post({ v: 1, type: "line", line: { anchor: "", anchorText: "", people: [{ en: "X" }] }, from });
assert.equal(r.status, 400);

// config and the approval hook
r = await worker.fetch(new Request("https://inbox.test/config", { headers: { Origin: ORIGIN } }), env);
assert.equal(r.status, 200);
r = await worker.fetch(new Request("https://inbox.test/github-hook", { method: "POST", headers: { "X-GitHub-Event": "issues" },
  body: JSON.stringify({ action: "labeled", label: { name: "approved" }, issue: { number: 100 } }) }), env);
assert.equal((await r.json()).started, true);
assert.equal(dispatched, 1);

// with a webhook secret, only calls signed by GitHub are accepted
const { createHmac } = await import("node:crypto");
const hookBody = JSON.stringify({ action: "labeled", label: { name: "approved" }, issue: { number: 101 } });
const hook = (sig) => worker.fetch(new Request("https://inbox.test/github-hook", { method: "POST",
  headers: { "X-GitHub-Event": "issues", ...(sig ? { "X-Hub-Signature-256": sig } : {}) }, body: hookBody }), { ...env, HOOK_SECRET: "s3cret" });
r = await hook(null);
assert.equal(r.status, 401, "unsigned hook refused");
r = await hook("sha256=" + "0".repeat(64));
assert.equal(r.status, 401, "wrongly signed hook refused");
r = await hook("sha256=" + createHmac("sha256", "s3cret").update(hookBody).digest("hex"));
assert.equal((await r.json()).started, true, "signed hook starts the merge");
assert.equal(dispatched, 2);

assert.equal(filed.length, 4, "four issues filed, the rest refused");
const readable = filed[1].body.split("<details>")[0];
assert.ok(!readable.includes("@someone"), "mentions are neutralised outside the data block");
assert.ok(!readable.includes("<b>"), "HTML is shown as text");
assert.equal((filed[1].body.match(/````/g) || []).length, 2, "the data block cannot be broken out of");
console.log("worker: all checks passed;", filed.map((i) => `#${i.number} ${i.title} [${i.labels}]`).join(" | "));
if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify(filed, null, 2));
await import("./family.mjs");
