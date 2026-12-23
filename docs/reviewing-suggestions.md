# Reviewing suggestions for the family tree

This is the editor's guide, for people and for AI agents. It covers how suggestions from the site
reach the private inbox, how to check them, how to decide, how to change them, and how to publish.

Nothing a visitor sends is published until an editor approves it.

## 1. The flow in one minute

```
visitor fills in contribute.html
  └─► Cloudflare Worker (inbox-worker/) checks it and files an issue in the PRIVATE repo
      JLaniado/laniado_family-inbox, labelled `suggestion` + `correction` | `memory` | `family` | `new-line`
        └─► an editor reviews it, edits its data if needed, and adds the label `approved`
              └─► webhook → Worker → "Merge approved suggestions" workflow (in this repo):
                    _build/inbox_merge.py apply   applies the data to data/people/, on a copy,
                                                  keeps it only if `family.py --check` passes
                    ./_build/build.sh             rebuilds the site
                    commit to a new branch, open a pull request to main
                    _build/inbox_merge.py finalize   comments on the issue with the pull request,
                                                     labels it `merged`, closes it, files living
                                                     people's details in records/ of the inbox
                    └─► someone checks the pull request's preview, adds `preview checked`, merges;
                        the merge republishes GitHub Pages
```

The whole chain takes about two minutes. The merge workflow also runs every 30 minutes, in case a
webhook call is lost.

| Where | What lives there |
|---|---|
| `JLaniado/laniado_family-inbox` (private) | One issue per suggestion. `records/<id>.json`: living people's dates, places and notes. Senders' emails. |
| `data/people/<id>.json` (this repo, public) | One file per person: the tree's source of truth. |
| `data/memories/<id>.json` (public) | Approved memories, shown in the tree drawer and on profile pages. |
| `_build/inbox_merge.py` | Preview, edit and merge tools (section 4). |
| `inbox-worker/README.md` | How the Worker and its secrets are set up. |

## 2. Rules that always apply

1. **Approving publishes once merged.** The label `approved` puts the change in a pull request; merging
   it, after checking its preview, puts it on the public site.
   An agent adds it only when the editor has said yes to that suggestion, or has given a standing
   instruction that covers it (for example, "approve memories that pass the checks"). Otherwise the
   agent reviews, prepares the edits, and asks.
2. **Living people are private.** Anyone alive, or born less than 100 years ago with no date of death,
   is published by name, Hebrew name and place in the tree only. Never write their dates, places,
   notes, contact details or the sender's email into this public repository: not in `data/`, commits,
   docs, profile pages or comments outside the inbox. Those belong in the inbox only.
3. **The book comes first for the old generations.** For the rabbis and the generations in
   *Likutei HaMelitz*, the tree follows the book. A suggestion that contradicts it is not merged as
   is: ask for the source, and if it holds up, record the disagreement in the person's `desc` or
   profile page instead of silently replacing the book's version. A family story with no written
   source is still welcome: it goes on the person's profile in a *Family tradition* box
   (`<aside class="tradition">` in `_build/`, see `CLAUDE.md`), never in place of the book.
4. **Don't invent.** Write only what the sender or a source says. Fixing the form (splitting a
   name and a place, a typo) is fine. Adding facts is not, and that includes guessing the Hebrew
   spelling of a name the sender wrote in English letters, unless the same name is already on the
   tree or the family confirms it.
5. **`source-documents/` is never published.** Use it to check facts. The Pages deploy leaves it out,
   along with `data/`, `_build/`, `inbox-worker/`, `docs/` and every dot-folder.
6. **Senders are answered by email, by a person.** Agents draft replies; they do not send them
   unless asked.

## 3. The review, step by step

### Step 1: see what is waiting

GitHub: the inbox's **Issues** tab, filtered by `label:suggestion is:open`.

Command line, with the GitHub CLI:

```sh
gh api "repos/JLaniado/laniado_family-inbox/issues?state=open&labels=suggestion" \
  --jq '.[] | "#\(.number) \(.title) [\([.labels[].name] | join(", "))]"'
```

Work oldest first. Leave alone anything labelled `needs-info` (waiting on the sender) unless the
answer has arrived.

### Step 2: read it

The top of the issue is a summary for people: what would change, the sender's name, email,
relationship and source. The **Data for the merge** block at the bottom is what actually gets
merged. If the two disagree, the data wins.

### Step 3: preview it

```sh
python3 _build/inbox_merge.py preview 12
```

This changes nothing. It prints:

