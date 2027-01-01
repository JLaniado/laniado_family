import sys; sys.path.insert(0, sys.argv[1])
from tpl import page

stories = [
("The barrel", "rabbis/shmuel-baal-hakelim.html", "the Ba'al HaKelim", """
    On a sea crossing, a fellow passenger of Rabbi Shmuel Laniado died, and the captain sold off the
    dead man's barrels of salted fish. Rabbi Shmuel bought one. Only the top layer was fish; beneath
    it were precious stones and gold coins. In thanks he named his books <em>Kelim</em>, "vessels,"
    and spent the money on printing them and on the community of Aleppo. The details vary from one
    telling to the next. The family holds that the core is true."""),
("“A man who is like me”", "rabbis/shmuel-baal-hakelim.html", "the Ba'al HaKelim", """
    Aleppo asked the Beit Yosef to come and be its rabbi. Occupied with his books, he sent his
    student Rabbi Shmuel Laniado instead, writing, "I have sent you a man who is like me." The city
    was split between its native Musta'rabim and the Sephardi exiles. Both communities accepted Rabbi
    Shmuel as their Nasi, and he led them for close to forty years."""),
("Writings in the mud", "rabbis/shlomo-hazakein.html", "Rabbi Shlomo the Elder", """
    Rabbi Shlomo the Elder left "mounds upon mounds" of halachot and derashot on loose sheets. A
    later rabbi found his letters thrown in the street, in the mud, and picked one up himself. Others
    had been taken by bookbinders to patch worn books. He begged every scholar to write his insights
    in a bound volume, "so that what happened to the novellae of these rabbis will not happen to
    theirs." """),
("A visitor from Poland", "rabbis/shmuel-hamufla.html", "Rabbi Shmuel HaMufla", """
    Around 1745 Rabbi Mordechai Yafeh Ashkenazi crossed "dangerous seas and rivers" on his way to the
    Land of Israel and stopped in Aleppo. He found men who studied Talmud and Kabbalah "nights and
    days, summer and winter alike… at midnight they rise." At their head, he wrote, stood Rabbi Shmuel
    Laniado: "no secret is hidden from him." """),
("Half an answer", "rabbis/shmuel-hamufla.html", "Rabbi Shmuel HaMufla", """
    Rabbi Shmuel HaMufla and Rabbi Shimon Dweck HaKohen argued over halacha for years, and Rabbi
    Shimon put his objections in writing. When Rabbi Shmuel's son came to answer them, he answered
    only half and left the rest on purpose. He did not want anyone to think, Heaven forbid, that Rabbi
    Shimon was not a Torah scholar.""", "tradition"),
("The funeral of a simple man", "rabbis/refael-shlomo-beit-dino.html", "the MaHaRaShal", """
    The MaHaRaShal's custom was to walk four cubits behind a bier and go back to his studies. When a
    poor water-carrier died, he walked all the way to the cemetery in pouring rain, ignoring everyone
    who urged him to turn back. He told his son Efraim that he had seen myriads of angels singing
    Tehillim over the bier, led by one who looked like King David. That night the water-carrier came
    to Efraim in a dream. He had known only the first book of Tehillim, he said, and every day after
    work he had sat in a corner of the synagogue and read it with all his strength."""),
("The body that remained whole", "rabbis/refael-shlomo-beit-dino.html", "the MaHaRaShal", """
    Thirty years after an embroiderer was buried, gravediggers uncovered his body, whole and
    fragrant. In a dream he told the MaHaRaShal his story. From the age of thirteen he had put every
    coin he did not need into an earthenware jar and never touched it. Then a new governor, bribed by
    jealous rivals, banned Jews from the embroidery trade, and two hundred families were left without
    bread. He carried the jar to the governor, threw himself at his feet and said, "Cut off the neck,
    but not the livelihood." The order was cancelled."""),
("Not to speak evil, even of an informer", "rabbis/refael-shlomo-beit-dino.html", "the MaHaRaShal", """
    Rebuking a man who was about to inform on a fellow Jew, the MaHaRaShal compared him to a notorious
    informer who had recently died. Two nights running, the dead informer came to him in dreams:
    "Why did you disgrace me?" The rabbi fasted, had the grave opened, and found the body intact. The
    informer then told him his one good deed. In a famine he had got a customs post for a starving
    father of ten. The MaHaRaShal's conclusion was never to speak evil of any Jew, "even if he be the
    worst of the worst." """),
("The plague parchment", "rabbis/refael-shlomo-beit-dino.html", "the MaHaRaShal", """
    During a plague in Aleppo, the MaHaRaShal wrote holy Names on parchment and sent the synagogue's
    shamash to wait there alone at night. Terrified, the shamash dozed off, and woke to hear spirits
    calling out people's names. He held out the parchment and heard them say, "Woe, we have lost our
    livelihood," and the plague stopped. The rabbi was glad, but sorry for the doze. The names called
    in those few moments belonged to people who died that night."""),
("“Of course they came”", "rabbis/efraim.html", "Rabbi Efraim", """
    One year the MaHaRaShal was too weak to lead the Yamim Noraim prayers, and his only son Efraim
    stood in for him. Afterward the congregation said the shofar-blowing had begun unsteadily.
    Efraim explained that when he recited the prayer asking for the angel appointed over the shofar,
    the angel came and stood before him. "Did you not say it in order that the angel should come?"
    his father asked. "Then why were you alarmed?" """),
("The husband who came back", "rabbis/refael-shlomo-beit-dino.html", "the MaHaRaShal", """
    A Jewish treasurer was condemned to hang on false charges. On the way to the gallows he bribed the
    hangman with a gold coin to hang a passing villager in his place, and fled. His wife mourned him.
    The beit din wanted to let her remarry, but the MaHaRaShal refused: no witness had seen her husband
    die. Years later, after the governor died, the man came back in secret to the rabbi's house. The
    rabbi hid him and called the dayanim to reconsider the case. When they had agreed to permit her
    to remarry, he knocked three times on the table, and the husband walked in. "Let this serve as a
    lesson to all the dayanim of Israel," he said."""),
("The snake on the road to Tedef", "rabbis/refael-shlomo-beit-dino.html", "the MaHaRaShal", """
    A merchant three times bribed the court's messenger to say he was not at home. On the road to the
    village of Tedef he sat down to rest, and a snake bit and killed him. Before anyone knew, the
    MaHaRaShal sent the burial society to dig his grave. He eulogized him with the verse "I did not
    heed the voice of my teachers," and taught the lesson of Kohelet: "He who breaches a fence, a
    snake shall bite him." """),
("“Whatever it takes”", "rabbis/refael-shlomo-beit-dino.html", "the MaHaRaShal", """
    Three men who fought with everyone, and who were said to have killed Jews, had a case before the
    MaHaRaShal. They told him that unless he ruled for them, they would torture and kill him. "I will
    do whatever it takes to uphold the Torah and the halacha," he answered, and ruled as the law
    required. They did not touch him. The family says it happened to him many times, and he never
    gave way.""", "tradition"),
("“Be very, very humble of spirit”", "rabbis/refael-shlomo-beit-dino.html", "the MaHaRaShal", """
    A childless man was told in a dream to go to "Rabbi Levitas of Yavneh," the sage of the Mishnah
    who taught "be very, very humble of spirit." Puzzled, he went to the MaHaRaShal. The rabbi sent
    him to Rabbi Yehudah Katzin, his great opponent in halacha. "Since I am the rabbi of the city, I
    cannot practice humility as is fitting," he said, "but Rabbi Yehudah is crowned with it." Rabbi
    Katzin prayed for the man and told him to tithe his earnings. Before long the man had children."""),
("A prayer answered with a homeland", "rabbis/avraham-hamechaven.html", "Rabbi Avraham HaMechaven", """
    Rabbi Avraham Laniado was at the bedside of Rabbi Mordechai Labaton, chief rabbi of Aleppo, when
    he died. Lightning came into the house as the soul departed. Rabbi Avraham felt the presence of
    the Shechinah and prayed at that moment to go up to the Land of Israel. He did, and spent his
    last years among the Kabbalists of Beit El in Jerusalem."""),
("A dream of the Ben Ish Chai's funeral", "rabbis/avraham-hamechaven.html", "Rabbi Avraham HaMechaven", """
    On the night of 13 Elul 5669 (1909), the Kabbalist Rabbi Avraham Ades dozed over his learning. He
    saw Rabbi Avraham Laniado, who had died long before, dressed in white. Rabbi Avraham said he was
    going to bring the Ben Ish Chai, who had just died in Baghdad, to Jerusalem. Rabbi Ades fell
    asleep again and saw the funeral and its eulogies. Nothing was yet known in Jerusalem, so in the
    morning he asked the Baghdadi sages only about the Ben Ish Chai's health. Hours later a telegram
    announced his death at dawn. Rabbi Ades then arranged the memorial in Jerusalem in the very order
    he had seen."""),
("The forgotten name", "rabbis/refael-shlomo-porat-yosef.html", "Rabbi Refael Shlomo of Porat Yosef", """
    On Shabbat, 14 Shevat 5685 (1925), Rabbi Avraham Ades murmured in his sleep, "R. Shlomo Laniado is
    ill." That night the news came. The next day, asked to pray for another sick person, he said he
    feared for Rabbi Shlomo. In the middle of the blessing for healing he had tried to pray for him
    and could not remember his name. Toward evening the lamp seemed to go dark before his eyes, though
    it was burning. "This is a sign," he told his sister, "that at this moment the holy Rav, R. Shlomo
    Laniado, has departed." """),
("Hebron, Shabbat, 18 Av 5689", "rabbis/dovid-zion.html", "Chacham Dovid Zion", """
    On the morning of the 1929 riots, Chacham Dovid Zion Laniado was on his way to the Cave of the
    Patriarchs when rioters surrounded him. The great sheikh passed by and stopped them: "This is the
    sage of the Jews." He fled with his wife and children and hid in a cave. Rioters were blocking its
    mouth when British police arrived and took the family to Jerusalem."""),
("The Saba Kadisha's maror", "rabbis/dovid-zion.html", "Chacham Dovid Zion", """
    The elder Kabbalist Rabbi Shlomo Eliezer Alfandari called even the great men of Jerusalem by their
    first names, but always called Dovid Laniado "Chacham Dovid." On his last Pesach he asked
    Chacham Dovid's wife, Mazal, to prepare his maror, because he trusted no one else to do it. At the
    end, with the sages of Jerusalem around his bed, he asked for water and would take it only from
    Chacham Dovid's hand."""),
]

