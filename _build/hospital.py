import sys; sys.path.insert(0, sys.argv[1])
from tpl import page
body = """
  <p class="crumbs"><a href="index.html">Home</a> / Laniado Hospital</p>
  <h1 class="page-title">Laniado Hospital</h1>
  <p class="page-he" lang="he">בית החולים לניאדו<span class="tr" lang="en">Beit haCholim Laniado</span></p>
  <p class="folio">Netanya, Israel · Founded 1975</p>
  <div class="lede-block">
    <p>
      Not every Laniado story is about Aleppo, rabbinic succession, or the 16th century. One of the
      most visible living uses of the family name today belongs to a hospital in Netanya, Israel,
      and it reaches the family through a different route entirely: Swiss banking, not the rabbinate.
    </p>
  </div>

  <h2 class="section-title">A Rebbe's response to loss</h2>
  <p>
    Laniado Hospital was founded by the <strong>Klausenberger Rebbe</strong>, Rabbi Yekutiel Yehuda
    Halberstam. After losing his wife and eleven children in the Holocaust, he devoted the rest of
    his life to rebuilding: first a religious community in Israel, and then a hospital that would
    operate according to halacha, with kosher food as standard, no unnecessary desecration of Shabbat,
    and care extended to patients of every background.
  </p>

  <h2 class="section-title">The Laniado family's role</h2>
  <p>
    <strong>Alphonse and Yaakov Avraham Laniado</strong> were wealthy Swiss businessmen who managed
    a family bank in Switzerland. In <strong>1975</strong> they gave the Klausenberger Rebbe the
    hospital's first major donation, <strong>$300,000</strong> (roughly $1.7 million in 2024 terms).
    They later left a majority of their estate to the hospital in their wills, which tied their
    name to the institution that carries it today.
  </p>

  <h2 class="section-title">Opening day</h2>
  <p>
    The hospital opened to patients on <strong>15 June 1976</strong> and was dedicated on
    <strong>11 August 1976</strong>. Both dates come from a cable the US State Department sent to its
    embassy in Tel Aviv on 10 August 1976, asking it to attend the dedication on the President's behalf.
    The cable quotes a letter saying the hospital was built partly with American aid and served a city of
    80,000 and a region of 200,000 that had no hospital beds
    (<a href="https://archive.org/details/StateDeptcable1976-43803">cable 1976STATE198031</a>).
  </p>

  <div class="placeholder-note">
    The exact family relationship between Alphonse and Yaakov Avraham Laniado and the rabbinic line
    documented elsewhere on this site has not yet been established. If you can help trace the
    connection, see <a href="sources.html">Sources</a>.
  </div>
"""
page("hospital.html", "Laniado Hospital — The Laniado Family",
     "The story of Laniado Hospital in Netanya, founded by the Klausenberger Rebbe with the support of Alphonse and Yaakov Avraham Laniado.",
     "hospital", body,
     "Sourced from public accounts of the hospital's founding and the Laniado family's recorded donations.")
