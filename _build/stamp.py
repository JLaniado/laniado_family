"""Give every page's links to assets/css and assets/js a version tag (?v=<hash of the file>), so
browsers load a changed file at once instead of an old copy from their cache. Runs last in build.sh."""
import glob, hashlib, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = re.compile(r'((?:\.\./)?(assets/(?:css|js)/[\w.-]+\.(?:css|js)))(?:\?v=[0-9a-f]+)?(?=")')
cache = {}


def tag(m):
    path = m.group(2)
    if path not in cache:
        full = os.path.join(ROOT, path)
        cache[path] = hashlib.sha256(open(full, "rb").read()).hexdigest()[:10] if os.path.exists(full) else None
    return m.group(1) + (f"?v={cache[path]}" if cache[path] else "")


n = 0
for page in glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "rabbis", "*.html")) \
        + glob.glob(os.path.join(ROOT, "stories", "*.html")):
    s = open(page, encoding="utf-8").read()
    t = REF.sub(tag, s)
    if t != s:
        open(page, "w", encoding="utf-8").write(t)
        n += 1
print(f"asset versions: {len(cache)} files, {n} pages updated")
