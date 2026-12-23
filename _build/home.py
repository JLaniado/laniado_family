import sys, math; sys.path.insert(0, sys.argv[1])
from tpl import page, NAV, gershayim, FLEURON
import family as FAM

# ------------------------------------------------------------ windrose
def windrose():
    out = []
    i = 0
    for cx, cy, kind in ((250, 800, "r"), (1370, 210, "g")):
        for n in range(32):
            a = n / 32 * math.tau
            x2, y2 = cx + math.cos(a) * 1900, cy + math.sin(a) * 1900
            cls = "rh " + kind if n % 4 == 0 else "rh"
            out.append(f'<path class="{cls}" style="--i:{i}" pathLength="1" d="M{cx} {cy}L{x2:.0f} {y2:.0f}"/>')
            i += 1
        pts = []
        for n in range(16):
            a = n / 16 * math.tau - math.pi / 2
            r = 120 if n % 4 == 0 else (74 if n % 2 == 0 else 46)
            a1, a2 = a - math.pi / 16, a + math.pi / 16
            pts.append(f"M{cx + math.cos(a1) * 16:.1f} {cy + math.sin(a1) * 16:.1f}L{cx + math.cos(a) * r:.1f} {cy + math.sin(a) * r:.1f}L{cx + math.cos(a2) * 16:.1f} {cy + math.sin(a2) * 16:.1f}")
        out.append(f'<path class="rose" pathLength="1" d="{"".join(pts)}"/>')
        out.append(f'<circle class="rose" pathLength="1" cx="{cx}" cy="{cy}" r="88"/>')
        out.append(f'<circle class="rose" pathLength="1" cx="{cx}" cy="{cy}" r="94"/>')
    return f'<svg class="windrose" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{"".join(out)}</svg>'


letters = "".join(f'<tspan style="--i:{i}">{c}</tspan>' for i, c in enumerate("לניאדו"))
opening = f"""
<section class="opening" aria-labelledby="t-open">
  {windrose()}
  <div class="opening-inner">
    <p class="kicker stagger" style="--d:200ms"><span class="yr">1492</span><span class="sep"></span>Castile · Aleppo · Jerusalem · the Americas<span class="sep"></span><span class="yr">Today</span></p>
    <h1 class="ink-name" id="t-open">
      <svg viewBox="0 0 1000 330" role="img" aria-label="לניאדו, Laniado"><text class="ink-he" x="500" y="250" text-anchor="middle">{letters}</text></svg>
      <span class="latin stagger" style="--d:2300ms">The Laniado family</span>
    </h1>
    <p class="opening-lede stagger" style="--d:2600ms">
      Five centuries of a rabbinic family: exiles from Spain, chief rabbis of Aleppo for more than two
      hundred years, Kabbalists and teachers in Jerusalem, and descendants across Israel and the Americas.
    </p>
    <div class="actions stagger" style="--d:2850ms">
      <a class="btn" href="#journey">Follow the journey <span class="arr">↓</span></a>
      <a class="btn ghost" href="family-tree.html">Explore the family tree <span class="arr">→</span></a>
    </div>
  </div>
  <a class="scroll-cue" href="#journey" aria-hidden="true" tabindex="-1">Scroll<span class="line"></span></a>
</section>
"""

