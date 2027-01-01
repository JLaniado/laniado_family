# Editing the site

This guide is for family members who edit laniadofamily.com, and for the AI agents that help them.
It covers what to edit for each kind of change, how to check it, and how a change reaches the
live site.

## How a change reaches the site

The live site is published from the `main` branch. Nobody pushes to `main` directly: every change
goes through a pull request.

1. **Start a branch** from the latest `main` (for example `edit/dovid-zion-dates`). Push it to this
   repository, not to a fork, so the preview can be published.
2. **Make the edit** (below), run the build, and commit the build's output with it.
3. **Open a pull request** into `main`. Three things happen on their own:
   - **Checks** build the site and run its tests and a browser check on a computer-sized and a
     phone-sized screen.
   - **A preview** of the whole site with your changes is published, and its link is posted as a
     comment in the pull request.
   - **The changes are sorted.** Content (text, the family tree, profiles, photos) gets the label
     `content only`. A change to how the site looks or works (styles, scripts, the shared template,
     the build, the checks) gets `needs Jaime` and waits for Jaime's approval.
4. **Look at the preview** on a computer and on a phone. Check the pages you changed. When it looks
   right, add the label `preview checked`. Each new push takes the label off, so look again after
   every change.
5. **Merge.** Content merges as soon as the checks pass and the label is on. With `needs Jaime`, the
   merge button opens once Jaime approves. The live site updates a minute or two after the merge, and
   the preview is taken down.

## What to edit

The pages are generated. Edit the sources below, never the `.html` files or `assets/js/*-data.js`
directly: the build overwrites them, and the checks fail when they don't match a fresh build.

| To change | Edit |
|---|---|
| A person on the family tree: name, Hebrew name, parents, spouses, description | `data/people/<id>.json` (the format is at the top of `_build/family.py`) |
| Add someone to the tree | a new `data/people/<id>.json`, linked from a parent through `parents` |
| A rabbi's or a branch's profile page | the `bio("<slug>", ...)` call for it in `_build/bios1.py` or `_build/bios2.py` |
| The rabbis' index and the generations | `_build/pages1.py` |
| A family story (a modern anecdote from family memory) | a new `data/stories/<id>.json` (the format is at the top of `_build/stories.py`). Its page is `stories/<id>.html`, and the tree and profiles of the people it lists link to it |
| Anecdotes, Sifrei Kodesh, Places, Diaspora, Records, Sources | `_build/pages2.py`, `pages3.py`, `pages4.py` (search for the page's title) |
| The home page | `_build/home.py` |
| The hospital page, the name index | `_build/hospital.py`, `_build/names.py` |
| A photo | add it to `assets/images/` (JPEG or PNG, under 3 MB, about 1600 px wide is plenty) |
| Styles, scripts, the header and footer, the build | `assets/css/`, `assets/js/`, `_build/tpl.py` and the other files in `_build/`. These go to Jaime for approval |

### Text on a page

Find the paragraph in the builder file and change the words inside the HTML. Keep the tags and
classes that are already there (`<p>`, `<em>`, `<span class="heb" lang="he">`, `<aside class="tradition">`),
so the page keeps its look. New markup, inline styles or scripts in these files count as a design
change and go to Jaime.

### A new profile page

1. Copy an existing `bio(...)` call in `_build/bios1.py` or `_build/bios2.py` (Dovid Zion's is a good
   model) and change the slug, names, dates and text. The slug becomes `rabbis/<slug>.html`.
2. Point the person's tree record at it: `"link": "rabbis/<slug>.html"` in `data/people/<id>.json`.
3. Add the page to the rabbis' index in `_build/pages1.py`, next to its neighbours, and set the
   `prev`/`nxt` links of the pages before and after it.

### The family tree

Each person is one JSON file in `data/people/`. The file name is the id. Siblings aren't stored: they
are the people who share parents. Check the tree with `python3 _build/family.py --check`.

## Rules for the content

- **Content comes from sources:** the book (*Likutei HaMelitz*), *LaKedoshim Asher BaAretz*, the family's
  own documents and family members. Never invent facts, dates or Hebrew spellings.
- **Family traditions are kept and labelled** in `<aside class="tradition">`. Where a book tells it
  differently, use `data-v="differs"`; never delete a tradition because a book disagrees.
- **Living people appear by name only.** Their dates, places, notes and anyone's email address go to
  the private repository `JLaniado/laniado_family-inbox`, never here. The checks fail if a living
  person's record has dates or a description.
- **`source-documents/` is for checking facts** and is never published.

## Commands

```sh
./_build/build.sh                                 # rebuild every page after any edit
python3 -m unittest discover -s _build/tests -v   # the same tests the pull request runs
python3 _build/family.py --check                  # check the family tree
python3 -m http.server 8123                       # look at the site at http://localhost:8123
```

Only Python's standard library is needed. Commit the files the build changes together with your edit.

## When a check fails

Open the check in the pull request: its message says what to fix. The common ones:

- **Build and test: files don't match a fresh build.** Run `./_build/build.sh` and commit what it changes.
- **Build and test: broken links or images.** A link points to a page or file that doesn't exist.
- **Browser check.** A page threw a script error, a file is missing, or a page is wider than a phone
  screen. The screenshots are attached to the check run.
- **Preview reviewed.** Look at the preview and add the label `preview checked`.
- **Design review.** The change touches how the site looks or works and is waiting for Jaime.

## Suggestions from the site

Suggestions sent from the site's forms arrive as issues in `JLaniado/laniado_family-inbox`. Reviewing
them is a separate flow, described in `docs/reviewing-suggestions.md`. Adding the label `approved`
there opens a pull request here with the suggestion applied. Like any other change, it goes live once
someone checks its preview, adds `preview checked` and merges it.
