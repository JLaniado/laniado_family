"""The family archive: books, photos, letters and papers the family has sent, each checked before it is listed.

Reads the catalog in data/archive/*.json (one file per item, written by the archive review once an item
passes) and writes family-archive.html and assets/js/archive-data.js, which the page's filters read.
The files themselves live in the public archive bucket; the catalog only points to them.

An item looks like this (only id, kind, title and description are required):
  {"id": "sefer-zikaron-1932", "kind": "book", "title": "Sefer Zikaron", "he": "ספר זכרון",
   "date": "1932", "decade": 1930, "place": "Aleppo", "language": "Hebrew",
   "people": ["meir-hasofer"], "peopleText": "Others named in it",
   "description": "What it is, in a few sentences.", "added": "2026-12-20",
   "thumb": "https://.../thumb.jpg", "catalogOnly": false, "credit": "From the family of ...",
   "note": "Shown in place of the files when an item has none, for example a book not yet scanned.",
   "files": [{"name": "Sefer Zikaron.pdf", "url": "https://.../sefer-zikaron.pdf", "size": 104857600, "pages": 212}]}
"""
import sys, os, json, glob, re, html as H
sys.path.insert(0, sys.argv[1])
from tpl import page, ROOT
import family as FAM

KINDS = {"book": "Books", "photo": "Photos", "document": "Documents", "letter": "Letters", "research": "Research and trees", "other": "Other"}
ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")


def load(folder):
    """Every catalog entry in folder, checked, newest first. A bad entry stops the build with its file name."""
    items = []
    for path in sorted(glob.glob(os.path.join(folder, "*.json"))):
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            it = json.load(f)
        for k in ("id", "kind", "title", "description"):
            if not isinstance(it.get(k), str) or not it[k].strip():
                raise SystemExit(f"data/archive/{name}: '{k}' is missing")
        if not ID.match(it["id"]) or name != it["id"] + ".json":
            raise SystemExit(f"data/archive/{name}: the id must be the file's name, in lower case with hyphens")
        if it["kind"] not in KINDS:
            raise SystemExit(f"data/archive/{name}: kind must be one of {', '.join(KINDS)}")
        for pid in it.get("people", []):
            if pid not in FAM.PEOPLE:
                raise SystemExit(f"data/archive/{name}: '{pid}' is not anyone on the tree")
        for fl in it.get("files", []):
            if not str(fl.get("url", "")).startswith("https://"):
                raise SystemExit(f"data/archive/{name}: every file needs an https address")
        if it.get("thumb") and not str(it["thumb"]).startswith("https://"):
            raise SystemExit(f"data/archive/{name}: the thumbnail needs an https address")
        items.append(it)
    # newest additions first; items added together keep the order of their dates, oldest first
    items.sort(key=lambda i: (i.get("date", ""), i["id"]))
    items.sort(key=lambda i: i.get("added", ""), reverse=True)
    return items


def public(it):
    """What the page needs: living relatives are shown by name only, as everywhere on the site."""
    out = {k: it[k] for k in ("id", "kind", "title", "he", "date", "decade", "place", "language", "peopleText",
                              "description", "thumb", "catalogOnly", "note", "credit", "added") if it.get(k) not in (None, "")}
    if "decade" not in out:
        m = re.search(r"(1[5-9]|20)\d\d", it.get("date", ""))
        if m:
            out["decade"] = int(m.group(0)) // 10 * 10
    out["people"] = [{"id": p, "en": FAM.PEOPLE[p]["en"], "b": FAM.NODES[p]["branch"]} for p in it.get("people", [])]
    if not it.get("catalogOnly"):
        out["files"] = [{k: f[k] for k in ("name", "url", "size", "pages") if f.get(k) not in (None, "")} for f in it.get("files", [])]
    return out


