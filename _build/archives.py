"""Build archives.html: Laniados found in community registers, census lists, cemeteries and directories."""
import sys, html as H
sys.path.insert(0, sys.argv[1])
from tpl import page

E = H.escape
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def gdate(s):
    """'1870-12-08' -> '8 Dec 1870'; anything else is shown as the register gives it."""
    special = {"1871-01/02": "Jan–Feb 1871", "1876-04 (10-15)": "10–15 Apr 1876"}
    if s in special:
        return special[s]
    y, m, d = s.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


# ---------------------------------------------------------------- births
# Aleppo Britot Milah Database (SephardicGen), every Laniado entry up to 1925, as the database gives it:
# record no., child, surname, father, father's title, grandfather, date of brit, Hebrew date, remarks.
BRITOT = [
 (102, 'Nisim', 'Laniado', 'Moshe', '', 'Bekhor', '1870-12-08', '14 Kislev 5631', ''),
 (145, 'Yosef', 'Laniado', 'David', '', '', '1871-01/02', 'Shvat 5631', ''),
 (151, 'Abraham', 'Malkishuva Laniado', 'Shlomo', '', '', '1871-02-28', '7 Adar 5631', ''),
 (152, 'Shlomo', 'Laniado', 'Eliyahu', '', '', '1871-02-28', '7 Adar 5631', ''),
 (164, 'Rafael', 'Laniado', 'Yehuda', '', 'Bekhor', '1871-04-13', '22 Nisan 5631', ''),
 (229, 'Rafael', 'Laniado', 'Sh.', 'Hakham', '', '1872-08-26', '22 Av 5632', ''),
 (320, 'Yitzhak', 'Laniado', 'Yehuda', 'Hakham', '', '1871-10-31', '16 Heshvan 5632', ''),
 (345, 'Abraham', 'Laniado', 'Haim', '', 'Shmuel', '1871-11-15', '2 Kislev 5632', ''),
 (392, 'Gabriel', 'Laniado', 'Oliyau', '', 'Bekhor', '1873-08-19', '26 Av 5633', ''),
 (488, 'Yosef', 'Laniado', 'David', '', 'Moshe', '1873-05-10', '13 Iyar 5633', ''),
 (527, 'Ezra', 'Laniado', 'Abraham', '', '', '1874-08-16', '3 Elul 5634', ''),
 (564, 'Abraham', 'Laniado', 'M', 'Hakham', '', '1874-02-19', '2 Adar 5634', ''),
 (575, 'Yitzhak', 'Laniado', 'Moshe', '', '', '1873-12-10', '20 Kislev 5634', ''),
 (754, 'Moshe', 'Laniado', 'Ezra', '', '', '1875-06-22', '19 Sivan 5635', ''),
 (890, 'Menahem', 'Laniado', 'Ezra', '', 'Yehuda', '1876-04 (10-15)', '16-21 Nisan 5636', ''),
 (972, 'Yosef', 'Laniado', 'Eliyahu', '', 'Bekhor', '1877-08-17', '8 Elul 5637', ''),
 (1075, 'Abraham', 'Laniado', 'Ezra', '', 'Bekhor', '1878-01-06', '2 Shvat 5638', ''),
 (1128, 'Obadia', 'Laniado', 'M', 'Hakham', '', '1879-05-12', '19 Iyar 5639', ''),
 (1130, 'Obadia', 'Laniado', 'Ezra', '', '', '1879-08-22', '3 Elul 5639', ''),
 (1318, 'Yosef', 'Laniado', 'E.', 'Hakham', '', '1880-09-21', '16 Tishrei 5641', ''),
 (1337, 'David', 'Laniado', 'Eliyahu', '', 'Bekhor', '1880-12-14', '12 Tevet 5641', ''),
 (1422, 'Haim', 'Laniado Shomer', 'Yitzhak', '', '', '1882-08-29', '14 Elul 5642', ''),
 (1464, 'Moshe', 'Laniado', 'Obadia', 'Hakham', '', '1883-04-23', '16 Nisan 5643', ''),
 (1469, 'Halfon', 'Laniado', 'Ezra', '', '', '1883-05-20', '13 Iyar 5643', ''),
 (1567, 'Daniel', 'Laniado', 'Nisim', '', 'Ezra', '1883-12-02', '3 Kislev 5644', ''),
 (1622, 'Yaakov', 'Laniado', 'Obadia', 'Hakham', '', '1885-08-05', '24 Av 5645', ''),
 (1635, 'Shalom', 'Laniado', 'Shlomo', '', 'Bekhor', '1885-02-08', '23 Shvat 5645', ''),
 (1691, 'Yaakov', 'Laniado', 'Moshe', '', '', '1885-10-12', '3 Heshvan 5646', ''),
 (1745, 'Aharon', 'Laniado', 'Yosef', '', 'Ezra (H) M.', '1886-07-13', '10 Tamuz 5646', ''),
 (1809, 'David', 'Laniado', 'Bekhor', '', '', '1887-09-16', '27 Elul 5647', ''),
 (1820, 'Nisim', 'Laniado', 'Yosef', '', 'Sh. son of Rafael', '1886-12-25', '28 Kislev 5647', ''),
 (1850, 'Shalom', 'Laniado', 'Ezra', '', '', '1886-12-15', '18 Kislev 5647', ''),
 (1861, 'Rafael', 'Laniado', 'Moshe', '', '', '1887-02-09', '15 Shvat 5647', ''),
 (1974, 'Nisim', 'Laniado', 'Yehuda', '', 'Bekhor', '1889-05-04', '3 Iyar 5649', ''),
 (1984, 'Eliyahu', 'Laniado', 'Yosef', '', 'Sh. Rafael (Hakham)', '1889-07-09', '10 Tamuz 5649', ''),
 (2236, 'Yosef', 'Laniado Zagir', 'Ezra', '', '', '1890-01-04', '12 Tevet 5650', ''),
 (2238, 'Bekhor', 'Laniado', 'Eliyahu', '', '', '1889-11-16', '22 Heshvan 5650', ''),
 (2319, 'Haim', 'Laniado', 'Moshe', '', '', '1890-11-24', '12 Kislev 5651', ''),
 (2405, 'Shlomo', 'Laniado', 'Moshe', '', '', '1891-01-05', '25 Tevet 5651', ''),
 (2463, 'Halfon', 'Laniado', 'Moshe', '', '', '1891-04-03', '27 Adar II 5651', ''),
 (2504, 'Yaakov', 'Laniado Charash', 'Yosef', '', '', '1892-09-19', '27 Elul 5652', ''),
 (2555, 'Eliyahu', 'Laniado', 'Shlomo', '', 'Eliyahu', '1892-06-12', '17 Sivan 5652', ''),
 (2625, 'Rafael', 'Laniado', 'Shaul', '', 'Selim', '1891-12-19', '18 Kislev 5652', ''),
 (2779, 'Rafael', 'Laniado', 'Ezra', '', '', '1892-09-23', '2 Tishrei 5653', ''),
 (2796, 'Yitzhak', 'Laniado', 'Moshe', '', 'Rafael', '1892-11-09', '19 Heshvan 5653', ''),
 (2868, 'Haim', 'Laniado', 'Shlomo', '', 'Eliyahu', '1894-08-24', '22 Av 5654', 'Middle name: Ezra'),
 (2874, 'David', 'Laniado', 'Moshe', '', '', '1894-07-26', '22 Tamuz 5654', ''),
 (2920, 'Yitzhak', 'Laniado', 'Moshe', '', '', '1893-09-14', '4 Tishrei 5654', ''),
 (3097, 'Meir', 'Laniado', 'Mordekhai', 'Hakham', 'Shlomo Meir', '1898-03-16', '22 Adar 5658', ''),
 (3378, 'Abud', 'Laniado', 'Yehezkel', '', '', '1904-07-01', '18 Tamuz 5664', ''),
 (3495, 'Mordekhai', 'Laniado', 'Yitzhak', '', '', '1905-03-29', '22 Adar II 5665', 'Middle name: Ezra Haim'),
 (3527, 'Yehuda', 'Laniado', 'Moshe', '', '', '1904-12-24', '16 Tevet 5665', ''),
 (3565, 'Yosef', 'Laniado', 'Jabra', '', 'Bekhor', '1905-03-14', '7 Adar II 5665', 'Brit not in time'),
 (3669, 'Moshe', 'Laniado', 'Haim', '', 'Moshe', '1905-10-01', '2 Tishrei 5666', ''),
 (3733, 'Salah', 'Laniado', 'Haim', '', '', '1907-04-05', '21 Nisan 5667', ''),
 (3760, 'Deeb', 'Laniado', '', '', '', '1907-02-02', '18 Shvat 5667', ''),
 (3792, 'Salah', 'Laniado', 'Haim', '', '', '1907-06-03', '21 Sivan 5667', ''),
 (3865, 'Nisim', 'Laniado', 'Bekhor', '', '', '1907-09-19', '11 Tishrei 5668', ''),
 (4137, 'Siahu', 'Laniado', 'Deeb', '', '', '1911-04-08', '10 Nisan 5671', ''),
 (4504, 'Abraham', 'Malkishuva Laniado', 'Rafael', '', '', '1912-11-16', '6 Kislev 5673', 'Middle name: Yehuda'),
 (4608, 'Reuben', 'Laniado', 'Haim', '', '', '1914-04-09', '13 Nisan 5674', 'Middle name: Askander'),
 (4777, 'Haim', 'Laniado', 'Yitzhak', '', 'Shabetai', '1915-08-22', '12 Elul 5675', 'Middle name: Rahamim'),
 (4869, 'Moshe', 'Laniado', 'Abraham', '', '', '1915-01-25', '10 Shvat 5675', 'Middle name: Nisim'),
 (4888, 'Shlomo', 'Laniado', 'Rafael', 'Hakham', 'Shlomo', '1914-12-15', '27 Kislev 5675', ''),
 (5090, 'Yaakov', 'Laniado', 'Yitzhak', '', '', '1917-06-02', '12 Sivan 5677', 'Middle name: Pinchas'),
 (5091, 'Moshe', 'Laniado Malkishuva', 'Rafael', '', '', '1917-05-23', '2 Sivan 5677', 'Middle name: Tawfik'),
 (5106, 'Moshe', 'Laniado', 'David', '', 'Moshe', '1916-12-18', '23 Kislev 5677', 'Middle name: Nisim'),
 (5239, 'Abraham', 'Laniado', 'Rafael', 'Hakham', 'Sh.', '1918-09-16', '10 Tishrei 5679', ''),
 (5389, 'Moshe', 'Laniado', 'David', '', 'Moshe', '1920-07-04', '18 Tamuz 5680', ''),
 (5556, 'Yehuda', 'Laniado', 'Selim', '', '', '1921-09-25', '22 Elul 5681', ''),
 (5608, 'Edmond', 'Laniado', 'Rafael', '', '', '1920-11-22', '11 Kislev 5681', 'Middle name: Yosef'),
 (5766, 'Ezra', 'Laniado', 'Abraham', '', 'Moshe', '1922-02-05', '7 Shvat 5682', 'Middle name: Dibo'),
 (5791, 'Ezra', 'Laniado', 'David', '', '', '1922-01-26', '26 Tevet 5682', ''),
 (5828, 'Yitzhak', 'Laniado Malki Shuva', 'Shaul', '', 'Kamal', '1923-03-12', '24 Adar 5683', ''),
 (5920, 'Nisim', 'Laniado', 'Selim', '', '', '1923-01-24', '7 Shvat 5683', ''),
 (5996, 'Salah', 'Laniado', 'Haim', '', '', '1924-03-14', '8 Adar II 5684', ''),
 (6009, '(none)', 'Laniado', 'David', '', '', '1923-10-20', '10 Heshvan 5684', ''),
 (6017, 'Moshe', 'Laniado', 'Abraham', '', 'Moshe', '1923-09-18', '8 Tishrei 5684', 'Middle name: Rahamim'),
 (6037, 'Nisim', 'Laniado', 'Yedidia', '', '', '1923-12-04', '26 Kislev 5684', 'Middle name: Edward'),
 (6080, 'Ezra', 'Laniado Malkishuva', 'Rafael', '', '', '1924-06-16', '14 Sivan 5684', 'Middle name: Haim'),
 (6083, 'Shlomo', 'Laniado', 'Kamal', '', '', '1924-07-29', '27 Tamuz 5684', '31 Jul 1924, 29 Tamuz; Middle name: Rafael'),
 (6159, 'Yosef', 'Laniado', 'Haim', '', 'Moshe', '1925-07-10', '18 Tamuz 5685', 'Middle name: Edward'),
 (6308, 'Selim', 'Laniado', 'Shalom', '', '', '1925-11-01', '14 Heshvan 5686', ''),
]

