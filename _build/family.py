"""The family data: one source for the tree explorer, the lineage spines and search.

Starts from the original tree (tree0.json), restructures the in-law links so that the
layout is faithful to the book, assigns each person a branch ink, and writes
assets/js/family-data.js.
"""
import json, os, re, copy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HEB_NUM = {1: "א׳", 2: "ב׳", 3: "ג׳", 4: "ד׳", 5: "ה׳", 6: "ו׳", 7: "ז׳", 8: "ח׳",
           9: "ט׳", 10: "י׳", 11: "י״א", 12: "י״ב", 13: "י״ג"}

BRANCHES = {
    "root":      {"en": "From Spain", "he": "שורש", "desc": "The exile from Spain and his son in Tzefat"},
    "aleppo":    {"en": "Chief rabbis of Aleppo", "he": "ארם צובא", "desc": "The Ba'al HaKelim and the line that led Aleppo until 1805"},
    "jerusalem": {"en": "The Jerusalem line", "he": "ירושלים", "desc": "From Eliyahu the Kabbalist to Porat Yosef"},
    "malchi":    {"en": "Malchi Shuvah", "he": "מלכי שובה", "desc": "From the author of Shulchan HaMelech to the Americas"},
    "magen":     {"en": "Sons-in-law", "he": "חתנים", "desc": "Magen Avraham and the sons-in-law of the Ba'al HaKelim"},
}

tree = json.load(open(os.path.join(HERE, "tree0.json"), encoding="utf-8"))


def walk(n, parent=None, depth=0, out=None):
    out = [] if out is None else out
    out.append((n, parent, depth))
    for c in n.get("children", []):
        walk(c, n, depth + 1, out)
    return out


def find(i):
    for n, p, d in walk(tree):
        if n["id"] == i:
            return n, p
    raise KeyError(i)


# --- restructure: Shulchan HaMelech is a son-in-law of the MaHaRaShal --------------
sh, bk = find("shulchan-hamelech")
bk["children"] = [c for c in bk["children"] if c["id"] != "shulchan-hamelech"]
maharshal, _ = find("maharshal")
sh["rel"] = "in-law"
sh["spouse"] = "maharshal-daughter"
sh["title"] = "Shulchan HaMelech · son-in-law"
sh.pop("uncertain", None)
sh["desc"] = ("Son of R. Shlomo and son-in-law of the MaHaRaShal. A descendant of the Ba'al HaKelim, "
              "but by which line the book cannot say. Head of the Malchi Shuvah branch.")
maharshal["children"].append(sh)

find("mordechai-ashkenazi")[0]["rel"] = "in-law"
find("moshe-son-in-law")[0]["rel"] = "in-law"

EXTRA = [
    {"from": "shmuel-baal-hakelim", "to": "shulchan-hamelech", "kind": "descent",
     "label": "Descended from the Ba'al HaKelim, by a line the book cannot trace.",
     "fromLabel": "Shmuel son of Shlomo, author of Shulchan HaMelech, descends from him by a line the book cannot trace."},
    {"from": "shmuel-baal-hakelim", "to": "avraham-magen", "kind": "marriage",
     "label": "Married the Ba'al HaKelim's daughter, his cousin.",
     "fromLabel": "His daughter married her cousin Avraham son of Yitzchak, author of Magen Avraham."},
]

# --- Jacobo's family in Mexico City, and the grandchildren of Hacham Yitzchak -------
def kids(parent_id, names, desc):
    p, _ = find(parent_id)
    p["children"] = [{"id": f"{parent_id}-{i+1}", "en": n, "he": "", "desc": d if d else desc,
                      "children": []} for i, (n, d) in enumerate(names)]
    p["collapsed"] = True

kids("y1", [(n, f"Son of Yaakov and Mazal-Tov Hannah Sithon, Buenos Aires.") for n in
            ["Abraham", "Isaac", "Moses", "Aaron", "Joseph", "David", "Solomon"]] +
           [(n, "Daughter of Yaakov and Mazal-Tov Hannah Sithon, born in the Land of Israel.") for n in ["Blor", "Sara"]] +
           [(n, "Daughter of Yaakov and Mazal-Tov Hannah Sithon, born in Argentina.") for n in ["Ufiya", "Leticia", "Neloda"]], "")
