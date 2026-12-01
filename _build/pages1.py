import sys; sys.path.insert(0, sys.argv[1])
from tpl import page, HEB_GEN


def row(href, gen_he, gen_en, name, heb, role, dates, b=""):
    return f"""    <li class="b-{b or BR.get(href, 'aleppo')}"><a href="{href}">
      <span class="t-folio"><span class="heb" lang="he">{gen_he}</span>{gen_en}</span>
      <span class="t-name">{name}<span class="heb" lang="he">{heb}</span><span class="t-role">{role}</span></span>
      <span class="t-dates">{dates}</span>
    </a></li>"""


BR = {"shmuel-harishon.html": "root", "avraham-hadarshan.html": "root", "ovadyah.html": "jerusalem",
      "avraham-hamechaven.html": "jerusalem", "meir-hasofer.html": "jerusalem", "refael-shlomo-porat-yosef.html": "jerusalem",
      "meir-and-avraham.html": "jerusalem", "sons-in-law.html": "magen", "shulchan-hamelech.html": "malchi",
      "yitzchak-vayizra-yitzchak.html": "malchi", "dovid-zion.html": "malchi"}

# ---------------------------------------------------------------- the chronicle
Y0, Y1 = 1480, 2000
pc = lambda y: round((max(Y0, min(Y1, y)) - Y0) / (Y1 - Y0) * 100, 2)
CHRON = [
    # label, hebrew, page, branch, start, end, fuzzy start, fuzzy end, tenure, tag
    ("Shmuel HaRishon", "שמואל הראשון", "shmuel-harishon", "root", 1470, 1532, 1, 0, None, "d. 1531–32"),
    ("Avraham HaDarshan", "אברהם הדרשן", "avraham-hadarshan", "root", 1505, 1585, 1, 0, None, "d. 1584–85"),
    ("Shmuel, the Ba'al HaKelim", "שמואל בעל הכלים", "shmuel-baal-hakelim", "aleppo", 1528, 1610, 1, 1, None, "d. 1604–05 or 1609–10"),
    ("Avraham, Magen Avraham", "אברהם בן יצחק", "sons-in-law", "magen", 1545, 1628, 0, 1, None, "c. 1545 – after 1620"),
    ("Avraham HaMusmach", "אברהם המוסמך", "avraham-hamusmach", "aleppo", 1568, 1645, 1, 0, (1605, 1645), "led Aleppo 1604–05 to 1644–45"),
    ("Shlomo HaZaken", "שלמה הזקן", "shlomo-hazakein", "aleppo", 1615, 1705, 1, 1, None, "17th century"),
    ("Shmuel HaMufla", "שמואל המופלא", "shmuel-hamufla", "aleppo", 1680, 1750, 1, 0, (1710, 1750), "d. 1750; judged about forty years"),
    ("Refael Shlomo, the MaHaRaShal", "רפאל שלמה", "refael-shlomo-beit-dino", "aleppo", 1715, 1794, 1, 0, (1740, 1794), "d. 1794; led for fifty-four years"),
    ("Ezra Efraim", "עזרא אפרים", "efraim", "aleppo", 1745, 1805, 1, 0, None, "d. 1805"),
    ("Shmuel, Shulchan HaMelech", "שמואל בן שלמה", "shulchan-hamelech", "malchi", 1765, 1820, 1, 1, None, "wrote Shulchan HaMelech, 1803–04"),
    ("Ovadyah", "עובדיה", "ovadyah", "jerusalem", 1760, 1817, 1, 0, None, "d. 1817"),
    ("Avraham HaMechaven", "אברהם המכוון", "avraham-hamechaven", "jerusalem", 1805, 1882, 0, 0, None, "c. 1805–1882"),
    ("Meir HaSofer", "מאיר הסופר", "meir-hasofer", "jerusalem", 1840, 1911, 1, 0, None, "d. 1911"),
    ("Hacham Yitzchak", "יצחק בן אליהו", "yitzchak-vayizra-yitzchak", "malchi", 1869, 1918, 0, 0, None, "c. 1869–1918"),
    ("Refael Shlomo, Porat Yosef", "רפאל שלמה", "refael-shlomo-porat-yosef", "jerusalem", 1876, 1925, 0, 0, None, "1876–1925"),
    ("Meir, the attorney", "מאיר", "meir-and-avraham", "jerusalem", 1898, 1975, 0, 1, None, "b. 1898"),
    ("Chacham Dovid Zion", "דוד ציון", "dovid-zion", "malchi", 1899, 1969, 0, 0, None, "1899–1969"),
]
EVENTS = [(1492, "1492 · expulsion"), (1805, "1805 · last Laniado chief rabbi"), (1929, "1929 · Hebron")]


