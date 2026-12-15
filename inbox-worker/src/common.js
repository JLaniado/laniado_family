/* Shared by the suggestions inbox (index.js) and the family archive (archive.js). */

export function json(data, status, headers) {
  return new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json; charset=utf-8", ...headers } });
}

export function gh(env, path, init = {}) {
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

export async function turnstile(secret, token, ip) {
  if (!token) return false;
  const form = new FormData();
  form.append("secret", secret);
  form.append("response", token);
  if (ip) form.append("remoteip", ip);
  const r = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body: form });
  const out = await r.json().catch(() => ({}));
  return !!out.success;
}

export const isStr = (v, max) => typeof v === "string" && v.length <= max;
export const optStr = (v, max) => v === undefined || v === null || isStr(v, max);
export const ID = /^[a-z0-9][a-z0-9-]{0,80}$/;

// visitor text is shown as plain text: no @mentions, no HTML, no breaking out of the data block
export const clean = (s) => String(s || "").replace(/@/g, "@​").replace(/</g, "&lt;").replace(/`{3,}/g, "``").replace(/\r/g, "").trim();
export const one = (s) => clean(s).replace(/\s*\n\s*/g, " ").replace(/\|/g, "\\|");

// signed links: the HMAC key comes from the inbox token, which only the Worker holds
export async function mac(env, text) {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", enc.encode("uploads:" + (env.INBOX_TOKEN || "")), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return [...new Uint8Array(await crypto.subtle.sign("HMAC", key, enc.encode(text)))].map((b) => b.toString(16).padStart(2, "0")).join("");
}
export async function signQuery(env, kind, fields) {
  const q = new URLSearchParams();
  for (const [k, v] of Object.entries(fields)) q.set(k, String(v));
  q.set("sig", await mac(env, kind + "?" + q.toString()));
  return q.toString();
}
export async function readSigned(env, kind, url, keys) {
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

export const SEP = "\n\n---\n\n";

// who sent it: the same "About you" answers for every form
export function checkFrom(p) {
  const f = p.from || {};
  if (!isStr(f.name, 120) || !f.name.trim()) return "Please tell us your name.";
  if (!isStr(f.email, 200) || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.email)) return "Please give an email address, so the editor can reply.";
  if (!optStr(f.relation, 300) || !optStr(f.source, 2000) || !optStr(p.note, 4000)) return "Some answers are too long.";
  if (f.consent !== true) return "Please tick the box agreeing to how suggestions are reviewed and published.";
  return null;
}