# ------------------------------------------------------------ journey
STEPS = [
    dict(box="iberia", focus="castile", routes="", branch="root", year="1492",
         title="Castile", he="קסטיליה", body="""
      <p>The family came out of the Spanish expulsion of 1492, most likely from Castile. Some say the
      name [[לניאדו]] (<em>Laniado</em>) means a man of wool or of hair. Others connect it to
      <em>linia</em>, which the family history glosses as Castilian for wood.</p>"""),
    dict(box="med", focus="adrianople", routes="r1", branch="root", year="c. 1500",
         title="Adrianople", he="אדריאנופולי · today Edirne", body="""
      <p>Rabbi Shmuel Laniado <em>HaRishon</em>, “the First,” the earliest of the family known by name,
      settled among the Spanish exiles in Adrianople, in Ottoman Turkey.</p>
      <a class="more" href="rabbis/shmuel-harishon.html">Shmuel HaRishon →</a>"""),
    dict(box="eastmed", focus="aleppo", routes="r2", branch="root", year="1531",
         title="Aleppo", he="ארם צובא · Aram Tzova", body="""
      <p>He moved on to Aleppo and died there in 1531–32. Its Jews were two communities, the native
      Musta'rabim and the Sephardi exiles.</p>"""),
    dict(box="levant", focus="tzefat", routes="r3", branch="root", year="1560",
         title="Tzefat", he="צפת", body="""
      <p>His son, Rabbi Avraham <em>HaDarshan</em>, the Preacher, lived in Tzefat in its glory. There
      his grandson Shmuel studied with the Beit Yosef, the Ari, the RaMaK, Rabbi Chayim Vital and Rabbi
      Shlomo Alkabetz.</p>
      <a class="more" href="rabbis/avraham-hadarshan.html">Avraham HaDarshan →</a>"""),
    dict(box="levant", focus="aleppo", routes="r4", branch="aleppo", year="1590",
         title="“A man who is like me”", he="איש אשר כמוני · ish asher kamoni", body="""
      <p>Aleppo asked the Beit Yosef to be its rabbi. He sent his student instead: “I have sent you a
      man who is like me.” Both communities accepted Rabbi Shmuel, the Ba'al HaKelim, as their Nasi.
      His descendants led the rabbis of Aleppo, with one break, until 1805.</p>
      <a class="more" href="rabbis/shmuel-baal-hakelim.html">The Ba'al HaKelim →</a>"""),
    dict(box="med", focus="venice prague", routes="r5 r5b", branch="aleppo", year="1603",
         title="Venice", he="ויניציאה · Venetziya", body="""
      <p>The family's early books were printed in Venice: <em>Keli Chemdah</em> in 1595–96,
      <em>Keli Yakar</em> in 1603, <em>Keli Paz</em> in 1656–57. <em>Keli Chemdah</em> was reprinted in
      Prague. Two brothers sailed to Venice with money that ran out, and a stranger lent them the rest.</p>
      <a class="more" href="sifrei-kodesh.html">The bookshelf →</a>"""),
    dict(box="eastmed", focus="alexandria damascus baghdad", routes="r6a r6b r6c", branch="aleppo", year="1745",
         title="Alexandria, Damascus, Baghdad", he="נא אמון · דמשק · בגדאד", body="""
      <p>Rabbi Levi Laniado was rav and head of the yeshiva of Alexandria, which the sources call
      <em>No Amon</em>. Rabbi Shmuel HaMufla sent his student Tzedakah Chutzin to be rabbi of Baghdad.
      Laniados lived in Damascus too. One, Yosef Chayim, died a martyr in the blood libel of 1840.</p>"""),
    dict(box="", focus="constantinople aleppo", routes="r7", branch="aleppo", year="1775",
         title="Constantinople", he="קושטא · Kushta", body="""
      <p>The MaHaRaShal, <em>Señor Chacham</em>, was dayan and leader of Aleppo for fifty-four years.
      His books <em>HaMaalos LiShlomo</em>, <em>Beis Dino shel Shlomo</em> and <em>Lechem Shlomo</em>
      were printed in Constantinople in 1774–75.</p>
      <a class="more" href="rabbis/refael-shlomo-beit-dino.html">The MaHaRaShal →</a>"""),
    dict(box="", focus="jerusalem aleppo", routes="r8", branch="jerusalem", year="1850",
         title="Jerusalem", he="ירושלים · Yerushalayim", body="""
      <p>Rabbi Efraim, the last Laniado chief rabbi of Aleppo, died in 1805. His cousin's grandson,
      Rabbi Avraham <em>HaMechaven</em>, went up to Jerusalem and prayed with the Kabbalists of Beit El.
      His son Meir wrote down the family's line in 1902. His grandson Refael Shlomo became the first
      Rosh Yeshiva of Porat Yosef.</p>
      <a class="more" href="rabbis/avraham-hamechaven.html">The Jerusalem line →</a>"""),
    dict(box="holyland", focus="hebron jerusalem", routes="r9a r9b", branch="malchi", year="1929",
         title="Hebron", he="חברון · Chevron", body="""
      <p>Chacham Dovid Zion Laniado left Aleppo for Jerusalem in 1919 and later moved to Hebron. He
      prayed every day at the Cave of the Patriarchs, and escaped the riots of 18 Av 1929. He went on
      to write <em>LaKedoshim Asher BaAretz</em>, the lives of Aleppo's rabbis.</p>
      <a class="more" href="rabbis/dovid-zion.html">Chacham Dovid Zion →</a>"""),
    dict(box="atlantic", focus="boston newyork buenosaires", routes="r10a r10b r10c", branch="malchi", year="1915",
         title="New York and Buenos Aires", he="ניו יורק · בואנוס איירס", body="""
      <p>In 1915 his uncle, Hacham Yitzchak, sailed on the <em>Canopic</em> to Boston. In New York his
      daughter Jamila married Ezra Dahab. He went on to Buenos Aires to visit his daughter Mazal-Tov
      Hannah. The war closed the roads home, and he died there in 1918.</p>
      <a class="more" href="rabbis/yitzchak-vayizra-yitzchak.html">Hacham Yitzchak →</a>"""),
    dict(box="world", focus="mexico saopaulo deal italy", routes="r11a r11b r11c r11d", branch="malchi", year="1950",
         title="Mexico City, São Paulo, Deal", he="מקסיקו · סאו פאולו · דיל", body="""
      <p>Hacham Yitzchak's son Jacobo lived his life in Mexico City with his wife, Maria Azrak, and
      their many children. Two of Chacham Dovid's sons became rabbis abroad, one in São Paulo, the
      other in Italy and then Deal, New Jersey. Most of his fourteen children stayed in Israel.</p>
      <a class="more" href="diaspora.html">The Diaspora →</a>"""),
    dict(box="world", focus="", routes="", branch="aleppo", year="Today", end=True,
         title="Five centuries, one family", he="משפחת לניאדו · Mishpachat Laniado", body="""
      <p>Israel, the United States, Mexico, Argentina and Brazil. Each name on the way has a place on
      the family tree, and the rabbis each have a page of their own.</p>
      <p style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px"><a class="btn" href="family-tree.html">Explore the tree <span class="arr">→</span></a><a class="btn ghost" href="rabbis/index.html">Meet the rabbis</a></p>"""),
]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII"]
steps = []
for i, s in enumerate(STEPS):
    steps.append(f"""    <article class="step{' end' if s.get('end') else ''}" data-box="{s['box']}" data-focus="{s['focus']}" data-routes="{s['routes']}" data-branch="{s['branch']}" data-year="{s['year']}">
      <div class="card b-{s['branch']}">
        <p class="j-when"><span>{s['year'] if s['year'] != 'Today' else 'Today'}</span><span class="n">{ROMAN[i]} / {ROMAN[len(STEPS) - 1]}</span></p>
        <h3>{s['title']}</h3>
        <p class="j-he" lang="he">{s['he']}</p>{s['body']}
      </div>
    </article>""")

