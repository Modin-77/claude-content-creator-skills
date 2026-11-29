# Studio publishing: scheduling, upload automation, audit, relink, cleanup

## 1. Timezone-aware scheduling
- The profile has an owner timezone (what Studio shows) and an audience timezone (when viewers are awake). Slots are written as LOCAL times in the audience timezone, and `scripts/schedule.py` converts with the IANA database, so daylight-saving changes (US clocks change in March and November) are handled. Example: 12:00 and 20:00 US Eastern are 22:00 same day and 06:00 next day in Pakistan during US winter time, and one hour earlier in US summer time.
- Studio's scheduler works in the owner timezone. `up_next.py` therefore prints date/time in the owner timezone.
- Two items per day: count per OWNER-local date, because that is what Studio's list shows.
- Do not schedule a Short's Related video to a long video that is still private/scheduled; YouTube only accepts public or unlisted targets.

## 2. Upload automation (Claude in Chrome)
Prerequisites: Chrome with the extension connected and signed in to Studio. If two browsers are connected, select the one that is open; if the user closed it, list connected browsers again.
1. Open Studio > Create > Upload videos (once). Inject `scripts/studio/studio_helper.js` with the javascript tool.
2. Get payloads: `python scripts/up_next.py --profile <name> N`.
3. Per video: `find "hidden file input"` -> `file_upload` the encoded file -> `UP.A(P)` -> real `Return` key -> `UP.B(P)` -> `UP.reopen()`.
4. After each confirmed schedule, tick the row: `python scripts/up_next.py --profile <name> mark <folder>`.
Hard-won details:
- Refs from `find` are valid only right after the call.
- Long text through key events times out; the helper uses `execCommand('insertText')`.
- A synthetic Enter does not commit the date; use a real keypress.
- `eval` and `new Function` are blocked by Studio's CSP; edit the helper file instead of patching live.
- Normalise whitespace before comparing displayed date/time (Studio inserts non-breaking spaces).
- The helper stops (returns STOP) if paid-promotion or AI-disclosure answers, date, time or title differ from the payload. Do not override it silently.
- "Keep this browser tab open until uploading completes" appears for processing; do not navigate away until the confirmation text appears.
- Each upload is about one tool batch (5 calls); do batches of several videos per session and tick as you go so a usage-limit cutoff loses nothing.
- Mind the user's usage limit; build everything that does not need rendering/uploading first when a limit is close.

## 3. Audit: paginated row verification
After the last upload, never trust the helper's confirmations alone:
1. Open Content > Shorts (or Videos), sort by date.
2. Run `scripts/studio/audit_scheduled.js` through the javascript tool. It walks every page and returns scheduled counts per date.
3. `python scripts/audit_compare.py --profile <name> --counts '<json>' --from <date> --to <date>` lists every gap or duplicate day.
4. Open 2-3 videos from different dates and confirm: date and time, title, tags saved, paid-promo = No, altered content answer, description with disclaimer, processing finished.
5. Any video still "processing" after upload may still publish; check again later before cleanup.

## 4. relink_schedule.md (long-to-short cross-links)
Template: `templates/relink_schedule.md`. For every long video, list its Shorts and the date the long video goes public. Once the long video is public or unlisted, open each of its Shorts in Studio and set Related video. Tick each row when done. Log Shorts that have no long video yet in a "no long video yet" section so they are not forgotten; revisit when the matching long video exists.

## 5. Post-verification cleanup
Only after step 3-4 passed:
`python scripts/cleanup.py --profile <name> --all --spot-checked` (dry run), then add `--yes`.
It deletes only the profile's named generated folders/files and keeps the final video, scripts, facts, credits, sources and upload data. Check free disk space before and after.

## 6. Hand-off report (when the owner is not watching)
Say plainly: how many scheduled, date range, verified per-day count, any item that is weak (thin images, over the length target), anything not done (cleanup, relinks), and when the queue runs out so the next batch can start in time.