- **Review notes**: automatic warnings worth a look. Hebrew names written in English letters, impossible
  dates, a child born less than 12 or more than 65 years after the parent, a possible duplicate
  (the parent already has a child with that first name), living spouses who will appear by name,
  contact details inside a note or memory, a correction to someone with a profile page, no source.
- **What would change in `data/`**: every new or changed person file, exactly as it would be committed.
- **What stays private**: the details that would go to `records/` in the inbox.
- Whether the merge would succeed. A change that breaks the tree says so here.

### Step 4: check it

Use the checklist for its type (section 5) and the tree itself:
`https://jlaniado.github.io/laniado_family/family-tree.html#<id>` opens the tree at a person.
A person's id is the end of that link, after `#`.

To check the book: the profile pages in `rabbis/` retell it, and the full text is in
`source-documents/Likutei HaMelitz Illustrated.pdf` (215 pages; `pdftotext -f N -l N "<pdf>" -` prints
page N). Cite page numbers when you rely on it.

### Step 5: decide

| Situation | Action |
|---|---|
| Correct and complete | Approve as is |
| Right in substance, wrong in form (name and place in one field, a typo) | Edit the data, then approve |
| Partly right | Edit out the doubtful part, approve the rest, and tell the sender what was left out and why |
| Plausible but unsourced, and it touches the book's generations or changes an established fact | Label `needs-info` and ask the sender for a source |
| The ancestor could not be found (`"anchor": ""`) | Find them on the tree, put their id in `anchor`; if they are not on the tree, `needs-info` |
| Same person as someone already on the tree | Edit it to point at the existing person (recipes below) |
| Duplicate of another suggestion | Merge the useful parts into one issue; close the other with `rejected` and a note "duplicate of #N" |
| Two suggestions contradict each other | Approve neither; ask both senders; record the outcome on both issues |
| Wrong, spam, or not about this family | Label `rejected`, close. No reply needed for spam |
| Needs something the form can't express (a profile page, a title in the book's style, a branch, "uncertain" links) | Approve what the form can carry, then make the rest by hand (section 7) |

Write the reasons on the issue as a comment before acting. It is the record of why the tree says
what it says.

### Step 6: edit the data, if needed

In GitHub: open the issue, **⋯ → Edit**, change the JSON between the ```` ````json ```` fences, save.

From the command line (safer: it checks the JSON and shows the review notes again):

```sh
python3 _build/inbox_merge.py data 12 > /tmp/12.json      # print the data
# edit /tmp/12.json
python3 _build/inbox_merge.py set-data 12 /tmp/12.json    # put it back; the summary gets a note
python3 _build/inbox_merge.py preview 12                  # check the result
```

The data format is in section 6, and common edits are in section 7.

### Step 7: approve and check the result