journey = f"""
<div class="frieze-band" aria-hidden="true"></div>
<section class="journey" id="journey" data-journey aria-label="The family's journey, in thirteen stops">
  <div class="journey-map" aria-hidden="true">
    <div class="im-host" style="position:absolute;inset:0"></div>
    <div class="j-year" aria-hidden="true">1492</div>
    <div class="j-dots"></div>
  </div>
  <div class="journey-steps">
{chr(10).join(steps)}
  </div>
</section>
"""

# ------------------------------------------------------------ the ladder: Rabbi Meir's line
line = FAM.lineage("meir-attorney")
rungs = []
for n in line:
    g = n["row"] - 1
    num = "שורש" if g < 1 else FAM.HEB_NUM[g]
    cls = f'b-{n["branch"]}' + (" chief" if n.get("chief") else "")
    name = n["en"]
    role = " · ".join(x for x in [n.get("title"), n.get("dates")] if x)
    if n["id"] == "eliyahu-mekubal":
        role = "the Kabbalist · brother of the MaHaRaShal"
    if n["id"] == "avraham-gen4":
        role = "per Rabbi Meir's record; the link is uncertain"
    href = n.get("link") or f'family-tree.html#{n["id"]}'
    rungs.append(f"""    <li class="{cls}{' gap' if n.get('uncertain') else ''}">
      <span class="l-he" lang="he"><a href="{href}" tabindex="-1">{n['he']}</a></span>
      <span class="l-n" lang="he" aria-hidden="true">{num}</span>
      <span class="l-en"><a href="{href}">{name}</a><span class="l-role">{'Ancestor' if g < 1 else 'Generation ' + str(g)}{' · ' + role if role else ''}</span></span>
    </li>""")

