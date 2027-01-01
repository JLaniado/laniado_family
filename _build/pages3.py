import sys; sys.path.insert(0, sys.argv[1])
from tpl import page

# ---------------------------------------------------------------- Sifrei Kodesh
books = [
 ("כלי חמדה", "Keli Chemdah", "rabbis/shmuel-baal-hakelim.html", "Shmuel, the Ba'al HaKelim", "Derashot on the Torah", "1593–94", "Venice, 1595–96; Prague, 1609–10"),
 ("מגן אברהם", "Magen Avraham", "rabbis/sons-in-law.html", "Avraham son of Yitzchak", "Seventeen derashot", "—", "Venice, 1602–03"),
 ("כלי יקר", "Keli Yakar", "rabbis/shmuel-baal-hakelim.html", "Shmuel, the Ba'al HaKelim", "Commentary on the Early Prophets", "—", "Venice, Elul 1603"),
 ("ראש מר דרור", "Rosh Mor Deror", "rabbis/sons-in-law.html", "Mordechai HaKohen Ashkenazi", "Derashot on the weekly portions", "—", "Venice, 1614–15"),
 ("נקודות הכסף", "Nekudos HaKesef", "rabbis/sons-in-law.html", "Avraham son of Yitzchak", "Shir HaShirim, from his Toras Chesed", "—", "Venice, 1618–19"),
 ("כלי פז", "Keli Paz", "rabbis/shmuel-baal-hakelim.html", "Shmuel, the Ba'al HaKelim", "Commentary on Yeshayahu", "—", "Venice, 1656–57"),
 ("המעלות לשלמה", "HaMaalos LiShlomo", "rabbis/refael-shlomo-beit-dino.html", "Refael Shlomo, the MaHaRaShal", "Halachic derashot", "—", "Constantinople, 1774–75"),
 ("בית דינו של שלמה", "Beis Dino shel Shlomo", "rabbis/refael-shlomo-beit-dino.html", "Refael Shlomo, the MaHaRaShal", "Responsa on the four Turim", "—", "Constantinople, 1774–75"),
 ("לחם שלמה", "Lechem Shlomo", "rabbis/refael-shlomo-beit-dino.html", "Refael Shlomo, the MaHaRaShal", "Torah novellae", "—", "Constantinople, 1774–75"),
 ("תרועת מלך", "Teruas Melech", "rabbis/shmuel-baal-hakelim.html", "Gleaned by Rabbi Yoel Bloch", "Tehillim, from Keli Chemdah", "—", "1862–63; reprinted 1930–31"),
 ("כסא שלמה", "Kisei Shlomo", "rabbis/refael-shlomo-beit-dino.html", "Refael Shlomo, the MaHaRaShal", "Responsa", "—", "Jerusalem, 1900–01"),
 ("רועי ישראל", "Ro'ei Yisrael", "rabbis/efraim.html", "Collected by Rabbi Shalom Hadaya", "Includes responsa of Efraim and his father", "—", "Jerusalem, 1900–01"),
 ("דגל מחנה אפרים", "Degel Machaneh Efraim", "rabbis/efraim.html", "Efraim Laniado", "Responsa on the four Turim", "—", "Jerusalem, 1901–02"),
 ("שלחן המלך", "Shulchan HaMelech", "rabbis/shulchan-hamelech.html", "Shmuel son of Shlomo", "Practical laws of Orach Chayim", "1803–04", "Aleppo, 1922–23"),
 ("מליץ טוב", "Melitz Tov", "rabbis/dovid-zion.html", "Published by Dovid Zion", "Collection of prayers", "—", "1925–26"),
 ("ויזרע יצחק", "Vayizra Yitzchak", "rabbis/yitzchak-vayizra-yitzchak.html", "Yitzchak son of Eliyahu", "Derashot drawing on Kabbalah", "—", "Aleppo, 1927–28"),
 ("לקדושים אשר בארץ", "LaKedoshim Asher BaAretz", "rabbis/dovid-zion.html", "Dovid Zion Laniado", "Lives, inscriptions and epitaphs", "—", "1933–34; 1951–52; 1979–80"),
]

YEAR = [1595, 1602, 1603, 1614, 1618, 1656, 1774, 1774, 1774, 1862, 1900, 1900, 1901, 1922, 1925, 1927, 1933]
LEATHER = ["#6e1f1c", "#7c5418", "#6e1f1c", "#5f4320", "#7c5418", "#6e1f1c", "#4f1717", "#5a1a19", "#4f1717",
           "#62302a", "#4f1717", "#3b2a20", "#6a2a1e", "#2e4a35", "#34503b", "#2b4433", "#24392b"]
