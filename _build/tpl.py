"""Shared page template for the Laniado family site (build helper, not part of the site)."""
import os, re, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@300..600'
         '&family=Instrument+Sans:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,300..600;'
         '1,6..72,300..500&display=swap" rel="stylesheet">')

# href, label, key, hebrew, description, preview image, in the header nav
NAV = [
    ("index.html", "Home", "home", "בית", "The journey, the twelve generations, and where to begin", "family-tree-manuscript.png", False),
    ("rabbis/index.html", "The rabbis", "rabbis", "רבני המשפחה", "Chief rabbis of Aleppo, the Jerusalem line, and the branches", "degel-machaneh-efraim.jpg", True),
    ("family-tree.html", "Family tree", "tree", "אילן יוחסין", "Ninety people across thirteen generations, to explore", "family-tree-manuscript.png", True),
    ("anecdotes.html", "Anecdotes", "anecdotes", "מעשיות", "Nineteen stories, from a barrel of gold to Hebron in 1929", "yitzchak-1914.jpg", True),
    ("family-stories.html", "Family stories", "stories", "סיפורי המשפחה", "Modern anecdotes from family memory, told by the relatives who lived them", "", True),
    ("sifrei-kodesh.html", "Sifrei Kodesh", "sifrei", "ספרי קודש", "The family's books, Venice 1595 to Jerusalem 1933", "keli-yakar-1603.jpg", True),
    ("places.html", "Places", "places", "מקומות", "Aleppo, Tzefat, Venice, Jerusalem, Hebron and the Americas", "great-synagogue-aleppo.jpg", True),
    ("diaspora.html", "Diaspora", "diaspora", "תפוצות", "Where the family settled in the 20th century", "yitzchak-family.jpg", True),
    ("family-archive.html", "The family archive", "archive", "ארכיון המשפחה", "Books, albums, letters and papers the family has sent, in full", "", True),
    ("hospital.html", "Laniado Hospital", "hospital", "בית החולים לניאדו", "The hospital in Netanya and the Laniados who funded it", "", False),
    ("records.html", "Records", "records", "רשומות", "Nineteen more Laniados, known from their gravestones", "nekudos-hakesef.jpg", False),
    ("archives.html", "From the archives", "archives", "מן הארכיונים", "Births, weddings and graves of Laniados in the community registers", "", False),
    ("contribute.html", "Help build the tree", "contribute", "הוסיפו ענף", "Correct a date, share a memory, or add your family's line", "", False),
    ("names.html", "Name index", "names", "מפתח שמות", "Every person on the site, A to Z, as in the book's index", "vayizra-yitzchak.jpg", False),
    ("sources.html", "Sources", "sources", "מקורות", "What the site is built from, and what is still missing", "shulchan-hamelech.jpg", False),
]
PREVIEW_CAP = {
    "family-tree-manuscript.png": "The family's chart, from LaKedoshim Asher BaAretz",
    "degel-machaneh-efraim.jpg": "Degel Machaneh Efraim, Jerusalem 1901–02",
    "yitzchak-1914.jpg": "Hacham Yitzchak Laniado, 1914",
    "keli-yakar-1603.jpg": "Keli Yakar, Venice 1603",
    "great-synagogue-aleppo.jpg": "The Great Synagogue of Aleppo. Photo: Govorkov, CC BY 2.0",
    "yitzchak-family.jpg": "Hacham Yitzchak's family, about 1914",
    "nekudos-hakesef.jpg": "Nekudos HaKesef, Venice 1618–19",
    "shulchan-hamelech.jpg": "Shulchan HaMelech, Aleppo 1922–23",
    "vayizra-yitzchak.jpg": "Vayizra Yitzchak, Aleppo 1927–28",
}

HEB_GEN = {1: "א׳", 2: "ב׳", 3: "ג׳", 4: "ד׳", 5: "ה׳", 6: "ו׳", 7: "ז׳", 8: "ח׳",
           9: "ט׳", 10: "י׳", 11: "י״א", 12: "י״ב"}
HEB_LETTERS = ["א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט", "י", "יא", "יב", "יג", "יד", "טו", "טז", "יז", "יח", "יט", "כ"]

SEARCH_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
               'stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg>')

