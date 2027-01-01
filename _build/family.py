"""The family data: one JSON file per person in data/people/.

This module loads those files, checks them, and derives everything else the site needs:
the nested tree the explorer draws, each person's line of descent, and family-data.js.

A person file holds (all optional except id and en):
  id, en, he (Hebrew letters), heLatin (the Hebrew name in English letters), title, dates (as displayed), born {year, place}, died {year, place}, desc,
  parents        [id or {"id": .., "certainty": "uncertain"}], at most two
  spouses        [id]  (kept symmetric)
  marriedChildOf {"id": .., "label": .., "fromLabel": ..}  married a child of this person,
                 whose own record is not on the tree
  descendsFrom   {"id": .., "label": .., "fromLabel": ..}  a descent the sources cannot trace
  order, branch, gen, chief, founder, collapsed, link, privacy ("living"), sources [..]

Siblings are not stored: they are the people who share parents.
Run `python3 family.py --check` to validate the data without building anything.
"""
import json, os, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

def _heb_num(n):
    ones, tens = "\0אבגדהוזחט", "\0יכלמנסעפצ"
    s = {15: "טו", 16: "טז"}.get(n) or (tens[n // 10] + ones[n % 10]).replace("\0", "")
    return s + "׳" if len(s) == 1 else s[:-1] + "״" + s[-1]


HEB_NUM = {n: _heb_num(n) for n in range(1, 100)}

BRANCHES = json.load(open(os.path.join(DATA, "branches.json"), encoding="utf-8"))
CORE = ("he", "heLatin", "title", "dates", "desc", "link", "gen", "chief", "founder", "collapsed")


def load_people():
    people = {}
    for path in sorted(glob.glob(os.path.join(DATA, "people", "*.json"))):
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
        if rec.get("id") != os.path.basename(path)[:-5]:
            raise SystemExit(f"{path}: id does not match the file name")
        people[rec["id"]] = rec
    return people


def load_memories():
    out = {}
    for path in sorted(glob.glob(os.path.join(DATA, "memories", "*.json"))):
        with open(path, encoding="utf-8") as f:
            out[os.path.basename(path)[:-5]] = json.load(f)
    return out


def load_stories():
    """The family stories in data/stories/, each linked to the people it is about (see _build/stories.py)."""
    out = []
    for path in sorted(glob.glob(os.path.join(DATA, "stories", "*.json"))):
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
        if rec.get("id") != os.path.basename(path)[:-5]:
            raise SystemExit(f"{path}: id does not match the file name")
        out.append(rec)
    return out


def story_url(s):
    return f"stories/{s['id']}.html"


def pid_of(entry):
    return entry if isinstance(entry, str) else entry["id"]


def validate(people):
    """Return a list of problems. Spouse links are made symmetric in place."""
    errs = []
    for pid, r in people.items():
        if not r.get("en"):
            errs.append(f"{pid}: no name")
        ps = r.get("parents", [])
        if len(ps) > 2:
            errs.append(f"{pid}: more than two parents")
        for e in ps:
            if pid_of(e) not in people:
                errs.append(f"{pid}: parent {pid_of(e)} is not on the tree")
            if pid_of(e) == pid:
                errs.append(f"{pid}: is listed as their own parent")
        for s in r.get("spouses", []):
            if s not in people:
                errs.append(f"{pid}: spouse {s} is not on the tree")
            elif pid not in people[s].setdefault("spouses", []):
                people[s]["spouses"].append(pid)
        for k in ("marriedChildOf", "descendsFrom"):
            if r.get(k) and r[k]["id"] not in people:
                errs.append(f"{pid}: {k} {r[k]['id']} is not on the tree")
        if r.get("branch") and r["branch"] not in BRANCHES:
            errs.append(f"{pid}: unknown branch {r['branch']}")
    # no one may be their own ancestor
    def ancestors(pid, seen):
        for e in people.get(pid, {}).get("parents", []):
            q = pid_of(e)
            if q in seen:
                return q
            if q in people:
                hit = ancestors(q, seen | {q})
                if hit:
                    return hit
        return None
    for pid in people:
        if ancestors(pid, {pid}):
            errs.append(f"{pid}: is their own ancestor (a loop in the parents)")
    return errs


def layout(people):
    """Choose, for each person, the one parent the drawn tree hangs them from."""
    lp, how = {}, {}

    def resolve(pid, stack=()):
        if pid in lp:
            return lp[pid]
        r = people[pid]
        if r.get("parents"):
            lp[pid], how[pid] = pid_of(r["parents"][0]), "child"
        elif r.get("marriedChildOf"):
            lp[pid], how[pid] = r["marriedChildOf"]["id"], "in-law"
        else:
            lp[pid], how[pid] = None, "root"
            for s in r.get("spouses", []):
                if s in stack:
                    continue
                if resolve(s, stack + (pid,)) is not None or people[s].get("parents"):
                    lp[pid], how[pid] = lp[s], ("in-law", s)
                    break
        return lp[pid]

    for pid in people:
        resolve(pid)
    return lp, how


def sort_key(people, pid, how):
    """Order siblings by "order", then birth year, then name. Someone who married into the family
    sorts straight after the person they married, so the two are drawn side by side."""
    def own(p):
        r = people[p]
        year = r.get("born", {}).get("year") if isinstance(r.get("born"), dict) else None
        y = int(re.sub(r"\D", "", str(year))[:4] or 9999) if year else 9999
        return (r.get("order", 999), y, r.get("en", ""))
    h = how.get(pid)
    if isinstance(h, tuple):
        return own(h[1]) + (1,) + own(pid)
    return own(pid) + (0, 0, 0, "")


def display_dates(r):
    if r.get("dates"):
        return r["dates"]
    b = (r.get("born") or {}).get("year")
    d = (r.get("died") or {}).get("year")
    if b and d:
        return f"{b}–{d}"
    if d:
        return f"d. {d}"
    if b:
        return f"b. {b}"
    return ""


def build(people, memories=None, stories=()):
    """Build the nested tree. Returns (root, extra links, problems)."""
    errs = validate(people)
    lp, how = layout(people)
    roots = [p for p in people if lp[p] is None]
    if len(roots) != 1:
        others = [p for p in roots if not people[p].get("founder")]
        errs.append("not connected to the tree: " + ", ".join(sorted(others)))
    nodes = {}
    for pid, r in people.items():
        living = r.get("privacy") == "living"
        n = {"id": pid, "en": r["en"], "children": []}
        for k in CORE:
            if r.get(k) not in (None, "", False):
                n[k] = r[k]
        dd = display_dates(r)
        if dd:
            n["dates"] = dd
        if living:
            for k in ("dates", "desc", "title"):
                n.pop(k, None)
            n["living"] = True
        h = how[pid]
        if h == "in-law" or isinstance(h, tuple):
            n["rel"] = "in-law"
        if isinstance(h, tuple):
            n["spouse"] = h[1]
        married = [x for x in r.get("spouses", []) if x in people]
        if married:
            n["married"] = married
        if r.get("parents") and isinstance(r["parents"][0], dict) and r["parents"][0].get("certainty") == "uncertain":
            n["uncertain"] = True
        if memories and memories.get(pid):
            n["memories"] = len(memories[pid])
        nodes[pid] = n
    for s in stories:
        for who in s.get("people", []):
            if who["id"] not in nodes:
                errs.append(f"story {s['id']}: {who['id']} is not on the tree")
                continue
            nodes[who["id"]].setdefault("stories", []).append(
                {"t": s["title"], "u": story_url(s), "r": who.get("role", "")})
    for pid in sorted(people, key=lambda p: sort_key(people, p, how)):
        if lp[pid] is not None:
            nodes[lp[pid]]["children"].append(nodes[pid])
    root = nodes[next((p for p in roots if people[p].get("founder")), roots[0] if roots else None)] if roots else None

    def down(n, parent, depth):
        n["row"] = depth
        n["branch"] = people[n["id"]].get("branch") or (parent["branch"] if parent else "root")
        for c in n["children"]:
            down(c, n, depth + 1)
    if root:
        down(root, None, 0)
    extra = []
    for pid, r in people.items():
        if r.get("descendsFrom"):
            d = r["descendsFrom"]
            extra.append({"from": d["id"], "to": pid, "kind": "descent", "label": d.get("label", ""), "fromLabel": d.get("fromLabel", "")})
        if r.get("marriedChildOf") and r.get("parents"):
            m = r["marriedChildOf"]
            extra.append({"from": m["id"], "to": pid, "kind": "marriage", "label": m.get("label", ""), "fromLabel": m.get("fromLabel", "")})
    return root, extra, errs, nodes


PEOPLE = load_people()
MEMORIES = load_memories()
STORIES = load_stories()
tree, EXTRA, PROBLEMS, _nodes = build(PEOPLE, MEMORIES, STORIES)


def walk(n, parent=None, depth=0, out=None):
    out = [] if out is None else out
    out.append((n, parent, depth))
    for c in n.get("children", []):
        walk(c, n, depth + 1, out)
    return out


NODES, PARENT = {}, {}
if tree:
    for n, p, d in walk(tree):
        NODES[n["id"]] = n
        PARENT[n["id"]] = p["id"] if p else None


def lineage(i):
    out = []
    while i:
        out.append(NODES[i])
        i = PARENT[i]
    return out[::-1]


def gen_label(n):
    """Generation counted from the Ba'al HaKelim (row 2)."""
    g = n["row"] - 1
    if g < 1:
        return ("שורש", "Ancestor")
    return (f"דור {HEB_NUM.get(g, g)}", f"Generation {g}")


def write_js():
    if PROBLEMS:
        raise SystemExit("family data has problems:\n  " + "\n  ".join(PROBLEMS))
    mem = {pid: [{k: m[k] for k in ("text", "by", "date") if k in m} for m in ms] for pid, ms in MEMORIES.items()}
    data = {"tree": tree, "extra": EXTRA, "branches": BRANCHES, "memories": mem}
    js = ("/* Generated from data/people by the site's build: the Laniado family data. */\n"
          "window.LANIADO_FAMILY = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    with open(os.path.join(ROOT, "assets/js/family-data.js"), "w", encoding="utf-8") as f:
        f.write(js)
    print("wrote assets/js/family-data.js", len(js) // 1024, "KB,", len(NODES), "people")


if __name__ == "__main__":
    if "--check" in sys.argv:
        if PROBLEMS:
            print("\n".join(PROBLEMS))
            sys.exit(1)
        print(f"ok: {len(PEOPLE)} people, all connected")
    else:
        write_js()
