"""The name index: every person on the site, A to Z, like the index at the back of the book."""
import sys, os, re, html as H
sys.path.insert(0, sys.argv[1])
from tpl import page, ROOT
import family as FAM

entries = []   # (sort key, name, descriptor, hebrew, url, kind)


def short(desc):
    d = re.split(r"(?<=[.;])\s", desc or "")[0].rstrip(".;")
    return d if len(d) < 110 else d[:107].rsplit(" ", 1)[0] + "…"


for n in FAM.NODES.values():
    if n["en"] == "(daughter)":
        continue
    name = n["en"]
    first = name.replace(" Laniado", "")
    g = n["row"] - 1
    bits = [n["title"]] if n.get("title") else []
    if n.get("dates"):
        bits.append(n["dates"])
    bits.append("ancestor" if g < 1 else f"generation {g}")
    desc = " · ".join(bits)
    if not n.get("title"):
        desc = short(n.get("desc")) + " · " + desc
    url = n["link"] if n.get("link") else f"family-tree.html#{n['id']}"
    entries.append((first.lower(), name, desc, n.get("he", ""), url, "Profile" if n.get("link") else "Tree"))

s = open(os.path.join(ROOT, "records.html"), encoding="utf-8").read()
for m in re.finditer(r'<tr id="(rec-\d+)" data-s-k="Record" data-s-t="([^"]*)" data-s-h="([^"]*)" data-s-d="([^"]*)"', s):
    rid, t, h, d = m.groups()
    t = H.unescape(t)
    place = H.unescape(d).split(".")[0]
    entries.append((t.lower(), t + " Laniado" if "Laniado" not in t else t, "known from a gravestone · " + place, H.unescape(h), f"records.html#{rid}", "Record"))

SEE = [("Ba'al HaKelim", "Shmuel, the Ba'al HaKelim", "rabbis/shmuel-baal-hakelim.html"),
       ("HaMusmach", "Avraham, the Ordained Rav", "rabbis/avraham-hamusmach.html"),
       ("HaDarshan", "Avraham, the Preacher", "rabbis/avraham-hadarshan.html"),
       ("MaHaRaShal", "Refael Shlomo, author of Beis Dino shel Shlomo", "rabbis/refael-shlomo-beit-dino.html"),
       ("Señor Chacham", "Refael Shlomo, the MaHaRaShal", "rabbis/refael-shlomo-beit-dino.html"),
       ("Mar Kashisha", "Shlomo, the Elder Rav", "rabbis/shlomo-hazakein.html"),
       ("HaMufla", "Shmuel, the Wondrous Rav", "rabbis/shmuel-hamufla.html"),
       ("HaMechaven", "Avraham, who prayed with kavanot", "rabbis/avraham-hamechaven.html"),
       ("HaSofer", "Meir, the Scribe", "rabbis/meir-hasofer.html"),
       ("Magen Avraham", "Avraham son of Yitzchak", "rabbis/sons-in-law.html"),
       ("Malchi Shuvah", "the branch of the author of Shulchan HaMelech", "rabbis/shulchan-hamelech.html"),
       ("Chacham Dovid", "Dovid Zion Laniado", "rabbis/dovid-zion.html"),
       ("Vayizra Yitzchak", "Hacham Yitzchak Laniado", "rabbis/yitzchak-vayizra-yitzchak.html")]
for k, target, url in SEE:
    entries.append((k.lower().replace("'", ""), k, "see " + target, "", url, "See"))

entries.sort(key=lambda e: (re.sub(r"[^a-z]", "", e[0].replace("é", "e").replace("ñ", "n").replace("ó", "o").replace("í", "i")), e[2]))
groups = {}
for e in entries:
    letter = re.sub(r"[^A-Z]", "", e[1].upper().replace("É", "E").replace("Ñ", "N"))[:1] or "#"
    groups.setdefault(letter, []).append(e)

nav = " ".join(f'<a href="#n-{L}">{L}</a>' for L in sorted(groups))
blocks = []
for L in sorted(groups):
    rows = []
    for key, name, desc, he, url, kind in groups[L]:
        hh = f'<span class="heb" lang="he">{he}</span>' if he else ""
        rows.append(f'      <li data-n="{H.escape(name.lower() + " " + desc.lower() + " " + he)}"><a href="{url}"><span class="nm">{name}</span>{hh}'
                    f'<span class="ds">{desc}</span><span class="kd k-{kind.lower()}">{kind}</span></a></li>')
    blocks.append(f'''    <section class="ni-group" id="n-{L}">
      <h2 class="ni-letter">{L}</h2>
      <ul class="ni-list">
{chr(10).join(rows)}
      </ul>
    </section>''')

body = f"""
  <p class="crumbs"><a href="index.html">Home</a> / Name index</p>
  <h1 class="page-title">Index of names</h1>
  <p class="page-he" lang="he">מפתח שמות המשפחה<span class="tr" lang="en">Mafte'ach shemot hamishpachah, the index of family names</span></p>
  <div class="lede-block">
    <p>
      <em>Likutei HaMelitz</em> ends with an index of the family's names and titles. This is the same
      index for the site: every Laniado on these pages, and the in-laws and grandchildren on the family
      tree, from A to Z. Titles the rabbis were known by, like <em>Señor Chacham</em> or <em>Mar
      Kashisha</em>, point to the person they belong to.
    </p>
  </div>
  <div class="ni-tools">
    <label for="ni-filter" class="visually-hidden">Filter the index</label>
    <input type="search" id="ni-filter" placeholder="Filter by name, title or place" autocomplete="off">
    <nav class="ni-nav" aria-label="Letters">{nav}</nav>
  </div>
  <div class="ni">
{chr(10).join(blocks)}
  </div>
  <p class="note ni-count">{len(entries)} entries. Profile: a page of their own. Tree: their place on the family tree. Record: a gravestone on the records page.</p>
"""
page("names.html", "Index of names — The Laniado Family",
     "An index of every person on the Laniado family site, from A to Z, after the index of names in Likutei HaMelitz.",
     "names", body, "After the index of family names and titles in <em>Likutei HaMelitz</em>.",
     main_class="wide", scripts=("assets/js/pages.js",))