def chronicle():
    ax = "".join(f'<span style="left:{pc(y)}%">{y}</span>' for y in range(1500, 1901, 100))
    cents = "".join(f'<div class="ch-cent" style="left:calc((100% - var(--l)) * {pc(y) / 100})"></div>' for y in range(1500, 2001, 100))
    era = (f'<div class="ch-era" style="left:calc((100% - var(--l)) * {pc(1570) / 100});width:calc((100% - var(--l)) * {(pc(1805) - pc(1570)) / 100});'
           f'background:linear-gradient(90deg,transparent,var(--oxblood-t) 12%)"><span>Laniado chief rabbis of Aleppo, until 1805</span></div>')
    evs = "".join(f'<div class="ch-event" style="left:calc((100% - var(--l)) * {pc(y) / 100})"><span>{t}</span></div>' for y, t in EVENTS)
    rows = []
    for i, (lab, he, slug, b, s, e, fs, fe, ten, tag) in enumerate(CHRON):
        cls = "ch-bar" + (" fs" if fs else "") + (" fe" if fe else "")
        tb = f'<span class="ch-bar tenure" style="--s:{pc(ten[0])};--e:{pc(ten[1])};--n:{i}"></span>' if ten else ""
        rows.append(f'<a class="ch-row b-{b}" href="{slug}.html"><span class="ch-label">{lab}<span class="heb" lang="he">{he}</span></span>'
                    f'<span class="ch-track"><span class="{cls}" style="--s:{pc(s)};--e:{pc(e)};--n:{i}"></span>{tb}'
                    f'<span class="ch-tag" style="--e:{pc(e)}">{tag}</span></span></a>')
    legend = "".join(f'<span class="b-{k}"><i></i>{v}</span>' for k, v in
                     [("root", "From Spain"), ("aleppo", "Chief rabbis of Aleppo"), ("jerusalem", "The Jerusalem line"),
                      ("malchi", "Malchi Shuvah"), ("magen", "Sons-in-law")])
    return f"""
  <div class="chronicle" data-reveal-once>
    <div class="ch-scroll"><div class="ch-grid">
      <div class="ch-axis">{ax}</div>
      <div class="ch-body">{cents}{era}{evs}
        {''.join(rows)}
      </div>
    </div></div>
    <p class="ch-legend">{legend}<span><i class="fz"></i>faded ends: years not recorded</span><span class="b-aleppo"><i style="height:3px;opacity:.6"></i>years leading Aleppo</span></p>
  </div>"""


def g(n):
    return (f"דור {HEB_GEN[n]}", f"Generation {n}")


ancestors = [
    row("shmuel-harishon.html", "שורש", "Ancestor", "Shmuel Laniado HaRishon", "ר׳ שמואל לניאדו הראשון",
        "Exile from Spain; Adrianople, then Aleppo", "d. 1531–32"),
    row("avraham-hadarshan.html", "שורש", "Ancestor", "Avraham Laniado “HaDarshan”", "ר׳ אברהם לניאדו ״הרב הדרשן״",
        "The Preacher; lived in Tzefat in its glory", "d. 1584–85"),
]
chiefs = [
    row("shmuel-baal-hakelim.html", *g(1), "Shmuel Laniado, the Ba'al HaKelim", "ר׳ שמואל לניאדו ״בעל הכלים״",
        "Sent to Aleppo by the Beit Yosef; author of the Kelim", "d. 1604–05 or 1609–10"),
    row("avraham-hamusmach.html", *g(2), "Avraham Laniado “HaMusmach”", "רב אברהם לניאדו ״הרב המוסמך״",
        "The Ordained Rav; led Aleppo for forty years", "1604–05 to 1644–45"),
    row("shlomo-hazakein.html", *g(3), "Shlomo Laniado “HaZaken”", "ר׳ שלמה לניאדו ״הזקן״",
        "The Elder Rav, Mar Kashisha; his brothers printed Keli Paz", "17th c."),
    """    <li class="gap"><span class="t-folio"><span class="heb" lang="he">דור ד׳</span>Generation 4</span>
      <span class="t-name">A link not known for certain<span class="t-role">Rabbi Meir's record names a Rabbi Avraham; other sources point elsewhere. Rabbi Levi's son Shmuel served Alexandria in this generation.</span></span>
      <span class="t-dates"></span></li>""",
    row("shmuel-hamufla.html", *g(5), "Shmuel Laniado “HaMufla”", "ר׳ שמואל לניאדו ״הרב המופלא״",
        "The Wondrous Rav; sent Tzedakah Chutzin to Baghdad", "d. 1750"),
    row("refael-shlomo-beit-dino.html", *g(6), "Refael Shlomo, the MaHaRaShal", "ר׳ רפאל שלמה לניאדו ״בית דינו של שלמה״",
        "Señor Chacham; dayan and leader for fifty-four years", "d. 1794"),
    row("efraim.html", *g(7), "Ezra Efraim Laniado", "ר׳ עזרא אפרים לניאדו",
        "The Rav the Dayan; last Laniado chief rabbi of Aleppo", "d. 1805"),
]
jerusalem = [
    row("ovadyah.html", *g(8), "Ovadyah Laniado", "ר׳ עובדיה לניאדו",
        "The Rav the Chasid; grandson of Eliyahu the Kabbalist", "d. 1817"),
    row("avraham-hamechaven.html", *g(9), "Avraham Laniado “HaMechaven”", "ר׳ אברהם לניאדו ״הרב המכוון״",
        "Went up to Jerusalem; prayed with kavanot at Beit El", "c. 1805–1882"),
    row("meir-hasofer.html", *g(10), "Meir Laniado “HaSofer”", "ר׳ מאיר לניאדו ״הרב הסופר״",
        "The Scribe; wrote the family genealogy in 1902", "d. 1911"),
    row("refael-shlomo-porat-yosef.html", *g(11), "Refael Shlomo Laniado", "ר׳ רפאל שלמה לניאדו",
        "First Rosh Yeshiva of Porat Yosef", "1876–1925"),
    row("meir-and-avraham.html", *g(12), "Meir and Avraham Laniado", "מאיר ואברהם לניאדו",
        "Attorneys and public servants in Jerusalem", "20th c."),
]
branches = [
    row("sons-in-law.html", "חתנים", "Sons-in-law", "The sons-in-law of the Ba'al HaKelim", "חתני בעל הכלים",
        "Avraham “Magen Avraham” and Mordechai HaKohen Ashkenazi", "c. 1545 – after 1620"),
    row("shulchan-hamelech.html", "ענף", "Branch", "The Malchi Shuvah branch", "ענף מלכי שובה",
        "From the author of Shulchan HaMelech to Refael Shlomo son of Eliyahu", "1803 – 1932"),
    row("yitzchak-vayizra-yitzchak.html", "ענף", "Branch", "Hacham Yitzchak Laniado", "ר׳ יצחק לניאדו",
        "Author of Vayizra Yitzchak; died in Buenos Aires", "c. 1869–1918"),
    row("dovid-zion.html", "ענף", "Branch", "Chacham Dovid Zion Laniado", "חכם דוד ציון לניאדו",
        "Author of LaKedoshim Asher BaAretz; survived Hebron 1929", "1899–1969"),
]