FLEURON = ('<svg class="fleuron" viewBox="0 0 72 18" aria-hidden="true"><path d="M2 9h22M48 9h22" stroke="currentColor" '
           'stroke-width="1"/><path d="M36 2c3 3 6 5 10 7-4 2-7 4-10 7-3-3-6-5-10-7 4-2 7-4 10-7z" fill="none" '
           'stroke="currentColor" stroke-width="1.1"/><circle cx="36" cy="9" r="1.6" fill="currentColor"/></svg>')


def heb(text):
    """[[...]] marks Hebrew; wrap it in an isolated, lang-tagged span."""
    return re.sub(r"\[\[(.+?)\]\]", r'<span class="heb" lang="he">\1</span>', text)


def gershayim(n):
    s = HEB_LETTERS[n - 1]
    return s + "׳" if len(s) == 1 else s[0] + "״" + s[1:]


def nav_html(prefix, active):
    rows = []
    for href, label, key, *_rest in NAV:
        if not _rest[-1]:
            continue
        cur = ' class="active" aria-current="page"' if key == active else ""
        short = {"rabbis": "Rabbis", "archive": "Archive", "stories": "Stories"}.get(key, label)
        rows.append(f'      <a href="{prefix}{href}"{cur}>{short}</a>')
    return "\n".join(rows)


def index_html(prefix, active):
    lis, imgs, seen = [], [], set()
    for i, (href, label, key, he, desc, img, _p) in enumerate(NAV):
        cur = ' class="active" aria-current="page"' if key == active else ""
        cap = PREVIEW_CAP.get(img, "")
        lis.append(f'      <li style="--i:{i}"><a href="{prefix}{href}"{cur} data-img="{img}" data-cap="{cap}">'
                   f'<span class="si-num" lang="he">{gershayim(i + 1)}</span>'
                   f'<span><span class="si-title">{label}</span><span class="si-desc">{desc}</span></span>'
                   f'<span class="si-he" lang="he" dir="rtl">{he}</span></a></li>')
        if img and img not in seen:
            seen.add(img)
            imgs.append(f'<img src="{prefix}assets/images/{img}" data-key="{img}" alt="" loading="lazy" decoding="async"'
                        f'{" class=on" if not imgs else ""}>')
    return f"""<div class="site-index" id="site-index" aria-label="Site index">
  <div class="si-inner">
    <ol class="si-list">
{chr(10).join(lis)}
    </ol>
    <figure class="si-preview" aria-hidden="true">{''.join(imgs)}<figcaption>{PREVIEW_CAP["family-tree-manuscript.png"]}</figcaption></figure>
  </div>
</div>"""


def footer_html(prefix, text):
    items = "\n".join(f'      <li><a href="{prefix}{href}">{label}<span class="he" lang="he">{he}</span></a></li>'
                      for href, label, key, he, *_ in NAV)
    return f"""<footer class="site-footer">
  <div class="f-inner">
    <div class="f-brand">
      <span class="mark" lang="he" aria-hidden="true">ל</span>
      <p>{heb(text)}</p>
    </div>
    <ul class="f-map">
{items}
    </ul>
  </div>
  <div class="f-end">
    <span class="tam" lang="he">תם ונשלם<em>Tam venishlam: “finished and complete,” as a sefer ends</em></span>
    <span>Press <kbd>/</kbd> to search the site · <a href="{prefix}contribute.html">Corrections and memories from the family are welcome</a></span>
  </div>
  <p class="f-credit">
    <span>Designed and built by <a href="https://www.linkedin.com/in/jaimelan/" rel="noopener" target="_blank">Jaime Laniado Cohen</a>, from family documents, family memories and the Sifrei Kodesh.</span>
    <span>Maintained by Avi and Jaime Laniado · <button type="button" class="f-contact" data-contact>Contact us</button></span>
  </p>
  <dialog class="contact-box" aria-labelledby="cb-title">
    <form class="cb-form" novalidate>
      <h2 id="cb-title">Contact us</h2>
      <p class="cb-note">Your message goes to Avi and Jaime Laniado. Your email is used only to reply.</p>
      <label>Name<input name="name" autocomplete="name" required maxlength="200"></label>
      <label>Email<input name="email" type="email" autocomplete="email" required maxlength="254"></label>
      <label>Comments<textarea name="message" rows="6" required maxlength="10000"></textarea></label>
      <input name="website" class="cb-hp" tabindex="-1" autocomplete="off" aria-hidden="true">
      <div class="cb-turnstile"></div>
      <p class="cb-status" role="status"></p>
      <div class="cb-actions">
        <button type="button" class="cb-cancel">Close</button>
        <button type="submit" class="cb-send">Send</button>
      </div>
    </form>
  </dialog>
</footer>"""