# Books that can be read on the site: index in `books` -> (PDF, the printing it scans, pages, size in MB,
# and, for a book too big for one file, its later parts). Only printings in the public domain. The scans
# come from HebrewBooks.org, by way of the family's own copies. Modern editions (the 1986 Beit Dino shel
# Shlomo, the 1997 She'elot uTeshuvot HaChadashot) stay off the site.
READ = {
    0: ("assets/books/kli-chemda.pdf", "Prague, 1610", 568, 86),
    1: ("assets/books/magen-avraham.pdf", "Venice, 1603 (a 1994 Brooklyn facsimile)", 361, 11),
    2: ("assets/books/kli-yakar-1.pdf", "Venice, 1603", 1126, 125, ["assets/books/kli-yakar-2.pdf"]),
    4: ("assets/books/nekudot-hakesef.pdf", "Venice, 1619", 99, 4.4),
    5: ("assets/books/kli-paz.pdf", "Venice, 1657", 521, 59),
    6: ("assets/books/hamaalot-lishlomo.pdf", "Constantinople, 1775", 397, 38),
    8: ("assets/books/lechem-shlomo.pdf", "Constantinople, 1775", 82, 6.3),
    9: ("assets/books/teruat-melech.pdf", "Ofen (Buda), 1863", 225, 12),
    10: ("assets/books/kisse-shlomo.pdf", "Jerusalem, 1900", 86, 3.6),
    12: ("assets/books/degel-machaneh-efraim.pdf", "Jerusalem, 1902", 114, 11),
    13: ("assets/books/shulchan-hamelech.pdf", "Aleppo, 1923", 324, 9.3),
    15: ("assets/books/vayizra-yitzchak.pdf", "Aleppo, 1928", 159, 2.8),
}

def parts(rd):
    """The links for a book: one, or Part 1, Part 2... for a book split in several files."""
    more = rd[4] if len(rd) > 4 else []
    if not more:
        return [("Read", rd[0])]
    return [(f"Part {n}", f) for n, f in enumerate([rd[0]] + more, 1)]

IMG = {2: "keli-yakar-1603.jpg", 4: "nekudos-hakesef.jpg", 12: "degel-machaneh-efraim.jpg", 13: "shulchan-hamelech.jpg", 15: "vayizra-yitzchak.jpg"}
SHELVES = [("Venice", "1595–1657 · six books from the Venice presses", range(0, 6)),
           ("Constantinople", "1774–75 · the MaHaRaShal's three books", range(6, 9)),
           ("Jerusalem, and a gleaning", "1862–1902 · printed two centuries late", range(9, 13)),
           ("Aleppo and Jerusalem", "1922–1934 · the Malchi Shuvah branch", range(13, 17))]
LOST = [("כלי גולה", "Keli Golah", "The Ba'al HaKelim", "Lost, with his commentaries on the rest of Scripture. Only a blurred photocopy survives, on Yirmiyahu, Yechezkel and most of the Twelve."),
        ("שכל טוב", "Sechel Tov", "The Ba'al HaKelim", "Lost."),
        ("מבקש ה׳", "Mevakesh Hashem", "The Ba'al HaKelim", "Lost."),
        ("דרשות", "Derashot", "Avraham HaDarshan", "His book of derashot, which his son quotes. Its title is not known."),
        ("תורת חסד", "Toras Chesed", "Avraham son of Yitzchak", "One volume of 220 leaves survives in the Benayahu collection. The rest burned in the Magen Gibborim study hall in Aleppo."),
        ("מדרש שלמה", "Midrash Shlomo", "Shlomo the Elder", "Lost, with his loose papers, which ended up in the street and in bookbinders' hands."),
        ("כנסת אפרים", "Kneses Efraim", "Efraim Laniado", "Lost, with his derashot and two booklets of responsa taken to Pressburg.")]

def q(x):
    return str(x).replace('"', "&quot;")

def book(i):
    he, en, href, who, subj, w, pr = books[i]
    h = 205 + (i * 37) % 70
    wd = 46 + (i * 13) % 20
    img = IMG.get(i, "")
    rd = READ.get(i)
    read = (f'data-read="{rd[0]}" data-read-ed="{q(rd[1])}" data-read-pp="{rd[2]}" data-read-mb="{rd[3]}" '
            + (f'data-read2="{rd[4][0]}" ' if rd and len(rd) > 4 else "") if rd else "")
    return (f'<button type="button" class="book" style="--h:{h}px;--w:{wd}px;--c:{LEATHER[i]};--i:{i % 6}" id="book-{i}" '
            f'data-he="{q(he)}" data-en="{q(en)}" data-who="{q(who)}" data-href="{href}" data-subj="{q(subj)}" '
            f'data-written="{q(w)}" data-printed="{q(pr)}" data-img="{img}" {read}'
            f'data-s-k="Book" data-s-t="{q(en)}" data-s-h="{q(he)}" data-s-d="{q(subj)} · {q(pr)}" data-s-u="sifrei-kodesh.html#book-{i}" '
            f'aria-label="{q(en)}, {q(subj)}, printed {q(pr)}"><span class="sp-he" lang="he">{he}</span><span class="sp-yr">{YEAR[i]}</span></button>')

