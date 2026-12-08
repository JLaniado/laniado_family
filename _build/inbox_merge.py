"""Merge approved suggestions from the private inbox into data/people.

  python3 _build/inbox_merge.py apply            read open issues labelled "approved", apply each one,
                                                 keep the ones that leave the tree valid
  python3 _build/inbox_merge.py finalize <sha>   report back on each issue, close the merged ones,
                                                 and file private details in the inbox repository
  python3 _build/inbox_merge.py apply --issues f.json   test with issues read from a file

Environment: INBOX_REPO (owner/name), INBOX_TOKEN, SITE_REPO, SITE_URL (for links in comments).
People marked living are published with their name and place in the tree only; their dates and
places go to records/<id>.json in the inbox repository, which is private.
"""
import base64, datetime, json, os, re, shutil, subprocess, sys, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PEOPLE = os.path.join(ROOT, "data", "people")
MEMORIES = os.path.join(ROOT, "data", "memories")
RESULT = os.path.join(HERE, ".merge-result.json")
INBOX = os.environ.get("INBOX_REPO", "JLaniado/laniado_family-inbox")
SITE_REPO = os.environ.get("SITE_REPO", "JLaniado/laniado_family")
SITE_URL = os.environ.get("SITE_URL", "https://jlaniado.github.io/laniado_family")
THIS_YEAR = datetime.date.today().year
FIELDS = ("en", "he", "title", "dates", "desc", "born", "died")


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


ORDER = ["id", "en", "he", "title", "dates", "born", "died", "desc", "parents", "spouses", "marriedChildOf",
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


def create(ctx, q, parents=(), spouses=(), src=""):
    """A new person record from a submitted description. Living people are published by name only."""
    pid = ctx.new_id(q["en"])
    rec = {"id": pid, "en": q["en"].strip()}
    if (q.get("he") or "").strip():
        rec["he"] = q["he"].strip()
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
            create(ctx, {"en": sp["en"], "he": sp.get("he", ""), "living": is_living(q)}, spouses=[pid], src=src)
        parent = pid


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


def cmd_apply(issues_file=None):
    issues = json.load(open(issues_file)) if issues_file else approved_issues()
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
            elif p.get("type") == "memory":
                apply_memory(ctx, p, issue)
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


def cmd_finalize(sha):
    if not os.path.exists(RESULT):
        return
    results = json.load(open(RESULT))
    commit = f"https://github.com/{SITE_REPO}/commit/{sha}" if sha else ""
    for r in results:
        n = r["issue"]
        if r["ok"]:
            for rec in r.get("private", {}).values():
                put_record(rec)
            lines = [f"Merged and published{f' in {commit}' if commit else ''}. The site updates within a few minutes.", ""]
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
    elif len(sys.argv) > 1 and sys.argv[1] == "finalize":
        cmd_finalize(sys.argv[2] if len(sys.argv) > 2 else "")
    else:
        print(__doc__)