def _ids(html):
    seen = set()
    def add(m):
        tag, cls, inner = m.group(1), m.group(2), m.group(3)
        txt = re.sub(r"<[^>]+>", "", inner)
        sid = re.sub(r"[^a-z0-9]+", "-", txt.lower().replace("'", "").replace("’", "")).strip("-")[:48] or "s"
        while sid in seen:
            sid += "-2"
        seen.add(sid)
        return f'<{tag} class="{cls}" id="{sid}">{inner}</{tag}>'
    return re.sub(r'<(h2|h3) class="((?:section|sub)-title[^"]*)">(.+?)</\1>', add, html)


# A passage told only in the family document ("Copy of Laniado"), or told there differently from
# the books, is written as <aside class="tradition"> … </aside> (add data-v="differs" when the books
# tell it otherwise). The books stay in the main text; the tradition is kept beside them, labeled.
TRADITION_HEAD = {
    "": "Told in the family document. The books do not record it.",
    "differs": "As the family document tells it. The books tell it differently, as above.",
}


def _traditions(html):
    def head(m):
        v = m.group(1) or ""
        return (f'<aside class="tradition{" differs" if v else ""}" aria-label="Family tradition">'
                f'<p class="tr-k"><span class="tr-seal" lang="he" aria-hidden="true">מסורת</span>'
                f'<span class="tr-t">Family tradition<em>{TRADITION_HEAD[v]}</em></span></p>')
    return re.sub(r'<aside class="tradition"(?: data-v="(differs)")?>', head, html)


# Link previews (WhatsApp, iMessage, Slack, X, Facebook): every page carries the same
# 1200x630 share image, at an absolute address on the live domain.
SITE_URL = "https://laniadofamily.com/"
SHARE_IMAGE = SITE_URL + "assets/images/share/laniado-share.png"
SHARE_ALT = ("לניאדו, The Laniado family: a rag-paper title page with gilt compass roses, "
             "from 1492 and Castile to Aleppo, Jerusalem and the Americas")


def share_meta(path, title, desc):
    url = SITE_URL + ("" if path == "index.html" else path)
    t, d, a = (H.escape(H.unescape(x), quote=True) for x in (title, desc, SHARE_ALT))
    return f"""<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="The Laniado Family">
<meta property="og:locale" content="en_US">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="{SHARE_IMAGE}">
<meta property="og:image:secure_url" content="{SHARE_IMAGE}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{a}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{SHARE_IMAGE}">
<meta name="twitter:image:alt" content="{a}">"""