# Notes on rows that may connect to people on this site. All are possibilities, not findings.
BRIT_NOTES = {
    151: "The branch name <em>Malkishuva</em> written as part of the surname, its first use in the register. See <a href=\"rabbis/shulchan-hamelech.html\">the Malchi Shuvah branch</a>.",
    152: "Same day as the brit above. Chacham Dovid Zion's father was Refael Shlomo son of Eliyahu; this could be him, but the family history puts his younger brother Yitzchak's birth around 1869, so the match is uncertain.",
    2555: "A son of Shlomo son of Eliyahu. If this Shlomo is Refael Shlomo, Chacham Dovid Zion's father, this is an older brother named, as Aleppo custom had it, after his grandfather Eliyahu. Not confirmed.",
    2868: "Same parents as Eliyahu, 1892. Possibly another older brother of Chacham Dovid Zion. Not confirmed.",
    4504: "A Rafael of the Malchi Shuvah branch. Chacham Dovid Zion's father, Refael Shlomo (d. 1932), was of this branch; this and the next two Malkishuva rows may be his younger sons. Not confirmed.",
    5091: "See Abraham Malkishuva, 1912.",
    6080: "See Abraham Malkishuva, 1912.",
    5828: "The father and grandfather are given as Shaul and Kamal. Hacham Yitzchak's son Avraham Kamel, who stayed in Aleppo, had a son Yitzhak; this may be him, with the names out of order. Not confirmed.",
    6083: "Father Kamal. Very likely a son of Avraham Kamel, son of <a href=\"rabbis/yitzchak-vayizra-yitzchak.html\">Hacham Yitzchak</a>, whose son Shlomo is on the family tree. A second Shlomo was born to Kamel in 1929 (see above), which usually means the first died young; the register does not say.",
}

