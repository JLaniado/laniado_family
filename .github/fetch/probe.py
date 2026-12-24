import re, urllib.request, urllib.parse
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r:
        return r.read().decode("utf-8", "replace")
h = get("https://hebrewbooks.org/19776")
print("HREFS", sorted(set(re.findall(r'href="([^"#]+)"', h))))
a = get("https://www.hebrewbooks.org/advanced.aspx")
print("INPUTS", re.findall(r'<(?:input|select)[^>]*name="([^"]+)"', a))
h2 = get("https://hebrewbooks.org/home.aspx")
print("HOME INPUTS", re.findall(r'<(?:input|select)[^>]*name="([^"]+)"[^>]*', h2))
print("HOME FORM", re.findall(r'<form[^>]*>', h2))
