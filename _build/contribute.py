"""The contribution page: corrections, memories and new lines, sent to the editor's private inbox.

Writes contribute.html and assets/js/people-data.js (a flat list of everyone on the tree, with
their parents and spouses, so the forms can show and change relationships).
"""
import sys, os, json
sys.path.insert(0, sys.argv[1])
from tpl import page, ROOT, SEARCH_ICON
import family as FAM


# ------------------------------------------------------------ people-data.js
def flat():
    out = []
    for pid, r in FAM.PEOPLE.items():
        n = FAM.NODES[pid]
        p = {"id": pid, "en": r["en"]}
        living = r.get("privacy") == "living"
        for k in ("he", "heLatin"):
            if r.get(k):
                p[k] = r[k]
        if not living:
            for k in ("title", "dates", "desc"):
                if r.get(k):
                    p[k] = r[k]
            for k in ("born", "died"):
                if isinstance(r.get(k), dict) and any(r[k].values()):
                    p[k] = r[k]
        else:
            p["living"] = 1
        if r.get("parents"):
            p["parents"] = [FAM.pid_of(e) for e in r["parents"]]
        if r.get("spouses"):
            p["spouses"] = list(r["spouses"])
        if r.get("marriedChildOf"):
            p["mc"] = r["marriedChildOf"]["id"]
        p["g"] = n["row"] - 1
        p["b"] = n["branch"]
        if r.get("link"):
            p["link"] = r["link"]
        out.append(p)
    order = {n["id"]: i for i, (n, _p, _d) in enumerate(FAM.walk(FAM.tree))}
    out.sort(key=lambda p: order.get(p["id"], 1e9))
    return out


people = flat()
js = ("/* Generated from data/people by the site's build: everyone on the tree, for the contribution forms. */\n"
      "window.LANIADO_PEOPLE = " + json.dumps(people, ensure_ascii=False, separators=(",", ":")) + ";\n")
with open(os.path.join(ROOT, "assets/js/people-data.js"), "w", encoding="utf-8") as f:
    f.write(js)
