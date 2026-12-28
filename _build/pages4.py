import sys; sys.path.insert(0, sys.argv[1])
from tpl import page

# ---------------------------------------------------------------- Places
places = """
  <p class="crumbs"><a href="index.html">Home</a> / Places</p>

  <h1 class="page-title">Places</h1>
  <p class="page-he" lang="he">מקומות<span class="tr" lang="en">Mekomot, places</span></p>
  <div class="lede-block">
    <p>
      The family's history runs through particular rooms and roads. There is the synagogue where the
      Ba'al HaKelim's Torah scroll was kept, the Venice presses that printed his books, a cave
      outside Aleppo that the city visited every year, and a hillside grave in Jerusalem that
      survives only on paper. These are the places, and who of the family belongs to each. The chart
      follows you as you read.
    </p>
  </div>
  <div class="atlas">
  <div class="atlas-text">

  <h2 class="section-title" id="p-aleppo" data-place="aleppo tedef" data-branch="aleppo" data-cap="Aleppo, Aram Tzova" data-s-k="Place" data-s-t="Aleppo" data-s-d="Aleppo, Aram Tzova" data-s-u="places.html#p-aleppo">Aleppo</h2>
  <figure class="plate wide-plate">
    <img src="assets/images/great-synagogue-aleppo.jpg" alt="Courtyard of the Great Synagogue of Aleppo, with arcades around a domed outdoor tevah" width="958" height="583">
    <figcaption>The courtyard and outdoor tevah of the Great Synagogue of Aleppo, 2011. Photo: Govorkov, Wikimedia Commons, CC BY 2.0</figcaption>
  </figure>
  <h3 class="sub-title" id="p-the-great-synagogue" data-place="aleppo" data-branch="aleppo" data-cap="The Great Synagogue of Aleppo" data-s-k="Place" data-s-t="The Great Synagogue" data-s-d="The Great Synagogue of Aleppo" data-s-u="places.html#p-the-great-synagogue">The Great Synagogue</h3>
  <p>
    Aleppo's ancient Great Synagogue had a middle, principal ark. In it was kept a Sefer Torah taken
    out only on Yom Kippur, in an eight-sided case made in 1709–10. Its engraved poem asks for
    redemption "in the merit of Shmuel," probably the <a href="rabbis/shmuel-baal-hakelim.html">Ba'al
    HaKelim</a>. The chief rabbi led its prayers on the Yamim Noraim, as the
    <a href="rabbis/refael-shlomo-beit-dino.html">MaHaRaShal</a> did for many years.
    <a href="rabbis/dovid-zion.html">Chacham Dovid Zion</a> copied its old inscriptions. Rioters set it on
    fire in 1947–48.
  </p>
  <h3 class="sub-title" id="p-the-study-halls" data-place="aleppo" data-branch="aleppo" data-cap="Magen Gibborim and Beit Nasi, Aleppo" data-s-k="Place" data-s-t="The study halls" data-s-d="Magen Gibborim and Beit Nasi, Aleppo" data-s-u="places.html#p-the-study-halls">The study halls</h3>
  <p>
    The manuscripts of <a href="rabbis/sons-in-law.html">Rabbi Avraham son of Yitzchak</a> were kept
    in the <strong>Magen Gibborim</strong> study hall, and burned there. The family of Rabbi Yosef son
    of Avraham Laniado owned a courtyard beside the <strong>Midrash Beit Nasi</strong>. His heirs sold
    it to the community in 1844 to enlarge the synagogue. A century later, after rioters burned Beit Nasi
    in 1947–48, the blind scholar Rabbi Moshe "Dib" Laniado oversaw its repair.
  </p>
  <h3 class="sub-title" id="p-tedef-and-the-cave-of-ezra" data-place="tedef aleppo" data-branch="aleppo" data-cap="Tedef and the cave of Ezra" data-s-k="Place" data-s-t="Tedef and the cave of Ezra" data-s-d="Tedef and the cave of Ezra" data-s-u="places.html#p-tedef-and-the-cave-of-ezra">Tedef and the cave of Ezra</h3>
  <p>
    Every year Aleppo's Jews went out to the village of Tedef to pray at the cave of Ezra the Scribe.
    The MaHaRaShal banned the visit because of Shabbat desecration there. That year illness spread,
    and Rabbi Yehudah Katzin made him lift the ban. Rabbi Katzin himself often went to study beside
    the cave. On the road to Tedef, the story goes, a snake killed a merchant who had defied the beit
    din (see the <a href="anecdotes.html">anecdotes</a>).
  </p>

  <h2 class="section-title" id="p-tzefat" data-place="tzefat" data-branch="root" data-cap="Tzefat" data-s-k="Place" data-s-t="Tzefat" data-s-d="Tzefat" data-s-u="places.html#p-tzefat">Tzefat</h2>
  <p>
    In the 16th century Tzefat was "a great city of sages and scribes." <a href="rabbis/avraham-hadarshan.html">Rabbi
    Avraham HaDarshan</a> lived there for years, and his son the Ba'al HaKelim studied with the Beit
    Yosef, the Ari, the RaMaK, Rabbi Chayim Vital and Rabbi Shlomo Alkabetz. The Ba'al HaKelim's
    sons-in-law also came out of Tzefat's study halls.
  </p>

  <h2 class="section-title" id="p-venice" data-place="venice" data-branch="aleppo" data-cap="Venice" data-s-k="Place" data-s-t="Venice" data-s-d="Venice" data-s-u="places.html#p-venice">Venice</h2>
  <p>
    Most of the family's early books were printed in Venice, the city whose printing the Beit Yosef
    called the most accurate "under all the heavens." <em>Keli Chemdah</em> came out in 1595–96,
    <em>Magen Avraham</em> in Daniel Zanetti's house in 1602–03, and <em>Keli Yakar</em> at Zuan di
    Gara's press in 1603. <em>Rosh Mor Deror</em> and <em>Nekudos HaKesef</em> were printed by order
    of the Bragadin family. <em>Keli Paz</em> was printed at Antonio Calleoni's press in 1656–57. See
    <a href="sifrei-kodesh.html">Sifrei Kodesh</a>.
  </p>

  <h2 class="section-title" id="p-alexandria-baghdad-and-damascus" data-place="alexandria baghdad damascus aleppo" data-branch="aleppo" data-cap="Alexandria, Baghdad and Damascus" data-s-k="Place" data-s-t="Alexandria, Baghdad and Damascus" data-s-d="Alexandria, Baghdad and Damascus" data-s-u="places.html#p-alexandria-baghdad-and-damascus">Alexandria, Baghdad and Damascus</h2>
  <p>
    Rabbi Levi Laniado, brother of Shlomo the Elder, was rav and head of the yeshiva of Alexandria,
    which the sources call <em>No Amon</em>. His son Shmuel, "the Outstanding Rav," succeeded him
    there. In the 18th century Rabbi Shmuel HaMufla sent his student Tzedakah Chutzin to be rabbi of
    Baghdad. Laniados also lived in Damascus. One of them, Yosef Chayim, died a martyr in the blood
    libel of 1840 (see the <a href="records.html">records</a>).
  </p>
  <aside class="tradition">
    <p>Many Laniados travelled to other countries to teach Torah or to learn it. The family's home was
    Aleppo, but members of the family lived in Egypt, Iraq and Baghdad, the Land of Israel, Turkey,
    Greece, the Netherlands and Italy.</p>
  </aside>

  <h2 class="section-title" id="p-jerusalem-and-hebron" data-place="jerusalem hebron" data-branch="jerusalem" data-cap="Jerusalem and Hebron" data-s-k="Place" data-s-t="Jerusalem and Hebron" data-s-d="Jerusalem and Hebron" data-s-u="places.html#p-jerusalem-and-hebron">Jerusalem and Hebron</h2>
  <h3 class="sub-title" id="p-beit-el-and-rechovot-hanahar" data-place="jerusalem" data-branch="jerusalem" data-cap="Beit El and Rechovot HaNahar, Jerusalem" data-s-k="Place" data-s-t="Beit El and Rechovot HaNahar" data-s-d="Beit El and Rechovot HaNahar, Jerusalem" data-s-u="places.html#p-beit-el-and-rechovot-hanahar">Beit El and Rechovot HaNahar</h3>
  <p>
    <a href="rabbis/avraham-hamechaven.html">Rabbi Avraham HaMechaven</a> prayed with the Kabbalists
    of Beit El. His son <a href="rabbis/meir-hasofer.html">Rabbi Meir</a> was a member of Rechovot
    HaNahar, the Kabbalists' yeshiva in the Bukharan quarter, where Hacham Yitzchak also studied.
  </p>
  <h3 class="sub-title" id="p-the-bukharan-quarter-ohel-moed-and-porat-yosef" data-place="jerusalem" data-branch="jerusalem" data-cap="Porat Yosef, Jerusalem" data-s-k="Place" data-s-t="The Bukharan quarter, Ohel Moed and Porat Yosef" data-s-d="Porat Yosef, Jerusalem" data-s-u="places.html#p-the-bukharan-quarter-ohel-moed-and-porat-yosef">The Bukharan quarter, Ohel Moed and Porat Yosef</h3>
  <p>
    <a href="rabbis/refael-shlomo-porat-yosef.html">Rabbi Refael Shlomo</a> taught in the Bukharan
    Talmud Torah. He headed Ohel Moed, which met upstairs in the Chagi Adoniyahu synagogue, and from
    1923 Porat Yosef in the Old City, facing the Temple Mount. Porat Yosef burned in 1948 with its
    books and Torah scrolls.
  </p>
  <h3 class="sub-title" id="p-the-silveira-house-in-machaneh-yehudah" data-place="jerusalem" data-branch="malchi" data-cap="Machaneh Yehudah, Jerusalem" data-s-k="Place" data-s-t="The Silveira house in Machaneh Yehudah" data-s-d="Machaneh Yehudah, Jerusalem" data-s-u="places.html#p-the-silveira-house-in-machaneh-yehudah">The Silveira house in Machaneh Yehudah</h3>
  <p>
    Señor Aharon Silveira dedicated a house for Torah and prayer, with rooms for scholars.
    Chacham Dovid Zion lived there when he first came to Jerusalem. His son-in-law Shlomo Mattos read
    the Torah at its sunrise minyan for forty years.
  </p>
  <h3 class="sub-title" id="p-the-mount-of-olives" data-place="jerusalem" data-branch="jerusalem" data-cap="The Mount of Olives" data-s-k="Place" data-s-t="The Mount of Olives" data-s-d="The Mount of Olives" data-s-u="places.html#p-the-mount-of-olives">The Mount of Olives</h3>
  <p>
    Rabbi Avraham HaMechaven dug his own grave there and engraved it in his lifetime. After 1948 many
    stones on the mountain were torn up to pave roads. His inscription is known only because Chacham
    Dovid Zion had copied it.
  </p>
  <h3 class="sub-title" id="p-hebron" data-place="hebron jerusalem" data-branch="malchi" data-cap="Hebron" data-s-k="Place" data-s-t="Hebron" data-s-d="Hebron" data-s-u="places.html#p-hebron">Hebron</h3>
  <p>
    Chacham Dovid Zion prayed daily at the Cave of the Patriarchs, and narrowly escaped the riots of
    18 Av 1929.
  </p>

  <h2 class="section-title" id="p-the-americas" data-place="buenosaires newyork mexico saopaulo deal" data-branch="malchi" data-cap="The Americas" data-s-k="Place" data-s-t="The Americas" data-s-d="The Americas" data-s-u="places.html#p-the-americas">The Americas</h2>
  <p data-place="buenosaires" data-branch="malchi" data-cap="Buenos Aires">
    <strong>Buenos Aires.</strong> <a href="rabbis/yitzchak-vayizra-yitzchak.html">Hacham Yitzchak</a>
    arrived during the First World War to visit his daughter Mazal-Tov Hannah and her husband Yaakov
    Sithon. He died there in 1918 and is buried there.
  </p>
  <p data-place="newyork" data-branch="malchi" data-cap="New York">
    <strong>New York.</strong> Hacham Yitzchak preached to the Aleppo congregation there from 1915.
    His daughter Jamila married Ezra Dahab there and raised eight children. Chacham Dovid's son
    Shmuel Meir later settled in Brooklyn.
  </p>
  <p data-place="mexico" data-branch="malchi" data-cap="Mexico City">
    <strong>Mexico City.</strong> Hacham Yitzchak's son Jacobo lived his life here with his wife,
    Maria Azrak, and their children.
  </p>
  <p data-place="saopaulo deal" data-branch="malchi" data-cap="São Paulo and Deal">
    <strong>São Paulo and Deal.</strong> Rabbi Efraim Ezra Laniado serves the Beit Yaakov congregation in
    São Paulo. His brother Avraham Moshe moved from a rabbinate in Italy to Deal, New Jersey (see the
    <a href="diaspora.html">Diaspora</a>).
  </p>
  </div>
  <div class="atlas-map" data-atlas aria-hidden="true"><div class="im-host" style="position:absolute;inset:0"></div><p class="im-cap"></p></div>
  </div>
"""
page("places.html", "Places — The Laniado Family",
     "The places in the Laniado family's history: Aleppo, Tzefat, Venice, Alexandria, Jerusalem, Hebron and the Americas.",
     "places", places,
     "Drawn from <em>Likutei HaMelitz</em> and the family document.", main_class="wide",
     scripts=("assets/js/map-data.js", "assets/js/map.js"))