def page(path, title, desc, active, body, footer, main_class="", head_extra="", scripts=(),
         before_main="", progress=True, body_class=""):
    prefix = "../" if "/" in path else ""
    main_attr = f' class="{main_class}"' if main_class else ""
    script_tags = "".join(f'<script src="{prefix}{s}" defer></script>\n' for s in scripts)
    bc = f' class="{body_class}"' if body_class else ""
    html = f"""<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
{share_meta(path, title, desc)}
<meta name="theme-color" content="#f6f1e7">
<link rel="icon" href="{prefix}assets/images/mark.svg" type="image/svg+xml">
<script>document.documentElement.className = "js";</script>
{FONTS}
<link rel="stylesheet" href="{prefix}assets/css/style.css">
{head_extra}</head>
<body data-page="{active}" data-root="{prefix}"{bc}>
<a class="skip" href="#main">Skip to content</a>
{'<div class="progress" aria-hidden="true"><span></span></div>' if progress else ''}
<header class="site-header">
  <div class="inner">
    <a class="brand" href="{prefix}index.html"><span class="mark" lang="he" aria-hidden="true">ל</span><span class="en">The Laniado Family</span><span class="he" lang="he" dir="rtl">משפחת לניאדו</span></a>
    <nav class="main-nav" aria-label="Site">
{nav_html(prefix, active)}
    </nav>
    <div class="tools">
      <button class="search-btn" type="button" data-open-search aria-label="Search the site">{SEARCH_ICON}<span>Search</span><kbd>/</kbd></button>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-index"><span class="bars" aria-hidden="true"></span><span class="label">Index</span></button>
    </div>
  </div>
</header>
{index_html(prefix, active)}
{heb(before_main)}
<main id="main"{main_attr}>
{_traditions(_ids(heb(body).strip()))}
</main>

{footer_html(prefix, footer)}

<script src="{prefix}assets/js/search-index.js" defer></script>
<script src="{prefix}assets/js/site.js" defer></script>
<script src="{prefix}assets/js/inbox-config.js" defer></script>
<script src="{prefix}assets/js/contact.js" defer></script>
{script_tags}
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.join(ROOT, path)), exist_ok=True)
    with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", path)


def folio(gen=None, he=None, en=None):
    if gen:
        return f'<p class="folio">[[דור {HEB_GEN[gen]}]] · Generation {gen}</p>'
    return f'<p class="folio">[[{he}]] · {en}</p>'


# ---------------------------------------------------------------- bio pages
import family as FAM

SLUG_NODE = {}
for _n in FAM.NODES.values():
    if _n.get("link", "").startswith("rabbis/"):
        SLUG_NODE.setdefault(_n["link"][7:-5], _n["id"])
SLUG_NODE["shulchan-hamelech"] = "shulchan-hamelech"
SLUG_NODE["ovadyah"] = "ovadyah"
SLUG_NODE["shlomo-hazakein"] = "shlomo-hazaken"
SLUG_NODE["avraham-hadarshan"] = "avraham-hadarshan"
SLUG_NODE["sons-in-law"] = "avraham-magen"


def _gen_tag(n):
    g = n["row"] - 1
    return "Ancestor" if g < 1 else f"Generation {g}"


def _toc(body):
    """Give the profile's section headings ids and return them for the spine."""
    items, seen = [], set()
    def add(m):
        cls, inner = m.group(1), m.group(2)
        txt = re.sub(r"<[^>]+>", "", inner)
        sid = re.sub(r"[^a-z0-9]+", "-", txt.lower().replace("'", "").replace("’", "")).strip("-")[:40] or "s"
        while sid in seen:
            sid += "-2"
        seen.add(sid)
        items.append((sid, txt))
        return f'<h2 class="{cls}" id="{sid}">{inner}</h2>'
    body = re.sub(r'<h2 class="(sub-title[^"]*)">(.+?)</h2>', add, body)
    return body, items


def spine_html(slug, toc=()):
    nid = SLUG_NODE.get(slug)
    here = ""
    if len(toc) >= 3:
        here = ('<h2 style="margin-top:22px">On this page</h2><ol class="here">'
                + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc) + "</ol>")
    if not nid:
        return f'<aside class="spine" aria-label="On this page">{here}</aside>' if here else ""
    me = FAM.NODES[nid]
    chain = FAM.lineage(nid)
    rows = []
    for n in chain:
        cls = ["b-" + n["branch"]]
        if n.get("chief"):
            cls.append("chief")
        if n["id"] == nid:
            cls.append("me")
        if n.get("rel") == "in-law":
            cls.append("inlaw")
        name = n["en"] if n["en"] != "(daughter)" else "a daughter"
        label = f'{name}<span class="g">{_gen_tag(n)}{" · " + n["title"] if n.get("title") and n["id"] != nid else ""}</span>'
        if n.get("link") and n["id"] != nid:
            link = n["link"][7:]
            rows.append(f'<li class="{" ".join(cls)}"><a href="{link}">{label}</a></li>')
        else:
            rows.append(f'<li class="{" ".join(cls)}"><span class="n">{label}</span></li>')
    kids = []
    for c in me.get("children", [])[:16]:
        name = c["en"] if c["en"] != "(daughter)" else "a daughter"
        inner = f'{name}{"<span class=g>" + c["dates"] + "</span>" if c.get("dates") else ""}'
        cls = f'b-{c["branch"]}' + (" chief" if c.get("chief") else "")
        if c.get("link") and c["link"][7:-5] != slug:
            kids.append(f'<li class="{cls}"><a href="{c["link"][7:]}">{inner}</a></li>')
        else:
            kids.append(f'<li class="{cls}"><span class="n">{inner}</span></li>')
    more = len(me.get("children", [])) - 16
    kid_block = ""
    if kids:
        kid_block = (f'<h2 style="margin-top:22px">Children{" and sons-in-law" if any(c.get("rel") == "in-law" for c in me["children"]) else ""}</h2>'
                     f'<ol class="kids">{"".join(kids)}</ol>' + (f'<p class="g">and {more} more</p>' if more > 0 else ""))
    return f"""<aside class="spine b-{me['branch']}" aria-label="Line of descent">
    <h2>Line of descent from Spain</h2>
    <ol>{"".join(rows)}</ol>
    {kid_block}
    <a class="tree-link" href="../family-tree.html#{nid}">See in the family tree →</a>
    {here}
  </aside>"""


