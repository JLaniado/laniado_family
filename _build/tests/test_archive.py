"""The family archive's page and catalog, built on a copy of the data so the repository is never touched.

    python3 -m unittest discover -s _build/tests -v
"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "_build"))
import family as FAM

DEAD = next(p for p, r in FAM.PEOPLE.items() if r.get("privacy") != "living")
LIVING = next((p for p, r in FAM.PEOPLE.items() if r.get("privacy") == "living"), None)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        for d in ("_build", "data"):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(self.tmp, d),
                            ignore=shutil.ignore_patterns("tests", "__pycache__", ".preview*", ".snapshot"))
        os.makedirs(os.path.join(self.tmp, "assets", "js"))
        self.cat = os.path.join(self.tmp, "data", "archive")
        for name in os.listdir(self.cat):  # start each test from an empty catalog, whatever the site lists
            if name.endswith(".json"):
                os.remove(os.path.join(self.cat, name))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def add(self, item):
        with open(os.path.join(self.cat, item["id"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False)

    def build(self):
        return subprocess.run([sys.executable, os.path.join(self.tmp, "_build", "archive.py"), os.path.join(self.tmp, "_build")],
                              capture_output=True, text=True)

    def catalog(self):
        js = open(os.path.join(self.tmp, "assets", "js", "archive-data.js"), encoding="utf-8").read()
        return json.loads(re.search(r"window.LANIADO_ARCHIVE = (.*);\n$", js, re.S).group(1))

    def test_empty_archive_builds(self):
        r = self.build()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.catalog(), [])
        page = open(os.path.join(self.tmp, "family-archive.html"), encoding="utf-8").read()
        self.assertIn('href="contribute.html#archive"', page)
        self.assertIn('class="ar-empty"', page)

    def test_items_are_listed_and_searchable(self):
        people = [DEAD] + ([LIVING] if LIVING else [])
        self.add({"id": "sefer-zikaron-1932", "kind": "book", "title": "Sefer Zikaron", "date": "c. 1932", "place": "Aleppo",
                  "language": "Hebrew", "people": people, "description": "A memorial book.", "added": "2026-12-20",
                  "files": [{"name": "Sefer Zikaron.pdf", "url": "https://files.example/sz.pdf", "size": 1000, "pages": 12}]})
        self.add({"id": "modern-history", "kind": "book", "title": "A history still in copyright", "description": "Listed only.",
                  "catalogOnly": True, "added": "2026-12-21", "files": [{"name": "x.pdf", "url": "https://files.example/x.pdf"}]})
        r = self.build()
        self.assertEqual(r.returncode, 0, r.stderr)
        items = {i["id"]: i for i in self.catalog()}
        self.assertEqual(list(items), ["modern-history", "sefer-zikaron-1932"], "newest first")
        sz = items["sefer-zikaron-1932"]
        self.assertEqual(sz["decade"], 1930)
        self.assertEqual([p["id"] for p in sz["people"]], people)
        for p in sz["people"]:
            self.assertEqual(set(p), {"id", "en", "b"}, "people are shown by name only")
        self.assertNotIn("files", items["modern-history"], "an in-copyright book is listed without its files")
        page = open(os.path.join(self.tmp, "family-archive.html"), encoding="utf-8").read()
        self.assertIn('data-s-t="Sefer Zikaron"', page)
        self.assertIn('data-s-u="family-archive.html#sefer-zikaron-1932"', page)

    def test_a_note_stands_in_for_missing_files(self):
        self.add({"id": "unscanned", "kind": "book", "title": "Not scanned yet", "description": "A book.",
                  "note": "No scan of this book is on the site yet."})
        r = self.build()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.catalog()[0]["note"], "No scan of this book is on the site yet.")

    def test_bad_entries_stop_the_build(self):
        for bad in ({"id": "a", "kind": "film", "title": "x", "description": "x"},
                    {"id": "b", "kind": "book", "title": "x", "description": "x", "people": ["nobody-at-all"]},
                    {"id": "c", "kind": "book", "title": "x", "description": "x", "files": [{"name": "f", "url": "javascript:alert(1)"}]},
                    {"id": "d", "kind": "book", "title": "", "description": "x"}):
            self.add(bad)
            r = self.build()
            self.assertNotEqual(r.returncode, 0, bad)
            self.assertIn(f"data/archive/{bad['id']}.json", r.stderr + r.stdout)
            os.remove(os.path.join(self.cat, bad["id"] + ".json"))


if __name__ == "__main__":
    unittest.main()