import re as _re
from tpl import gershayim
BRANCH = {"shmuel-baal-hakelim": "aleppo", "shlomo-hazakein": "aleppo", "shmuel-hamufla": "aleppo", "refael-shlomo-beit-dino": "aleppo",
          "efraim": "aleppo", "avraham-hamechaven": "jerusalem", "refael-shlomo-porat-yosef": "jerusalem", "dovid-zion": "malchi"}
slug = lambda t: _re.sub(r"[^a-z0-9]+", "-", t.lower().replace("’", "").replace("'", "")).strip("-")
index, body = [], []
WORDS = {17: "Seventeen", 18: "Eighteen", 19: "Nineteen", 20: "Twenty", 21: "Twenty-one", 22: "Twenty-two"}
TRAD = ' <span class="s-trad" title="Told in the family document; the books do not record it">Family tradition</span>'
for i, (title, href, who, text, *kind) in enumerate(stories):
    trad = bool(kind) and kind[0] == "tradition"
    sid = "s-" + slug(title.strip("“”"))
    b = BRANCH.get(href[7:-5], "aleppo")
    plain = _re.sub(r"<[^>]+>", "", text).strip().replace('"', "&quot;")
    index.append(f'      <li><a href="#{sid}"><span class="n" lang="he">{gershayim(i + 1)}</span><span>{title}</span></a></li>')
    body.append(f"""
    <article class="story b-{b}" id="{sid}" data-s-k="Story" data-s-t="{title.replace('"', '&quot;')}" data-s-d="{plain[:140]}…" data-s-u="anecdotes.html#{sid}">
      <p class="s-num" lang="he">{gershayim(i + 1)}<span class="n" lang="en">{i + 1} of {len(stories)}</span></p>
      <h2>{title}</h2>
      <p class="initial-p">{text.strip()}</p>
      <p class="s-who">From the life of <a href="{href}">{who}</a>{TRAD if trad else ""}</p>
    </article>""")

