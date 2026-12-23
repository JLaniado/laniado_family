"""Merge approved suggestions from the private inbox into data/people.

  python3 _build/inbox_merge.py apply            read open issues labelled "approved", apply each one,
                                                 keep the ones that leave the tree valid
  python3 _build/inbox_merge.py finalize <link>  report back on each issue, close the merged ones,
                                                 and file private details in the inbox repository
  python3 _build/inbox_merge.py apply --issues f.json   test with issues read from a file
  python3 _build/inbox_merge.py preview 12              show what approving inbox issue #12 would change,
                                                 with review notes; changes nothing
  python3 _build/inbox_merge.py preview --issues f.json the same for an issue saved in a file
  python3 _build/inbox_merge.py data 12 > d.json        print the data of inbox issue #12, to edit
  python3 _build/inbox_merge.py set-data 12 d.json      put the edited data back into the issue

Environment: INBOX_REPO (owner/name), INBOX_TOKEN, SITE_REPO, SITE_URL (for links in comments).
Without INBOX_TOKEN, `preview`, `data` and `set-data` use the GitHub CLI (`gh api`) instead.
People marked living are published with their name and place in the tree only; their dates and
places go to records/<id>.json in the inbox repository, which is private.
"""
import base64, datetime, difflib, json, os, re, shutil, subprocess, sys, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PEOPLE = os.path.join(ROOT, "data", "people")
MEMORIES = os.path.join(ROOT, "data", "memories")
RESULT = os.path.join(HERE, ".merge-result.json")
INBOX = os.environ.get("INBOX_REPO", "JLaniado/laniado_family-inbox")
SITE_REPO = os.environ.get("SITE_REPO", "JLaniado/laniado_family")
SITE_URL = os.environ.get("SITE_URL", "https://laniadofamily.com")
THIS_YEAR = datetime.date.today().year
FIELDS = ("en", "he", "heLatin", "title", "dates", "desc", "born", "died")


# ------------------------------------------------------------------ GitHub
def api(path, method="GET", data=None):
    req = urllib.request.Request("https://api.github.com" + path, method=method,
                                 data=json.dumps(data).encode() if data is not None else None)
    req.add_header("Authorization", "Bearer " + os.environ["INBOX_TOKEN"])
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "laniado-family-merge")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as r:
            body = r.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        if e.code == 404 and method == "GET":
            return None
        raise SystemExit(f"GitHub {method} {path}: {e.code} {e.read()[:300]}")


def gh_get(path):
    """GET from GitHub with INBOX_TOKEN, or with the GitHub CLI when there is no token (local review)."""
    if os.environ.get("INBOX_TOKEN"):
        return api(path)
    out = subprocess.run(["gh", "api", path.lstrip("/")], capture_output=True, text=True)
    if out.returncode:
        raise SystemExit(f"GitHub GET {path}: {out.stderr.strip()}")
    return json.loads(out.stdout)


def gh_patch(path, data):
    if os.environ.get("INBOX_TOKEN"):
        return api(path, "PATCH", data)
    out = subprocess.run(["gh", "api", "-X", "PATCH", path.lstrip("/"), "--input", "-"],
                         input=json.dumps(data), capture_output=True, text=True)
    if out.returncode:
        raise SystemExit(f"GitHub PATCH {path}: {out.stderr.strip()}")
    return json.loads(out.stdout)


def approved_issues():
    out = api(f"/repos/{INBOX}/issues?state=open&labels=approved&per_page=50&sort=created&direction=asc")
    if out is None:
        raise SystemExit(f"Cannot read the inbox {INBOX}: INBOX_TOKEN needs access to that repository, "
                         "with the permission Issues: Read and write.")
    print(f"Read the inbox {INBOX}: {len(out)} approved suggestion(s) waiting.")
    return [i for i in out if "pull_request" not in i]


def payload_of(issue):
    blocks = re.findall(r"`{3,}json\s*\n(.*?)\n`{3,}", issue.get("body") or "", re.S)
    if not blocks:
        raise ValueError("No data block was found in the issue.")
    try:
        return json.loads(blocks[-1])
    except json.JSONDecodeError as e:
        raise ValueError(f"The data block is not valid JSON ({e.msg}, line {e.lineno}). Fix it by editing the issue.")