Add the label `approved` (GitHub: **Labels** in the issue's sidebar). From the command line:

```sh
gh api -X POST repos/JLaniado/laniado_family-inbox/issues/12/labels -f 'labels[]=approved'
```

Within about two minutes:
- The issue gets a comment "Added to <pull request>", listing what changed. The issue is labelled
  `merged` and closed.
- The pull request "Suggestions #12 from the inbox" opens in this repo, and its checks and preview run.
- Open the preview linked in the pull request, check it, add the label `preview checked`, and merge.
  The **Deploy site to GitHub Pages** run then finishes, and the change is on the site.
- If GitHub didn't let the workflow open the pull request, the comment links the page to open it
  yourself. To let it open them, turn on **Settings → Actions → General → Allow GitHub Actions to
  create and approve pull requests**.

If instead the issue is labelled `merge-failed`, its comment says why. Fix the data (Step 6) and add
`approved` again.

To watch from the command line:

```sh
gh api "repos/JLaniado/laniado_family/actions/workflows/inbox-merge.yml/runs?per_page=1" \
  --jq '.workflow_runs[0] | "\(.status) \(.conclusion) \(.html_url)"'
```

## 4. The tools

| Command | Does |
|---|---|
| `python3 _build/inbox_merge.py preview N` | Shows what approving #N would change, with review notes. Changes nothing. |
| `python3 _build/inbox_merge.py data N` | Prints #N's data. |
| `python3 _build/inbox_merge.py set-data N file.json` | Replaces #N's data with the file, after checking it. |
| `python3 _build/family.py --check` | Checks the whole tree: links, two parents at most, no loops, everyone connected. |
| `./_build/build.sh` | Rebuilds every page and the tree's data from `data/`. |
| `node inbox-worker/test/run.mjs` | Tests the Worker locally, with GitHub mocked. |

Locally these use the GitHub CLI (`gh`); in the workflow they use `INBOX_TOKEN`. The commands here use
`gh api` (GitHub's REST API) throughout, because it works everywhere `gh` is signed in, including
cloud agent sessions where other `gh` commands may be unavailable.

## 5. Checklists

### Correction (`correction`)

- [ ] Is it the right person? Open them on the tree. A changed **name** may really be a different person.
- [ ] **Dates:** born before died, plausible against parents and children. Years like "about 1850"
      are fine. Places in the place field, not in the year.
- [ ] **Hebrew name**: Hebrew or English letters are both fine (recipe below).
- [ ] **Parents:** at most two. Removing a parent must not cut a branch off (the merge refuses it if it does).
- [ ] **New people** in the relationships: not already on the tree under another spelling? Living or not?
- [ ] **Profile pages:** if the person has a page in `rabbis/`, the merge changes the tree, not the
      page's text. Update the page in `_build/` by hand if the correction affects it (section 7).
- [ ] Against the book, for the book's generations (rule 3).

### Memory (`memory`)

- [ ] About the person named, and kind or at least fair. It will be public, under the person's name.
- [ ] No contact details, and no private details of living people (health, addresses, quarrels).
- [ ] Facts in it that contradict the tree: query them rather than publish both.
- [ ] Attribution: `showName: true` shows the sender's name, otherwise "A family member".
      Respect what the sender chose.
- [ ] Length: trim with care if very long, keeping the sender's words. Long stories may deserve
      their own page (ask the editor).

### Family (`family`)

Sent from "Add your family" on the site: relatives of any kind around someone already on the tree (children,
brothers and sisters, husbands, wives and partners, parents, grandparents, aunts, uncles, cousins), by birth,
adoption or marriage. Older suggestions of this kind arrived as `new-line` (below).

- [ ] **Look at it in place.** The issue has a link, *See it on the tree*, that opens the live tree with the
      suggestion drawn as preliminary (dashed cards), exactly as the sender sees it. Only people with the link see it.
- [ ] **Where it starts.** `start` is the person the sender began from. Each new person hangs from `parents` or
      `spouses`, which name someone on the tree (`{"id": ...}`) or someone else in the suggestion (`{"ref": "n2"}`).
- [ ] **Loose links.** A relative with only `related` (for example a cousin whose aunt or uncle the sender didn't know)
      can't be placed by the merge. Find where they belong and give them `parents` or `spouses`, or remove them.
      `preview` lists them, and the merge refuses the suggestion until they are placed.
- [ ] **New parents for people on the tree** are in `links`. Check them against the sources, above all for the
      book's generations: they change someone already published.
- [ ] **Kinds.** A parent can be `adopted`, `step` or `foster`, and a spouse `partner` or `former`. The tree draws them
      like any parent or marriage; the kind is kept in the person's file.
- [ ] **Duplicates and living people:** as for a new line, below.
- [ ] **Changes by the sender.** Until you add `approved`, the sender can change the suggestion from the site.
      Each change rewrites the summary and data, and adds a comment with the version before. Once it is approved,
      the site no longer lets them change it.

### New line (`new-line`)

- [ ] **Anchor:** the right ancestor? Their id is in `"anchor"`. If the sender could not find them,
      `anchorText` describes them: search the tree (and the name index, `names.html`).
- [ ] **Duplicates:** does the anchor already have a child who is the first generation here? Then
      anchor the line on that child and drop the first generation (recipe below).
- [ ] **Generations:** each one is a child of the one before. Birth years should step down
      20–40 years at a time.
- [ ] **Hebrew names**: Hebrew or English letters are both fine (recipe below).
- [ ] **Living people** (most of a new line): they appear by name only. Spouses appear by name too.
      Confirm the sender is happy with that if they are someone else's living spouse.
- [ ] **Sender's relationship** matches the line (for example "great-grandson of X" means three
      steps from X).

## 6. The data block

Every suggestion has `"v": 1`, a `"type"`, an optional `"note"` for the editor, and
`"from": {name, email, relation, source, consent}`. The merge never publishes `from`.
Only `source` is used, in the new person's `sources`.

**A person** (in a line, or new in a correction):

```json
{ "en": "Given-name Surname", "he": "שם בעברית",
  "born": { "year": "about 1900", "place": "City" }, "died": { "year": "1970", "place": "City" },
  "living": false, "spouse": { "en": "Spouse's name" }, "note": "Anything short about them" }
```

`spouse` only exists in a line. `note` becomes the public `desc`, unless the person is living, in
which case it goes to the private records. `he` can be written in Hebrew or English letters: the
merge files it as `he` (Hebrew letters) or `heLatin` (English letters, shown in italics as how
the name sounds). A person may have both, as `"he"` and `"heLatin"`.

**Correction:**

```json
{ "v": 1, "type": "correction", "person": "y3", "personName": "Jacobo Laniado",
  "changes": { "born": { "from": null, "to": { "year": "1903", "place": "Jerusalem" } },
               "he":   { "from": "יעקב", "to": "יעקב דוד" } },
  "relations": {
    "spouses":  { "add": [ { "new": { "en": "Maria Azrak" } } ] },
    "children": { "add": [ { "id": "y3-2" } ], "remove": [ "y3-9" ] },
    "parents":  { "remove": [ "someone-id" ] } } }
```

Fields that can change: `en`, `he` (either script, filed as above), `heLatin`, `title`, `dates` (the text the tree shows, like "1899–1969"),
`born`, `died`, `desc`. An empty `to` removes the field.

**Memory:**

```json
{ "v": 1, "type": "memory", "person": "dovid-zion", "personName": "Dovid Zion Laniado",
  "memory": { "text": "…", "showName": true } }
```

**Family:**

```json
{ "v": 1, "type": "family", "start": "enrique-laniado-seade-1-1", "startName": "Enrique Laniado Seade",
  "people": [
    { "ref": "n1", "en": "…", "parents": [ { "id": "enrique-laniado-seade-1-1" }, { "id": "linda-cohen-1-2" } ], "living": true },
    { "ref": "n2", "en": "…", "spouses": [ { "ref": "n1", "kind": "partner" } ] },
    { "ref": "n3", "en": "…", "parents": [ { "ref": "n1" }, { "ref": "n2", "kind": "step" } ] },
    { "ref": "n4", "en": "…", "related": { "id": "y3-1", "how": "cousin", "text": "through his mother" } } ],
  "links": [ { "child": "y3-1", "parent": { "ref": "n5" }, "kind": "adopted" } ] }
```

Each person has the fields of a person above, a `ref`, and at most two `parents`. `links` gives someone already
on the tree a new parent from the suggestion. `related` (`sibling`, `cousin`, `aunt-uncle`, `grandparent`,
`grandchild`, `niece-nephew`, `in-law`, `other`) is only a description for you: replace it with `parents` or
`spouses` before approving. With no `start`, `startText` is the sender's description of where the family joins.

**Line:**

```json
{ "v": 1, "type": "line",
  "line": { "anchor": "y3-1", "anchorName": "Isaac", "anchorText": "",
            "people": [ { "en": "…" }, { "en": "…" } ] } }
```

`people[0]` is a child of the anchor, `people[1]` a child of `people[0]`, and so on.

New people get ids like `jaime-laniado-cohen-1-3` (name, issue number, order).

## 7. Recipes

**Hebrew name in English letters.** Many relatives can't type Hebrew, so this is accepted as is:
it is published as `heLatin`, in italics ("Haim · Hebrew name"). The form also has an on-screen
Hebrew keyboard (the א button) for those who want Hebrew letters. If you know the Hebrew spelling
for certain (the same name is already on the tree: `grep -l "Haviv" data/people/*.json`, or the
family confirms it), add it: put the Hebrew in `"he"` and the English-letter form in `"heLatin"`,
and both are shown. Never guess a spelling.

**The first generation of a line is already on the tree.** Set `"anchor"` to that person's id and
delete the first entry of `people`. If the submission adds facts about them, approve those as a
separate correction.

**Connect to an existing person instead of creating one.** In a correction, replace
`{ "new": { … } }` with `{ "id": "their-id" }`.

**Drop part of a suggestion.** Delete that entry (one `add` item, one generation at the end of a
line, one field under `changes`), and say so in your comment.

**Anchor unknown.** Search the tree for the description in `anchorText`. If you find the person, set
`"anchor"`. If not, `needs-info`: ask the sender for the names of that ancestor's parents and where
they lived, and look again.

**Place a relative with a loose link.** In a family suggestion, find the person they are related through
(the cousin's parent, the uncle's parent) on the tree or in the suggestion, and replace `"related"` with
`"parents": [{"id": "..."}]`. If that person isn't on the tree either, add them to `people` with their own `ref`
and parents. If you can't place them, delete them from `people` and tell the sender.

**Things the form can't carry.** Some facts need the data files themselves: a title in the
book's style, which `branch` ink a line uses, an uncertain parent
(`{"id": "x", "certainty": "uncertain"}`), `marriedChildOf` for a son-in-law whose own parents
aren't on the tree, `order` among siblings, or a `link` to a profile page. For these, edit
`data/people/<id>.json` directly, run `python3 _build/family.py --check` and `./_build/build.sh`,
and commit on a branch with a message that names the inbox issue ("…, from inbox #12"), then open a
pull request to `main` (see `docs/editing-guide.md`). The file format
is described at the top of `_build/family.py`. Profile pages are written in `_build/bios1.py`,
`_build/bios2.py` and `_build/pages*.py`.

**Undo a published merge.** On a new branch from `main`, revert the merge (`git revert -m 1 <sha>`
for a merged pull request), run `./_build/build.sh`, commit, push the branch and open a pull request.
Merging it republishes the site by itself.
Leave a comment on the inbox issue. Private records in the inbox can stay; they are not published.

**Nothing happened after approving.** Check **Actions → Merge approved suggestions** in this repo.
If no run started, the 30-minute schedule picks it up. To start it now:
**Run workflow** in the Actions tab, or
`gh api -X POST repos/JLaniado/laniado_family/actions/workflows/inbox-merge.yml/dispatches -f ref=main`. If runs fail
with "Cannot read the inbox", `INBOX_TOKEN` has expired or lost access: make a new one
(`inbox-worker/README.md`), then rerun.

## 8. A worked example: inbox #1

The first real suggestion (December 2026) was a line of two generations under Isaac (`y3-1`),
son of Jacobo, sent by a member of that branch. (Living people's dates and places are left out
here on purpose: this repository is public.)

1. **Read.** Enrique Laniado Seade, married Linda Cohen; his son Jaime Laniado Cohen, married
   Liann Tussie. All living, with birth years and places. No source: the sender's own family.
2. **Preview.** `preview 1` flagged both Hebrew names as written in English letters ("Haviv Ben
   Tziyyon", "Haim"), noted that all four were living and that both spouses would appear by name,
   and showed four new person files and two private records. The merge would succeed.
3. **Check.** Isaac had no children on the tree, so no duplicates. "Great-grandson of Jacobo"
   matched Jacobo → Isaac → Enrique → Jaime. The tree already spells the name Haviv Ben Tziyyon,
   for Jacobo's brother (`y6`), as חביב בן ציון.
4. **Decide.** The editor chose Hebrew letters (חביב בן ציון and חיים), confirmed for their own family,
   and to show the spouses by name. (Since then, names in English letters are also published as
   they are; at the time they would have shown in the Hebrew slot.)
5. **Edit.** The two `he` values in the data were replaced, then previewed again: no warnings left
   except the ones already decided.
6. **Record.** A comment on the issue listed the checks and the edits.
7. **Approve.** The label `approved` went on at 02:17:15. The merge started two seconds later, the
   site was republished, and the issue was closed as `merged`. Birth years and places went to the
   inbox's `records/`.
8. **Look.** The tree showed Isaac → Enrique → Jaime with their wives beside them, no dates. It
   also revealed a bug the review could not have caught: generation 14 was the first to need the
   Hebrew numeral י״ד, which the tree did not know yet. It was fixed the same day.

## Photos, documents and attachments

Any suggestion can carry up to six attached files (JPG, PNG, HEIC, TIFF, WebP or PDF, 25 MB in all), and
the "Share a photo or document" form (label `document`) exists just for them. The inbox stores the files
in the private inbox repository under `uploads/<issue number>/` and lists them, with previews, at the top
of the issue. They never touch this public repository until an editor puts one there.

The form sends the suggestion first and then each file on its own, so the issue appears a moment before
its files. If the top line still says the attachments are "on their way", or says some "did not arrive",
the sender's browser stopped partway; look in `uploads/<issue number>/` and, if a file is missing, ask the
sender for it (the form already told them to send it again).

Documents are added by hand; approving a `document` issue changes nothing and the merge run will say so.
To use one:

1. Read the sender's description, and check the box at the end: if they asked for "the editors' reference
   only", the file may inform the text but must not be shown on the site.
2. Never publish a photo of a living person, or a document that shows a living person's dates, address or
   other details, without that person's agreement (see the privacy rule in `CLAUDE.md`).
3. To show it, copy the file into `assets/images/`, make it a sensible size (about 1600 px on the long side),
   and add it to the person's page in `_build/` with a caption that names the sender as the source, e.g.
   "Courtesy of Ana Laniado". Build, commit, and push.
4. Reply to the sender, then close the issue.