shelves = []
for name, cap, rng in SHELVES:
    shelves.append(f"""    <div class="shelf-row">
      <p class="shelf-cap"><b>{name}</b><span>{cap}</span></p>
      <div class="shelf" data-reveal-once>{''.join(book(i) for i in rng)}</div>
      <div class="shelf-board"></div>
    </div>""")
lost = "".join(
    f'<button type="button" class="book lost" style="--h:{200 + (i * 29) % 60}px;--w:{44 + (i * 11) % 16}px;--i:{i}" id="lost-{i}" '
    f'data-he="{q(he)}" data-en="{q(en)}" data-who="{q(who)}" data-note="{q(note)}" data-lost="1" '
    f'aria-label="{q(en)}, lost"><span class="sp-he" lang="he">{he}</span><span class="sp-yr">lost</span></button>'
    for i, (he, en, who, note) in enumerate(LOST))
shelves.append(f"""    <div class="shelf-row lost">
      <p class="shelf-cap"><b>The lost shelf</b><span>books written and never printed, or burned</span></p>
      <div class="shelf" data-reveal-once>{lost}</div>
      <div class="shelf-board" style="opacity:.55"></div>
    </div>""")

def read_cell(i):
    rd = READ.get(i)
    if not rd:
        return "—"
    links = " · ".join(
        f'<a class="read-pdf" href="{f}" target="_blank" rel="noopener" '
        f'aria-label="{q(label)}: {q(books[i][1])}, the {q(rd[1])} printing (PDF)">{label}</a>'
        for label, f in parts(rd))
    return f'{links}<span class="read-ed">{rd[1]} · {rd[3]} MB</span>'

rows = "\n".join(
    f'      <tr><td><span class="heb" lang="he">{he}</span><span class="book-en">{en}</span></td>'
    f'<td><a href="{href}">{who}</a></td><td>{subj}</td><td class="num">{w}</td><td class="num">{p}</td><td>{read_cell(i)}</td></tr>'
    for i, (he, en, href, who, subj, w, p) in enumerate(books))

def reading_item(i, rd):
    ps = parts(rd)
    title = f'<span class="heb" lang="he">{books[i][0]}</span> <em>{books[i][1]}</em>'
    head = f'<a href="{ps[0][1]}" target="_blank" rel="noopener">{title}</a>' if len(ps) == 1 else title
    more = "" if len(ps) == 1 else ", in two files: " + " and ".join(
        f'<a href="{f}" target="_blank" rel="noopener">{label.lower()}</a>' for label, f in ps)
    return f'    <li>{head}, {books[i][3]}. The {rd[1]} printing, {rd[2]} pages (PDF, {rd[3]} MB){more}</li>'

reading = "\n".join(reading_item(i, rd) for i, rd in sorted(READ.items()))