# ------------------------------------------------------------------ people
def path_of(pid):
    return os.path.join(PEOPLE, pid + ".json")


def load(pid):
    p = path_of(pid)
    if not os.path.exists(p):
        raise ValueError(f"There is no person with the id `{pid}` on the tree.")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


ORDER = ["id", "en", "he", "heLatin", "title", "dates", "born", "died", "desc", "parents", "spouses", "marriedChildOf",
         "descendsFrom", "order", "branch", "gen", "chief", "founder", "collapsed", "link", "privacy", "sources"]


def save(rec, touched):
    touched.add(rec["id"])
    ordered = {k: rec[k] for k in ORDER if k in rec}
    ordered.update({k: v for k, v in rec.items() if k not in ordered})
    with open(path_of(rec["id"]), "w", encoding="utf-8") as f:
        json.dump(ordered, f, ensure_ascii=False, indent=2)
        f.write("\n")


def slug(s):
    s = s.lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n"), ("ü", "u"), ("ç", "c")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40] or "person"


def year_of(d):
    m = re.search(r"\d{4}", str((d or {}).get("year") or ""))
    return int(m.group()) if m else None


def is_living(q):
    if q.get("living"):
        return True
    if q.get("died") and (q["died"].get("year") or q["died"].get("place")):
        return False
    y = year_of(q.get("born"))
    return bool(y and y > THIS_YEAR - 100)


def he_field(value):
    """A Hebrew name goes in `he` when written in Hebrew letters, in `heLatin` when written in English letters."""
    return "he" if re.search(r"[\u0590-\u05FF]", value) else "heLatin"


def clean_life(d):
    if not isinstance(d, dict):
        return None
    d = {k: str(v).strip() for k, v in d.items() if k in ("year", "place") and str(v or "").strip()}
    return d or None


class Ctx:
    def __init__(self, issue):
        self.issue = issue["number"]
        self.n = 0
        self.touched = set()
        self.private = {}       # id -> full record kept in the inbox repository
        self.summary = []

    def new_id(self, name):
        while True:
            self.n += 1
            pid = f"{slug(name)}-{self.issue}-{self.n}"
            if not os.path.exists(path_of(pid)):
                return pid


def create(ctx, q, parents=(), spouses=(), src="", pid=None):
    """A new person record from a submitted description. Living people are published by name only."""
    pid = pid or ctx.new_id(q["en"])
    rec = {"id": pid, "en": q["en"].strip()}
    for k in ("he", "heLatin"):
        v = (q.get(k) or "").strip()
        if v:
            rec[he_field(v)] = v
    living = is_living(q)
    born, died = clean_life(q.get("born")), clean_life(q.get("died"))
    if living:
        rec["privacy"] = "living"
        ctx.private[pid] = {"id": pid, "en": rec["en"], "he": rec.get("he", ""), "born": born, "died": died,
                            "note": (q.get("note") or "").strip(), "issue": ctx.issue}
    else:
        if born:
            rec["born"] = born
        if died:
            rec["died"] = died
        if (q.get("note") or "").strip():
            rec["desc"] = q["note"].strip()
    if parents:
        rec["parents"] = list(parents)
    if spouses:
        rec["spouses"] = list(spouses)
    rec["sources"] = [src or f"Family submission, inbox #{ctx.issue}"]
    save(rec, ctx.touched)
    ctx.summary.append(f"added {rec['en']} (`{pid}`){' · living, name only' if living else ''}")
    return pid


def link_spouse(ctx, a, b):
    ra, rb = load(a), load(b)
    for r, other in ((ra, b), (rb, a)):
        if other not in r.setdefault("spouses", []):
            r["spouses"].append(other)
            save(r, ctx.touched)