# ---------------------------------------------------------------- weddings
# Aleppo Marriage Database (SephardicGen): every record whose groom's father is a Laniado.
# Source codes: B = National Library of Israel and Benayahu Library registers 43737–43739;
# J = Marriage records in Jerusalem (copy in Rabbi Efraim Laniado's collection).
# date, Hebrew date, groom's father, groom, bride, bride's father, witnesses, source, note
WEDDINGS = [
    ("11 Mar 1849", "17 Adar 5609", "Shmuel Laniado", "Mordekhai", "", "", "", "B", ""),
    ("30 Mar 1849", "7 Nisan 5609", "Moshe Laniado", "Haim", "Esther", "Ezra Laniado", "", "B", "A marriage within the family."),
    ("27 Mar 1850", "14 Nisan 5610", "Shlomo Laniado", "Yitzhak", "Rachel", "Mordekhai Ancona", "", "B", ""),
    ("11 Mar 1856", "4 Adar II 5616", "Abraham Laniado", "Shmuel", "Sara", "Abraham Mehana Halevi", "Hakham Y. Antebi; Hakham A. Laniado", "B", ""),
    ("28 May 1856", "23 Iyar 5616", "Rafael Laniado Chira", "Yeshua", "Manya", "Yitzhak Shomer", "Hakham Yitzhak Shrem; Hakham Shaul Dahab", "B", ""),
    ("20 Aug 1856", "19 Av 5616", "Abraham Laniado", "Shlomo", "Sitty", "Yitzhak Jemal", "Hakham Yitzhak Dayan; Hakham Yishaya Dayan", "B", ""),
    ("7 Oct 1856", "8 Tishrei 5617", "Ezra Laniado", "Obadia", "Mazal", "Rabbi Aharon Silvera", "", "B", ""),
    ("27 Mar 1857", "2 Nisan 5617", "Rafael Laniado", "Shlomo", "Leah", "Eliyahu Laniado", "Hakham David Kassin", "B", "A marriage within the family."),
    ("19 Mar 1858", "4 Nisan 5618", "Rafael Laniado", "Moshe", "Rachel", "Shlomo Sasson", "Hakham David Kassin; Hakham Avraham Laniado", "B", ""),
    ("27 May 1858", "14 Sivan 5618", "Shlomo Laniado", "Yehuda", "Salha", "Mordekhai Ashkenazi", "Rabbi Mordekhai Labaton; Hakham Moshe Cohen", "B", ""),
    ("12 Apr 1859", "8 Nisan 5619", "Ezra Laniado", "Shlomo", "Marhaba", "Aharon S.T. Sutton", "Hakham Ezra Khasky; Hakham Yitzhak Dayan", "B", ""),
    ("3 Aug 1860", "15 Av 5620", "Yitzhak Laniado", "Yehuda", "Garaz", "Eliyahu Shaul", "Hakham A. Dayan", "B", ""),
    ("28 Sep 1860", "12 Tishrei 5621", "Shlomo Laniado", "Yitzhak", "Salha", "Rabbi Kollel Abraham Dayan", "Hakham Sh. Mizrahi", "B", ""),
    ("5 Nov 1862", "12 Heshvan 5623", "Rabbi Haim Laniado", "Ezra", "Rachel", "Nisim Mizrahi", "Hakham A. Dayan", "B", ""),
    ("9 Oct 1864", "9 Tishrei 5625", "Abraham Laniado", "Yosef", "Bannol", "Shaul Aboud", "Hakham A. Dayan; Hakham Yehoshua", "B", ""),
    ("14 Dec 1864", "15 Kislev 5625", "Rafael Laniado", "Yeshua", "Mazal", "Haim Laniado Shomer", "Hakham A. Dayan", "B", "A marriage within the family."),
    ("21 Mar 1865", "23 Adar 5625", "Yitzhak Laniado", "Nisim", "Hanum", "Abraham Mizrahi", "Hakham Ezra Khasky; Hakham David Kassin", "B", ""),
    ("10 Apr 1865", "14 Nisan 5625", "Shmuel Laniado", "Yosef", "Garaz", "Eliyahu Sasson", "", "B", ""),
    ("24 Nov 1865", "6 Kislev 5626", "Yosef Laniado Gero", "Abraham", "Sara", "Aharon Sutton", "Hakham Yitzhak Sutton; Hakham Yosef Labaton (?)", "B", ""),
    ("2 Jan 1866", "15 Tevet 5626", "Rabbi (Abraham) Laniado", "Hakham Muvhak Rabbi Meir", "Dina", "Shlomo Harari Raful", "Hakham Yitzhak Dayan; Hakham Mordekhai Abadi", "B",
     "The register notes that the bride was from Antioch. This is <a href=\"rabbis/meir-hasofer.html\">Rabbi Meir HaSofer</a>, who wrote the family's genealogy in 1902: the book gives the same day, 15 Teves 5626, and the same bride."),
    ("21 Sep 1868", "5 Tishrei 5629", "Abraham Laniado", "Eliyahu", "Regina", "Yosef Harari Hakatuv", "Hakham Y. Dayan", "B", ""),
    ("18 Mar 1874", "29 Adar 5634", "Rabbi Gabriel Laniado", "Yehuda", "Sara", "Yeshaya Salem", "", "B", ""),
    ("10 Aug 1877", "1 Elul 5637", "Abraham Laniado", "Moshe", "Sara", "Moshe Hefetz", "Hakham Yedidia Dayan; Hakham Ezra Halek", "B", "The bride's father had died."),
    ("17 Jan 1894", "10 Shvat 5654", "Laniado", "Shabetai", "Simcha", "Abraham Laham", "", "B", ""),
    ("1894", "5654", "Hakham Meir Laniado", "Shlomo", "", "Abraham Abadi", "", "B",
     "The database's editors identify the groom as <a href=\"rabbis/refael-shlomo-porat-yosef.html\">Rabbi Refael Shlomo</a>, son of Rabbi Meir, later first head of Porat Yosef. The book says he married Zinbul, daughter of Rabbi Avraham Abadi; this gives the year."),
    ("12 Apr 1894", "6 Nisan 5654", "Yitzhak Laniado Gero", "Shaul", "", "Ezra Yosef Sutton Dabah", "", "B", ""),
    ("2 Oct 1925", "14 Tishrei 5686", "Rabbi Shlomo Laniado Malki-Shuva", "David", "Mazal", "Selim Zveideh", "", "J",
     "<a href=\"rabbis/dovid-zion.html\">Chacham Dovid Zion</a>, in Jerusalem. The book says only that he married Mazal of the Zevidyah family in 1925; the record gives the day (perhaps 16 Tishrei) and her father's name."),
    ("20 Oct 1933", "30 Tishrei 5694", "Rafael Shlomo Laniado", "Meir", "", "", "", "J",
     "In Jerusalem. Very likely <a href=\"rabbis/meir-and-avraham.html\">Meir</a>, son of Rabbi Refael Shlomo of Porat Yosef. The bride is not named in the database."),
]
# Two undated records (an engagement contract with a penalty clause, Moshe Laniado Katiya's son Yitzhak
# and Sara daughter of Eliyahu Mizrahi; and Abraham Laniado's son Shmuel and Belor daughter of Abraham
# Mehana) are left out of the table because the register gives no year.