if __name__ == "__main__":
    items = [public(i) for i in load(os.path.join(ROOT, "data", "archive"))]
    js = ("/* Generated from data/archive by the site's build: the family archive's catalog. */\n"
          "window.LANIADO_ARCHIVE = " + json.dumps(items, ensure_ascii=False, separators=(",", ":")) + ";\n")
    with open(os.path.join(ROOT, "assets/js/archive-data.js"), "w", encoding="utf-8") as f:
        f.write(js)
    print("wrote assets/js/archive-data.js,", len(items), "items")

    kind_opts = "".join(f'<option value="{k}">{H.escape(v)}</option>' for k, v in KINDS.items())
    # each item is also a search entry, so the site's quick search finds books by title
    marks = "".join(
        f'<span hidden data-s-k="Archive" data-s-t="{H.escape(i["title"])}" data-s-d="{H.escape(KINDS[i["kind"]][:-1] if i["kind"] != "other" else "Archive item")}'
        f'{H.escape(", " + i["date"]) if i.get("date") else ""}" data-s-u="family-archive.html#{i["id"]}"></span>' for i in items)

    body = f"""
  <p class="crumbs"><a href="index.html">Home</a> / The family archive</p>
  <h1 class="page-title">The family archive</h1>
  <p class="page-he" lang="he">ארכיון המשפחה<span class="tr" lang="en">Archiyon hamishpacha: the family's archive</span></p>
  <div class="lede-block">
    <p>Books, photo albums, letters and papers that the family has kept, in full, for anyone to read.
    Every item is checked before it is listed here: it is described and labelled so it can be found,
    and copies of what is already here, damaged files and things that don't belong are set aside.</p>
    <p><a class="btn" href="contribute.html#archive">Add to the archive <span class="arr">→</span></a></p>
  </div>
{marks}
  <noscript><p class="placeholder-note">The archive's search needs JavaScript.</p></noscript>
  <form class="ar-filters" role="search" aria-label="Search the archive" hidden>
    <label class="ar-q"><span class="ct-l">Search</span><input type="search" name="q" placeholder="A title, a person, a place" autocomplete="off"></label>
    <label><span class="ct-l">Kind</span><select name="kind"><option value="">All kinds</option>{kind_opts}</select></label>
    <label><span class="ct-l">Person</span><select name="person"><option value="">Anyone</option></select></label>
    <label><span class="ct-l">Decade</span><select name="decade"><option value="">Any time</option></select></label>
    <label><span class="ct-l">Language</span><select name="language"><option value="">Any language</option></select></label>
  </form>
  <p class="ar-count" aria-live="polite"></p>
  <ul class="ar-grid" aria-label="Archive items"></ul>
  <div class="ar-empty" hidden>
    <p class="ct-seal big" lang="he" aria-hidden="true">ארכיון</p>
    <h2>The archive opens with the first things the family sends</h2>
    <p>Nothing has been added yet. If you have a book, an album, letters or family papers, they can be the first.</p>
    <a class="btn" href="contribute.html#archive">Add to the archive <span class="arr">→</span></a>
  </div>

  <h2 class="section-title" id="what-belongs">What belongs in the archive</h2>
  <ul class="works-list">
    <li>Books by or about the family, including the rabbis' sefarim and memorial books</li>
    <li>Photographs and albums, with whoever and wherever can be named</li>
    <li>Letters, ketubot, certificates, records and other family papers</li>
    <li>Research and family trees, including drafts and notes</li>
  </ul>
  <p>Things with no tie to the family, adverts, and anything hurtful or private about someone are not listed.
  Photos and papers about living relatives wait for an editor, and are shown only with the family's agreement.
  Published books still under copyright are listed with a description but without the full text.</p>

  <h2 class="section-title" id="how-it-works">How an item joins the archive</h2>
  <ol class="ct-steps">
    <li><b>Someone in the family sends it.</b> From <a href="contribute.html#archive">Add to the family archive</a>,
    with a few words about what it is.</li>
    <li><b>It is checked.</b> The file is opened to make sure it is whole, compared with what the archive already has,
    described, and labelled with its people, places, dates and language.</li>
    <li><b>It is listed here.</b> Anything unclear waits for an editor, who may write to the sender with a question.</li>
  </ol>
  <div class="source-note">
    <strong>Something wrong?</strong> If an item is mislabelled, is a copy of another, or shouldn't be here,
    use <button type="button" class="f-contact" data-contact>Contact us</button> and name the item.
  </div>
"""

    page("family-archive.html", "The family archive — The Laniado Family",
         "Books, photo albums, letters and papers kept by the Laniado family, in full, each checked and labelled before it is listed.",
         "archive", body,
         "Every item in the archive is checked and labelled before it is listed.",
         main_class="ar-main", scripts=("assets/js/archive-data.js", "assets/js/archive.js"))