# ---------------------------------------------------------------- Sources
sources = """
  <p class="crumbs"><a href="index.html">Home</a> / Sources and corrections</p>

  <h1 class="page-title">Sources and corrections</h1>
  <div class="lede-block">
    <p>
      Almost everything on this site comes from two family documents and the books they draw on.
      The books lead; the family's own telling is kept beside them. See
      <a href="#how-the-site-weighs-its-sources">how the site weighs its sources</a>.
    </p>
  </div>

  <h2 class="section-title">How the site weighs its sources</h2>
  <p>
    The written sources come first: <em>Likutei HaMelitz</em>, Hacham Yitzchak's <em>Vayizra
    Yitzchak</em>, <em>LaKedoshim Asher BaAretz</em>, <em>Kisei Shlomo</em> and the introductions to the
    family's own books. They cite letters, responsa and gravestones, and the main text of every page
    follows them.
  </p>
  <p>
    The family document, "Copy of Laniado," records what the family remembers and tells. Much of it
    has no written proof, and some of it disagrees with the books on dates or names. None of it is
    left out. It appears in boxes marked <em>Family tradition</em>, with the seal
    [[מסורת]] (<em>masoret</em>, tradition):
  </p>
  <ul class="works-list">
    <li><strong>A gold box</strong> holds a story only the family document tells. The books are silent,
      not contrary.</li>
    <li><strong>A red-brown box</strong> holds the family's version where the books tell it otherwise.
      The book's version stays in the main text, and a note under the box says where they differ.</li>
  </ul>
  <p>Where the family remembers:</p>
  <ul class="works-list">
    <li>The House of David and the Beit Yosef's letter: <a href="rabbis/shmuel-baal-hakelim.html">the Ba'al HaKelim</a></li>
    <li>The ban on <em>Me'or Einayim</em>: <a href="rabbis/sons-in-law.html">the sons-in-law</a></li>
    <li>Shabbtai Tzvi: <a href="rabbis/shlomo-hazakein.html">Shlomo HaZaken</a></li>
    <li>The half-answered objections, and the Shelah's visit: <a href="rabbis/shmuel-hamufla.html">Shmuel HaMufla</a></li>
    <li>The three men who threatened him: <a href="rabbis/refael-shlomo-beit-dino.html">the MaHaRaShal</a></li>
    <li>Ohel Moed and the Turkish draft: <a href="rabbis/refael-shlomo-porat-yosef.html">Refael Shlomo of Porat Yosef</a></li>
    <li>Rabbi Kaduri's bindings: <a href="rabbis/dovid-zion.html">Chacham Dovid Zion</a></li>
    <li>Where the family travelled: <a href="places.html#p-alexandria-baghdad-and-damascus">Places</a></li>
    <li>Two stories marked on the <a href="anecdotes.html">anecdotes</a> page</li>
  </ul>
  <p>
    Everything else in the family document, its other stories, the children of Chacham Dovid Zion and
    the list of other sages, agrees with the books and is told in the main text of each page.
  </p>

  <h2 class="section-title">Primary sources</h2>
  <ul class="works-list">
    <li><strong><em>Likutei HaMelitz</em>, History of the Laniado Family.</strong> The main source for
      this site. In 1902 Rabbi <a href="rabbis/meir-hasofer.html">Meir Laniado</a> wrote down the
      family's lineage, generation by generation. A son of Rabbi Ezra Batzri of Jerusalem built a full
      Hebrew history around that manuscript, with sources, gravestone texts and a dated list of the
      family's sefarim. The English version used here, with an illustrated appendix of portraits,
      synagogues, graves, title pages and Hebrew family trees, was translated with AI by a member of
      the family. Its quotations are approximate, so this site retells the history in its own words
      and quotes only short passages. An earlier English translation of Rabbi Meir's history, by Aliza
      Keddem with the help of Adina Abadi, is in the
      <a href="https://www.nli.org.il/en/books/NNL_ALEPH990025830980205171/NLI">National Library of Israel</a>
      and could be used to check it.</li>
    <li><strong>[[לקדושים אשר בארץ]] (<em>LaKedoshim Asher BaAretz</em>)</strong> by
      <a href="rabbis/dovid-zion.html">Chacham Dovid Zion Laniado</a>, 1933–34. Lives of the rabbis of
      Aleppo and the epitaphs he copied from their graves. Rabbi David Sutton's <em>Aleppo: City of
      Scholars</em> is based on it.</li>
    <li><strong>[[כסא שלמה]] (<em>Kisei Shlomo</em>)</strong> by Rabbi Refael Shlomo Laniado, whose
      first responsum traces the family back to Shmuel HaRishon.</li>
    <li>The introductions to the family's own books, above all <em>Keli Paz</em>, where the Ba'al
      HaKelim's grandsons describe their father and grandfather.</li>
    <li><strong>The family document</strong>, an English and Hebrew summary compiled by a family member.
      It was this site's first source, and it adds family memories the book does not have.</li>
    <li>The handwritten family chart [[שושלת משפחת לניאדו]], shown on the
      <a href="family-tree.html">family tree</a> page.</li>
  </ul>

  <h2 class="section-title">The book, chapter by chapter</h2>
  <p>
    Every chapter of <em>Likutei HaMelitz</em> now has a place on this site. The table shows where. Page
    numbers are those of the illustrated English edition.
  </p>
  <div class="table-scroll">
  <table class="data-table concord">
    <thead><tr><th scope="col">In the book</th><th scope="col">On this site</th></tr></thead>
    <tbody>
      <tr><td>Introduction; Rabbi Shmuel the First<span class=pp>pp. 3–6</span></td><td><a href="rabbis/shmuel-harishon.html">Shmuel HaRishon</a></td></tr>
      <tr><td>Rabbi Avraham HaDarshan<span class=pp>pp. 7–10</span></td><td><a href="rabbis/avraham-hadarshan.html">Avraham HaDarshan</a></td></tr>
      <tr><td>First generation: the Ba'al HaKelim, his books and manuscripts<span class=pp>pp. 11–41</span></td><td><a href="rabbis/shmuel-baal-hakelim.html">The Ba'al HaKelim</a></td></tr>
      <tr><td>Second generation: the Ordained Rav<span class=pp>pp. 42–43</span></td><td><a href="rabbis/avraham-hamusmach.html">Avraham HaMusmach</a></td></tr>
      <tr><td>The sons-in-law of the Ba'al HaKelim<span class=pp>pp. 44–50</span></td><td><a href="rabbis/sons-in-law.html">The sons-in-law</a></td></tr>
      <tr><td>Third and fourth generations: Shlomo the Elder, Levi, Yitzchak; Shmuel of Alexandria<span class=pp>pp. 51–60</span></td><td><a href="rabbis/shlomo-hazakein.html">Shlomo HaZaken</a></td></tr>
      <tr><td>Fifth generation: the Wondrous Rav<span class=pp>pp. 61–71</span></td><td><a href="rabbis/shmuel-hamufla.html">Shmuel HaMufla</a></td></tr>
      <tr><td>Sixth generation: the MaHaRaShal<span class=pp>pp. 72–91</span></td><td><a href="rabbis/refael-shlomo-beit-dino.html">The MaHaRaShal</a></td></tr>
      <tr><td>Praises of the MaHaRaShal: eight stories<span class=pp>pp. 79–89</span></td><td><a href="anecdotes.html">Anecdotes</a></td></tr>
      <tr><td>Seventh generation: Rabbi Efraim<span class=pp>pp. 92–99</span></td><td><a href="rabbis/efraim.html">Efraim Laniado</a></td></tr>
      <tr><td>Shmuel son of Eliyahu; eighth generation: Ovadyah<span class=pp>pp. 99–101</span></td><td><a href="rabbis/ovadyah.html">Ovadyah Laniado</a></td></tr>
      <tr><td>Ninth generation: HaMechaven<span class=pp>pp. 102–106</span></td><td><a href="rabbis/avraham-hamechaven.html">Avraham HaMechaven</a></td></tr>
      <tr><td>Tenth generation: Rabbi Meir; his letter and the genealogy<span class=pp>pp. 107–118</span></td><td><a href="rabbis/meir-hasofer.html">Meir HaSofer</a></td></tr>
      <tr><td>Eleventh generation: the first head of Porat Yosef<span class=pp>pp. 119–127</span></td><td><a href="rabbis/refael-shlomo-porat-yosef.html">Refael Shlomo of Porat Yosef</a></td></tr>
      <tr><td>Twelfth generation: the attorneys Meir and Avraham<span class=pp>pp. 128–130</span></td><td><a href="rabbis/meir-and-avraham.html">Meir and Avraham</a></td></tr>
      <tr><td>The Malchi Shuvah branch, to Refael Shlomo son of Eliyahu<span class=pp>pp. 131–135</span></td><td><a href="rabbis/shulchan-hamelech.html">The Malchi Shuvah branch</a></td></tr>
      <tr><td>Hacham Yitzchak, his derashot and tefillah, his children<span class=pp>pp. 135–142</span></td><td><a href="rabbis/yitzchak-vayizra-yitzchak.html">Hacham Yitzchak</a></td></tr>
      <tr><td>Chacham Dovid Zion<span class=pp>pp. 143–151</span></td><td><a href="rabbis/dovid-zion.html">Chacham Dovid Zion</a></td></tr>
      <tr><td>His children<span class=pp>pp. 148–151</span></td><td><a href="diaspora.html">Diaspora</a></td></tr>
      <tr><td>Additional sages of the family<span class=pp>pp. 152–156</span></td><td><a href="records.html">Records</a></td></tr>
      <tr><td>Chronology of the family's sefarim<span class=pp>pp. 157–158</span></td><td><a href="sifrei-kodesh.html">Sifrei Kodesh</a></td></tr>
      <tr><td>Index of family names and titles<span class=pp>pp. 159–161</span></td><td><a href="names.html">Name index</a></td></tr>
      <tr><td>Illustrated appendix: portraits, title pages, family charts</td><td><a href="family-tree.html">Family tree, profiles and Sifrei Kodesh</a></td></tr>
    </tbody>
  </table>
  </div>

  <h2 class="section-title">What changed when the book arrived</h2>
  <p>
    The first version of this site followed the family document. <em>Likutei HaMelitz</em> corrected
    it in several places:
  </p>
  <ul class="works-list">
    <li><strong>Dates.</strong> The rabbis from Shlomo the Elder onward lived about a century later than
      the site said. The MaHaRaShal died in 1794, not in the 17th century, and his father in 1750.
      Exact dates were added throughout.</li>
    <li><strong>Generations.</strong> The site now counts generations as the family did, from the Ba'al
      HaKelim. The link between Shlomo the Elder and Shmuel HaMufla is marked as uncertain.</li>
    <li><strong>People.</strong> The rabbi who praised Shmuel HaMufla was Rabbi Mordechai Yafeh
      Ashkenazi, not the Shelah HaKadosh. A quotation credited to "Rabbi Yehuda Tzadka" is by Rabbi
      Tzedakah Chutzin. The author of <em>Shulchan HaMelech</em> was not a grandson of the Ba'al HaKelim
      but a son-in-law of the MaHaRaShal.</li>
    <li><strong>Photographs.</strong> A portrait captioned as Chacham Yaakov Shaul Dweck HaCohen is
      in fact Chacham Dovid Zion Laniado. A photograph at the Kotel captioned as Chacham Dovid is
      unidentified in the book and has been removed.</li>
    <li><strong>Records.</strong> Nine rows in the genealogical records were corrected (listed on that page).</li>
  </ul>
  <p>
    The family document's own versions of these passages are still on the site, in its
    <em>Family tradition</em> boxes (see above).
  </p>

  <h2 class="section-title">What's still missing</h2>
  <ul class="works-list">
    <li>The names of all of Jacobo and Maria Laniado's children in Mexico City</li>
    <li>The grandchildren of Chacham Dovid Zion, and other 20th-century branches</li>
    <li>The family connection, if any, to Alphonse and Yaakov Avraham Laniado of <a href="hospital.html">Laniado Hospital</a></li>
    <li>The titles of Rabbi Efraim Ezra Laniado's sefarim</li>
    <li>Family photographs whose subjects can be named</li>
  </ul>

  <h2 class="section-title">How to contribute</h2>
  <p>
    Corrections, memories and your own family's line go through <a href="contribute.html">Help build the tree</a>.
    Whole books, photo albums, letters and papers go to <a href="family-archive.html">the family archive</a>,
    where anyone can read them once they have been checked.
  </p>
"""
page("sources.html", "Sources and corrections — The Laniado Family",
     "The sources behind this site, what Likutei HaMelitz corrected, and what is still missing.",
     "sources", sources,
     "Compiled and maintained on behalf of the Laniado family. Corrections are welcome.")