sifrei = f"""
  <p class="crumbs"><a href="index.html">Home</a> / Sifrei Kodesh</p>

  <h1 class="page-title">Sifrei Kodesh</h1>
  <p class="page-he" lang="he">ספרי הקודש של המשפחה<span class="tr" lang="en">Sifrei hakodesh, the family's holy books</span></p>
  <div class="two-col hero-split">
    <div class="lede-block">
      <p>
        For more than three hundred years, almost every generation of the family left a sefer:
        commentary, responsa, sermons, Kabbalah, prayers. Some were printed in the author's
        lifetime in Venice or Constantinople. Others waited two centuries for a Jerusalem printer,
        and many were lost. Here they stand on their shelves, in the order they were printed.
        Take one down to open it.
      </p>
      <p>
        The family borrowed to print. The rabbis of Venice gave free loans. Two brothers sailed to
        Venice in 1656 with money that ran out, and a stranger lent them the rest. A son-in-law
        published his father-in-law's book with borrowed funds and hoped an Italian translation
        would sell it.
      </p>
    </div>
    <figure class="plate">
      <img src="assets/images/keli-yakar-1603.jpg" alt="Engraved arch title page of Keli Yakar, Venice 1603" width="900" height="1257">
      <figcaption>[[כלי יקר]] (<em>Keli Yakar</em>), title page of the Venice edition of 1603. Only 190 copies of the printing survived.</figcaption>
    </figure>
  </div>

  <h2 class="section-title">The shelves</h2>
  <p class="note lead-in">Seventeen printed books and seven lost ones. Spines are coloured by branch: oxblood for the chief rabbis, ochre for the sons-in-law, green for Malchi Shuvah.</p>
  <div class="shelves">
{chr(10).join(shelves)}
  </div>

  <dialog class="book-dialog" aria-label="Book">
    <div class="spread">
      <div class="pg-l"></div>
      <div class="pg-r">
        <button class="bk-x" type="button" aria-label="Close">✕</button>
        <p class="bk-k"></p>
        <h2 lang="he" dir="rtl"></h2>
        <p class="bk-en"></p>
        <dl></dl>
        <div class="bk-nav"><button type="button" data-step="-1">← Previous book</button><button type="button" data-step="1">Next book →</button></div>
      </div>
    </div>
  </dialog>

  <h2 class="section-title" id="read">Read the books</h2>
  <p class="note lead-in">Scans of the family's own printings, to read on screen or download. Each opens as a PDF. The scans
  were made by <a href="https://www.hebrewbooks.org/" rel="noopener">HebrewBooks.org</a>. Twelve of the seventeen printed books are here, in printings old enough to be free for
  everyone; on the shelves above, a book you can read has a page marker.</p>
  <ul class="works-list read-list">
{reading}
  </ul>

  <h2 class="section-title">The printed books, in order</h2>
  <div class="table-scroll">
  <table class="data-table">
    <thead><tr><th scope="col">Sefer</th><th scope="col">Author</th><th scope="col">Subject</th><th scope="col">Written</th><th scope="col">Printed</th><th scope="col">Read</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>
  <p class="note">Also by Rabbi Mordechai HaKohen Ashkenazi: <em>Siftei Kohen</em>, on the Torah, printed in Venice. Rabbi Efraim Ezra Laniado, rav of the Beit Yaakov congregation in São Paulo, has written several sefarim whose titles this site does not yet list. A modern edition from manuscript, <em>Beit Dino shel Shmuel</em>, the responsa of Rabbi Shmuel son of Shlomo Laniado of Aleppo and his colleagues, about 1700 to 1740, was edited by Leah Bornstein-Makovetsky (Jerusalem: Ben-Zvi Institute, 2016) and is in the <a href="https://www.nli.org.il/en/books/NNL_ALEPH990039806480205171/NLI">National Library of Israel</a>. Its author is very likely <a href="rabbis/shmuel-hamufla.html">Rabbi Shmuel HaMufla</a>, whose sermons and eulogies appeared from manuscript as <em>Sefer HaEshel BaRamah</em> (New York, 2024).</p>

  <h2 class="section-title">Lost and unpublished</h2>
  <ul class="works-list">
    <li>The Ba'al HaKelim's commentaries on the rest of Scripture, "from Yirmiyahu to the end of Divrei HaYamim." Only a blurred photocopy survives, on Yirmiyahu, Yechezkel and most of the Twelve. Also lost: <em>Keli Golah</em>, <em>Sechel Tov</em> and <em>Mevakesh Hashem</em></li>
    <li>Rabbi Avraham HaDarshan's book of derashot, which his son quotes</li>
    <li>Rabbi Avraham son of Yitzchak's <em>Toras Chesed</em>. One volume of 220 leaves survives in the Benayahu collection; the rest burned in the Magen Gibborim study hall in Aleppo</li>
    <li>Rabbi Shlomo the Elder's <em>Midrash Shlomo</em>, and his loose papers, which ended up in the street and in bookbinders' hands</li>
    <li>Rabbi Efraim's <em>Kneses Efraim</em>, his derashot, and two booklets of responsa taken to Pressburg</li>
    <li>Rabbi Meir Laniado's handwritten genealogy and family record, the basis of <em>Likutei HaMelitz</em></li>
  </ul>
"""
page("sifrei-kodesh.html", "Sifrei Kodesh — The Laniado Family",
     "The books written by the Laniado family, from Keli Chemdah (Venice, 1595) to LaKedoshim Asher BaAretz (1933), on their shelves.",
     "sifrei", sifrei,
     "Dates from the chronology of sefarim in <em>Likutei HaMelitz</em>, pp. 157–158.", main_class="wide", scripts=("assets/js/pages.js",))

