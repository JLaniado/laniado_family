"""The merge of approved suggestions, run on a copy of the data so the repository is never touched.

    python3 -m unittest discover -s _build/tests -v
"""
import json, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def issue(number, payload):
    data = json.dumps(payload, ensure_ascii=False, indent=2)
    return {"number": number, "title": "test", "created_at": "2026-12-23T10:00:00Z",
            "body": f"Summary\n\n<details><summary>Data for the merge</summary>\n\n````json\n{data}\n````\n\n</details>"}


FROM = {"name": "Ana", "email": "ana@example.com", "consent": True, "source": "family papers"}


class FamilyMergeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        for d in ("_build", "data"):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(self.tmp, d),
                            ignore=shutil.ignore_patterns("tests", "__pycache__", ".preview*", ".snapshot"))
        self.people = os.path.join(self.tmp, "data", "people")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_merge(self, payload, number=900):
        f = os.path.join(self.tmp, "issue.json")
        with open(f, "w", encoding="utf-8") as fh:
            json.dump(issue(number, payload), fh)
        env = {k: v for k, v in os.environ.items() if k not in ("INBOX_TOKEN", "GITHUB_OUTPUT")}
        out = subprocess.run([sys.executable, os.path.join(self.tmp, "_build", "inbox_merge.py"), "apply", "--issues", f],
                             capture_output=True, text=True, env=env)
        with open(os.path.join(self.tmp, "_build", ".merge-result.json")) as fh:
            result = json.load(fh)
        return result[0], out.stdout + out.stderr

    def rec(self, pid):
        with open(os.path.join(self.people, pid + ".json"), encoding="utf-8") as fh:
            return json.load(fh)

    def by_name(self, name):
        for f in os.listdir(self.people):
            r = self.rec(f[:-5])
            if r["en"] == name and "-900-" in r["id"]:
                return r
        self.fail(f"{name} was not added")

    def test_siblings_several_children_partners_and_parents(self):
        # Jaime (on the tree, son of Enrique and Linda) gets a sister and two children with his wife Liann;
        # Isaac gets an adopted daughter; the sister gets a partner; Jaime's grandparent's line gets a brother.
        payload = {"v": 1, "type": "family", "start": "jaime-laniado-cohen-1-3", "people": [
            {"ref": "n1", "en": "Rebeca Laniado", "parents": [{"id": "enrique-laniado-seade-1-1"}, {"id": "linda-cohen-1-2"}], "living": True,
             "born": {"year": "1994", "place": "Mexico City"}},
            {"ref": "n2", "en": "Daniel Laniado", "parents": [{"id": "jaime-laniado-cohen-1-3"}, {"id": "liann-tussie-1-4"}], "living": True},
            {"ref": "n3", "en": "Sara Laniado", "parents": [{"id": "jaime-laniado-cohen-1-3"}, {"id": "liann-tussie-1-4"}], "living": True},
            {"ref": "n4", "en": "Moises Cohen", "spouses": [{"ref": "n1", "kind": "partner"}], "living": True},
            {"ref": "n5", "en": "Elena Laniado", "parents": [{"id": "y3-1", "kind": "adopted"}], "died": {"year": "1999"},
             "born": {"year": "1930"}, "note": "Taught school in Mexico City."},
            {"ref": "n6", "en": "Victor Laniado", "parents": [{"ref": "n5"}], "died": {"year": "2015"}, "born": {"year": "1955"}},
        ], "from": FROM}
        r, log = self.run_merge(payload)
        self.assertTrue(r["ok"], log)
        rebeca, daniel, sara = self.by_name("Rebeca Laniado"), self.by_name("Daniel Laniado"), self.by_name("Sara Laniado")
        self.assertEqual(rebeca["parents"], ["enrique-laniado-seade-1-1", "linda-cohen-1-2"])
        self.assertEqual(daniel["parents"], sara["parents"])
        self.assertEqual(rebeca["privacy"], "living")
        self.assertNotIn("born", rebeca, "a living person's dates stay private")
        self.assertIn("rebeca-laniado-900-1", r["private"])
        moises = self.by_name("Moises Cohen")
        self.assertEqual(moises["spouses"], [rebeca["id"]])
        self.assertEqual(self.rec(rebeca["id"])["spouses"], [moises["id"]], "spouses are kept on both sides")
        elena = self.by_name("Elena Laniado")
        self.assertEqual(elena["parents"], [{"id": "y3-1", "kind": "adopted"}])
        self.assertEqual(elena["desc"], "Taught school in Mexico City.")
        self.assertEqual(self.by_name("Victor Laniado")["parents"], [elena["id"]])
        check = subprocess.run([sys.executable, os.path.join(self.tmp, "_build", "family.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout)

    def test_a_new_parent_for_someone_on_the_tree(self):
        payload = {"v": 1, "type": "family", "people": [
            {"ref": "n1", "en": "Maria Azrak", "spouses": [{"id": "y3"}], "born": {"year": "1905"}, "died": {"year": "1980"}}],
            "links": [{"child": "y3-1", "parent": {"ref": "n1"}}], "from": FROM}
        r, log = self.run_merge(payload)
        self.assertTrue(r["ok"], log)
        maria = self.by_name("Maria Azrak")
        self.assertEqual(self.rec("y3-1")["parents"], ["y3", maria["id"]])
        self.assertIn(maria["id"], self.rec("y3")["spouses"])

    def test_a_relative_with_only_a_loose_link_is_not_merged(self):
        before = sorted(os.listdir(self.people))
        payload = {"v": 1, "type": "family", "people": [
            {"ref": "n1", "en": "David Laniado", "related": {"id": "y3-1", "name": "Isaac", "how": "cousin", "text": "his mother's side"}}],
            "from": FROM}
        r, log = self.run_merge(payload)
        self.assertFalse(r["ok"])
        self.assertIn("Not yet placed on the tree: David Laniado (cousin of Isaac)", r["error"])
        self.assertEqual(sorted(os.listdir(self.people)), before, "nothing is left behind")

    def test_a_third_parent_is_refused(self):
        # Isaac has one parent on the tree (Jacobo); two more can't both be added
        payload = {"v": 1, "type": "family", "people": [{"ref": "n1", "en": "Someone", "spouses": [{"id": "y3"}]},
                                                        {"ref": "n2", "en": "Someone else", "spouses": [{"id": "y3"}]}],
                   "links": [{"child": "y3-1", "parent": {"ref": "n1"}}, {"child": "y3-1", "parent": {"ref": "n2"}}], "from": FROM}
        r, log = self.run_merge(payload)
        self.assertFalse(r["ok"])
        self.assertIn("already has two parents", r["error"])

    def test_review_notes_point_out_loose_links(self):
        sys.path.insert(0, os.path.join(self.tmp, "_build"))
        try:
            import importlib
            import inbox_merge
            importlib.reload(inbox_merge)
            notes = inbox_merge.review_notes({"v": 1, "type": "family", "people": [
                {"ref": "n1", "en": "David", "related": {"id": "y3-1", "name": "Isaac", "how": "cousin"}},
                {"ref": "n2", "en": "Ana", "parents": [{"id": "y3-1", "kind": "step"}], "living": True}], "from": FROM})
        finally:
            sys.path.pop(0)
        self.assertTrue(any("not placed yet: cousin of Isaac" in n for n in notes), notes)
        self.assertTrue(any("step child of" in n for n in notes), notes)


if __name__ == "__main__":
    unittest.main()