body = f"""
  <p class="crumbs"><a href="../index.html">Home</a> / The rabbis</p>

  <h1 class="page-title">The rabbis of the Laniado family</h1>
  <p class="page-he" lang="he">רבני משפחת לניאדו<span class="tr" lang="en">Rabbanei mishpachat Laniado</span></p>
  <div class="lede-block">
    <p>
      In the 16th century the community of Aleppo asked Rabbi Yosef Karo, the Beit Yosef, to become
      its rabbi. He sent his student instead, with the words <em>"ish asher kamoni"</em>,
      [[איש אשר כמוני]], "a man who is like me." That student was Rabbi Shmuel Laniado, the Ba'al
      HaKelim. His descendants led the rabbis of Aleppo until 1805. Another line went up to Jerusalem
      and produced the first Rosh Yeshiva of Porat Yosef.
    </p>
    <p>
      Generations are counted as the family itself counted them. In 1902 Rabbi Meir Laniado wrote
      down the lineage, starting from the Ba'al HaKelim as the first generation. The two ancestors
      before him are listed first.
    </p>
  </div>

  <h2 class="section-title">Five centuries at a glance</h2>
  <p class="note lead-in">Each line is a life, as far as the sources record it. Select a name to open the profile.</p>
{chronicle()}

  <h2 class="section-title">The ancestors</h2>
  <ol class="toc">
{chr(10).join(ancestors)}
  </ol>

  <h2 class="section-title">The chief rabbis of Aleppo</h2>
  <ol class="toc">
{chr(10).join(chiefs)}
  </ol>

  <h2 class="section-title">The line that went up to Jerusalem</h2>
  <ol class="toc">
{chr(10).join(jerusalem)}
  </ol>

  <h2 class="section-title">Other branches</h2>
  <ol class="toc">
{chr(10).join(branches)}
  </ol>

  <div class="placeholder-note">
    Dozens more Laniado rabbis are known only by a name, a year and a city. They are in the
    <a href="../records.html">genealogical records</a>. How all these people connect is drawn on the
    <a href="../family-tree.html">family tree</a>.
  </div>
"""
page("rabbis/index.html", "The rabbis — The Laniado Family",
     "The rabbis of the Laniado family: the chief rabbis of Aleppo, the line that went up to Jerusalem, and the other branches.",
     "rabbis", body,
     "Generations follow the family genealogy written by Rabbi Meir Laniado in 1902. Source: <em>Likutei HaMelitz</em>.", main_class="wide")