print("wrote assets/js/people-data.js", len(js) // 1024, "KB,", len(people), "people")


# ------------------------------------------------------------ the page
def field(name, label, hint="", kind="input", attrs="", wide=False):
    ctl = (f'<textarea name="{name}" rows="4"{attrs}></textarea>' if kind == "textarea"
           else f'<input name="{name}" type="{kind}"{attrs}>')
    h = f'<span class="ct-hint">{hint}</span>' if hint else ""
    return f'<label class="ct-field{" wide" if wide else ""}"><span class="ct-l">{label}</span>{ctl}{h}</label>'


doors = [
    ("correct", "תיקון", "tikkun", "Correct a person", "A date, a name, a husband or wife, a child or a parent"),
    ("memory", "זיכרון", "zikaron", "Share a memory", "A story, a recollection, or a comment about someone on the tree"),
    ("line", "ענף", "anaf", "Add your family", "Your relatives: children, brothers and sisters, parents, partners, cousins"),
    ("document", "מסמך", "mismach", "Share a photo or document", "A photograph, a letter, a ketubah, a gravestone, a page from a book"),
    ("archive", "ארכיון", "archiyon", "Add to the family archive", "Whole books, photo albums, letters and papers, for everyone to read"),
]
door_html = "".join(
    f'<a class="ct-door" role="tab" id="door-{k}" href="#{k}" data-door="{k}" aria-controls="p-{k}" aria-selected="false">'
    f'<span class="ct-seal" lang="he">{he}</span><span class="ct-dt">{t}<em>{tr}</em></span><span class="ct-dd">{d}</span></a>'
    for k, he, tr, t, d in doors)

body = f"""
  <p class="crumbs"><a href="index.html">Home</a> / Help build the tree</p>
  <h1 class="page-title">Help build the tree</h1>
  <p class="page-he" lang="he">הוסיפו ענף לאילן<span class="tr" lang="en">Hosifu anaf la'ilan: add a branch to the tree</span></p>
  <div class="lede-block">
    <p>The tree on this site is the family's own record, and the family is the best source for it.
    If you know a date, a name or a marriage the tree has wrong, a story worth keeping, or how your
    own family comes down from someone on it, send it here.</p>
    <p>Nothing you send appears on the site by itself. An editor in the family reads every suggestion,
    checks it, may write to you with a question, and then adds it to the tree.</p>
  </div>

  <noscript><p class="placeholder-note">These forms need JavaScript. Please turn it on to send a suggestion.</p></noscript>

  <div class="ct-doors" role="tablist" aria-label="What would you like to send?">{door_html}</div>

  <form class="ct-form" id="ct-form" novalidate>
    <section class="ct-panel" id="p-correct" data-panel="correct" role="tabpanel" aria-labelledby="door-correct" hidden>
      <h2 class="ct-h">Who is it about?</h2>
      <div class="ct-pick" data-picker="correct"></div>
      <div class="ct-person" hidden>
        <div class="ct-card"></div>
        <h3 class="ct-h3">Name and dates</h3>
        <p class="ct-hint">Change whatever is wrong or missing. Anything you leave as it is stays as it is.</p>
        <div class="ct-grid ct-fields"></div>
        <h3 class="ct-h3">Family</h3>
        <p class="ct-hint">Add or take away a parent, a husband or wife, or a child. They can be someone already
        on the tree, or someone new. Brothers and sisters come from shared parents.</p>
        <div class="ct-rels"></div>
        {field("c-note", "Anything else the editor should know", "Optional. For example, where two sources disagree.", "textarea", wide=True)}
      </div>
    </section>

    <section class="ct-panel" id="p-memory" data-panel="memory" role="tabpanel" aria-labelledby="door-memory" hidden>
      <h2 class="ct-h">Who is it about?</h2>
      <div class="ct-pick" data-picker="memory"></div>
      <div class="ct-person" hidden>
        <div class="ct-card"></div>
        {field("m-text", "Your memory or comment", "A sentence or a whole story. The editor may shorten it a little.", "textarea", ' rows="8" maxlength="8000"', wide=True)}
        <label class="ct-check"><input type="checkbox" name="m-show"><span>Show my name with it. Otherwise it reads
        “from a family member.”</span></label>
      </div>
    </section>

    <section class="ct-panel" id="p-line" data-panel="line" role="tabpanel" aria-labelledby="door-line" hidden>
      <h2 class="ct-h">Who on the tree is closest to you?</h2>
      <p class="ct-hint">Start from someone already on the tree: you, a parent or a grandparent. Then add your relatives
      around them, one at a time: children, brothers and sisters, husbands, wives and partners, parents, grandparents,
      aunts, uncles and cousins, by birth, adoption or marriage. Everyone you add can have relatives of their own.</p>
      <div class="ct-pick" data-picker="line"></div>
      <div class="fb-start" hidden></div>
      <label class="ct-check"><input type="checkbox" name="l-unknown"><span>I can't find anyone of my family on the tree</span></label>
      <div class="ct-unknown" hidden>
        {field("l-anchor-text", "Tell the editor about your family", "Who they were, where and when they lived, and anything the family says about how they connect to the Laniados.", "textarea", wide=True)}
      </div>
      <div class="fb" hidden>
        <h3 class="ct-h3">Your relatives</h3>
        <p class="ct-hint fb-count"></p>
        <ol class="fb-list"></ol>
        <div class="ct-add"><button type="button" data-fb-other>+ A relative of someone else on the tree</button></div>
        <div class="fb-other-host"></div>
        <div class="fb-see" hidden>
          <p><strong>See it before you send it.</strong> Your relatives appear on the tree with dashed outlines, marked
          preliminary, so you can check where everyone hangs. Only you see them, on this device.</p>
          <a class="btn ghost" href="family-tree.html?draft=1" target="_blank" rel="noopener">See it on the tree <span class="arr">↗</span></a>
        </div>
        {field("l-note", "Anything else the editor should know", "Optional. For example, where the family's memories disagree.", "textarea", wide=True)}
      </div>
    </section>

    <section class="ct-panel" id="p-document" data-panel="document" role="tabpanel" aria-labelledby="door-document" hidden>
      <h2 class="ct-h">Who is it about?</h2>
      <p class="ct-hint">Optional. Choose the person on the tree it shows or concerns, or leave it empty.</p>
      <div class="ct-pick" data-picker="document"></div>
      <div class="ct-person" hidden><div class="ct-card"></div></div>
      <div class="ct-grid">
        {field("d-title", "What is it?", "For example, “Wedding photograph” or “Letter from Aleppo.”", "text", ' maxlength="200"')}
        {field("d-date", "When", "Optional. A year or roughly when.", "text", ' maxlength="80"')}
        {field("d-place", "Where", "Optional.", "text", ' maxlength="160"')}
      </div>
      {field("d-text", "Tell the editor about it", "Who is in it, where it comes from, who has the original.", "textarea", ' rows="5" maxlength="8000"', wide=True)}
      <label class="ct-check"><input type="checkbox" name="d-publish" checked><span>It may be shown on the site. Untick to send it
      for the editors' reference only.</span></label>
    </section>
    <section class="ct-panel" id="p-archive" data-panel="archive" role="tabpanel" aria-labelledby="door-archive" hidden>
      <h2 class="ct-h">What are you sending?</h2>
      <p class="ct-hint">Books, photo albums, letters, documents and research about the family, in full. Each file is
      checked before it joins the archive: it is described and labelled so people can find it, and anything already
      there, damaged or off topic is set aside. Photos and papers about living relatives wait for an editor.</p>
      <div class="ct-grid">
        <label class="ct-field"><span class="ct-l">Kind</span><select name="a-kind">
          <option value="">Choose one</option><option value="book">A book</option><option value="photo">Photos</option>
          <option value="document">A document</option><option value="letter">Letters</option>
          <option value="research">Research or a family tree</option><option value="other">Something else</option></select></label>
        {field("a-title", "Title", "Optional. The book's title, or a few words like “Photos from Aleppo, 1930s.”", "text", ' maxlength="200"')}
        {field("a-date", "When", "Optional. A year or roughly when.", "text", ' maxlength="80"')}
        {field("a-place", "Where", "Optional.", "text", ' maxlength="160"')}
        {field("a-language", "Language", "Optional. For example, Hebrew, Spanish, Ladino or Arabic.", "text", ' maxlength="80"')}
        <label class="ct-field"><span class="ct-l">Who does it belong to?</span><select name="a-rights">
          <option value="family">The family made it or owns it</option>
          <option value="published">It is a published book or someone else's work</option>
          <option value="unsure">I'm not sure</option></select>
          <span class="ct-hint">Published books still under copyright are listed in the archive without the full text.</span></label>
      </div>
      <h3 class="ct-h3">Who is in it?</h3>
      <p class="ct-hint">Optional. Choose the people on the tree it shows or mentions.</p>
      <ul class="ct-chips" aria-label="People chosen"></ul>
      <div class="ct-pick" data-picker="archive"></div>
      {field("a-people", "Anyone not on the tree", "Optional. Names of other people in it.", "text", ' maxlength="1000"', wide=True)}
      {field("a-text", "Tell us about it", "What it is, where it comes from, who has the original.", "textarea", ' rows="5" maxlength="8000"', wide=True)}
      <h3 class="ct-h3">The files</h3>
      <p class="ct-hint">PDF, Word, text, JPG, PNG, HEIC, TIFF or WebP. Up to 20 files, each up to 500 MB, sent as they are.
      A large book can take a while: keep this page open until it says it is done.</p>
      <label class="btn ghost ct-files-pick">+ Choose files<input type="file" name="a-files" multiple
        accept=".pdf,.doc,.docx,.odt,.rtf,.txt,.jpg,.jpeg,.png,.webp,.gif,.heic,.heif,.tif,.tiff"></label>
      <ul class="ct-filelist ct-arch-list"></ul>
      <label class="ct-check"><input type="checkbox" name="a-publish" checked><span>It may be shown in the family archive.
      Untick to send it for the editors only.</span></label>
      <p class="ct-closed ct-arch-closed" hidden>The archive is being set up and opens for uploads soon.</p>
    </section>
    <section class="ct-files" aria-labelledby="t-files" hidden>
      <h2 class="ct-h" id="t-files">Photos and documents</h2>
      <p class="ct-hint ct-files-hint">Optional. Add a photo of a document, a gravestone or a page that supports what you send.
      JPG, PNG, HEIC or PDF, up to 6 files. Large photos are made smaller before sending.</p>
      <label class="btn ghost ct-files-pick">+ Choose files<input type="file" name="files" multiple
        accept="image/jpeg,image/png,image/webp,image/gif,image/heic,image/heif,image/tiff,application/pdf,.heic,.heif"></label>
      <ul class="ct-filelist"></ul>
      <p class="ct-hint ct-files-count" aria-live="polite"></p>
    </section>
    <section class="ct-you" aria-labelledby="t-you" hidden>
      <h2 class="ct-h" id="t-you">About you</h2>
      <p class="ct-hint">So the editor can write back with a question. Your email address is never shown on the site.</p>
      <div class="ct-grid">
        {field("f-name", "Your name", "", "text", ' autocomplete="name" maxlength="120" required')}
        {field("f-email", "Your email", "", "email", ' autocomplete="email" maxlength="200" required')}
        {field("f-relation", "How are you related to the family?", "Optional. For example, “great-granddaughter of Jacobo Laniado.”", "text", ' maxlength="300"')}
        {field("f-source", "How do you know?", "Optional. A document, a gravestone, a family Bible, a grandparent's memory.", "text", ' maxlength="2000"')}
      </div>
      <div class="ct-hp" aria-hidden="true"><label>Leave this empty <input name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
      <label class="ct-check"><input type="checkbox" name="f-consent" required><span>I agree that the editor may add what I send
      to the site after checking it, and may write to me about it.</span></label>
      <div class="ct-turnstile"></div>
      <p class="ct-err" role="alert"></p>
      <div class="ct-send">
        <button class="btn" type="submit">Send to the editor <span class="arr">→</span></button>
        <p class="ct-closed" hidden>The inbox is being set up and opens soon. You can fill in the form, but it cannot be sent yet.</p>
      </div>
    </section>
  </form>

  <div class="ct-done" tabindex="-1" hidden></div>

  <h2 class="section-title">What happens to what you send</h2>
  <ol class="ct-steps">
    <li><b>It goes to the editor.</b> Suggestions arrive in a private inbox that only the family's editors can read.</li>
    <li><b>The editor checks it.</b> Against the book, the other sources and what other relatives have sent.
    If something is unclear, they write to you.</li>
    <li><b>It joins the tree.</b> Once accepted, it is added to the family's records and the site updates within minutes.
    The tree's checks make sure no change can cut a branch off.</li>
  </ol>
  <div class="source-note">
    <strong>Living relatives.</strong> People who are alive appear on the site by name and place in the tree only.
    Their dates, places and notes are kept in the family's private records and are never published.
    Memories and stories are shown as from “a family member” unless you choose to give your name.
  </div>
"""

page("contribute.html", "Help build the tree — The Laniado Family",
     "Send a correction, a memory, or your own family's line to the Laniado family tree. An editor reviews every suggestion before it appears.",
     "contribute", body,
     "Every suggestion is reviewed by the family's editor before it is published.",
     main_class="ct-main", head_extra='<link rel="stylesheet" href="assets/css/family.css">\n',
     scripts=("assets/js/people-data.js", "assets/js/inbox-config.js", "assets/js/family-builder.js", "assets/js/contribute.js"))
