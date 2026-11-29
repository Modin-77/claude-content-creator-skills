/* YouTube Studio upload helper. Paste into the page via the browser tool's javascript executor AFTER opening Studio's upload dialog
 * (re-inject after any page reload; it lives only in the page). Selectors reflect Studio as of 2026-11 and are brittle: if a step
 * reports a missing element, inspect the DOM and fix the selector here, not the workflow.
 *
 * Per-video cycle (Claude in Chrome):
 *   1. file_upload the video into the dialog's hidden file input (run `find "hidden file input"` first, refs change every time)
 *   2. javascript:  window.P = {title, desc, tags, date, time};  await UP.A(P)
 *   3. a REAL keypress of Return (synthetic Enter does not commit the date)
 *   4. javascript:  await UP.B(P)      -> returns the "set to public on <date> at <time>" confirmation or a STOP reason
 *   5. javascript:  await UP.reopen()  -> next upload dialog
 * P.date like "Jan 3, 2027", P.time like "6:00 AM", both in the timezone Studio displays (owner timezone).
 * P.paidPromo / P.altered: "NO" by default; set "YES" only after the profile's disclosure rule says so (then UP.B will STOP; handle by hand).
 */
window.UP = {
  sleep: ms => new Promise(r => setTimeout(r, ms)),
  norm: s => (s || "").replace(/\s+/g, " ").trim(),
  async waitFor(fn, ms = 30000) {
    const t0 = Date.now();
    while (Date.now() - t0 < ms) { const v = fn(); if (v) return v; await this.sleep(300); }
    throw new Error("timeout waiting for element");
  },
  setText(el, text) {
    el.focus();
    document.execCommand("selectAll", false);
    document.execCommand("insertText", false, text);   // typing long text via key events times out; this does not
  },
  async A(P) {
    const boxes = await this.waitFor(() => { const b = document.querySelectorAll("#textbox[contenteditable]"); return b.length >= 2 ? b : null; });
    this.setText(boxes[0], P.title);
    this.setText(boxes[1], P.desc);
    if (!document.querySelector("#tags-container input")) document.querySelector("#toggle-button")?.click();   // "Show more"
    await this.sleep(800);
    const paid = (P.paidPromo || "NO") === "NO" ? "VIDEO_PAID_PRODUCT_PLACEMENT_NO" : "VIDEO_PAID_PRODUCT_PLACEMENT_YES";
    const alt = (P.altered || "NO") === "NO" ? "VIDEO_HAS_ALTERED_CONTENT_NO" : "VIDEO_HAS_ALTERED_CONTENT_YES";
    document.querySelector(`tp-yt-paper-radio-button[name=${paid}]`)?.click();
    document.querySelector(`tp-yt-paper-radio-button[name=${alt}]`)?.click();
    const tagInput = await this.waitFor(() => document.querySelector("#tags-container input"));
    this.setText(tagInput, P.tags);
    this.chk = {
      paid: String(document.querySelector(`tp-yt-paper-radio-button[name=${paid}]`)?.getAttribute("aria-checked")),
      ai: String(document.querySelector(`tp-yt-paper-radio-button[name=${alt}]`)?.getAttribute("aria-checked")),
      title: this.norm(boxes[0].innerText),
    };
    for (let i = 0; i < 3; i++) { document.querySelector("#next-button")?.click(); await this.sleep(1200); }   // details, elements, checks -> visibility
    document.querySelector("#second-container-expand-button")?.click();                                         // "Schedule"
    const timeInput = await this.waitFor(() => document.querySelector("#time-of-day-container input"));
    this.setText(timeInput, P.time);
    document.querySelector("#datepicker-trigger")?.click();
    const dateInput = await this.waitFor(() => document.querySelector("ytcp-date-picker input"));
    this.setText(dateInput, P.date);                 // no Enter here: send a real Return keypress next
    return "A ok";
  },
  async B(P) {
    const dateVal = this.norm(document.querySelector("ytcp-date-picker input")?.value);
    const timeVal = this.norm(document.querySelector("#time-of-day-container input")?.value);
    const c = this.chk || {};
    const wantPaid = (P.paidPromo || "NO") === "NO", wantAi = (P.altered || "NO") === "NO";
    if (c.paid !== "true" || c.ai !== "true" || !wantPaid || !wantAi || dateVal !== this.norm(P.date) || timeVal !== this.norm(P.time) || c.title !== this.norm(P.title))
      return "STOP mismatch " + JSON.stringify({ c, dateVal, timeVal });
    const done = await this.waitFor(() => { const d = document.querySelector("#done-button"); return d && !d.hasAttribute("disabled") && d.getAttribute("aria-disabled") !== "true" ? d : null; }, 120000);
    done.click();
    for (let i = 0; i < 60; i++) {
      const m = document.body.innerText.match(/set to (public|private)[^\n]*/);
      if (m) return m[0];
      await this.sleep(1000);
    }
    return "NO CONFIRMATION";
  },
  async reopen() {
    for (const b of document.querySelectorAll("ytcp-button")) if (/^(Close)$/i.test(this.norm(b.innerText))) b.click();   // share / still-processing dialogs
    await this.sleep(1200);
    [...document.querySelectorAll("ytcp-button")].find(b => this.norm(b.innerText) === "Create")?.click();               // Create has no id
    await this.sleep(800);
    [...document.querySelectorAll("tp-yt-paper-item")].find(i => /Upload videos/i.test(i.innerText))?.click();
    await this.sleep(1500);
    return document.querySelectorAll("input[type=file]").length;
  },
};
"UP ready";