# ---------------------------------------------------------------- Beirut
# Beirut Jewish Cemetery tombstone index (Nagi Georges Zeidan, on SephardicGen): every Laniado grave.
# year, Hebrew year, name, father, husband, note
BEIRUT = [
    ("1893", "5653", "Selim", "", "", "The index notes that his eldest son was called Edouard."),
    ("1896", "5656", "(name not legible)", "", "", ""),
    ("1899", "5659", "Bolissa", "", "Elyahou", ""),
    ("1909", "5669", "Ezra", "", "", ""),
    ("1914", "5674", "Esther", "", "", ""),
    ("1919", "5679", "Abraham", "", "", ""),
    ("1927", "5687", "Sara", "", "", ""),
    ("1930", "5690", "Isaac", "", "", ""),
    ("1938", "5698", "Saad", "Isaac", "", ""),
    ("27 Jul 1950", "13 Av 5710", "Garaz", "Abraham", "", ""),
    ("", "", "Bolissa", "Abraham", "", "Year not legible."),
    ("", "", "Selim", "", "", "Year not legible."),
    ("", "", "Yehouda", "", "", "Year not legible."),
]


# ---------------------------------------------------------------- tables
def brit_rows():
    out = []
    for rec, given, surname, father, ftitle, gfather, date, heb_date, remarks in BRITOT:
        fam = E(father) if father else "<span class=\"entry\">not given</span>"
        if ftitle:
            fam = f"{E(ftitle)} {fam}"
        if gfather:
            fam += f'<span class="entry">grandfather {E(gfather)}</span>'
        name = E(given)
        if surname != "Laniado":
            name += f'<span class="entry">written “{E(surname)}”</span>'
        note = E(remarks) if remarks else ""
        if rec in BRIT_NOTES:
            note = (note + " " if note else "") + BRIT_NOTES[rec]
        out.append(
            f'      <tr id="brit-{rec}" data-s-k="Record" data-s-t="{E(given)} son of {E(father or "?")} Laniado" '
            f'data-s-d="Brit in Aleppo, {gdate(date)}" data-s-u="archives.html#brit-{rec}">'
            f'<td>{name}</td><td>{fam}</td><td class="num">{gdate(date)}<span class="entry">{E(heb_date)}</span></td>'
            f'<td>{note}<span class="entry">Record {rec}</span></td></tr>')
    return "\n".join(out)