ladder = f"""
<section class="band alt frieze" aria-labelledby="t-ladder">
  <div class="band-head" data-rv>
    <p class="eyebrow">[[שלשלת היוחסין]] · <em>shalshelet hayuchasin</em>, the chain of descent</p>
    <h2 id="t-ladder">Twelve generations, written down in Jerusalem</h2>
    <p>In 1902 Rabbi Meir Laniado wrote down his own line, generation by generation, counting from the
    Ba'al HaKelim. Hebrew on one side, English on the other. Ringed seals mark the chief rabbis of Aleppo.</p>
  </div>
  <div class="ladder" data-ladder>
    <span class="ink-line" aria-hidden="true"></span>
    <ol>
{chr(10).join(rungs)}
    </ol>
  </div>
</section>
"""

quote = """
<section class="band lapis" aria-label="The words of the Beit Yosef">
  <figure class="quote-big" data-reveal-once>
    <blockquote>
      <p class="q-he" lang="he"><span style="--i:0">איש</span> <span style="--i:1">אשר</span> <span style="--i:2">כמוני</span></p>
      <p class="q-tr"><em>Ish asher kamoni</em>: “I have sent you a man who is like me.”</p>
    </blockquote>
    <figcaption class="q-src">Rabbi Yosef Karo, the Beit Yosef, sending his student Rabbi Shmuel Laniado to lead Aleppo</figcaption>
  </figure>
</section>
"""

rows = []
for i, (href, label, key, he, desc, img, _p) in enumerate(NAV[1:]):
    peek = f' data-peek="assets/images/{img}"' if img else ""
    rows.append(f"""    <li><a href="{href}"{peek}><span class="c-num" lang="he">{gershayim(i + 1)}</span>
      <span class="c-title">{label}<span class="heb" lang="he">{he}</span></span>
      <span class="c-desc">{desc}.</span><span class="c-arr" aria-hidden="true">→</span></a></li>""")
codex = f"""
<section class="band leather" aria-labelledby="t-codex">
  <div class="band-head" data-rv>
    <p class="eyebrow">[[תוכן העניינים]] · <em>tochen ha'inyanim</em>, the contents</p>
    <h2 id="t-codex">The book of the family</h2>
    <p>Everything here is drawn from <em>Likutei HaMelitz</em>, the family's own history, from
    Chacham Dovid Zion's <em>LaKedoshim Asher BaAretz</em>, and from family memory.</p>
  </div>
  <ol class="codex">
{chr(10).join(rows)}
  </ol>
  <div class="invite" style="max-width:1240px;margin:72px auto 0" data-rv>
    <div>
      <h2>Is your family on the tree?</h2>
      <p>The family's descendants live today in Israel, the Americas and elsewhere. If your line comes down from someone
      here, or the tree has a name or a date wrong, send it to the family's editor.</p>
    </div>
    <div class="ct-row"><a class="btn" href="contribute.html#line">Add your family <span class="arr">→</span></a>
    <a class="btn ghost" href="contribute.html#correct">Suggest a correction</a></div>
  </div>
  <div style="margin-top:72px">{FLEURON}</div>
</section>
"""

page("index.html", "The Laniado Family — Rabbis of Aleppo and Their Descendants",
     "Five centuries of the Laniado family: exiles from Spain, chief rabbis of Aleppo, Kabbalists in Jerusalem, and descendants across Israel and the Americas.",
     "home", opening + journey + ladder + quote + codex,
     "Compiled from <em>Likutei HaMelitz</em>, [[לקדושים אשר בארץ]] (<em>LaKedoshim Asher BaAretz</em>), [[כסא שלמה]] (<em>Kisei Shlomo</em>) and family memory.",
     main_class="full", scripts=("assets/js/map-data.js", "assets/js/map.js", "assets/js/pages.js"), progress=False)