# ---------------------------------------------------------------- Diaspora
CITY = [("Buenos Aires", "buenosaires"), ("New York", "newyork"), ("Brooklyn", "newyork"), ("Mexico City", "mexico"),
        ("Aleppo", "aleppo"), ("Tel Aviv", "telaviv"), ("Ashdod", "ashdod"), ("São Paulo", "saopaulo"),
        ("Italy", "italy"), ("Deal", "deal"), ("Jerusalem", "jerusalem")]
def people(rows):
    out = ['  <dl class="people">']
    for name, he, place, note in rows:
        pl = f'<span class="place">{place}</span>' if place else ""
        keys = " ".join(dict.fromkeys(k for t, k in CITY if t in place))
        dc = f' data-city="{keys}"' if keys else ""
        out.append(f'    <div class="row"{dc}><dt>{name}<span class="heb" lang="he">{he}</span></dt><dd>{pl}{note}</dd></div>')
    out.append("  </dl>")
    return "\n".join(out)

yitzchak_children = people([
 ("Mazal-Tov Hannah", "מזל טוב חנה", "Buenos Aires", "Married Yaakov Sithon. Seven sons (Abraham, Isaac, Moses, Aaron, Joseph, David, Solomon) and five daughters (Blor, Sara, Ufiya, Leticia, Neloda). The two eldest daughters were born in the Land of Israel, the three younger in Argentina. Her father died in Buenos Aires in 1918."),
 ("Jamila", "ג׳מילה", "New York", "Married Ezra Dahab in New York in 1915. Eight children: Isaac Julius, Lillian, Madeline, Rachel, Sareena, Helen, Mildred, Stella."),
 ("Yaakov David (Jacobo)", "יעקב דוד", "Mexico City", "Married Maria Azrak and lived his life in Mexico City. The family remembers about thirteen children. Those named so far: Isaac, José (Pepe), Jeanette, Ramón, Elvira, Elías, Moisés."),
 ("Avraham Kamel", "אברהם כמאל", "Aleppo", "Printed his father's <em>Vayizra Yitzchak</em> in Aleppo in 1927–28. Children: Yitzhak, Shlomo, Yosef, Sarah, Adina-Letife, Hila-Zahie."),
 ("Eliyahu Hayyim", "אליהו חיים", "", "Named in the family record."),
 ("Habib Ben Tzion", "חביב בן ציון", "Mexico City", "Later known as Enrique. Died in 1956; the family's own account of how he was moved to a Jewish cemetery in 2025 is on <a href=\"stories/habib-ben-tzion.html\">Family stories</a>."),
])

dovid_israel = people([
 ("Refael Shlomo", "רפאל שלמה", "1927–2000 · Jerusalem, then the United States", "Served Chief Rabbi Isser Yehuda Unterman and the Rishon LeTzion Rabbi Ovadia Yosef. Only after his death did the family learn how much he had given to yeshivot in secret. Married Rinah; daughters Mazal Tov and Dalyah."),
 ("Yitzchak Eliezer", "יצחק אליעזר", "b. 1929 · Jerusalem", "Worked at the Bank of Israel."),
 ("Yaakov Chayim", "יעקב חיים", "b. 1930 · Jerusalem", "Served as a soldier. Family accounts describe a long career as a commander and in intelligence."),
 ("Sarah", "שרה", "b. 1932 · Tel Aviv", "Married Rabbi Shabsai Shamai."),
 ("Rachel", "רחל", "b. 1935 · Jerusalem", "Married Rabbi Shlomo Mattos (Mattisyahu), 1926–1986, deputy director of the yeshivot department of the Ministry of Religious Affairs. They married in 1954. On the recommendation of Chacham Avraham Antebi-Sakah, who admired his precise reading, he read the Torah at the sunrise minyan of the Silveira synagogue for forty years, beginning with <em>Ki Savo</em> and finishing, forty years later, with <em>Ki Setzei</em>. Chacham Yosef Ades came there to hear him read. As an inspector of yeshivot he fought for their budgets, and he had people's mezuzot and tefillin checked without payment."),
 ("Esther", "אסתר", "b. 1937 · Jerusalem", "Secretary at the Sephardi orphanage of the Kehal Tzion synagogue. Married Rabbi Saadyah Lofes (born in Brazil, 1925–1972), son of the Kabbalist Rabbi Nissim Lofez, a Porat Yosef student and later deputy director-general of the Ministry of Religious Affairs. He helped found and sustain yeshivot and charities, and helped rabbis publish their books."),
 ("Eliyahu Pinchas", "אליהו פנחס", "b. 1943 · Jerusalem", "Secretary to the Chief Rabbi of Jerusalem, and active in public work for Torah."),
 ("Tziporah", "ציפורה", "b. 1947 · Jerusalem", "Married Rabbi Michael Malah, principal of the Sukkas Dovid Talmud Torah."),
 ("Yisrael Ovadyah", "ישראל עובדיה", "b. 1950 · Ashdod", ""),
 ("Rinah", "רינה", "b. 1952 · Jerusalem", "Married Roni Avraham."),
])
dovid_abroad = people([
 ("Efraim Ezra", "אפרים עזרא", "b. 1941 · São Paulo, Brazil", "Rav of the Beit Yaakov congregation. He writes and works to strengthen Torah study, and has written introductions to his father's books. Married Rus."),
 ("Avraham Moshe", "אברהם משה", "b. 1939 · Italy, then Deal, New Jersey", "Served as rav in Italy and then in the United States. Married Mazal; children Rinah, Ronit, Yael, Dovid, Ariel and Shlomo."),
 ("Aharon Yosef", "אהרן יוסף", "b. 1940 · United States, then Jerusalem", "Served as gabbai tzedakah of Nakash in America, then moved to Jerusalem (Yeshivat Lev Aharon). Married Navah."),
 ("Shmuel Meir", "שמואל מאיר", "b. 1944 · Brooklyn, New York", ""),
])

