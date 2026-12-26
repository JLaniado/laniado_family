"""Open every page in a real browser at desktop and phone widths and check that it works.

    python3 _build/tests/browser_check.py _site     (a folder assembled like the Pages deploy)

Fails on a script error, a missing file on the site, a page wider than a phone screen (the
layout would scroll sideways), or a part of a page that stays invisible after scrolling past it. Saves screenshots of a few key pages to _site-shots/ for review.
Needs Playwright: pip install playwright && python3 -m playwright install --with-deps chromium
"""
import functools, glob, http.server, os, sys, threading
from playwright.sync_api import sync_playwright

SITE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "_site")
SHOTS = os.path.abspath(os.environ.get("SHOTS", "_site-shots"))
SIZES = {"desktop": (1366, 900), "phone": (390, 844)}
KEY_PAGES = ("index.html", "family-tree.html", "rabbis/index.html", "rabbis/shmuel-harishon.html", "contribute.html")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def outside(text, base):
    """Errors about other sites (the suggestions inbox refuses this test's address, fonts) aren't the page's."""
    import re
    urls = [u for u in re.findall(r"https?://[^\s'\"]+", text) if not u.startswith(base)]
    return bool(urls) and ("CORS policy" in text or "Failed to load resource" in text or "net::ERR_" in text)


SCROLL_THROUGH = """async () => {
  const step = Math.round(window.innerHeight * 0.8);
  for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
    window.scrollTo(0, y);
    await new Promise((r) => setTimeout(r, 60));
  }
  window.scrollTo(0, document.documentElement.scrollHeight);
  await new Promise((r) => setTimeout(r, 250));
}"""
STILL_HIDDEN = """() => [...document.querySelectorAll("main .rv:not(.in), main .rv-fade:not(.in)")]
  .filter((el) => el.getClientRects().length)
  .slice(0, 3)
  .map((el) => el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + "." + [...el.classList].join(".")
       + " (" + (el.textContent || "").trim().replace(/\\s+/g, " ").slice(0, 40) + ")")"""


def hidden_after_scroll(page):
    """Scroll the whole page as a reader would; anything that fades in on scroll must have appeared.
    A part that never appears leaves a blank gap, as a long table on a phone once did."""
    page.evaluate(SCROLL_THROUGH)
    page.wait_for_timeout(300)
    return [f"{d} stays invisible after scrolling past it" for d in page.evaluate(STILL_HIDDEN)]


def family_flow(browser, base, size, w, h):
    """Add your family: relatives of every kind around someone on the tree, then the draft on the tree as preliminary."""
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1,
                              is_mobile=(size == "phone"), has_touch=(size == "phone"))
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(f"script error: {e}"))
    page.on("console", lambda m: errors.append(f"console error: {m.text}")
            if m.type == "error" and not outside(m.text + " " + (m.location or {}).get("url", ""), base) else None)
    try:
        # start from someone with one parent (who has parents of their own) and a husband or wife, whoever
        # that is on the tree today, so a child, a brother or sister and a new parent can all be added
        page.goto(base + "contribute.html", wait_until="load")
        pick = page.evaluate("""() => { const P = window.LANIADO_PEOPLE, by = new Map(P.map((p) => [p.id, p]));
          const p = P.find((q) => (q.parents || []).length === 1 && (q.spouses || []).length && (by.get(q.parents[0]).parents || []).length);
          return p && [p.id, p.spouses[0], p.parents[0]]; }""")
        if not pick:
            raise RuntimeError("no one on the tree to start the test from")
        start, spouse, parent = pick
        page.goto(base + f"contribute.html?anchor={start}#line", wait_until="load")
        form = ".fb-form"

        def add(on, rel, name, extra=None):
            if on:
                page.click(f'.fb-card[data-key="{on}"] .fb-plus')
            page.select_option(f"{form} [data-f=rel]", rel)
            for sel, val in (extra or {}).items():
                el = page.locator(f"{form} {sel}")
                if el.evaluate("e => e.tagName") == "SELECT":
                    el.select_option(val)
                else:
                    el.fill(val)
            page.fill(f'{form} [data-n="en"]', name)
            page.click(f"{form} [data-ok]")

        add(None, "child", "Test Child One", {"[data-n='born.year']": "2025"})
        add(f"t:{start}", "child", "Test Child Two")
        add("n:n1", "sibling", "Test Sibling")
        add("n:n1", "spouse", "Test Partner", {"[data-f=kind]": "partner"})
        # "not in the list": the editor places them, whatever aunts and uncles the tree has by now
        add("n:n1", "cousin", "Test Cousin", {"[data-f=via]": "", "[data-f=text]": "through the other side"})
        add(f"t:{start}", "parent", "Test Grandmother")
        cards = page.locator(".fb-card.fb-new").count()
        if cards != 6:
            errors.append(f"Add your family: {cards} relatives listed, expected 6")
        d = page.evaluate("JSON.parse(localStorage.getItem('laniado-ct-family-draft'))")
        people = {q["en"]: q for q in d["people"]}
        if [r.get("id") for r in people["Test Child One"].get("parents", [])] != [start, spouse]:
            errors.append(f"Add your family: a child should have both parents: {people['Test Child One'].get('parents')}")
        if [r.get("id") for r in people["Test Sibling"].get("parents", [])] != [start, spouse]:
            errors.append(f"Add your family: a brother or sister should share the parents: {people['Test Sibling'].get('parents')}")
        if (people["Test Cousin"].get("related") or {}).get("how") != "cousin":
            errors.append("Add your family: a cousin with no known aunt or uncle should be left for the editor")
        if [l["child"] for l in d.get("links", [])] != [start] or people["Test Grandmother"].get("spouses", [{}])[0].get("id") != parent:
            errors.append(f"Add your family: a new parent should join the child and the other parent: {d.get('links')}")
        if size == "phone":
            over = page.evaluate("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth")
            if over > 2:
                errors.append(f"Add your family: the form is {over}px wider than a phone screen")
        page.locator(".fb").screenshot(path=os.path.join(SHOTS, f"family-builder-{size}.png"))

        page.goto(base + "family-tree.html?draft=1", wait_until="load")
        page.wait_for_timeout(3600)
        drawn = page.locator("g.tn.pending").count()
        if drawn != 5:
            errors.append(f"Preliminary view: {drawn} suggested people drawn, expected 5 (the cousin waits for the editor)")
        box = page.locator(".ex-pending")
        if not box.is_visible() or "Test Cousin" not in box.inner_text():
            errors.append("Preliminary view: the note listing the suggestion is missing")
        if not page.evaluate("location.hash.startsWith('#pending-draft-')"):
            errors.append("Preliminary view: the tree did not open on the suggested people")
        page.screenshot(path=os.path.join(SHOTS, f"family-draft-tree-{size}.png"))
    except Exception as e:  # a step that couldn't be done is a problem to report, not a crash
        errors.append(f"Add your family: {type(e).__name__}: {str(e).splitlines()[0]}")
    ctx.close()
    return [f"family flow ({size}): {e}" for e in errors]