def apply_correction(ctx, p, src):
    pid = p["person"]
    rec = load(pid)
    living = rec.get("privacy") == "living"
    for k, c in (p.get("changes") or {}).items():
        if k not in FIELDS:
            raise ValueError(f"Unknown field `{k}`.")
        to = c.get("to") if isinstance(c, dict) else c
        if k in ("born", "died"):
            to = clean_life(to)
            if living:
                ctx.private.setdefault(pid, {"id": pid, "issue": ctx.issue})[k] = to
                ctx.summary.append(f"{k} kept private for {rec['en']}")
                continue
        else:
            to = (to or "").strip() if isinstance(to, str) else to
            if k in ("he", "heLatin") and to:
                k = he_field(to)
        if to in (None, "", {}):
            rec.pop(k, None)
        else:
            rec[k] = to
        ctx.summary.append(f"{k} of {rec['en']} updated")
    save(rec, ctx.touched)
    rel = p.get("relations") or {}
    for kind in ("parents", "spouses", "children"):
        r = rel.get(kind) or {}
        for ref in r.get("add") or []:
            if ref.get("id"):
                other = ref["id"]
                load(other)
            else:
                q = ref.get("new") or {}
                if kind == "parents":
                    other = create(ctx, q, src=src)
                elif kind == "spouses":
                    other = create(ctx, q, spouses=[pid], src=src)
                else:
                    other = create(ctx, q, parents=[pid], src=src)
            if kind == "parents":
                rec = load(pid)
                ps = rec.setdefault("parents", [])
                if other not in [x if isinstance(x, str) else x["id"] for x in ps]:
                    if len(ps) >= 2:
                        raise ValueError(f"{rec['en']} already has two parents; remove one first.")
                    ps.append(other)
                    save(rec, ctx.touched)
                ctx.summary.append(f"parent added to {rec['en']}")
            elif kind == "spouses":
                link_spouse(ctx, pid, other)
                ctx.summary.append("spouse linked")
            else:
                child = load(other)
                ps = child.setdefault("parents", [])
                if pid not in [x if isinstance(x, str) else x["id"] for x in ps]:
                    if len(ps) >= 2:
                        raise ValueError(f"{child['en']} already has two parents.")
                    ps.append(pid)
                    save(child, ctx.touched)
                ctx.summary.append("child linked")
        for other in r.get("remove") or []:
            if kind == "parents":
                rec = load(pid)
                rec["parents"] = [x for x in rec.get("parents", []) if (x if isinstance(x, str) else x["id"]) != other]
                if not rec["parents"]:
                    rec.pop("parents")
                save(rec, ctx.touched)
            elif kind == "spouses":
                for a, b in ((pid, other), (other, pid)):
                    r2 = load(a)
                    r2["spouses"] = [x for x in r2.get("spouses", []) if x != b]
                    if not r2["spouses"]:
                        r2.pop("spouses")
                    save(r2, ctx.touched)
            else:
                child = load(other)
                child["parents"] = [x for x in child.get("parents", []) if (x if isinstance(x, str) else x["id"]) != pid]
                if not child["parents"]:
                    child.pop("parents")
                save(child, ctx.touched)
            ctx.summary.append(f"{kind[:-1] if kind != 'children' else 'child'} link removed")


def apply_line(ctx, p, src):
    line = p.get("line") or {}
    anchor = (line.get("anchor") or "").strip()
    if not anchor:
        raise ValueError('This line has no ancestor yet. Edit the issue: put the tree id of the person it '
                         'descends from in "anchor" (the id is the end of the family-tree link, after #).')
    load(anchor)
    parent = anchor
    for q in line.get("people") or []:
        pid = create(ctx, q, parents=[parent], src=src)
        sp = q.get("spouse") or {}
        if (sp.get("en") or "").strip():
            create(ctx, {"en": sp["en"], "he": sp.get("he", ""), "heLatin": sp.get("heLatin", ""), "living": is_living(q)},
                   spouses=[pid], src=src)
        parent = pid


HOW = {"sibling": "brother or sister", "cousin": "cousin", "aunt-uncle": "aunt or uncle", "grandparent": "grandparent",
       "grandchild": "grandchild", "niece-nephew": "niece or nephew", "child": "child", "parent": "parent",
       "spouse": "husband, wife or partner", "in-law": "in-law", "other": "relative"}


def family_loose(p):
    """People in a family suggestion that nothing places on the tree: only a loose link ("cousin of ...")."""
    parents_of_tree = {(l.get("parent") or {}).get("ref") for l in p.get("links") or []}
    return [q for q in p.get("people") or []
            if not q.get("parents") and not q.get("spouses") and q.get("ref") not in parents_of_tree]


