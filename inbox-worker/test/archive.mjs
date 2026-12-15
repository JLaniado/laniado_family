// Local test of the family archive's upload routes: GitHub, Turnstile and the R2 bucket are mocked,
// nothing leaves this machine. Usage: node inbox-worker/test/archive.mjs
import assert from "node:assert/strict";
import worker from "../src/index.js";
import { PART } from "../src/archive.js";

const filed = [], patched = [], labelled = [];
globalThis.fetch = async (url, init = {}) => {
  url = String(url);
  if (url.includes("turnstile")) return new Response(JSON.stringify({ success: true }));
  if (url.endsWith("/issues") && init.method === "POST") {
    const issue = JSON.parse(init.body);
    const n = 200 + filed.length;
    filed.push({ number: n, ...issue });
    return new Response(JSON.stringify({ number: n }), { status: 201 });
  }
  if (/\/issues\/\d+\/labels$/.test(url)) { labelled.push([url.split("/").at(-2), JSON.parse(init.body).labels]); return new Response("[]"); }
  if (/\/issues\/\d+$/.test(url) && init.method === "PATCH") { patched.push(JSON.parse(init.body).body); return new Response("{}"); }
  if (/\/issues\/\d+$/.test(url)) return new Response(JSON.stringify({ body: filed.find((i) => url.endsWith("/" + i.number)).body }));
  throw new Error("unexpected fetch " + url);
};

// a stand-in for an R2 bucket binding: keeps what it is given, by key
const objects = new Map(), uploads = new Map();
const read = async (body) => new Uint8Array(await new Response(body).arrayBuffer());
const INCOMING = {
  async put(key, body, opts) { const b = await read(body); objects.set(key, { b, opts }); return { key, size: b.length }; },
  async delete(key) { objects.delete(key); },
  async list({ prefix }) { return { objects: [...objects].filter(([k]) => k.startsWith(prefix)).map(([key, o]) => ({ key, size: o.b.length })) }; },
  async createMultipartUpload(key, opts) { const id = "up" + uploads.size; uploads.set(id, { key, opts, parts: new Map() }); return { uploadId: id }; },
  resumeMultipartUpload(key, id) {
    const u = uploads.get(id);
    return {
      async uploadPart(n, body) { if (!u || u.key !== key) throw new Error("no such upload"); u.parts.set(n, await read(body)); return { partNumber: n, etag: "e" + n }; },
      async complete(parts) {
        const all = parts.map((p) => u.parts.get(p.partNumber));
        const b = new Uint8Array(all.reduce((s, x) => s + x.length, 0));
        let at = 0; for (const x of all) { b.set(x, at); at += x.length; }
        objects.set(key, { b, opts: u.opts }); uploads.delete(id); return { key, size: b.length };
      },
      async abort() { uploads.delete(id); },
    };
  },
};

const ORIGIN = "https://jlaniado.github.io";
const env = { INBOX_TOKEN: "test-token", INBOX_REPO: "JLaniado/laniado_family-inbox", SITE_REPO: "JLaniado/laniado_family",
  SITE_URL: "https://jlaniado.github.io/laniado_family", ALLOWED_ORIGINS: ORIGIN, TURNSTILE_SECRET: "x", INCOMING };
const from = { name: "Ana Laniado", email: "ana@example.com", relation: "his granddaughter", source: "my aunt's shelf", consent: true };
const call = (path, method, body, { origin = ORIGIN, e = env, len } = {}) => {
  const headers = { Origin: origin };
  if (len !== undefined) headers["Content-Length"] = String(len);
  return worker.fetch(new Request("https://inbox.test" + path, { method, headers, body, duplex: "half" }), e);
};
const begin = (payload, files, extra = {}, opts) => call("/archive/start", "POST",
  JSON.stringify({ payload, files, turnstile: "tok", website: "", elapsed: 9000, ...extra }), opts);
