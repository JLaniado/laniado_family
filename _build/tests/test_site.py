"""Basic checks that keep the live site from breaking. Standard library only.

    python3 -m unittest discover -s _build/tests -v

They run on every pull request (.github/workflows/site-checks.yml) and must pass before anything
merges to main. Each failure message says what to fix.
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile, unittest
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE_DIRS = ("rabbis", "stories")   # folders of generated pages
PAGES = sorted(glob.glob(os.path.join(ROOT, "*.html"))
               + [p for d in PAGE_DIRS for p in glob.glob(os.path.join(ROOT, d, "*.html"))])

# What the Pages deploy publishes from the top of the repository (see .github/workflows/pages.yml).
# A new top-level folder is published too unless pages.yml leaves it out, so it has to be listed
# here or there on purpose.
PUBLISHED_DIRS = {"assets", "rabbis", "stories"}
UNPUBLISHED = {"_build", "data", "docs", "inbox-worker", "source-documents", "CLAUDE.md", "AGENTS.md"}

# Living people appear by name only. These fields would put their private details on the site.
PRIVATE_FIELDS = ("born", "died", "dates", "desc", "title", "link", "notes")

MAX_IMAGE_BYTES = 3 * 1024 * 1024


def rel(path):
    return os.path.relpath(path, ROOT)


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self._in_title = "", False
        self.meta, self.links, self.ids, self.refs, self.tags = {}, [], set(), [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.meta[key] = a.get("content", "")
        if tag == "link":
            self.links.append(a)
        for attr in ("href", "src"):
            if a.get(attr):
                self.refs.append((tag, a[attr]))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def parse(path):
    p = Page()
    with open(path, encoding="utf-8") as f:
        p.feed(f.read())
    return p


PARSED = {path: parse(path) for path in PAGES}


class BuildTests(unittest.TestCase):
    def test_build_reproduces_the_committed_files(self):
        """The generated pages must be exactly what the builders in _build/ produce.
        If this fails, run ./_build/build.sh and commit every file it changes. Edit _build/ or data/,
        never the generated HTML or data files by hand."""
        tmp = tempfile.mkdtemp()
        try:
            copy = os.path.join(tmp, "site")
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules", "_site"))
            r = subprocess.run(["bash", os.path.join(copy, "_build", "build.sh")], cwd=copy,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, "The build failed:\n" + r.stdout[-3000:] + r.stderr[-3000:])
            generated = [os.path.join(copy, rel(p)) for p in PAGES]
            generated += glob.glob(os.path.join(copy, "*.html")) + [p for d in PAGE_DIRS for p in glob.glob(os.path.join(copy, d, "*.html"))]
            generated += [os.path.join(copy, "assets", "js", f) for f in
                          ("family-data.js", "people-data.js", "search-index.js")]
            stale = []
            for g in sorted(set(generated)):
                orig = os.path.join(ROOT, os.path.relpath(g, copy))
                if not os.path.exists(orig) or not os.path.exists(g):
                    stale.append(os.path.relpath(g, copy))
                elif open(orig, "rb").read() != open(g, "rb").read():
                    stale.append(os.path.relpath(g, copy))
            self.assertEqual(stale, [], "These files don't match a fresh build. Run ./_build/build.sh "
                                        "and commit the result:\n  " + "\n  ".join(stale))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class DataTests(unittest.TestCase):
    def test_every_data_file_is_valid_json(self):
        bad = []
        for path in glob.glob(os.path.join(ROOT, "data", "**", "*.json"), recursive=True):
            try:
                json.load(open(path, encoding="utf-8"))
            except ValueError as e:
                bad.append(f"{rel(path)}: {e}")
        self.assertEqual(bad, [], "Fix the JSON in:\n  " + "\n  ".join(bad))

    def test_family_tree_passes_its_own_check(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "_build", "family.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, "python3 _build/family.py --check found problems:\n" + r.stdout + r.stderr)

    def test_living_people_are_published_by_name_only(self):
        leaks = []
        for path in glob.glob(os.path.join(ROOT, "data", "people", "*.json")):
            rec = json.load(open(path, encoding="utf-8"))
            if rec.get("privacy") == "living":
                leaks += [f"{rel(path)}: {k}" for k in PRIVATE_FIELDS if rec.get(k)]
        self.assertEqual(leaks, [], "Living people appear by name only. Their dates, places and notes go to "
                                    "the private inbox repository, not here. Remove:\n  " + "\n  ".join(leaks))

    def test_no_email_addresses_in_public_data(self):
        found = []
        for path in glob.glob(os.path.join(ROOT, "data", "**", "*.json"), recursive=True):
            for m in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", open(path, encoding="utf-8").read()):
                found.append(f"{rel(path)}: {m}")
        self.assertEqual(found, [], "Senders' emails belong in the private inbox only:\n  " + "\n  ".join(found))


class PageTests(unittest.TestCase):
    def test_there_are_pages(self):
        self.assertGreater(len(PAGES), 10)
        self.assertIn(os.path.join(ROOT, "index.html"), PAGES)

    def test_every_page_has_its_title_and_share_tags(self):
        need = ("viewport", "description", "og:title", "og:description", "og:image", "og:url", "twitter:card")
        missing = []
        for path, p in PARSED.items():
            if not p.title.strip():
                missing.append(f"{rel(path)}: <title>")
            missing += [f"{rel(path)}: {k}" for k in need if not p.meta.get(k)]
            if not any(l.get("rel") == "canonical" and l.get("href") for l in p.links):
                missing.append(f"{rel(path)}: canonical link")
        self.assertEqual(missing, [], "Pages should be made with page() or bio() in _build/tpl.py, which adds "
                                      "these. Missing:\n  " + "\n  ".join(missing))

    def test_every_page_uses_the_shared_layout(self):
        """Header, navigation, footer, stylesheet and scripts all come from the shared template."""
        markers = ('<header class="site-header">', 'class="main-nav"', '<main id="main"',
                   '<footer class="site-footer">', 'assets/css/style.css', 'assets/js/site.js')
        missing = []
        for path in PAGES:
            with open(path, encoding="utf-8") as f:
                s = f.read()
            missing += [f"{rel(path)}: {m}" for m in markers if m not in s]
        self.assertEqual(missing, [], "Build new pages with page() or bio() from _build/tpl.py. Missing:\n  "
                                      + "\n  ".join(missing))

    def test_each_page_has_one_main_heading(self):
        bad = [f"{rel(path)}: {p.tags.count('h1')} h1" for path, p in PARSED.items() if p.tags.count("h1") != 1]
        self.assertEqual(bad, [], "Each page needs exactly one main heading (h1):\n  " + "\n  ".join(bad))

    def test_internal_links_and_images_exist(self):
        broken = []
        for path, p in PARSED.items():
            for tag, ref in p.refs:
                u = urlsplit(ref)
                if u.scheme or ref.startswith(("//", "#", "mailto:", "tel:", "data:", "javascript:")) or not u.path:
                    continue
                target = os.path.normpath(os.path.join(os.path.dirname(path), unquote(u.path)))
                if os.path.isdir(target):
                    target = os.path.join(target, "index.html")
                if not os.path.exists(target):
                    broken.append(f"{rel(path)}: <{tag}> {ref}")
                elif os.path.basename(target) in ("family-tree.html", "contribute.html"):
                    # Links to a person on the tree (family-tree.html#<id>) or to the form about them
                    # (contribute.html?person=<id>) must name someone in data/people/.
                    pid = u.fragment if os.path.basename(target) == "family-tree.html" else \
                        dict(q.split("=", 1) for q in u.query.split("&") if "=" in q).get("person", "")
                    if pid and not os.path.exists(os.path.join(ROOT, "data", "people", pid + ".json")):
                        broken.append(f"{rel(path)}: <{tag}> {ref} (no one with the id \"{pid}\" in data/people)")
        self.assertEqual(broken, [], "Broken links or images:\n  " + "\n  ".join(sorted(set(broken))))

    def test_pages_link_only_to_published_files(self):
        bad = []
        for path, p in PARSED.items():
            for tag, ref in p.refs:
                if urlsplit(ref).scheme or ref.startswith("//"):
                    continue
                target = os.path.normpath(os.path.join(os.path.dirname(path), unquote(urlsplit(ref).path)))
                top = os.path.relpath(target, ROOT).split(os.sep)[0]
                if top in UNPUBLISHED:
                    bad.append(f"{rel(path)}: {ref}")
        self.assertEqual(bad, [], "These links point to folders the site doesn't publish:\n  " + "\n  ".join(bad))


class DeployTests(unittest.TestCase):
    def test_no_unexpected_published_folders(self):
        """A new top-level folder would be published on the live site. Keep private things out."""
        new = [d for d in os.listdir(ROOT)
               if os.path.isdir(os.path.join(ROOT, d)) and not d.startswith(".")
               and d not in PUBLISHED_DIRS | UNPUBLISHED and d not in ("_site", "node_modules", "__pycache__")]
        self.assertEqual(new, [], "New top-level folders are published as they are. Put files in an existing "
                                  "folder, or ask Jaime to add the folder to the deploy:\n  " + "\n  ".join(new))

    def test_images_are_a_reasonable_size(self):
        big = [f"{rel(p)}: {os.path.getsize(p) // 1024} KB"
               for p in glob.glob(os.path.join(ROOT, "assets", "images", "**", "*"), recursive=True)
               if os.path.isfile(p) and os.path.getsize(p) > MAX_IMAGE_BYTES]
        self.assertEqual(big, [], "Images over 3 MB load slowly on phones. Resize them (about 1600 px wide "
                                  "is plenty):\n  " + "\n  ".join(big))


if __name__ == "__main__":
    unittest.main()