def loose_why(p, q):
    r = q.get("related")
    byref = {x.get("ref"): x for x in p.get("people") or []}
    if r:
        who = r.get("name") or r.get("id") or (byref.get(r.get("ref")) or {}).get("en") or "?"
        return f"{HOW.get(r.get('how'), 'relative')} of {who}"
    kids = [x.get("en", "?") for x in p.get("people") or [] if any(y.get("ref") == q.get("ref") for y in x.get("parents") or [])]
    if kids:
        return f"parent of {', '.join(kids)}, with no parents or husband or wife of their own to hang from"
    return "not tied to anyone on the tree yet"


def apply_family(ctx, p, src):
    """Relatives of any kind: each new person is tied by parents and spouses to people on the tree
    or to other new people in the same suggestion (by "ref"). See inbox-worker/src/family.js."""
    people = p.get("people") or []
    if not people:
        raise ValueError("This suggestion has no people in it.")
    loose = family_loose(p)
    if loose:
        names = "; ".join(f"{q.get('en', '?')} ({loose_why(p, q)})" for q in loose)
        raise ValueError(f"Not yet placed on the tree: {names}. Edit the data: give each of them \"parents\" or \"spouses\" "
                         '(someone on the tree as {"id": "..."}, or someone in this suggestion as {"ref": "n2"}), or remove them.')
    refs = {}
    for q in people:
        if not q.get("ref") or q["ref"] in refs:
            raise ValueError("Every person needs its own \"ref\" (n1, n2, ...).")
        refs[q["ref"]] = ctx.new_id(q["en"])

    def resolve(r):
        if r.get("id"):
            load(r["id"])
            return r["id"]
        if r.get("ref") in refs:
            return refs[r["ref"]]
        raise ValueError(f"`{r.get('ref')}` is not one of the people in this suggestion.")

    def parent_entry(r):
        pid = resolve(r)
        kind = (r.get("kind") or "").strip()
        return {"id": pid, "kind": kind} if kind and kind != "birth" else pid

    for q in people:
        parents = [parent_entry(r) for r in q.get("parents") or []]
        if len(parents) > 2:
            raise ValueError(f"{q['en']} has more than two parents.")
        create(ctx, q, parents=parents, src=src, pid=refs[q["ref"]])
        if q.get("related"):
            r = q["related"]
            ctx.summary.append(f"{q['en']} is {HOW.get(r.get('how'), 'a relative')} of {r.get('name') or r.get('id') or r.get('ref')}, as the sender says")
    for q in people:
        for r in q.get("spouses") or []:
            link_spouse(ctx, refs[q["ref"]], resolve(r))
            if r.get("kind") in ("partner", "former"):
                ctx.summary.append(f"{q['en']}: {'partner' if r['kind'] == 'partner' else 'former husband or wife'}, drawn like a marriage")
    for l in p.get("links") or []:
        child = load(l["child"])
        new = parent_entry(l["parent"])
        ps = child.setdefault("parents", [])
        if len(ps) >= 2:
            raise ValueError(f"{child['en']} already has two parents on the tree.")
        ps.append(new)
        save(child, ctx.touched)
        ctx.summary.append(f"parent added to {child['en']}")