content = f"""
  <p class="crumbs"><a href="index.html">Home</a> / Anecdotes and teachings</p>
  <div class="stories-layout">
    <nav class="story-index" aria-label="The stories">
      <h2>{WORDS.get(len(stories), len(stories))} stories</h2>
      <ol>
{chr(10).join(index)}
      </ol>
    </nav>
    <div class="stories">
      <h1 class="page-title">Anecdotes and teachings</h1>
      <p class="page-he" lang="he">מעשיות ושבחים<span class="tr" lang="en">Ma'asiyot ushevachim, stories and praises</span></p>
      <div class="lede-block">
        <p>
          These are the stories the family and the city of Aleppo kept telling about its rabbis. Most
          come from the “Praises of the Rabbis of Aram Tzova” at the end of <em>LaKedoshim Asher
          BaAretz</em>, and from <em>Likutei HaMelitz</em>. A few are known only from the family's own
          telling; they are marked <em>Family tradition</em>. They are told here in order of time, and
          each links to the life of the rabbi it belongs to. Stories from the family's own memory, told
          by the relatives who lived them, are on <a href="family-stories.html">Family stories</a>.
        </p>
      </div>
{"".join(body)}
      <div class="placeholder-note">
        Do you know a family story that isn't here, or a different version of one that is? See
        <a href="sources.html">Sources</a>.
      </div>
    </div>
  </div>
"""
page("anecdotes.html", "Anecdotes and teachings — The Laniado Family",
     "Stories told about the Laniado rabbis, from a barrel of gold in the 16th century to Hebron in 1929.",
     "anecdotes", content,
     "Stories from <em>LaKedoshim Asher BaAretz</em> and <em>Likutei HaMelitz</em>, retold in this site's own words.",
     main_class="wide", scripts=("assets/js/pages.js",))