kids("y2", [(n, "Child of Ezra and Jamila Dahab, raised in the United States.") for n in
            ["Isaac Julius", "Lillian", "Madeline", "Rachel", "Sareena", "Helen", "Mildred", "Stella"]], "")
find("y2-1")[0]["desc"] = ("Son of Ezra and Jamila Dahab. His grandson David Isaac Adelman helped bring the English "
                           "edition of Vayizra Yitzchak into print.")
kids("y3", [(n, "Child of Jacobo and Maria Laniado, Mexico City. The family remembers about thirteen children; "
             "this is one of those named so far.") for n in
            ["Isaac", "José (Pepe)", "Jeanette", "Ramón", "Elvira", "Elías", "Moisés"]], "")
kids("y4", [(n, "Child of Avraham Kamel Laniado.") for n in
            ["Yitzhak", "Shlomo", "Yosef", "Sarah", "Adina-Letife", "Hila-Zahie"]], "")
find("y3")[0]["en"] = "Jacobo Laniado"
find("y3")[0]["title"] = "Yaakov David · Mexico City"

# --- people whose stories are told inside another profile
for nid, page in (("moshe-son-in-law", "sons-in-law"), ("levi", "shlomo-hazakein"), ("shmuel-muvhak", "shlomo-hazakein"),
                  ("yitzchak-g3", "shlomo-hazakein"), ("eliyahu-mekubal", "ovadyah"), ("shmuel-g7", "ovadyah"),
                  ("shlomo-sm", "shulchan-hamelech"), ("eliyahu-sm", "shulchan-hamelech"), ("yitzchak-g0", "avraham-hadarshan")):
    find(nid)[0]["link"] = f"rabbis/{page}.html"

# --- branches, generations, clean titles --------------------------------------------
def set_branch(n, b):
    n["branch"] = b
    for c in n.get("children", []):
        set_branch(c, b)

set_branch(tree, "aleppo")
for i in ("shmuel-harishon", "moshe-1", "avraham-hadarshan"):
    find(i)[0]["branch"] = "root"
set_branch(find("eliyahu-mekubal")[0], "jerusalem")
set_branch(find("shulchan-hamelech")[0], "malchi")
set_branch(find("yitzchak-g0")[0], "magen")
find("mordechai-ashkenazi")[0]["branch"] = "magen"

for n, p, d in walk(tree):
    t = n.get("title", "")
    m = re.search(r"Gen\. (\d+)", t)
    if m:
        n["gen"] = int(m.group(1))
        t = re.sub(r"\s*·?\s*Gen\. \d+\s*·?\s*", " · ", t).strip(" ·")
        if t:
            n["title"] = t
        else:
            n.pop("title")
    n["row"] = d          # layout row; generation from the Ba'al HaKelim is row - 1
    if n.get("chiefRabbi"):
        n["chief"] = True
    n.pop("chiefRabbi", None)
    n.pop("historian", None)
    if n.get("dates", None) == "":
        n.pop("dates")

# index
NODES, PARENT = {}, {}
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
    return (f"דור {HEB_NUM[g]}", f"Generation {g}")


def strip(n):
    keep = {k: v for k, v in n.items() if k != "children"}
    keep["children"] = [strip(c) for c in n.get("children", [])]
    return keep


def write_js():
    data = {"tree": strip(tree), "extra": EXTRA, "branches": BRANCHES}
    js = ("/* Generated from the site's build: the Laniado family data. */\n"
          "window.LANIADO_FAMILY = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    with open(os.path.join(ROOT, "assets/js/family-data.js"), "w", encoding="utf-8") as f:
        f.write(js)
    print("wrote assets/js/family-data.js", len(js) // 1024, "KB,", len(NODES), "people")


if __name__ == "__main__":
    write_js()