def document_flow(browser, base, size, w, h):
    """The photo form: a chosen file shows in its list with a thumbnail, and choosing it again adds no copy."""
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1,
                              is_mobile=(size == "phone"), has_touch=(size == "phone"))
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(f"script error: {e}"))
    photo = os.path.join(SITE, "assets", "images", "dovid-zion-laniado.jpg")
    try:
        page.goto(base + "contribute.html#document", wait_until="load")
        page.wait_for_timeout(400)
        pick = page.locator(".ct-files input[type=file]")
        rows = page.locator(".ct-files .ct-filelist li:not(.ct-file-err):not(.ct-file-busy)")
        pick.set_input_files(photo)
        rows.first.wait_for(state="visible", timeout=8000)
        if "dovid-zion-laniado" not in rows.first.inner_text():
            errors.append("the chosen photo's name is not in the list")
        if not page.locator(".ct-files .ct-filelist img.ct-thumb").first.is_visible():
            errors.append("the chosen photo has no thumbnail")
        pick.set_input_files(photo)
        page.locator(".ct-files .ct-file-err").wait_for(state="visible", timeout=8000)
        if rows.count() != 1:
            errors.append(f"choosing the same photo twice listed it {rows.count()} times")
        page.locator(".ct-files").screenshot(path=os.path.join(SHOTS, f"photo-form-{size}.png"))
        page.locator(".ct-files [data-file-x]").first.click()
        if rows.count() != 0:
            errors.append("remove did not take the photo off the list")
    except Exception as e:
        errors.append(f"{type(e).__name__}: {str(e).splitlines()[0]}")
    ctx.close()
    return [f"photo form ({size}): {e}" for e in errors]


def main():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=SITE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    pages = sorted(os.path.relpath(p, SITE) for p in glob.glob(os.path.join(SITE, "*.html"))
                   + glob.glob(os.path.join(SITE, "rabbis", "*.html")))
    os.makedirs(SHOTS, exist_ok=True)
    problems = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size, (w, h) in SIZES.items():
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1,
                                      is_mobile=(size == "phone"), has_touch=(size == "phone"))
            for rel in pages:
                page = ctx.new_page()
                errors = []
                page.on("pageerror", lambda e, errors=errors: errors.append(f"script error: {e}"))
                page.on("console", lambda m, errors=errors: errors.append(f"console error: {m.text}")
                        if m.type == "error" and not outside(m.text + " " + (m.location or {}).get("url", ""), base) else None)
                page.on("response", lambda r, errors=errors: errors.append(f"missing file: {r.url[len(base):]} ({r.status})")
                        if r.url.startswith(base) and r.status >= 400 else None)
                page.goto(base + rel, wait_until="load")
                page.wait_for_timeout(400)
                over = page.evaluate("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth")
                if size == "phone" and over > 2:
                    errors.append(f"page is {over}px wider than a phone screen, so it scrolls sideways")
                errors += hidden_after_scroll(page)
                if rel in KEY_PAGES:
                    page.screenshot(path=os.path.join(SHOTS, f"{rel.replace('/', '_')[:-5]}-{size}.png"), full_page=False)
                problems += [f"{rel} ({size}): {e}" for e in errors]
                page.close()
            ctx.close()
            problems += family_flow(browser, base, size, w, h)
            problems += document_flow(browser, base, size, w, h)
        browser.close()
    server.shutdown()
    print(f"checked {len(pages)} pages at {', '.join(SIZES)} widths")
    if problems:
        print("\nProblems:\n  " + "\n  ".join(problems))
        sys.exit(1)
    print("no problems")


if __name__ == "__main__":
    main()
