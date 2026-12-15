"""Open every page in a real browser at desktop and phone widths and check that it works.

    python3 _build/tests/browser_check.py _site     (a folder assembled like the Pages deploy)

Fails on a script error, a missing file on the site, or a page wider than a phone screen (the
layout would scroll sideways). Saves screenshots of a few key pages to _site-shots/ for review.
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
                if rel in KEY_PAGES:
                    page.screenshot(path=os.path.join(SHOTS, f"{rel.replace('/', '_')[:-5]}-{size}.png"), full_page=False)
                problems += [f"{rel} ({size}): {e}" for e in errors]
                page.close()
            ctx.close()
        browser.close()
    server.shutdown()
    print(f"checked {len(pages)} pages at {', '.join(SIZES)} widths")
    if problems:
        print("\nProblems:\n  " + "\n  ".join(problems))
        sys.exit(1)
    print("no problems")


if __name__ == "__main__":
    main()
