# The Laniado Family site

A static site about the Laniado family: exiles from Spain, chief rabbis of Aleppo, a Jerusalem line,
and descendants in Israel and the Americas. It is built from Python sources in `_build/` and the
family data in `data/`, and published with GitHub Pages at https://laniadofamily.com/
from `main`.

## Layout

| Path | What it is |
|---|---|
| `data/people/<id>.json` | One file per person: the family tree's source of truth (format at the top of `_build/family.py`) |
| `data/memories/<id>.json` | Approved memories, by person |
| `data/branches.json` | The five branches and their inks |
| `_build/` | Page builders (`tpl.py` is the shared template), `family.py` (tree), `inbox_merge.py` (suggestions) |
| `*.html`, `rabbis/*.html`, `assets/js/*-data.js`, `assets/js/search-index.js` | Generated. Edit the builders, not these |
| `assets/css/style.css`, `assets/js/*.js` (other than the data files) | Hand-written styles and scripts |
| `inbox-worker/` | Cloudflare Worker that turns site suggestions into issues in the private inbox |
| `source-documents/` | The book (*Likutei HaMelitz*) and notes. For checking facts only; never published |
| `docs/` | Guides for editors and agents |

## Commands

```sh
./_build/build.sh                       # rebuild every page and the data files
python3 _build/family.py --check        # validate the tree
python3 _build/inbox_merge.py preview N # what approving inbox suggestion #N would change
node inbox-worker/test/run.mjs          # test the Worker locally
python3 -m http.server 8123             # look at the site locally
```

Only the Python standard library is used. After changing anything in `_build/` or `data/`, run the
build and commit the generated files with it.

## Rules

- **Content comes from sources.** The book, *LaKedoshim Asher BaAretz*, the family's own documents,
  and family members. Retell with short quotes and page numbers; never invent facts, dates or Hebrew.
  For the book's generations, the book wins unless a source says otherwise, and disagreements are
  written down, not silently resolved.
- **Family tradition is kept, labeled.** Stories from the family document ("Copy of Laniado") or from
  relatives that the books don't record go in `<aside class="tradition">`; where the books tell it
  otherwise, `<aside class="tradition" data-v="differs">`, with the book's version in the main text and
  a `source-note` below the box. Never delete a tradition because a book disagrees. The policy is on
  the Sources page (`_build/pages4.py`).
- **Living people are private.** They appear on the site by name only. Their dates, places, notes
  and senders' emails live in the private repo `JLaniado/laniado_family-inbox`, never in this
  public repo.
- **The Pages deploy publishes the working tree, minus** `data/`, `_build/`, `inbox-worker/`,
  `source-documents/`, `docs/`, `CLAUDE.md`, `AGENTS.md` and dot-folders (see `.github/workflows/pages.yml`).
  Keep it that way when adding folders.
- **Approving a suggestion puts it in a pull request,** which goes live once its preview is checked and it
  is merged. Agents prepare and recommend, and add the `approved` label only with the editor's go-ahead.

## Making changes

Changes reach `main` only through pull requests: a branch, a pull request, checks, a preview link to
look at on a computer and a phone, the label `preview checked`, then the merge. Content changes merge
on their own; changes to how the site looks or works wait for Jaime's approval. The steps and what to
edit for each kind of change are in `docs/editing-guide.md`. Run
`python3 -m unittest discover -s _build/tests -v` before opening a pull request.

## Reviewing suggestions from the site

Follow `docs/reviewing-suggestions.md`. The `/review-suggestions` skill walks through it.
