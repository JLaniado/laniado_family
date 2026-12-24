// Local test of family suggestions and their preliminary view: GitHub and Turnstile are mocked.
// Usage: node inbox-worker/test/family.mjs   (run.mjs runs it too)
import assert from "node:assert/strict";
import worker from "../src/index.js";

const issues = new Map(), comments = [];
let next = 500;
globalThis.fetch = async (url, init = {}) => {
  url = String(url);
  if (url.includes("turnstile")) return new Response(JSON.stringify({ success: true }));
  if (url.endsWith("/issues") && init.method === "POST") {
    const b = JSON.parse(init.body);
    const n = next++;
    issues.set(n, { number: n, state: "open", title: b.title, body: b.body, labels: b.labels.map((name) => ({ name })) });
    return new Response(JSON.stringify({ number: n }), { status: 201 });
  }
  const m = url.match(/\/issues\/(\d+)(\/comments)?$/);
  if (m && m[2] && init.method === "POST") { comments.push({ n: +m[1], body: JSON.parse(init.body).body }); return new Response("{}", { status: 201 }); }
  if (m && init.method === "PATCH") { Object.assign(issues.get(+m[1]), JSON.parse(init.body)); return new Response("{}"); }
  if (m) return issues.has(+m[1]) ? new Response(JSON.stringify(issues.get(+m[1]))) : new Response("{}", { status: 404 });
  throw new Error("unexpected fetch " + url);
};

const env = { INBOX_TOKEN: "test-token", INBOX_REPO: "JLaniado/laniado_family-inbox", SITE_REPO: "JLaniado/laniado_family",
  SITE_URL: "https://laniadofamily.com", ALLOWED_ORIGINS: "https://laniadofamily.com", TURNSTILE_SECRET: "x" };
const ORIGIN = "https://laniadofamily.com";
const from = { name: "Ana Laniado", email: "ana@example.com", relation: "granddaughter of Isaac", source: "", consent: true };
const call = (path, { method = "POST", body, origin = ORIGIN } = {}) => worker.fetch(new Request("https://inbox.test" + path, {
  method, headers: { Origin: origin, "Content-Type": "application/json" }, body: body === undefined ? undefined : JSON.stringify(body) }), env);
const submit = (payload, extra = {}) => call("/submit", { body: { payload, turnstile: "tok", website: "", elapsed: 9000, ...extra } });

// A family around Isaac (y3-1): two children, one of them with a wife and two children of her own,
// a brother of Isaac's (through Isaac's father, Jacobo), a cousin whose exact link isn't known, and an
// adoptive parent for someone already on the tree.
const family = {
  v: 1, type: "family", start: "y3-1", startName: "Isaac",
  people: [
    { ref: "n1", en: "Enrique Laniado", parents: [{ id: "y3-1", name: "Isaac" }], born: { year: "1958", place: "Mexico City" }, living: true, note: "lives in Miami" },
    { ref: "n2", en: "Rebeca Laniado", parents: [{ id: "y3-1", name: "Isaac" }], died: { year: "2010" } },
    { ref: "n3", en: "Linda Cohen", spouses: [{ ref: "n1", kind: "married" }], living: true },
    { ref: "n4", en: "Jaime Laniado", parents: [{ ref: "n1" }, { ref: "n3" }], living: true },
    { ref: "n5", en: "Sofia Laniado", parents: [{ ref: "n1" }, { ref: "n3", kind: "step" }], living: true },
    { ref: "n6", en: "Moises Laniado", parents: [{ id: "y3", name: "Jacobo Laniado" }] },
    { ref: "n7", en: "David Laniado", related: { id: "y3-1", name: "Isaac", how: "cousin", text: "through his mother's side" } },
    { ref: "n8", en: "Esther Dabbah", spouses: [{ id: "y3-1", name: "Isaac", kind: "partner" }] },
  ],
  links: [{ child: "y3-1", childName: "Isaac", parent: { ref: "n8" }, kind: "adopted" }],
  note: "Isaac had two children, not one.", from,
};

let r = await submit(family);
assert.equal(r.status, 200, await r.clone().text());
const out = await r.json();
assert.match(out.key, /^[0-9a-f]{32}$/, "a family suggestion gets an edit key");
const issue = issues.get(out.ref);
assert.deepEqual(issue.labels.map((l) => l.name), ["suggestion", "family"]);
assert.match(issue.title, /^Family: 8 relatives of Isaac$/);
assert.ok(issue.body.includes(`<!-- edit-key: ${out.key} -->`), "the key is kept in the private issue");
assert.ok(issue.body.includes(`family-tree.html?pending=${out.ref}&key=${out.key}`), "the editor gets the preliminary link");
assert.match(issue.body, /\*\*Jaime Laniado\*\* · child of \*\*Enrique Laniado\*\* and \*\*Linda Cohen\*\*/);
assert.match(issue.body, /cousin of \[Isaac\]/);
assert.match(issue.body, /the editor places them/);
assert.match(issue.body, /\*\*Esther Dabbah\*\* · partner of \[Isaac\][^·]*· parent of \[Isaac\][^·]*\(adopted\)/);