def wedding_rows():
    out = []
    for i, (date, heb_date, gfather, groom, bride, bfather, wit, src, note) in enumerate(WEDDINGS):
        bride_cell = E(bride) if bride else "<span class=\"entry\">not named</span>"
        if bfather:
            bride_cell += f'<span class="entry">daughter of {E(bfather)}</span>'
        extra = note
        if wit:
            extra += f'<span class="entry">Witnesses: {E(wit)}</span>'
        place = "Jerusalem" if src == "J" else "Aleppo"
        extra += f'<span class="entry">{"Jerusalem marriage records" if src == "J" else "Aleppo register, NLI and Benayahu Library"}</span>'
        out.append(
            f'      <tr id="wed-{i}" data-s-k="Record" data-s-t="{E(groom)} son of {E(gfather)}" '
            f'data-s-d="Wedding, {place}, {E(date)}" data-s-u="archives.html#wed-{i}">'
            f'<td class="num">{E(date)}<span class="entry">{E(heb_date)}</span></td>'
            f'<td>{E(groom)}<span class="entry">son of {E(gfather)}</span></td><td>{bride_cell}</td><td>{extra}</td></tr>')
    return "\n".join(out)


def beirut_rows():
    out = []
    for i, (year, heb_year, name, father, husband, note) in enumerate(BEIRUT):
        who = E(name)
        if father:
            who += f'<span class="entry">child of {E(father)}</span>'
        if husband:
            who += f'<span class="entry">wife of {E(husband)}</span>'
        out.append(
            f'      <tr id="beirut-{i}" data-s-k="Record" data-s-t="{E(name)} Laniado" data-s-d="Grave in Beirut{", " + E(year) if year else ""}" '
            f'data-s-u="archives.html#beirut-{i}"><td>{who}</td>'
            f'<td class="num">{E(year) or "—"}<span class="entry">{E(heb_year)}</span></td><td>{note}</td></tr>')
    return "\n".join(out)