def apply_memory(ctx, p, issue):
    pid = p["person"]
    rec = load(pid)
    m = p.get("memory") or {}
    text = (m.get("text") or "").strip()
    if not text:
        raise ValueError("The memory is empty.")
    f = p.get("from") or {}
    by = (f.get("name") or "").strip() if m.get("showName") else "A family member"
    os.makedirs(MEMORIES, exist_ok=True)
    path = os.path.join(MEMORIES, pid + ".json")
    items = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
    items.append({"text": text, "by": by or "A family member", "date": (issue.get("created_at") or "")[:7], "issue": ctx.issue})
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(items, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    ctx.touched.add("memory:" + pid)
    ctx.summary.append(f"memory added to {rec['en']}")


def check_tree():
    r = subprocess.run([sys.executable, os.path.join(HERE, "family.py"), "--check"], capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def load_issues(issues_file):
    data = json.load(open(issues_file, encoding="utf-8"))
    return [data] if isinstance(data, dict) else data


def cmd_apply(issues_file=None):
    issues = load_issues(issues_file) if issues_file else approved_issues()
    results = []
    for issue in issues:
        snap_dir = os.path.join(HERE, ".snapshot")
        shutil.rmtree(snap_dir, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "data"), snap_dir)
        ctx = Ctx(issue)
        try:
            p = payload_of(issue)
            src = f"Family submission, inbox #{ctx.issue}"
            if (p.get("from") or {}).get("source"):
                src += f": {p['from']['source'].strip()[:200]}"
            if p.get("type") == "correction":
                apply_correction(ctx, p, src)
            elif p.get("type") == "line":
                apply_line(ctx, p, src)
            elif p.get("type") == "family":
                apply_family(ctx, p, src)
            elif p.get("type") == "memory":
                apply_memory(ctx, p, issue)
            elif p.get("type") == "document":
                raise ValueError("Photos and documents are added to the site by hand, not by approving: "
                                 "see docs/reviewing-suggestions.md. Remove the `approved` label and close the issue "
                                 "once the document is on the site.")
            else:
                raise ValueError(f"Unknown suggestion type `{p.get('type')}`.")
            ok, out = check_tree()
            if not ok:
                raise ValueError("After this change the tree no longer holds together:\n\n" + out)
            results.append({"issue": ctx.issue, "ok": True, "summary": ctx.summary, "private": ctx.private})
            print(f"#{ctx.issue}: merged ({'; '.join(ctx.summary)})")
        except (ValueError, KeyError, TypeError) as e:
            shutil.rmtree(os.path.join(ROOT, "data"))
            shutil.copytree(snap_dir, os.path.join(ROOT, "data"))
            msg = str(e) if isinstance(e, ValueError) else f"The data block is missing something ({e!r})."
            results.append({"issue": ctx.issue, "ok": False, "error": msg})
            print(f"#{ctx.issue}: not merged: {msg}")
        finally:
            shutil.rmtree(snap_dir, ignore_errors=True)
    with open(RESULT, "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    merged = [r for r in results if r["ok"]]
    print(f"{len(merged)} merged, {len(results) - len(merged)} not merged")
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a") as f:
            f.write(f"merged={len(merged)}\nissues={' '.join('#' + str(r['issue']) for r in merged)}\n")


# ------------------------------------------------------------------ review
HEBREW = re.compile(r"[\u0590-\u05FF]")
CONTACT = re.compile(r"[^\s@]+@[^\s@]+\.[a-z]{2,}|\+?\d[\d ().-]{7,}\d", re.I)


def review_notes(p):
    """Things a reviewer should look at before approving. Warnings only; nothing here blocks a merge."""
    people = {f[:-5]: json.load(open(os.path.join(PEOPLE, f), encoding="utf-8")) for f in os.listdir(PEOPLE)}
    kids = {}
    for r in people.values():
        for e in r.get("parents", []):
            kids.setdefault(e if isinstance(e, str) else e["id"], []).append(r)
    notes = []

    def first(name):
        return slug(name or "").split("-")[0]

    def person(q, where, parent=None):
        if not isinstance(q, dict):
            return
        if q.get("he") and not HEBREW.search(q["he"]):
            notes.append(f"{where}: the Hebrew name \u201c{q['he']}\u201d is in English letters, and will be shown that way. "
                         "If you know the Hebrew spelling, put it in \"he\" and move this to \"heLatin\" to show both.")
        b, d = year_of(q.get("born")), year_of(q.get("died"))
        if b and d and d < b:
            notes.append(f"{where}: the death year is before the birth year.")
        if b and b > THIS_YEAR:
            notes.append(f"{where}: born in the future ({b}).")
        if parent is not None:
            pb = year_of(parent.get("born"))
            if b and pb and not 12 <= b - pb <= 65:
                notes.append(f"{where}: born {b - pb} years after their parent ({pb}). Check the generations.")
            same = [k["en"] for k in kids.get(parent.get("id"), []) if first(k["en"]) == first(q.get("en"))]
            if same:
                notes.append(f"{where}: {parent.get('en')} already has a child called {', '.join(same)} on the tree. "
                             "Same person? If so, anchor the line on them instead.")
        sp = q.get("spouse") or {}
        if sp.get("en") and is_living(q):
            notes.append(f"{where}: their husband or wife, {sp['en']}, will appear on the site by name (as living, without dates).")
        if q.get("note") and CONTACT.search(q["note"]):
            notes.append(f"{where}: the note seems to contain an email address or phone number.")

    t = p.get("type")
    if t == "line":
        line = p.get("line") or {}
        anchor = people.get(line.get("anchor") or "")
        if not anchor:
            notes.append("No ancestor on the tree yet: set \"anchor\" to their tree id before approving.")
        elif anchor.get("privacy") == "living":
            notes.append(f"The line hangs from {anchor['en']}, who is living.")
        parent = anchor
        for i, q in enumerate(line.get("people") or []):
            person(q, f"Generation {i + 1} ({q.get('en', '?')})", parent)
            parent = dict(q, id=None)
            if is_living(q):
                notes.append(f"Generation {i + 1} ({q.get('en', '?')}) is living: published by name only; "
                             "dates and notes go to the private records.")
    elif t == "correction":
        rec = people.get(p.get("person") or "")
        if not rec:
            notes.append(f"There is no person `{p.get('person')}` on the tree.")
        ch = p.get("changes") or {}
        if "he" in ch and ch["he"].get("to") and not HEBREW.search(ch["he"]["to"]):
            notes.append(f"The Hebrew name \u201c{ch['he']['to']}\u201d is in English letters: it is kept as how the name "
                         "sounds (heLatin), and any Hebrew spelling already on the tree stays.")
        if "en" in ch:
            notes.append(f"The name changes from \u201c{ch['en'].get('from')}\u201d to \u201c{ch['en'].get('to')}\u201d. "
                         "Check that it is a correction and not a different person.")
        for kind, r in (p.get("relations") or {}).items():
            for ref in r.get("add") or []:
                if ref.get("new"):
                    person(ref["new"], f"New {kind[:-1] if kind != 'children' else 'child'} ({ref['new'].get('en', '?')})",
                           rec if kind == "children" else None)
            if r.get("remove"):
                notes.append(f"Removes {kind}: {', '.join(r['remove'])}. Removing a link can cut people off; the merge "
                             "refuses it if it does.")
        if rec and rec.get("link") and set(ch) & {"en", "he", "dates", "born", "died"}:
            notes.append(f"{rec['en']} has a profile page ({rec['link']}). Its text is not changed by the merge; "
                         "update the page in _build/ if the correction affects it.")
    elif t == "family":
        if p.get("start") and not people.get(p["start"]):
            notes.append(f"The sender started from `{p['start']}`, which is not on the tree.")
        byref = {q.get("ref"): q for q in p.get("people") or []}
        for q in p.get("people") or []:
            ps = q.get("parents") or []
            tree_parent = next((people.get(r["id"]) for r in ps if r.get("id") and people.get(r["id"])), None)
            new_parent = next((byref.get(r["ref"]) for r in ps if r.get("ref") in byref), None)
            person(q, q.get("en", "?"), tree_parent if tree_parent else (dict(new_parent, id=None) if new_parent else None))
            for r in ps:
                if r.get("id") and r["id"] not in people:
                    notes.append(f"{q.get('en', '?')}: parent `{r['id']}` is not on the tree.")
                if r.get("kind") and r["kind"] != "birth":
                    notes.append(f"{q.get('en', '?')}: {r['kind']} child of {r.get('name') or r.get('id') or (byref.get(r.get('ref')) or {}).get('en')}. "
                                 "The tree draws this like any parent; the kind is kept in the data.")
            for r in q.get("spouses") or []:
                if r.get("id") and r["id"] not in people:
                    notes.append(f"{q.get('en', '?')}: husband or wife `{r['id']}` is not on the tree.")
            if is_living(q) and (q.get("spouses") or q.get("parents")):
                notes.append(f"{q.get('en', '?')} is living: published by name only; dates and notes go to the private records.")
        for q in family_loose(p):
            r = q.get("related") or {}
            notes.append(f"{q.get('en', '?')} is not placed yet: {loose_why(p, q)}"
                         f"{(', ' + chr(8220) + r['text'] + chr(8221)) if r.get('text') else ''}. Place them before approving "
                         "(give them \"parents\" or \"spouses\"), or remove them; the merge refuses otherwise.")
        for l in p.get("links") or []:
            child = people.get(l.get("child") or "")
            if not child:
                notes.append(f"New parent for `{l.get('child')}`, who is not on the tree.")
            elif len(child.get("parents", [])) >= 2:
                notes.append(f"{child['en']} already has two parents; the new parent can't be added.")
            else:
                notes.append(f"Adds a parent to {child['en']}, who is already on the tree. Check it against the sources.")
    elif t == "memory":
        text = (p.get("memory") or {}).get("text") or ""
        if CONTACT.search(text):
            notes.append("The memory seems to contain an email address or phone number.")
        if len(text) > 1500:
            notes.append(f"The memory is long ({len(text)} characters). Consider shortening it, or a page of its own.")
    if not (p.get("from") or {}).get("source"):
        notes.append("No source given. Fine for the sender's own family; ask for one when it touches the book's generations.")
    return notes


def cmd_preview(issues_file=None, number=None):
    if number:
        issue = gh_get(f"/repos/{INBOX}/issues/{number}")
        if not issue:
            raise SystemExit(f"There is no inbox issue #{number}.")
        tmp = os.path.join(HERE, ".preview-issue.json")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(issue, f)
        issues_file = tmp
    data = os.path.join(ROOT, "data")
    orig = os.path.join(HERE, ".preview")
    shutil.rmtree(orig, ignore_errors=True)
    shutil.copytree(data, orig)
    try:
        for issue in load_issues(issues_file):
            print(f"== #{issue['number']}: {issue.get('title', '')}")
            try:
                notes = review_notes(payload_of(issue))
            except ValueError as e:
                notes = [str(e)]
            print("Review notes:" if notes else "Review notes: none.")
            for n in notes:
                print("  - " + n)
        print()
        cmd_apply(issues_file)
        results = json.load(open(RESULT))
        print("\nWhat would change in data/ (public):")
        before = set(os.listdir(os.path.join(orig, "people")))
        after = set(os.listdir(os.path.join(data, "people")))
        for name in sorted(after - before):
            print(f"\n+ new person data/people/{name}")
            print(open(os.path.join(data, "people", name), encoding="utf-8").read().rstrip())
        for name in sorted(after & before):
            a = open(os.path.join(orig, "people", name), encoding="utf-8").read().splitlines()
            b = open(os.path.join(data, "people", name), encoding="utf-8").read().splitlines()
            if a != b:
                print(f"\n~ changed data/people/{name}")
                print("\n".join(l for l in difflib.unified_diff(a, b, lineterm="", n=1) if not l.startswith(("---", "+++"))))
        for name in sorted(before - after):
            print(f"\n- removed data/people/{name}")
        mdir_a, mdir_b = os.path.join(orig, "memories"), os.path.join(data, "memories")
        for name in sorted(os.listdir(mdir_b)) if os.path.isdir(mdir_b) else []:
            old = open(os.path.join(mdir_a, name), encoding="utf-8").read() if os.path.exists(os.path.join(mdir_a, name)) else ""
            new = open(os.path.join(mdir_b, name), encoding="utf-8").read()
            if old != new:
                print(f"\n~ memories for {name[:-5]}:\n{new.rstrip()}")
        for r in results:
            for rec in (r.get("private") or {}).values():
                kept = {k: v for k, v in rec.items() if v and k not in ("id", "en", "issue")}
                if kept:
                    print(f"\nKept private in the inbox's records/{rec['id']}.json: {json.dumps(kept, ensure_ascii=False)}")
    finally:
        shutil.rmtree(data)
        shutil.copytree(orig, data)
        shutil.rmtree(orig, ignore_errors=True)
        for f in (RESULT, os.path.join(HERE, ".preview-issue.json")):
            if os.path.exists(f):
                os.remove(f)
    print("\nPreview only: nothing was changed.")


BLOCK = re.compile(r"(`{3,}json\s*\n)(.*?)(\n`{3,})", re.S)
EDITED = "_Edited by the reviewer: the data below is what will be merged, where it differs from the summary above._"


def cmd_data(number):
    """Print the data block of inbox issue N, ready to edit."""
    print(json.dumps(payload_of(gh_get(f"/repos/{INBOX}/issues/{number}")), ensure_ascii=False, indent=2))


def cmd_set_data(number, path):
    """Put edited data back into inbox issue N, keeping the rest of the issue as it was."""
    try:
        p = json.load(open(path, encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"{path} is not valid JSON: {e}")
    if p.get("v") != 1 or p.get("type") not in ("correction", "memory", "line", "family", "document"):
        raise SystemExit('The data needs "v": 1 and a "type" of correction, memory, line, family or document.')
    issue = gh_get(f"/repos/{INBOX}/issues/{number}")
    body = issue.get("body") or ""
    blocks = list(BLOCK.finditer(body))
    if not blocks:
        raise SystemExit(f"Inbox issue #{number} has no data block.")
    m = blocks[-1]
    dump = json.dumps(p, ensure_ascii=False, indent=2).replace("```", "``")
    body = body[:m.start(2)] + dump + body[m.end(2):]
    if EDITED not in body:
        body = body.replace("<details><summary>Data for the merge</summary>", EDITED + "\n\n<details><summary>Data for the merge</summary>", 1)
    gh_patch(f"/repos/{INBOX}/issues/{number}", {"body": body})
    print(f"Updated the data of inbox issue #{number}.")
    notes = review_notes(p)
    print("Review notes:" if notes else "Review notes: none.")
    for n in notes:
        print("  - " + n)


def put_record(rec):
    path = f"/repos/{INBOX}/contents/records/{rec['id']}.json"
    old = api(path)
    content = base64.b64encode((json.dumps(rec, ensure_ascii=False, indent=2) + "\n").encode()).decode()
    data = {"message": f"Private details for {rec['id']} (inbox #{rec.get('issue')})", "content": content}
    if old and old.get("sha"):
        prev = json.loads(base64.b64decode(old["content"]).decode())
        prev.update({k: v for k, v in rec.items() if v not in (None, "")})
        data["content"] = base64.b64encode((json.dumps(prev, ensure_ascii=False, indent=2) + "\n").encode()).decode()
        data["sha"] = old["sha"]
    api(path, "PUT", data)


def cmd_finalize(link):
    """link is the pull request that holds the change (or the page to open it), or a commit."""
    if not os.path.exists(RESULT):
        return
    results = json.load(open(RESULT))
    if "/compare/" in link:
        where = (f"Ready on a branch. Open {link} to make the pull request; it goes live once someone "
                 "checks its preview and merges it.")
    elif link.startswith("https://"):
        where = f"Added to {link}. It goes live once someone checks the preview there and merges it."
    elif link:
        where = f"Merged and published in https://github.com/{SITE_REPO}/commit/{link}. The site updates within a few minutes."
    else:
        where = "Merged."
    for r in results:
        n = r["issue"]
        if r["ok"]:
            for rec in r.get("private", {}).values():
                put_record(rec)
            lines = [where, ""]
            lines += [f"- {s}" for s in r["summary"]]
            if r.get("private"):
                lines += ["", "Details of living people were kept private, in `records/` in this repository."]
            api(f"/repos/{INBOX}/issues/{n}/comments", "POST", {"body": "\n".join(lines)})
            api(f"/repos/{INBOX}/issues/{n}/labels/approved", "DELETE")
            api(f"/repos/{INBOX}/issues/{n}/labels", "POST", {"labels": ["merged"]})
            api(f"/repos/{INBOX}/issues/{n}", "PATCH", {"state": "closed", "state_reason": "completed"})
        else:
            api(f"/repos/{INBOX}/issues/{n}/comments", "POST",
                {"body": "This could not be merged yet:\n\n" + r["error"] + "\n\nEdit the data in the issue, then add `approved` again."})
            api(f"/repos/{INBOX}/issues/{n}/labels/approved", "DELETE")
            api(f"/repos/{INBOX}/issues/{n}/labels", "POST", {"labels": ["merge-failed"]})
    os.remove(RESULT)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "apply":
        f = sys.argv[sys.argv.index("--issues") + 1] if "--issues" in sys.argv else None
        cmd_apply(f)
    elif len(sys.argv) > 1 and sys.argv[1] == "preview":
        if "--issues" in sys.argv:
            cmd_preview(issues_file=sys.argv[sys.argv.index("--issues") + 1])
        elif len(sys.argv) > 2 and sys.argv[2].lstrip("#").isdigit():
            cmd_preview(number=sys.argv[2].lstrip("#"))
        else:
            print(__doc__)
    elif len(sys.argv) > 2 and sys.argv[1] == "data":
        cmd_data(sys.argv[2].lstrip("#"))
    elif len(sys.argv) > 3 and sys.argv[1] == "set-data":
        cmd_set_data(sys.argv[2].lstrip("#"), sys.argv[3])
    elif len(sys.argv) > 1 and sys.argv[1] == "finalize":
        cmd_finalize(sys.argv[2] if len(sys.argv) > 2 else "")
    else:
        print(__doc__)
