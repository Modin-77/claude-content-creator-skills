/* Paginated audit of scheduled uploads. Run in Studio on  Content > Shorts (or Videos) with the list sorted by date.
 * Walks every page, counts rows per scheduled date, and returns JSON like {"Jan 7, 2027":2, ...,"other":3}.
 * Compare against profile.schedule.per_day: any date with fewer (or more) rows is a gap or a duplicate.
 * Reads only the visible text; changes nothing. Brittle selectors: ytcp-video-row, #navigate-after (Studio 2026-11).
 * NOTE: rows are counted per page load; if a page fails to advance the loop stops, so check that the page count matches the footer total.
 */
(async () => {
  const counts = {}, seen = new Set();
  for (let page = 0; page < 40; page++) {
    for (const r of document.querySelectorAll("ytcp-video-row")) {
      const t = r.innerText.replace(/\s+/g, " ");
      if (seen.has(t)) continue;                     // same row seen twice if a page did not advance
      seen.add(t);
      const m = t.match(/Scheduled\s+([A-Z][a-z]{2} \d+, \d{4})/);
      const k = m ? m[1] : "other";
      counts[k] = (counts[k] || 0) + 1;
    }
    const next = document.querySelector("#navigate-after");
    if (!next || next.disabled || next.getAttribute("aria-disabled") === "true") break;
    next.click();
    await new Promise(r => setTimeout(r, 3500));
  }
  return JSON.stringify(counts);
})();