// read it back, as the tree does: living people by name only, no email
r = await call(`/pending?ref=${out.ref}&key=${out.key}`, { method: "GET" });
assert.equal(r.status, 200, await r.clone().text());
let got = await r.json();
assert.equal(got.state, "waiting");
const enrique = got.suggestion.people.find((q) => q.ref === "n1");
assert.equal(enrique.living, true);
assert.equal(enrique.born, undefined, "a living person's dates are not shown");
assert.equal(enrique.note, undefined, "nor their note");
assert.deepEqual(got.suggestion.people.find((q) => q.ref === "n2").died, { year: "2010" });
assert.ok(!JSON.stringify(got).includes("ana@example.com"), "the sender's email never comes back");

// a wrong key, a wrong origin, an incomplete link
r = await call(`/pending?ref=${out.ref}&key=${"0".repeat(32)}`, { method: "GET" });
assert.equal(r.status, 404);
r = await call(`/pending?ref=${out.ref}&key=${out.key}`, { method: "GET", origin: "https://evil.example" });
assert.equal(r.status, 403);
r = await call(`/pending?ref=${out.ref}`, { method: "GET" });
assert.equal(r.status, 400);

// the sender changes it: a third child for Enrique, and the cousin removed
const changed = structuredClone(family);
changed.people.push({ ref: "n9", en: "Isaac Laniado", parents: [{ ref: "n1" }, { ref: "n3" }], living: true });
changed.people = changed.people.filter((q) => q.ref !== "n7");
changed.from = { name: "Ana Laniado", email: "someone-else@example.com", consent: true };
r = await call(`/pending/update?ref=${out.ref}&key=${out.key}`, { body: { payload: changed } });
assert.equal(r.status, 200, await r.clone().text());
assert.ok(issues.get(out.ref).body.includes("**Isaac Laniado**"), "the issue shows the new version");
assert.ok(!issues.get(out.ref).body.includes("David Laniado") || issues.get(out.ref).body.indexOf("David Laniado") > issues.get(out.ref).body.indexOf("<details>"),
  "the removed cousin is gone from the summary");
assert.ok(issues.get(out.ref).body.includes(`<!-- edit-key: ${out.key} -->`), "the key stays");
assert.ok(issues.get(out.ref).body.includes('"email": "ana@example.com"'), "the sender's email can't be changed from the site");
assert.equal(comments.length, 1);
assert.match(comments[0].body, /The sender changed this suggestion/);
assert.match(comments[0].body, /David Laniado/, "the version before is kept in the comment");

// changed from another device, which only had the public view: the living people's private details stay
r = await call(`/pending?ref=${out.ref}&key=${out.key}`, { method: "GET" });
const view = (await r.json()).suggestion;
view.people.find((q) => q.ref === "n2").en = "Rebeca Laniado Sutton";
r = await call(`/pending/update?ref=${out.ref}&key=${out.key}`, { body: { payload: { ...view, from: { name: "Ana" } }, partial: true } });
assert.equal(r.status, 200, await r.clone().text());
assert.ok(issues.get(out.ref).body.includes('"note": "lives in Miami"'), "a living person's note is kept");
assert.ok(issues.get(out.ref).body.includes("Rebeca Laniado Sutton"));

// a broken change is refused: someone their own ancestor, someone tied to no one
const loop = structuredClone(changed);
loop.people.find((q) => q.ref === "n1").parents = [{ ref: "n4" }];
r = await call(`/pending/update?ref=${out.ref}&key=${out.key}`, { body: { payload: loop } });
assert.equal(r.status, 400);
assert.match((await r.json()).error, /own ancestor/);
const loose = structuredClone(changed);
loose.people.push({ ref: "n10", en: "Someone" });
r = await call(`/pending/update?ref=${out.ref}&key=${out.key}`, { body: { payload: loose } });
assert.equal(r.status, 400);
assert.match((await r.json()).error, /not connected/);

// once the editor approves it, it can't be changed from the site
issues.get(out.ref).labels.push({ name: "approved" });
r = await call(`/pending?ref=${out.ref}&key=${out.key}`, { method: "GET" });
got = await r.json();
assert.equal(got.state, "approved");
r = await call(`/pending/update?ref=${out.ref}&key=${out.key}`, { body: { payload: changed } });
assert.equal(r.status, 409);

// other kinds of suggestion get no key
r = await submit({ v: 1, type: "memory", person: "dovid-zion", memory: { text: "A long enough memory" }, from });
assert.equal((await r.json()).key, undefined);

// refusals at the door
r = await submit({ ...family, people: [] });
assert.equal(r.status, 400);
r = await submit({ ...family, people: [{ ref: "n1", en: "X", parents: [{ ref: "n2" }] }] });
assert.equal(r.status, 400, "a parent that isn't in the form");
r = await submit({ ...family, people: [{ ref: "n1", en: "X", parents: [{ id: "a" }, { id: "b" }, { id: "c" }] }] });
assert.equal(r.status, 400, "three parents");
console.log("family suggestions: all checks passed");
