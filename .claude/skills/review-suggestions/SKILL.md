---
name: review-suggestions
description: Review the family tree suggestions waiting in the private inbox (JLaniado/laniado_family-inbox), check each one against the tree and the book, propose edits and a decision, and approve the ones the editor agrees to. Use when asked to review, triage, approve or merge suggestions, corrections, memories, families or new lines sent from the site.
---

# Review the suggestions inbox

The full guide is `docs/reviewing-suggestions.md`. Read it first: it has the rules, checklists,
data format and recipes. This skill is the order of work.

1. **List what is waiting.**
   `gh api "repos/JLaniado/laniado_family-inbox/issues?state=open&labels=suggestion" --jq '.[] | "#\(.number) \(.title) [\([.labels[].name] | join(", "))]"'`
   Skip `needs-info` unless the sender's answer is in the comments. Oldest first.

2. **For each suggestion:**
   - Read it: `gh api repos/JLaniado/laniado_family-inbox/issues/N --jq .body`, and its comments.
   - Preview it: `python3 _build/inbox_merge.py preview N`. Read every review note.
   - Check it with the checklist for its type (guide, section 5). Look people up in `data/people/`
     (`grep -il "<name>" data/people/*.json`). For the book's generations, check the relevant profile in
     `rabbis/` or the book itself (`pdftotext -f P -l P "source-documents/Likutei HaMelitz Illustrated.pdf" -`).
   - Decide with the table in section 3, step 5 of the guide.
   - For a `family` suggestion, open its *See it on the tree* link to see it in place, and place any relative
     that has only a loose link (`related`) before recommending approval (guide, section 5, Family).
   - If it needs edits: `python3 _build/inbox_merge.py data N > /tmp/N.json`, edit, then
     `python3 _build/inbox_merge.py set-data N /tmp/N.json`, and preview again.

3. **Report to the editor before approving anything.** For each suggestion give: what it says, what
   you checked, the review notes that matter, your recommendation (approve / approve with edits /
   needs-info / reject), and any decision that is theirs: spelling of names in their family, whether
   a living spouse appears by name, conflicts with the book. Ask with AskUserQuestion when a choice is
   needed. Draft any reply to the sender for the editor to send.

4. **Act on what the editor decides.**
   - Comment the review on the issue first (checks, edits, reasons), ending with the
     Claude Code attribution footer.
   - Approve: `gh api -X POST repos/JLaniado/laniado_family-inbox/issues/N/labels -f 'labels[]=approved'`
   - Needs info: label `needs-info`. Reject: label `rejected`, then close
     (`gh api -X PATCH repos/JLaniado/laniado_family-inbox/issues/N -f state=closed -f state_reason=not_planned`).

5. **Confirm the merge.** Wait for the run (do not poll with sleep; use an until-loop or Monitor):
   `gh api "repos/JLaniado/laniado_family/actions/workflows/inbox-merge.yml/runs?per_page=1" --jq '.workflow_runs[0] | "\(.status) \(.conclusion)"'`
   Then check that the issue is closed as `merged`, the Pages deploy succeeded, and, with
   `git pull`, that the new or changed files in `data/people/` look right. Open the tree locally
   (`python3 -m http.server 8123`, then `family-tree.html#<id>`) and look at the result. If the issue
   is `merge-failed`, read its comment, fix the data with `set-data`, and approve again.

6. **Follow-ups the form can't carry** (profile pages, titles, branches, uncertain links): edit
   `data/people/` or `_build/` by hand, `python3 _build/family.py --check`, `./_build/build.sh`,
   commit to `main` naming the inbox issue.

Never put a sender's email or a living person's dates, places or notes into this public repository.
