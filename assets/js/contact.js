/* The contact box in the site footer. Sends name, email and comments to the
   private inbox (window.LANIADO_INBOX.url + "/contact"); no address appears on the site. */
(function () {
  const box = document.querySelector(".contact-box");
  const opens = [...document.querySelectorAll("[data-contact]")];   // the footer's button, and any on the page
  if (!box || !opens.length || typeof box.showModal !== "function") return;
  const form = box.querySelector(".cb-form");
  const status = box.querySelector(".cb-status");
  const send = box.querySelector(".cb-send");
  let openedAt = 0, widget = null, tsReady = null;
  const inbox = () => ((window.LANIADO_INBOX || {}).url || "").replace(/\/+$/, "");

  function loadTurnstile() {
    if (tsReady) return tsReady;
    tsReady = (async () => {
      const r = await fetch(inbox() + "/config");
      const cfg = await r.json();
      if (!cfg.turnstile) return;
      if (!window.turnstile) {
        await new Promise((res, rej) => {
          const s = document.createElement("script");
          s.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
          s.onload = res; s.onerror = rej; document.head.appendChild(s);
        });
      }
      widget = window.turnstile.render(box.querySelector(".cb-turnstile"),
        { sitekey: cfg.turnstile, theme: "light", action: "contact" });
    })().catch(() => {});
    return tsReady;
  }

  opens.forEach((open) => open.addEventListener("click", () => {
    openedAt = Date.now();
    status.textContent = "";
    box.showModal();
    if (inbox()) loadTurnstile();
  }));
  box.querySelector(".cb-cancel").addEventListener("click", () => box.close());
  box.addEventListener("click", (e) => { if (e.target === box) box.close(); });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = new FormData(form);
    const name = (f.get("name") || "").trim(), email = (f.get("email") || "").trim(),
          message = (f.get("message") || "").trim();
    if (!name || !email || !message) { status.textContent = "Please fill in your name, email and comments."; return; }
    if (!form.querySelector('[name="email"]').checkValidity()) { status.textContent = "Please check your email address."; return; }
    if (!inbox()) { status.textContent = "Messages can't be sent just now. Please try again later."; return; }
    send.disabled = true; status.textContent = "Sending…";
    try {
      const r = await fetch(inbox() + "/contact", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name, email, message, website: f.get("website") || "",
          elapsed: Date.now() - openedAt, page: location.href,
          turnstile: widget !== null && window.turnstile ? window.turnstile.getResponse(widget) : "",
        }),
      });
      const out = await r.json().catch(() => ({}));
      if (!r.ok || !out.ok) throw new Error(out.error || "The message could not be sent. Please try again.");
      form.reset();
      status.textContent = "Thank you. Your message was sent to Avi and Jaime.";
    } catch (err) {
      status.textContent = err.message;
    } finally {
      send.disabled = false;
      if (widget !== null && window.turnstile) window.turnstile.reset(widget);
    }
  });
})();
