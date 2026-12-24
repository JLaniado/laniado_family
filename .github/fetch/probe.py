import re, urllib.request, urllib.parse
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r:
        return r.status, r.read().decode("utf-8", "replace")
st, h = get("https://hebrewbooks.org/home.aspx?search=" + urllib.parse.quote("כלי יקר"))
print("STATUS", st)
for m in re.finditer(r'(ashx|asmx|\.aspx|search|req=)[^"\'\s<>]{0,120}', h):
    print("REF", h[max(0, m.start()-80):m.end()+40].replace("\n", " "))
for js in re.findall(r'src="([^"]+\.js[^"]*)"', h):
    print("JS", js)
for u in ["https://hebrewbooks.org/19776", "https://hebrewbooks.org/pdfpager.aspx?req=19776",
          "https://www.hebrewbooks.org/advanced.aspx", "https://hebrewbooks.org/ajax.ashx?req=19776"]:
    try:
        st, x = get(u); print("PAGE", u, st, len(x)); print(re.sub(r"\s+", " ", re.sub(r"<script.*?</script>|<style.*?</style>", "", x, flags=re.S))[:3000])
    except Exception as e:
        print("PAGE", u, "ERR", e)