diaspora = f"""
  <p class="crumbs"><a href="index.html">Home</a> / Diaspora</p>

  <h1 class="page-title">The Diaspora</h1>
  <p class="page-he" lang="he">תפוצות המשפחה<span class="tr" lang="en">Tefutzot hamishpachah, the family's dispersion</span></p>
  <div class="lede-block">
    <p>
      For three centuries the family's story was Aleppo's story. In the 20th century it spread out
      along two lines, both from the Malchi Shuvah branch, the descendants of Rabbi Eliyahu son of
      Shlomo. His younger son, <a href="rabbis/yitzchak-vayizra-yitzchak.html">Hacham Yitzchak</a>,
      left Jerusalem in 1915 and died in Buenos Aires. His children settled in Argentina, New York and
      Mexico City. His elder son's son,
      <a href="rabbis/dovid-zion.html">Chacham Dovid Zion</a>, had fourteen children in Jerusalem.
      They spread out across Israel and to Brazil, Italy and the United States.
    </p>
    <p>
      The Jerusalem line of the chief rabbis, through the
      <a href="rabbis/refael-shlomo-porat-yosef.html">first Rosh Yeshiva of Porat Yosef</a>, stayed in
      Jerusalem with his sons <a href="rabbis/meir-and-avraham.html">Meir and Avraham</a>.
    </p>
  </div>

  <div class="map-frame" data-diaspora>
    <div class="im-host" style="position:absolute;inset:0"></div>
    <p class="im-cap">Select a city to see who settled there. Dotted: route not recorded.</p>
  </div>
  <div class="map-filter" aria-label="Show the family by city">
    <button type="button" data-city="" aria-pressed="true">Everyone</button>
    <button type="button" data-city="jerusalem" aria-pressed="false">Jerusalem</button>
    <button type="button" data-city="buenosaires" aria-pressed="false">Buenos Aires</button>
    <button type="button" data-city="newyork" aria-pressed="false">New York</button>
    <button type="button" data-city="mexico" aria-pressed="false">Mexico City</button>
    <button type="button" data-city="saopaulo" aria-pressed="false">São Paulo</button>
    <button type="button" data-city="deal" aria-pressed="false">Deal</button>
  </div>

  <h2 class="section-title">Buenos Aires, New York and Mexico City</h2>
  <p class="note lead-in">The children of Hacham Yitzchak and Salha Laniado</p>
{yitzchak_children}

  <h2 class="section-title">Israel</h2>
  <p class="note lead-in">The children of Chacham Dovid Zion and Mazal Laniado, by year of birth</p>
{dovid_israel}

  <h2 class="section-title">Brazil, Italy and the United States</h2>
  <p class="note lead-in">More of Chacham Dovid Zion's children</p>
{dovid_abroad}

  <div class="placeholder-note">
    The lists stop at the generation of the grandchildren, and some are incomplete, above all the
    thirteen children of Jacobo and Maria Laniado in Mexico City. If you can fill them in, see
    <a href="sources.html">Sources</a>.
  </div>
"""
page("diaspora.html", "Diaspora — The Laniado Family",
     "Where the Laniado family settled in the 20th century: Jerusalem, Buenos Aires, New York, Mexico City, São Paulo and Deal.",
     "diaspora", diaspora,
     "From <em>Likutei HaMelitz</em>, pp. 135–151, and family members. Birth years are from the book's list of Chacham Dovid Zion's children.",
     main_class="wide", scripts=("assets/js/map-data.js", "assets/js/map.js"))

