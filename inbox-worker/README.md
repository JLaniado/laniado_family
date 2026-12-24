# The suggestions inbox

GitHub Pages only serves files, so the "Help build the tree" forms send to this small
Cloudflare Worker instead. It checks each suggestion and files it as an issue in the private
repository `JLaniado/laniado_family-inbox`. Nothing is published until an editor approves it there.

```
contribute.html ──POST /submit──► Worker ──► issue in laniado_family-inbox
                                                 │ editor adds the label "approved"
                                                 ▼ (webhook → Worker → POST /github-hook)
   .github/workflows/inbox-merge.yml: _build/inbox_merge.py applies it to data/people,
   checks the tree, rebuilds the site, commits, publishes, and comments on the issue
```

| Path | What it is |
|---|---|
| `src/index.js` | The Worker: `/submit`, `/upload` (one attached file, by a signed link from `/submit`), `/finish`, `/config`, `/github-hook`, `/health` |
| `src/family.js` | Family suggestions ("Add your family"): their checks and summary, and `/pending` and `/pending/update`, which let the sender see the suggestion on the tree as preliminary and change it until it is approved, with the edit key kept in the private issue |
| `test/family.mjs` | Local test of family suggestions (run by `test/run.mjs`) |
| `wrangler.toml` | Its name and settings (inbox repository, site address, allowed origin) |
| `scripts/turnstile.mjs` | Creates the Cloudflare Turnstile widget (the robot check on the forms) |
| `scripts/webhook.mjs` | Connects the inbox repository's webhook to the Worker |
| `test/run.mjs` | Local test with GitHub mocked: `node inbox-worker/test/run.mjs` |
| `../_build/inbox_merge.py` | The merge: `apply` then `finalize` |
| `../.github/workflows/inbox-worker.yml` | Deploys all of this |
| `../.github/workflows/inbox-merge.yml` | Merges approved suggestions (on approval, and every 30 minutes) |

## One-time setup

Three repository secrets in `JLaniado/laniado_family` (Settings → Secrets and variables → Actions):

1. **`CLOUDFLARE_ACCOUNT_ID`**: from the Cloudflare dashboard (Account home, or Workers & Pages,
   "Account ID" on the right). A free Cloudflare account is enough. Open **Workers & Pages** once
   so the account gets its `workers.dev` address.
2. **`CLOUDFLARE_API_TOKEN`**: My Profile → API Tokens → Create Token → template
   **Edit Cloudflare Workers**. Before creating it, add one more permission row:
   **Account → Turnstile → Edit**.
3. **`INBOX_TOKEN`**: a GitHub fine-grained personal access token (Settings → Developer settings →
   Fine-grained tokens). Resource owner `JLaniado`; only the repositories `laniado_family` and
   `laniado_family-inbox`; repository permissions **Issues**, **Contents**, **Actions** and
   **Webhooks**, each *Read and write*. An expiry of a year is sensible; when it runs out, make a new one,
   replace the secret, and run the deploy workflow again.

Then run **Actions → Deploy the suggestions inbox → Run workflow**. It deploys the Worker, creates the
Turnstile widget, connects the inbox webhook, gives the Worker its secrets, writes the Worker's address
into `assets/js/inbox-config.js`, and republishes the site. The forms work from then on.

## Day to day

Review suggestions in the inbox repository; its README explains approving, editing and declining.
Run the deploy workflow again after changing anything here or replacing a token. It runs by itself when
`inbox-worker/` changes on `main`.

## Good to know

- **Privacy.** People marked as alive are published by name only. Their dates and notes go to
  `records/` in the private inbox. Senders' email addresses stay in the inbox.
- **Spam.** The Worker accepts posts only from the site's address, drops forms with the hidden
  `website` field filled or sent in under three seconds, and checks Turnstile when it is set up. The
  approval hook needs GitHub's signature, and the Worker still confirms the label itself.
- **Safety of the tree.** Each approved suggestion is applied on a copy and kept only if
  `python3 _build/family.py --check` still passes; otherwise the issue gets `merge-failed` with the reason.
- **Limits.** Cloudflare's free plan allows 100,000 requests a day. GitHub turns off scheduled
  workflows in a public repository after 60 days without commits; approvals still merge through the
  webhook, and any commit (or Actions → Merge approved suggestions → Enable) turns the schedule back on.
