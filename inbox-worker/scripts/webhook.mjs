// Connect the private inbox to the worker: create or update the inbox repository's webhook so that
// labelling an issue "approved" calls <worker>/github-hook at once. The webhook's secret is derived
// from INBOX_TOKEN, so it stays the same between deploys and changes when the token is replaced.
// On success the secret is written to $RUNNER_TEMP/hook-secret for the worker. Without the
// permission it warns and stops: approvals are then picked up by the half-hourly merge run.
import { createHmac } from "node:crypto";
import { writeFileSync } from "node:fs";

const { INBOX_TOKEN: token, INBOX_REPO: repo, WORKER_URL: base, RUNNER_TEMP: tmp } = process.env;
const secret = createHmac("sha256", token).update("laniado-inbox-webhook").digest("hex");
console.log(`::add-mask::${secret}`);
const target = base.replace(/\/+$/, "") + "/github-hook";
const gh = (path, init = {}) => fetch("https://api.github.com" + path, {
  ...init,
  headers: { Authorization: `Bearer ${token}`, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "laniado-family-deploy", "Content-Type": "application/json" },
});
const warn = (why) => {
  console.log(`::warning::Could not connect the inbox webhook (${why}). Approved suggestions will still be merged ` +
    `by the run every 30 minutes. To make it immediate, give INBOX_TOKEN the repository permission ` +
    `"Webhooks: Read and write" on ${repo}, then run this workflow again.`);
  process.exit(0);
};

const list = await gh(`/repos/${repo}/hooks`);
if (!list.ok) warn(`GitHub answered ${list.status}`);
const hooks = await list.json();
const mine = hooks.find((h) => /\.workers\.dev\/github-hook$/.test((h.config || {}).url || ""));
const config = { url: target, content_type: "json", secret, insecure_ssl: "0" };
const r = mine
  ? await gh(`/repos/${repo}/hooks/${mine.id}`, { method: "PATCH", body: JSON.stringify({ active: true, events: ["issues"], config }) })
  : await gh(`/repos/${repo}/hooks`, { method: "POST", body: JSON.stringify({ name: "web", active: true, events: ["issues"], config }) });
if (!r.ok) warn(`GitHub answered ${r.status}`);
writeFileSync(`${tmp}/hook-secret`, secret);
console.log(mine ? "Updated the inbox webhook." : "Created the inbox webhook.");