def bio(slug, title, folio_html, heb_name, en_name, dates_role, body, sources,
        prev=None, nxt=None, crumb="The rabbis"):
    nid = SLUG_NODE.get(slug)
    branch = FAM.NODES[nid]["branch"] if nid else "aleppo"
    succ = ['  <nav class="succession-nav" aria-label="Previous and next">']
    if prev:
        succ.append(f'    <a href="{prev[0]}">← Previous<span class="s-name">{prev[1]}</span></a>')
    if nxt:
        succ.append(f'    <a class="next" href="{nxt[0]}">Next →<span class="s-name">{nxt[1]}</span></a>')
    succ.append("  </nav>")
    chips = ""
    if nid:
        bl = FAM.BRANCHES[branch]["en"]
        chips = (f'<div class="chips"><a class="chip b-{branch}" href="../family-tree.html#{nid}"><i></i>{bl} · see in the tree</a>'
                 f'<a class="chip" href="index.html">All the rabbis</a>'
                 f'<a class="chip" href="../contribute.html?person={nid}#correct">Suggest a correction</a></div>')
    mems = FAM.MEMORIES.get(nid) or [] if nid else []
    if nid:
        quotes = "".join(
            f'<blockquote><p>{H.escape(m["text"])}</p><footer>{H.escape(m.get("by") or "A family member")}'
            f'{", " + H.escape(m["date"]) if m.get("date") else ""}</footer></blockquote>' for m in mems)
        body += (f'\n<h2 class="sub-title">Memories from the family</h2>\n<div class="memories">{quotes}</div>' if mems else "")
        told = FAM.NODES[nid].get("stories") or []
        body += ('\n<h2 class="sub-title">Family stories</h2>\n<ul class="story-links">'
                 + "".join(f'<li><a href="../{H.escape(t["u"])}">{H.escape(t["t"])}</a>'
                           f'{" · " + H.escape(t["r"]) if t.get("r") else ""}</li>' for t in told)
                 + '</ul>' if told else "")
        body += (f'\n<p class="note" style="margin-top:40px">Do you know something about {H.escape(FAM.NODES[nid]["en"])} that belongs here? '
                 f'<a href="../contribute.html?person={nid}#memory">Share a memory</a> or '
                 f'<a href="../contribute.html?person={nid}#correct">suggest a correction</a>.</p>')
    body, toc = _toc(heb(body))
    content = f"""
  <p class="crumbs"><a href="../index.html">Home</a> / <a href="index.html">{crumb}</a> / {title}</p>
  <div class="bio-layout">
  {spine_html(slug, toc)}
  <article class="bio-article">
  <div class="bio-header b-{branch}">
    {folio_html}
    <h1 class="heb-name" lang="he" dir="rtl">{heb_name}</h1>
    <div class="en-name">{en_name}</div>
    <div class="dates-role">{dates_role}</div>
    {chips}
  </div>
{body}
{chr(10).join(succ)}
  </article>
  </div>
"""
    page(f"rabbis/{slug}.html", f"{title} — The Laniado Family",
         f"{title}: life and works, from the Laniado family history.", "rabbis", content,
         f'Source: <em>Likutei HaMelitz</em>, {sources}. <a href="index.html">Back to the rabbis</a>',
         main_class="wide")