# ---------------------------------------------------------------- Records
recs = [
 ("ר׳ ישעיה לניאדו", "Yeshayah", 1722, "Aleppo", "One of the sages and notables of the city. Died 3 Tammuz.", 257),
 ("ר׳ אליהו לניאדו", "Eliyahu", 1828, "Damascus", "Died 8 Elul.", 243),
 ("ר׳ יוסף חיים לניאדו", "Yosef Chayim", 1840, "Damascus", "A merchant and communal leader. Imprisoned in the Damascus blood libel and died a martyr, at about 80.", 250),
 ("ר׳ בכור רפאל לניאדו", "Bechor Refael", 1867, "Aleppo", "\"Helps the poor from what comes to his hand.\" Perhaps the father of the brothers Ovadyah and Shlomo below.", 245),
 ("ר׳ עזרא אל-זגי׳ר לניאדו", "Ezra al-Zagir", 1868, "Aleppo", "Known from a eulogy delivered on 23 Cheshvan, parashat Toldot.", 263),
 ("ר׳ אליהו לניאדו", "Eliyahu", 1869, "Damascus", "Died 4 Elul.", 243),
 ("ר׳ אברהם לניאדו", "Avraham", 1872, "Aleppo", "Signed with the rabbis of Aleppo on the approbation of <em>Hadar Ezer</em>. Died the first day of Pesach.", 241),
 ("ר׳ אליהו לניאדו", "Eliyahu", 1884, "Aleppo", "\"A tzaddik like a date palm,\" died in his prime on 13 Cheshvan.", 243),
 ("ר׳ אליהו לניאדו", "Eliyahu", 1888, "Damascus", "A venerable rav; died Rosh Chodesh Cheshvan.", 243),
 ("ר׳ יעקב לניאדו", "Yaakov son of Eliyahu", 1889, "Damascus", "One of the sages of Damascus. Died 15 Adar.", 251),
 ("ר׳ חיים משה לניאדו", "Señor Chayim Moshe", 1898, "Aleppo", "Son-in-law of Rabbi Yitzchak Moshe Aboulafia, whose <em>Lev Nishbar</em> he helped to print. Year from the family document.", 248),
 ("ר׳ יהודה לניאדו", "Yehudah", 1902, "Aleppo", "A shochet and bodek known for his derashot on Tanach, which remained in manuscript. Died 19 Adar II.", 249),
 ("ר׳ עובדיה לניאדו", "Ovadyah", 1909, "Aleppo", "Founder and supporter of Aleppo's general Talmud Torah. Died 4 Shevat.", 262),
 ("ר׳ יצחק לניאדו", "Yitzchak son of Yehudah", 1916, "Aleppo", "Taught in the general Talmud Torah and the orphans' Talmud Torah. Died young, with no children, on 15 Shevat.", 255),
 ("ר׳ שלמה לניאדו", "Shlomo, brother of Ovadyah", 1918, "Aleppo", "\"Humble like Hillel the Elder.\" Died during Chol HaMoed Sukkot. Their father was named Refael.", 272),
 ("ר׳ שלמה משה לניאדו", "Shlomo Moshe son of Sheikh Shaul", 1938, "Baghdad", "1868–1938. Perhaps the head of the Knesset Meir Eliyahu yeshiva.", 269),
 ("ר׳ ציון יצחק לניאדו", "Tzion Yitzchak son of Avraham", 1947, "Aleppo", "One of the great rabbis of the family in the last generation; wrote for <em>HaMe'asef</em> as a young man. Died in Cheshvan.", 264),
 ("ר׳ שלמה רפאל שמעון לניאדו", "Shlomo Refael Shimon", 1947, "Tel Aviv", "A bridegroom of eighteen, who died at the time of his wedding.", 273),
 ("ר׳ משה ״דיב״ לניאדו", "Moshe “Dib” son of Shaul", 1968, "Tel Aviv", "Born in Aleppo in 1892 and blind from the age of five, he knew the Talmud and more than a thousand piyutim by heart. He restored the Beit Nasi synagogue after it was burned in 1948.", 261),
]
import re as _re
trs = "\n".join(
    f'      <tr id="rec-{i}" data-s-k="Record" data-s-t="{en}" data-s-h="{he}" data-s-d="{city}, {y}. {_re.sub(r"<[^>]+>", "", note).replace(chr(34), "")[:110]}" data-s-u="records.html#rec-{i}"><td class="heb-cell"><span class="heb" lang="he">{he}</span><span class="book-en">{en}</span></td>'
    f'<td class="num">{y}</td><td>{city}</td><td>{note} <span class="entry">LaKedoshim {e}</span></td></tr>'
    for i, (he, en, y, city, note, e) in enumerate(recs))
