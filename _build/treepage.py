import sys; sys.path.insert(0, sys.argv[1])
from tpl import page, SEARCH_ICON
import family as FAM

FAM.write_js()

legend = "".join(
    f'<button type="button" class="b-{k}" data-branch="{k}" aria-pressed="false" title="{b["desc"]}"><i></i>{b["en"]}</button>'
    for k, b in FAM.BRANCHES.items())
keys = ('<span class="key"><svg viewBox="0 0 22 6"><path d="M1 3h20" stroke="#776b5d" stroke-width="1.6" stroke-dasharray="4 3"/></svg>uncertain</span>'
        '<span class="key"><svg viewBox="0 0 22 6"><path d="M1 1.5h20M1 4.5h20" stroke="#776b5d" stroke-width="1.6" stroke-dasharray="1 3" stroke-linecap="round"/></svg>by marriage</span>')


def outline(n, depth=0):
    name = n["en"] if n["en"] != "(daughter)" else "A daughter"
    bits = f'<a href="{n["link"]}">{name}</a>' if n.get("link") else name
    if n.get("title"):
        bits += f', <em>{n["title"]}</em>'
    if n.get("he"):
        bits += f'<span class="heb" lang="he">{n["he"]}</span>'
    if n.get("dates"):
        bits += f'<span class="o-d">{n["dates"]}</span>'
    if n.get("rel") == "in-law":
        sp = FAM.NODES.get(n.get("spouse") or "")
        bits += f'<span class="o-d">married to {"a daughter" if sp["en"] == "(daughter)" else sp["en"]}</span>' if sp else '<span class="o-d">by marriage</span>'
    kids = n.get("children", [])
    if not kids:
        return f'<li class="leaf">{bits}</li>'
    inner = "".join(outline(c, depth + 1) for c in kids)
    return f'<li><details{" open" if depth < 3 else ""}><summary>{bits}</summary><ul>{inner}</ul></details></li>'


explorer = f"""
<section class="explorer" aria-label="Family tree explorer">
  <div class="ex-canvas" tabindex="0" role="application" aria-roledescription="family tree"
       aria-label="The Laniado family tree. Click a name, or use the search box. With a person selected, the arrow keys move to the parent, children and siblings. Plus and minus zoom. An outline of the whole tree follows below."></div>
  <div class="ex-axis" aria-hidden="true"></div>
  <div class="ex-top">
    <div class="ex-title">
      <h1>Family tree <span class="heb" lang="he">אילן יוחסין</span></h1>
      <p><em>Ilan yuchasin</em>, the tree of lineage · {len(FAM.NODES)} people, Spain to the Americas</p>
    </div>
    <div class="ex-search" role="search">
      {SEARCH_ICON}
      <input type="search" placeholder="Find a person, in English or Hebrew" aria-label="Find a person in the tree" autocomplete="off" spellcheck="false">
      <div class="ex-results" role="listbox" aria-label="People found"></div>
    </div>
  </div>
  <div class="ex-legend" aria-label="Highlight a branch">{legend}{keys}</div>
  <div class="ex-zoom" role="group" aria-label="Zoom">
    <button type="button" data-zoom="in" aria-label="Zoom in">+</button>
    <button type="button" data-zoom="out" aria-label="Zoom out">−</button>
    <button type="button" data-zoom="fit" aria-label="Show the whole tree"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4"/></svg></button>
    <button type="button" data-zoom="home" aria-label="Back to the beginning"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="8" cy="8" r="5.5"/><circle cx="8" cy="8" r="1.5" fill="currentColor"/></svg></button>
  </div>
  <div class="ex-mini" aria-hidden="true" title="Overview: click or drag to move"></div>
  <p class="ex-hint" aria-hidden="true">Drag to move · pinch or Ctrl + scroll to zoom · click a name</p>
  <aside class="ex-drawer" aria-label="Details of the selected person">
    <div class="dr-top"></div>
    <button class="dr-x" type="button" aria-label="Close details">✕</button>
    <div class="dr-body"></div>
    <div class="dr-foot" aria-label="Help build the tree"></div>
  </aside>
  <p class="ex-live visually-hidden" aria-live="polite"></p>
</section>
"""

below = f"""
<div class="outline-wrap">
  <div class="two-col">
    <div>
      <h2 class="section-title" style="margin-top:0">How to read the tree</h2>
      <div class="lede-block" style="font-size:18px">
        <p>Each branch has its own ink. Oxblood is the line of the chief rabbis of Aleppo, indigo the
        line that went up to Jerusalem, verdigris the Malchi Shuvah branch that reached the Americas,
        ochre the sons-in-law, and umber the two ancestors who came from Spain.</p>
        <p>The ringed seal on a card gives the generation as the family counted it, from the Ba'al
        HaKelim, in Hebrew numerals: [[א׳]] is the first, [[י״ב]] the twelfth. Filled seals mark the chief
        rabbis. Dashed lines are links the sources are unsure of. Dotted double lines are marriages.</p>
        <p>A number under a card, like <strong>+12</strong>, means a family is folded up. Click it to
        open it. Every profile page links back here, to its own place in the tree.</p>
      </div>
      <h2 class="section-title">The family's own chart</h2>
      <p>This handwritten chart, [[שושלת משפחת לניאדו]] (<em>shoshelet mishpachat Laniado</em>, the
      lineage of the Laniado family), comes from <em>LaKedoshim Asher BaAretz</em>. It numbers the
      chief rabbis in its own way. Where it and the written history differ, the tree follows
      <em>Likutei HaMelitz</em>, and the profile pages explain the disagreement.</p>
    </div>
    <figure class="plate">
      <img src="assets/images/family-tree-manuscript.png" alt="Handwritten Hebrew genealogical chart of the Laniado family" width="1633" height="2273" loading="lazy">
      <figcaption>[[שושלת משפחת לניאדו]], from <em>LaKedoshim Asher BaAretz</em></figcaption>
    </figure>
  </div>

  <h2 class="section-title" id="outline">The whole tree as a list</h2>
  <p class="note">The same family, as an outline. Open a name to see the next generation.</p>
  <nav class="outline" aria-label="Family tree outline"><ul>{outline(FAM.tree)}</ul></nav>

  <div class="invite">
    <div>
      <h2>Help build the tree</h2>
      <p>Is a date wrong, a marriage missing, or your own family not here yet? Send it to the family's editor.
      Every suggestion is checked before it joins the tree.</p>
    </div>
    <div class="ct-row"><a class="btn" href="contribute.html#line">Add your family <span class="arr">→</span></a>
    <a class="btn ghost" href="contribute.html#correct">Suggest a correction</a>
    <a class="btn ghost" href="contribute.html#memory">Share a memory</a></div>
  </div>
</div>
"""

page("family-tree.html", "Family tree — The Laniado Family",
     "Explore the Laniado family tree: ninety people from Shmuel HaRishon, an exile from Spain, to the 20th century in Israel and the Americas.",
     "tree", explorer + below,
     "Genealogy from <em>Likutei HaMelitz</em>, [[לקדושים אשר בארץ]] (<em>LaKedoshim Asher BaAretz</em>) and family members.",
     main_class="full", head_extra='<link rel="stylesheet" href="assets/css/family.css">\n', progress=False,
     scripts=("assets/js/family-data.js", "assets/js/inbox-config.js", "assets/js/pending.js", "assets/js/tree.js"))