const item = (archive = {}) => ({ v: 1, type: "archive", from, archive: { kind: "book", title: "Sefer Zikaron", text: "A memorial book printed in Aleppo, from my aunt's shelf.",
  people: [{ id: "meir-hasofer", name: "Meir Laniado" }], date: "1932", place: "Aleppo", language: "Hebrew", rights: "family", publish: true, ...archive } });

// the site learns whether the archive is open
let r = await call("/config", "GET");
assert.equal((await r.json()).archive, true);
r = await worker.fetch(new Request("https://inbox.test/config", { headers: { Origin: ORIGIN } }), { ...env, INCOMING: undefined });
assert.equal((await r.json()).archive, false);
r = await begin(item(), [{ name: "a.pdf", size: 10 }], {}, { e: { ...env, INCOMING: undefined } });
assert.equal(r.status, 503, "without the bucket the archive says it is not open yet");

// a book of three parts and a small photo
const big = PART * 2 + 1234;
r = await begin(item(), [{ name: "Sefer Zikaron (scan).PDF", size: big }, { name: "cover.jpeg", size: 6 }]);
assert.equal(r.status, 200, await r.clone().text());
const s = await r.json();
assert.equal(s.ref, 200);
assert.deepEqual(filed[0].labels, ["archive"]);
assert.match(filed[0].title, /^Archive: Sefer Zikaron \(2 files\)$/);
assert.match(filed[0].body, /^\*\*Files\*\* \(2\): on their way/);
assert.match(filed[0].body, /\[Meir Laniado\]\([^)]+#meir-hasofer\)/);
assert.ok(s.uploads[0].mpu && !s.uploads[0].put, "a large file goes in parts");
assert.ok(s.uploads[1].put && !s.uploads[1].mpu, "a small one in one go");

// the small one: the size must match what the form said
const photo = new Uint8Array([0xff, 0xd8, 0xff, 0xe0, 1, 2]);
r = await call(s.uploads[1].put, "PUT", photo.slice(0, 5), { len: 5 });
assert.equal(r.status, 400, "a file of another size than agreed is refused");
r = await call(s.uploads[1].put.replace("ext=jpg", "ext=pdf"), "PUT", photo, { len: 6 });
assert.equal(r.status, 403, "a changed link is refused");
r = await call(s.uploads[1].put, "PUT", photo, { len: 6, origin: "https://evil.example" });
assert.equal(r.status, 403, "files come only from the site");
r = await call(s.uploads[1].put, "PUT", photo, { len: 6 });
assert.equal(r.status, 200, await r.clone().text());
assert.deepEqual([...objects.get("incoming/200/2-cover.jpg").b], [...photo]);
assert.equal(objects.get("incoming/200/2-cover.jpg").opts.httpMetadata.contentType, "image/jpeg");

// the large one, in parts
const mpu = s.uploads[0].mpu;
r = await call(mpu + "&action=create", "POST", "");
const { upload, parts } = await r.json();
assert.equal(parts, 3);
const sizes = [PART, PART, 1234];
r = await call(`${mpu}&action=part&upload=${upload}&part=4`, "PUT", new Uint8Array(10), { len: 10 });
assert.equal(r.status, 400, "a part beyond the file is refused");
r = await call(`${mpu}&action=part&upload=${upload}&part=3`, "PUT", new Uint8Array(1000), { len: 1000 });
assert.equal(r.status, 400, "a part of the wrong size is refused");
const etags = [];
for (let n = 1; n <= 3; n++) {
  const chunk = new Uint8Array(sizes[n - 1]).fill(n);
  r = await call(`${mpu}&action=part&upload=${upload}&part=${n}`, "PUT", chunk, { len: chunk.length });
  assert.equal(r.status, 200, await r.clone().text());
  etags.push({ partNumber: n, etag: (await r.json()).etag });
}
r = await call(`${mpu}&action=complete&upload=${upload}`, "POST", JSON.stringify({ parts: etags.slice(0, 2) }));
assert.equal(r.status, 400, "completing with a part missing is refused");
r = await call(`${mpu}&action=complete&upload=${upload}`, "POST", JSON.stringify({ parts: etags }));
assert.equal(r.status, 200, await r.clone().text());
const book = objects.get("incoming/200/1-Sefer-Zikaron-scan.pdf");
assert.equal(book.b.length, big);
assert.equal(book.b[PART * 2], 3);
assert.equal(book.opts.httpMetadata.contentType, "application/pdf");

// finish: the issue lists what arrived and is labelled for review
r = await call(s.finish, "POST", "");
assert.equal(r.status, 200, await r.clone().text());
assert.equal((await r.json()).files, 2);
assert.match(patched[0], /^\*\*Files\*\* \(2 of 2\)/);
assert.match(patched[0], /1-Sefer-Zikaron-scan\.pdf` \(100\.0 MB\)/);
assert.ok(!patched[0].includes("on their way"), "the placeholder line is replaced");
assert.ok(patched[0].includes("A memorial book printed in Aleppo"), "the description is kept");
assert.deepEqual(labelled, [["200", ["archive-received"]]]);
const expired = new URL("https://inbox.test" + s.finish);
expired.searchParams.set("exp", "1");
r = await call(expired.pathname + expired.search, "POST", "");
assert.equal(r.status, 403, "an expired or altered link is refused");

// a form whose files never came: said on the issue, not sent for review
r = await begin(item({ kind: "photo", title: "" }), [{ name: "IMG_0001.HEIC", size: 99 }]);
const s2 = await r.json();
assert.match(filed[1].title, /^Archive: Photo \(1 file\)$/);
r = await call(s2.finish, "POST", "");
assert.match(patched[1], /1 of the 1 files did not arrive/);
assert.equal(labelled.length, 1, "nothing to review, so no label");

// refusals
const no = async (payload, files, why, extra) => { const x = await begin(payload, files, extra); assert.equal(x.status, 400, why); };
await no(item(), [{ name: "setup.exe", size: 10 }], "a kind of file the archive does not take");
await no(item(), [{ name: "huge.pdf", size: 501 * 1024 * 1024 }], "a file over 500 MB");
await no(item(), Array.from({ length: 21 }, (_, k) => ({ name: `p${k}.jpg`, size: 10 })), "more than 20 files");
await no(item(), [], "no files");
await no(item({ kind: "film" }), [{ name: "a.pdf", size: 10 }], "an unknown kind");
await no(item({ text: "a book" }), [{ name: "a.pdf", size: 10 }], "too short a description");
await no(item({ publish: undefined }), [{ name: "a.pdf", size: 10 }], "whether it may be shown is not said");
await no(item({ people: [{ id: "../../x" }] }), [{ name: "a.pdf", size: 10 }], "a person id that is not an id");
await no({ ...item(), from: { ...from, consent: false } }, [{ name: "a.pdf", size: 10 }], "no consent");
await no(item(), [{ name: "a.pdf", size: 10 }], "sent impossibly fast", { elapsed: 200 });
r = await begin(item(), [{ name: "a.pdf", size: 10 }], { website: "spam" });
assert.equal((await r.json()).ref, 0, "honeypot answers quietly and files nothing");
r = await begin(item(), [{ name: "a.pdf", size: 10 }], {}, { origin: "https://evil.example" });
assert.equal(r.status, 403);

// a link for one route does not work on another
r = await call(s.uploads[1].put.replace("/archive/put", "/archive/mpu") + "&action=create", "POST", "");
assert.equal(r.status, 403);

assert.equal(filed.length, 2, "two archive issues filed, the rest refused");
const readable = filed[0].body.split("<details>")[0];
assert.ok(!readable.includes("<b>"));
console.log("archive: all checks passed;", filed.map((i) => `#${i.number} ${i.title} [${i.labels}]`).join(" | "));
