"""Build family-stories.html and one page per story in stories/, from data/stories/*.json.

These are modern anecdotes from family memory, not from the books. Each story file holds:
  id          the page's name: stories/<id>.html (its permanent link; to rename it, put the old id in oldIds)
  oldIds      earlier ids, whose pages now send readers to the new address
  title       the story's title
  summary     one or two sentences, shown on the list and when the link is shared
  toldBy      the id of the relative who tells it, if they are on the tree; toldByName their name
  branch      the branch whose colour the page takes
  people      [{"id", "name", "role", "main"}] everyone on the tree the story is about, in order;
              the tree and their profile pages link back to the story
  text        the story, one paragraph per entry, in the teller's own words
  sources     where the text came from
"""
import sys, html as H
sys.path.insert(0, sys.argv[1])
from tpl import page
import family as FAM

E = H.escape
STORIES = FAM.STORIES
HE = "סיפורי המשפחה"


def person_link(who, prefix):
    return f'{prefix}family-tree.html#{who["id"]}'


def main_person(s):
    return next((w for w in s["people"] if w.get("main")), s["people"][0] if s["people"] else None)


def told_by(s, prefix):
    name = E(s.get("toldByName", ""))
    if s.get("toldBy") in FAM.NODES:
        return f'Told by <a href="{prefix}family-tree.html#{s["toldBy"]}">{name}</a>'
    return f"Told by {name}" if name else "From family memory"


# ---------------------------------------------------------------- one page per story
for s in STORIES:
    b = s.get("branch", "aleppo")
    rows = []
    for w in s["people"]:
        n = FAM.NODES.get(w["id"], {})
        cls = f'b-{n.get("branch", b)}' + (" me" if w.get("main") else "")
        rows.append(f'<li class="{cls}"><a href="{person_link(w, "../")}">{E(w.get("name") or n.get("en", ""))}'
                    f'<span class="g">{E(w.get("role", ""))}</span></a></li>')
    first = ' class="initial-p"'
    paras = "\n".join(f"  <p{first if i == 0 else ''}>{E(t)}</p>" for i, t in enumerate(s["text"]))
    mp = main_person(s)
    chips = ""
    if mp:
        chips = (f'<div class="chips"><a class="chip b-{b}" href="{person_link(mp, "../")}"><i></i>'
                 f'{E(mp.get("name") or FAM.NODES[mp["id"]]["en"])} · see in the tree</a>'
                 f'<a class="chip" href="../family-stories.html">All family stories</a></div>')
    content = f"""
  <p class="crumbs"><a href="../index.html">Home</a> / <a href="../family-stories.html">Family stories</a> / {E(s["title"])}</p>
  <div class="bio-layout">
  <aside class="spine b-{b}" aria-label="People in this story">
    <h2>People in this story</h2>
    <ol>{"".join(rows)}</ol>
    <a class="tree-link" href="../family-tree.html#{mp["id"] if mp else ""}">See them in the family tree →</a>
  </aside>
  <article class="bio-article story-page">
  <div class="bio-header b-{b}">
    <p class="folio"><span class="heb" lang="he">{HE}</span> · Family stories</p>
    <h1 class="page-title">{E(s["title"])}</h1>
    <div class="dates-role">{told_by(s, "../")}</div>
    {chips}
  </div>
{paras}
  <p class="note" style="margin-top:40px">This story comes from family memory, in the teller's own words. Do you have a
    story, a document or a photo of your own? <a href="../contribute.html#memory">Share a memory</a> or
    <a href="../contribute.html#document">send a document</a>, or
    <button type="button" class="f-contact" data-contact>contact us</button>.</p>
  </article>
  </div>
"""
    page(f"stories/{s['id']}.html", f"{s['title']} — The Laniado Family", E(s["summary"]), "stories", content,
         f'{E("; ".join(s.get("sources", [])))}. <a href="../family-stories.html">All family stories</a>',
         main_class="wide")

# ---------------------------------------------------------------- old links
# A story that changed its address keeps its old one ("oldIds") as a page that sends readers on,
# so links already shared keep working.
from tpl import SITE_URL
import os
for s in STORIES:
    for old in s.get("oldIds", []):
        new = f"{s['id']}.html"
        path = f"stories/{old}.html"
        page(path, f"{s['title']} — The Laniado Family", E(s["summary"]), "stories", f"""
  <p class="crumbs"><a href="../index.html">Home</a> / <a href="../family-stories.html">Family stories</a></p>
  <div class="stories-one">
    <h1 class="page-title">{E(s["title"])}</h1>
    <p class="lede-block">This story has a new address: <a href="{new}">{E(s["title"])}</a>.</p>
  </div>
""", "Stories from family members, in their own words.", main_class="wide",
             head_extra=f'<meta http-equiv="refresh" content="0; url={new}">\n')
        full = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), path)
        html = open(full, encoding="utf-8").read().replace(SITE_URL + path, SITE_URL + "stories/" + new)
        open(full, "w", encoding="utf-8").write(html)

# ---------------------------------------------------------------- the list
items = []
for i, s in enumerate(STORIES):
    who = ", ".join(E(w.get("name") or FAM.NODES[w["id"]]["en"]) for w in s["people"] if w.get("main"))
    items.append(f"""
    <article class="story b-{s.get("branch", "aleppo")}" id="{s["id"]}" data-s-k="Story" data-s-t="{E(s["title"])}" data-s-d="{E(s["summary"])}" data-s-u="stories/{s["id"]}.html">
      <h2><a href="stories/{s["id"]}.html">{E(s["title"])}</a></h2>
      <p>{E(s["summary"])}</p>
      <p class="s-who">{told_by(s, "")}{" · about " + who if who else ""} · <a href="stories/{s["id"]}.html">Read the story →</a></p>
    </article>""")

content = f"""
  <p class="crumbs"><a href="index.html">Home</a> / Family stories</p>
  <div class="stories-one">
      <h1 class="page-title">Family stories</h1>
      <p class="page-he" lang="he">{HE}<span class="tr" lang="en">Modern anecdotes, from family memory</span></p>
      <div class="lede-block">
        <p>
          The <a href="anecdotes.html">anecdotes</a> on this site come from the rabbinic books. The stories
          here come from the family's own memory: told by the relatives who lived them or heard them, in
          their own words. Each one links to the people it is about on the <a href="family-tree.html">family
          tree</a>, and their place on the tree links back to it.
        </p>
      </div>
{"".join(items)}
      <div class="placeholder-note">
        Do you have a family story, or a document or photo that goes with one? <a href="contribute.html#memory">Share
        a memory</a> or <a href="contribute.html#document">send a document</a> on the site, or
        <button type="button" class="f-contact" data-contact>contact us</button>.
      </div>
  </div>
"""
page("family-stories.html", "Family stories — The Laniado Family",
     "Modern anecdotes from the Laniado family's own memory, told by the relatives who lived them.",
     "stories", content,
     "Stories from family members, in their own words.",
     main_class="wide")
