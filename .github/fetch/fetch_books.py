"""One-off: find the family's large sefarim on HebrewBooks.org by exact file size (matching Jaime's
Drive copies) and save them in assets/books/. Prints what it tried."""
import os, re, sys, time, urllib.request, urllib.parse
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
BOOKS = {  # slug: (exact bytes of Jaime's copy, search terms)
    "kli-yakar": (131558135, ["כלי יקר"]),
    "kli-chemda": (90275514, ["כלי חמדה"]),
    "kli-paz": (61399998, ["כלי פז"]),
    "hamaalot-lishlomo": (40344358, ["המעלות לשלמה", "מעלות לשלמה"]),
    "teruat-melech": (12829686, ["תרועת מלך", "תהלים תרועת מלך"]),
    "magen-avraham": (11546165, ["מגן אברהם"]),
    "degel-machaneh-efraim": (11245618, ["דגל מחנה אפרים"]),
}
OUT = "assets/books"
def get(url, method="GET"):
    req = urllib.request.Request(url, headers=UA, method=method)
    return urllib.request.urlopen(req, timeout=120)
import http.cookiejar
_jar = http.cookiejar.CookieJar()
_op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_jar))
def _fetch(url, data=None):
    req = urllib.request.Request(url, data=data, headers=dict(UA, **({"Content-Type": "application/x-www-form-urlencoded"} if data else {})))
    with _op.open(req, timeout=120) as r:
        return r.read().decode("utf-8", "replace")
def search(term, author="לאניאדו"):
    ids = []
    for auth in (author, "לניאדו", ""):
        try:
            home = _fetch("https://hebrewbooks.org/home.aspx")
            form = dict(re.findall(r'<input type="hidden" name="([^"]+)" id="[^"]*" value="([^"]*)"', home))
            form.update({"ctl00$cpMstr$txtsefer": term, "ctl00$cpMstr$author": auth, "ctl00$cpMstr$btnSearch": "Search", "ctl00$cpMstr$hfNumRows": "200"})
            html = _fetch("https://hebrewbooks.org/home.aspx", urllib.parse.urlencode(form).encode())
        except Exception as e:
            print(f"   search {term!r}/{auth!r}: {e}"); continue
        found = re.findall(r'href="(?:https?://(?:www\.)?hebrewbooks\.org)?/?(\d{2,6})"', html) + re.findall(r'req=(\d{2,6})', html)
        found = [f for f in dict.fromkeys(found)]
        print(f"   search {term!r}/{auth!r}: {len(html)} bytes, ids {found[:40]}")
        if not found and auth == "" and not globals().get("_dumped"):
            globals()["_dumped"] = 1
            body = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S)
            print("   RESULT LINKS", sorted(set(re.findall(r'(?:href|onclick)="([^"]{0,160})"', body)))[:80])
            i = body.find(term); print("   AROUND", re.sub(r"\s+", " ", body[max(0, i-1500):i+1500]))
        ids += found
        if found: break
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

try:
    t = _fetch("https://hebrewbooks.org/virtmedia/TermsofUse111925_.html")
    t = re.sub(r"<style.*?</style>", "", t, flags=re.S)
    print("TERMS:", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))[:12000])
except Exception as e:
    print("TERMS ERR", e)
