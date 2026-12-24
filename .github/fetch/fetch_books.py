"""One-off: find the family's large sefarim on HebrewBooks.org by exact file size (matching Jaime's
Drive copies) and save them in assets/books/. Prints what it tried."""
import os, re, sys, time, urllib.request, urllib.parse
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
BOOKS = {  # slug: (exact bytes of Jaime's copy, search terms)
    "kli-yakar": (131558135, ["כלי יקר לאנייאדו", "כלי יקר לניאדו", "כלי יקר"]),
    "kli-chemda": (90275514, ["כלי חמדה לאנייאדו", "כלי חמדה לניאדו", "כלי חמדה"]),
    "kli-paz": (61399998, ["כלי פז לאנייאדו", "כלי פז לניאדו", "כלי פז"]),
    "hamaalot-lishlomo": (40344358, ["המעלות לשלמה", "מעלות לשלמה"]),
    "teruat-melech": (12829686, ["תרועת מלך", "תהלים תרועת מלך"]),
    "magen-avraham": (11546165, ["מגן אברהם לאנייאדו", "מגן אברהם לניאדו"]),
    "degel-machaneh-efraim": (11245618, ["דגל מחנה אפרים לאניאדו", "דגל מחנה אפרים לאנייאדו", "דגל מחנה אפרים"]),
}
OUT = "assets/books"
def get(url, method="GET"):
    req = urllib.request.Request(url, headers=UA, method=method)
    return urllib.request.urlopen(req, timeout=120)
def search(term):
    ids = []
    for pat in ("https://hebrewbooks.org/home.aspx?search={q}", "https://www.hebrewbooks.org/home.aspx?stitle={q}",
                "https://hebrewbooks.org/home.aspx?sdesc={q}"):
        url = pat.format(q=urllib.parse.quote(term))
        try:
            with get(url) as r:
                html = r.read().decode("utf-8", "replace")
        except Exception as e:
            print(f"   search {url}: {e}"); continue
        found = re.findall(r'href="(?:https?://(?:www\.)?hebrewbooks\.org)?/(\d{2,6})"', html)
        found += re.findall(r'req=(\d{2,6})', html)
        print(f"   search {url}: {len(html)} bytes, ids {sorted(set(found))[:30]}")
        if not found:
            print("   page start:", re.sub(r"\s+", " ", html[:600]))
        ids += found
    return list(dict.fromkeys(ids))
def size_of(i):
    url = f"https://download.hebrewbooks.org/downloadhandler.ashx?req={i}"
    try:
        with get(url, "HEAD") as r:
            n = r.headers.get("Content-Length")
            return url, int(n) if n else None
    except Exception as e:
        return url, f"error {e}"
os.makedirs(OUT, exist_ok=True)
found = {}
for slug, (want, terms) in BOOKS.items():
    print(f"== {slug} wants {want} bytes")
    tried = set()
    for t in terms:
        for i in search(t):
            if i in tried or len(tried) > 60: continue
            tried.add(i)
            url, n = size_of(i)
            print(f"   id {i}: {n}")
            if n == want:
                print(f"   MATCH {slug} = HebrewBooks {i}")
                path = os.path.join(OUT, slug + ".pdf")
                with get(url) as r, open(path, "wb") as fh:
                    while True:
                        b = r.read(1 << 20)
                        if not b: break
                        fh.write(b)
                got = os.path.getsize(path)
                head = open(path, "rb").read(5)
                if got != want or head != b"%PDF-":
                    print(f"   bad download ({got} bytes, starts {head!r}); removed"); os.remove(path)
                else:
                    found[slug] = i
                break
            time.sleep(0.5)
        if slug in found: break
print("FOUND", found)
missing = [s for s in BOOKS if s not in found]
print("MISSING", missing)