def table(cols, rows, cls=""):
    head = "".join(f'<th scope="col">{c}</th>' for c in cols)
    return f'''  <div class="table-scroll">
  <table class="data-table{cls}">
    <thead><tr>{head}</tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>'''


body = f"""
  <p class="crumbs"><a href="index.html">Home</a> / From the archives</p>

  <h1 class="page-title">From the archives</h1>
  <p class="page-he" lang="he">מן הארכיונים<span class="tr" lang="en">Min haarchiyonim, from the archives</span></p>
  <div class="lede-block">
    <p>
      The rest of this site follows the family's books. This page adds what other kinds of record
      say: the circumcision book kept by two mohalim of Aleppo, the city's marriage registers, a
      cemetery in Beirut, a census of Alexandria, a business directory of Egypt, and the work of
      historians. None of these was written about the family, and most give only a name, a father
      and a date. Together they add more than a hundred Laniados the books do not name, and fix
      the day of three weddings the books give only by year.
    </p>
    <p>
      Where a record seems to be someone already on this site, the note says how sure that is.
      Names are spelled as each database spells them. Births after 1925 are left out, because some
      of those children may still be living.
    </p>
  </div>

  <h2 class="section-title" id="confirmed">What the registers confirm</h2>
  <ul>
    <li><strong>Rabbi Meir HaSofer's wedding.</strong> The Aleppo register records the marriage of
      Rabbi Meir, son of Rabbi Avraham, to Dina, daughter of Shlomo Harari Raful, on Tuesday
      15 Tevet 5626, <strong>2 January 1866</strong>. It adds what the book does not: the bride came
      from Antioch. <a href="rabbis/meir-hasofer.html">Meir HaSofer</a></li>
    <li><strong>Rabbi Refael Shlomo of Porat Yosef's wedding,</strong> to a daughter of Abraham Abadi,
      in <strong>5654 (1893–94)</strong>. <a href="rabbis/refael-shlomo-porat-yosef.html">Refael Shlomo</a></li>
    <li><strong>Chacham Dovid Zion's wedding,</strong> in Jerusalem on 14 Tishrei 5686,
      <strong>2 October 1925</strong> (the record says perhaps 16 Tishrei), to Mazal, daughter of
      Selim Zveideh. His father is written “Rabbi Shlomo Laniado Malki-Shuva.”
      <a href="rabbis/dovid-zion.html">Dovid Zion</a></li>
    <li><strong>The sons of Avraham Kamel,</strong> who printed his father Hacham Yitzchak's
      <em>Vayizra Yitzchak</em> in Aleppo. The circumcision book records sons of a Kamal or Kamel
      Laniado: Shlomo, 29 July 1924, and Shlomo Rafael Shimon, <strong>9 September 1929</strong>. The
      second is very likely the Shlomo Refael Shimon of the <a href="records.html">records</a>, the
      bridegroom of eighteen who died at his wedding in Tel Aviv in 1947.</li>
    <li><strong>Malchi Shuvah as a surname.</strong> The registers write the branch's name as part of
      the family name, as “Malkishuva Laniado” or “Laniado Malki Shuva,” from 1871 to the 1940s.
      <a href="rabbis/shulchan-hamelech.html">The Malchi Shuvah branch</a></li>
  </ul>

  <h2 class="section-title" id="births">Births in Aleppo, 1870–1925</h2>
  <p>
    Ottoman Aleppo kept no birth records. What survives is the book of two mohalim, Rabbi Yeshayah
    Dayan (1833–1903) and his son Rabbi Yitzhak Dayan (1878–1964), who wrote down each brit milah
    they performed: 7,549 in all, from 1868 to 1945, in the Rashi script of Aleppo. The World Center
    for Aleppan Jewry put it into modern Hebrew, and Sarina Roffé published it in English. It holds
    101 Laniado entries. The 83 up to 1925 are below. Most are given by their own name and their
    father's; where a third name appears, it is usually the grandfather's.
  </p>
{table(("Child", "Father", "Brit", "Notes"), brit_rows())}
  <p class="note">Some rows can be read more than one way: the database records a name as the
    register writes it and does not guess. The other mohalim of Aleppo kept their own books, so a
    child missing here, such as Chacham Dovid Zion himself (born 1899), was not necessarily born
    elsewhere.</p>

  <h2 class="section-title" id="weddings">Weddings, 1849–1933</h2>
  <p>
    Three marriage registers of the Aleppo community, now in the National Library of Israel and the
    library of Professor Meir Benayahu, and a list of Jerusalem marriages, were also put into English
    by Sarina Roffé. These are the 28 dated weddings of Laniado grooms. The brides' families are the
    families of Aleppo: Abadi, Harari, Sutton, Sasson, Mizrahi, Dayan. Three times a Laniado married a
    Laniado. A Hakham Avraham Laniado signed as a witness in 1856 and in 1858; the register does not
    say which of the Avrahams of those years he was.
  </p>
{table(("Date", "Groom", "Bride", "Notes"), wedding_rows())}

  <h2 class="section-title" id="beirut">The Laniados of Beirut</h2>
  <p>
    The Jewish cemetery of Beirut opened in 1829. From 1975 to 1990 it lay on the front line of the
    civil war; it was mined and shelled, and never desecrated. In the 2000s Nagi Georges Zeidan read
    and indexed its 3,184 legible stones, checking them against the Lebanese civil registers. Thirteen
    are Laniados, buried between 1893 and 1950. Nothing on this site yet connects them to the rabbis
    of Aleppo.
  </p>
{table(("Name", "Died", "Notes"), beirut_rows())}

  <h2 class="section-title" id="egypt">In Egypt</h2>
  <p>
    The family's link to Egypt is old: Rabbi Levi, a son of Avraham HaMusmach, and then his son
    Shmuel were rabbis of Alexandria in the 17th century (see <a href="rabbis/shlomo-hazakein.html">Shlomo
    HaZaken</a>). Later records show Laniados there again.
  </p>
  <ul>
    <li><strong>1840.</strong> The census of the Jews of Alexandria made for Sir Moses Montefiore lists
      Moshe, Shlomo, Eliahou, Bekhora and Sol Laniado.</li>
    <li><strong>1934–35.</strong> The marriage authorizations of the Alexandria rabbinate, in the National
      Library of Israel, include Ezra, Joseph and Yvonne Zarifa Laniado.</li>
    <li><strong>1941.</strong> A directory of Egypt lists a firm, <em>Laniado Frères</em>, and about a
      dozen Laniados, among them Elie, Ezra, Jacob, Jacques, Joseph, Raphael and Selim.</li>
  </ul>
  <p>Whether these families descend from the Alexandria rabbis or came later from Aleppo is not known.</p>

  <h2 class="section-title" id="historians">What historians add</h2>
  <h3 class="sub-title" id="shabbtai-tzvi">Shlomo HaZaken and Shabbtai Tzvi</h3>
  <p>
    The family remembers that Rabbi Shlomo HaZaken believed in Shabbtai Tzvi at first and then turned
    away from him early. Historians tell it differently. Gershom Scholem found that Rabbi Shlomo, son of
    Avraham, met Shabbtai Tzvi when he passed through Aleppo in 1665 and heard from him many details of
    his life. With Rabbi Nathan (or Nissim) son of Mordechai, he wrote letters that spread the news of
    the messiah: one to the Jews of Ancona, and one to Kurdistan dated 1669, three years after Shabbtai
    Tzvi had converted to Islam. His name appears in the list of “kings” Shabbtai Tzvi appointed in
    Smyrna. The letters are among the sources for Shabbtai Tzvi's life. He went on serving as a rabbi in
    Aleppo, which Abraham David, writing in the <em>Encyclopaedia Judaica</em>, takes as a sign of how
    far the movement reached there. The family's version is on
    <a href="rabbis/shlomo-hazakein.html">Shlomo HaZaken's page</a>.
  </p>
  <h3 class="sub-title" id="damascus-widow">The widow of Yosef Laniado</h3>
  <p>
    Rabbi Yosef Chayim Laniado died under torture in the Damascus blood libel of 1840 (see the
    <a href="records.html">records</a>). The women of the accused were also brought before the
    investigators. According to an account published by the National Library of Israel, his widow
    testified that the French consul demanded favours of a sexual kind as a bribe; the daughter of
    David Harari, another of the accused, said the same.
  </p>
  <h3 class="sub-title" id="hospital-donors">The hospital's donors came from Aleppo</h3>
  <p>
    The <a href="hospital.html">hospital page</a> says the family link of Alphonse and Yaakov Avraham
    Laniado is not known. Laniado Hospital's own history says the brothers were from Aleppo and moved
    to Switzerland at some point in their lives, where they managed the family bank, and that their
    wills left their estate to a hospital in Israel to be called Laniado. The sources disagree on the
    dates: the hospital says it opened in 1976, the site says 1975, and Wikipedia puts the first major
    gift in 1963.
  </p>

  <h2 class="section-title" id="next">Where to look next</h2>
  <p>These sources exist and are open, but were not searched for this page.</p>
  <ul>
    <li><strong>The Ottoman population registers of Palestine, 1876–1917,</strong> held by the Israel State
      Archives and searchable on FamilySearch, which list Jerusalem's households before 1917, among
      them perhaps Hacham Yitzchak's and Rabbi Meir's.</li>
    <li><strong>Mexican civil and immigration records,</strong> some of them on FamilySearch, for Jacobo
      Laniado and Maria Azrak and the names of their children.</li>
    <li><strong>The Aleppo cemetery register, 1916–1957,</strong> brought to Israel by Rabbi Shaul Mazrab and
      searchable at the World Center for the Heritage of Aleppo Jewry.</li>
    <li><strong>The Jewish press:</strong> the National Library of Israel's historical newspapers, above
      all the Sephardi papers of Jerusalem before 1917.</li>
    <li><strong>Moshe David Gaon's <em>Oriental Jews in Eretz Israel</em></strong> (Jerusalem, 1938), whose
      second volume has 27 entries for Laniados.</li>
    <li><strong>Montefiore's census of 1839,</strong> which lists a Mazal Laniado in the Land of Israel.</li>
  </ul>

  <div class="source-note">
    <strong>Sources.</strong> Births: Aleppo Britot Milah Database, 1868–1945, prepared by Sarina Roffé
    (SephardicGen). Weddings: Aleppo Marriage Database, by Sarina Roffé (SephardicGen), from registers
    43737–43739 of the National Library of Israel and the Benayahu Library and from Jerusalem marriage
    records. Beirut: Beirut Jewish Cemetery tombstone index, by Nagi Georges Zeidan (SephardicGen).
    Egypt: the Montefiore 1840 Alexandria census, the Alexandria marriage authorizations of 1934–35
    and the Egypt directory of 1941, as indexed in SephardicGen's Consolidated Index of Sephardic
    Surnames. Shabbtai Tzvi: Abraham David, “Laniado, Solomon ben Abraham,” <em>Encyclopaedia
    Judaica</em>, citing G. Scholem in <em>Zion</em> 7 and <em>Kiryat Sefer</em> 33, and M. Benayahu in
    <em>Kiryat Sefer</em> 35. Damascus: “The Bravery of the Women of the Damascus Affair,” National
    Library of Israel blog. Hospital: Laniado Hospital, “Our history.” All searched in December 2026.
  </div>
"""

page("archives.html", "From the archives — The Laniado Family",
     "Laniados in the registers of Aleppo, Jerusalem, Beirut and Alexandria: 83 births, 28 weddings and 13 graves the family's books do not record.",
     "archives", body,
     "Compiled in December 2026 from public genealogy databases and historians' work. Corrections are welcome.",
     main_class="wide")