RX0, RX1 = 1700, 1980
cities = ["Aleppo", "Damascus", "Baghdad", "Tel Aviv"]
crow = []
for c in cities:
    dots = "".join(f'<button type="button" class="rc-dot{" martyr" if y == 1840 else ""}" style="--x:{(y - RX0) / (RX1 - RX0) * 100:.2f}" data-rec="{i}" data-tip="{en} · {y}" data-he="{he}" aria-label="{en}, died {y}, {city}"></button>'
                   for i, (he, en, y, city, note, e) in enumerate(recs) if city == c)
    crow.append(f'<div class="rc-row"><span class="rc-city">{c}</span><span class="rc-track">{dots}</span></div>')
axis = "".join(f'<span style="left:{(y - RX0) / (RX1 - RX0) * 100:.2f}%">{y}</span>' for y in range(1700, 1981, 40))
chart = f'''
  <div class="rec-chart" data-recchart>
    {"".join(crow)}
    <div class="rc-axis">{axis}</div>
    <div class="rec-tip" role="status"></div>
  </div>
  <p class="note">Each dot is a gravestone, by year of death and city. Select one to find it in the table. The dark dot is Yosef Chayim, the martyr of Damascus, 1840.</p>'''


records = f"""
  <p class="crumbs"><a href="index.html">Home</a> / Genealogical records</p>

  <h1 class="page-title">Genealogical records</h1>
  <p class="page-he" lang="he">מצבות ורשומות<span class="tr" lang="en">Matzevot ureshumot, gravestones and records</span></p>
  <div class="lede-block">
    <p>
      Beyond the rabbis on the <a href="family-tree.html">family tree</a>, many more Laniados are known,
      almost all from gravestones that Chacham Dovid Zion Laniado copied in Aleppo and Damascus. Where
      each fits in the family is not known. Each row gives a name, a year, a city, and what the
      inscription or a contemporary says about him. The last column gives the entry number in
      <em>LaKedoshim Asher BaAretz</em>.
    </p>
  </div>

{chart}

  <div class="table-controls">
    <div><label for="filter-input">Filter by name, city or note</label>
    <input type="search" id="filter-input"></div><span class="count" aria-live="polite"></span>
  </div>

  <div class="table-scroll">
  <table class="data-table records" id="records-table">
    <thead>
      <tr>
        <th scope="col"><button type="button" data-sort="0">Name<span class="arrow" aria-hidden="true">↕</span></button></th>
        <th scope="col"><button type="button" data-sort="1">Died<span class="arrow" aria-hidden="true">↕</span></button></th>
        <th scope="col"><button type="button" data-sort="2">City<span class="arrow" aria-hidden="true">↕</span></button></th>
        <th scope="col">Notes</th>
      </tr>
    </thead>
    <tbody>
{trs}
    </tbody>
  </table>
  </div>
  <p class="note">Select a column header to sort.</p>

  <div class="source-note">
    This table first came from the family document. <em>Likutei HaMelitz</em> corrects several rows:
    <ul>
      <li>Ezra al-Zagir died in 1868, not 1865.</li>
      <li>Tzion Yitzchak died in 1947, not 1875.</li>
      <li>Two of the Eliyahus died in 1828 and 1884, not 1827 and 1885; another in 1888, not 1889.</li>
      <li>Yitzchak son of Yehudah died in 1916, not 1915.</li>
      <li>Shlomo, brother of Ovadyah, died in 1918, not 1919.</li>
      <li>Shlomo Refael Shimon died in Tel Aviv, not Aleppo.</li>
      <li>Moshe "Dib" was born in 1892 and died in Tel Aviv in 1968.</li>
    </ul>
    Recognize a name here? See <a href="sources.html">Sources</a>. More Laniados, from the birth,
    marriage and cemetery registers of Aleppo, Jerusalem and Beirut, are on <a href="archives.html">From the archives</a>.
  </div>


"""
page("records.html", "Genealogical records — The Laniado Family",
     "Laniados known from gravestones in Aleppo, Damascus, Baghdad and Tel Aviv, with what each inscription says.",
     "records", records,
     "Source: <em>Likutei HaMelitz</em>, pp. 152–156, drawing on <em>LaKedoshim Asher BaAretz</em>.", main_class="wide", scripts=("assets/js/pages.js",))
