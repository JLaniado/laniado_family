// Create, or reuse, the Cloudflare Turnstile widget that guards the suggestion forms.
// Writes the public site key to $GITHUB_OUTPUT and the secret to $RUNNER_TEMP/turnstile-secret.
// If the API token has no Turnstile permission, it says so and the inbox runs without Turnstile.
import { appendFileSync, writeFileSync } from "node:fs";

const { CLOUDFLARE_API_TOKEN: token, CLOUDFLARE_ACCOUNT_ID: account, GITHUB_OUTPUT: out, RUNNER_TEMP: tmp } = process.env;
const NAME = "laniado-family-site";
// every address the site is served from: the robot check refuses to run on any other
// (a domain also covers its subdomains, so laniadofamily.com covers www.laniadofamily.com)
const DOMAINS = ["laniadofamily.com", "jlaniado.github.io"];
const base = `https://api.cloudflare.com/client/v4/accounts/${account}/challenges/widgets`;
const call = async (path = "", init = {}) => {
  const r = await fetch(base + path, { ...init, headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" } });
  return r.json().catch(() => ({ success: false }));
};
const done = (sitekey, secret) => {
  if (secret) {
    console.log(`::add-mask::${secret}`);
    writeFileSync(`${tmp}/turnstile-secret`, secret);
  }
  appendFileSync(out, `sitekey=${sitekey || ""}\nready=${sitekey && secret ? "true" : "false"}\n`);
};

const list = await call("?per_page=50");
if (!list.success) {
  console.log("::warning::This Cloudflare token cannot manage Turnstile, so the forms will run without the robot check. " +
    "Add the permission Account > Turnstile > Edit to the token to turn it on.");
  done("", "");
} else {
  let widget = (list.result || []).find((w) => w.name === NAME);
  let secret = "";
  if (!widget) {
    const made = await call("", { method: "POST", body: JSON.stringify({ name: NAME, domains: DOMAINS, mode: "managed" }) });
    if (!made.success) {
      console.log("::warning::Could not create the Turnstile widget: " + JSON.stringify(made.errors || []));
      done("", "");
      process.exit(0);
    }
    widget = made.result;
    secret = made.result.secret;
    console.log("Created the Turnstile widget.");
  } else {
    const one = await call(`/${widget.sitekey}`);
    secret = one.success && one.result && one.result.secret;
    if (!secret) {
      const rot = await call(`/${widget.sitekey}/rotate_secret`, { method: "POST", body: JSON.stringify({ invalidate_immediately: false }) });
      secret = rot.success && rot.result && rot.result.secret;
    }
    // a widget made before the site had its own address only allows the old one: add what is missing
    const missing = DOMAINS.filter((d) => !(widget.domains || []).includes(d));
    if (missing.length) {
      const up = await call(`/${widget.sitekey}`, { method: "PUT", body: JSON.stringify({
        name: widget.name, mode: widget.mode || "managed", domains: [...new Set([...(widget.domains || []), ...DOMAINS])] }) });
      if (up.success) console.log(`Allowed the robot check on ${missing.join(", ")}.`);
      else console.log(`::warning::Could not allow the robot check on ${missing.join(", ")}: ${JSON.stringify(up.errors || [])}. ` +
        "Add them by hand: Cloudflare dashboard > Turnstile > laniado-family-site > Settings > Hostnames.");
    }
    console.log("Reusing the Turnstile widget.");
  }
  done(widget.sitekey, secret);
}
