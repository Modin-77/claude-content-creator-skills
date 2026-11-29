# Quality and duration gates

## 1. Fact verification (small batches)
- Verify in blocks of `facts.batch_size` (15-20) topics or claims at a time. Large blocks get skimmed and errors slip through.
- `facts.md` line format: `- [STATUS] claim | scene N | url1 ; url2`. STATUS is VERIFIED, CORRECTED (the line states the corrected value and the script already uses it), REMOVED, or UNVERIFIED (blocks rendering).
- Key claims need two independent reliable sources (primary documents, government/central-bank archives, university or museum sites, major newspapers, established reference works). Wikipedia alone does not count for a key claim.
- Every number and date in the narration must appear in a VERIFIED or CORRECTED line, in the same form the narration uses. Narration words like "about" or "over" must match the source ("over $40 billion" vs "$42 billion": write both honestly).
- Quotes: exact wording, original speaker, date. If a quote cannot be traced to a primary source, remove it.
- For high-stakes claims (deaths, crimes, accusations, named people, legal outcomes) use a SEPARATE subagent that never saw the script, give it only the claims, and record its verdict next to each line.
- Topic lists from another AI (Gemini, ChatGPT) contained wrong dates, merged events and unsupported numbers in Batch 1. Treat them as leads, never as facts; expect to correct or drop some topics.

## 2. Word count to seconds (so no Short overshoots)
Do not guess duration. Calibrate:
1. Render 5-10 finished items with your chosen voice and speed.
2. `python scripts/validate_batch.py --profile <name> --calibrate` prints words/second.
3. Put that into `formats.<kind>.wps_estimate` and size `words_max` so that `words_max / wps_estimate` is at least 3 seconds under `seconds_max` (room for a slower sentence or two).
4. `validate_batch.py --stage script` rejects any script whose words exceed the window or whose estimated seconds exceed the cap, BEFORE audio is generated.
5. After narration is generated, the real duration from timing/audio is authoritative. A Short that renders over the cap is trimmed (cut a clause, not a number) and re-narrated.
Batch 1 lesson: a 70-105 word window let 7-8 Shorts run 43-45 s against a 42 s cap. The tightened window is 85-95 words at about 2.4 w/s.

## 3. Hard duration gate
- Shorts: `seconds_min..seconds_max` of narration; the encoded upload file is checked with ffprobe (end card allowance added). Never open Studio until `validate_batch.py --stage render` exits 0.
- Long videos: never below `seconds_min` (the channel's rule is 7:00). A render below the floor is refused, not "fixed in Studio".
- Encoded Short size under `encode.max_mb`.

## 4. Pre-upload audio and framing checks
- Loudness near `audio.loudness_lufs` (-14 LUFS for YouTube), music under the voice, no clipping.
- Pronunciation: add misread names/acronyms to the profile's pronunciation file (spoken text only; captions keep the real spelling) and re-listen to those lines.
- Frames: look at stills of the hook (0-3 s), a mid scene, a text/graphic scene, and the last 3 s. Check no cut-off text at 9:16 safe margins, no wrong labels, no placeholder text, hook text readable on a phone.
- Captions/SRT exist if the profile uses them.
- Thumbnails (long videos): `variants` files, at most `max_words` words, text provable from the video, under `max_bytes`.
- Metadata: title within `title_max_chars`, disclaimer present when required, tags within limits and no competitor names, description under the limit.
- Policy check per profile: originality (not template-identical to the last videos), no advice, no fake claims, no graphic content, correct AI-disclosure decision.

## 5. Written review
Record a short `review.md` per item (one line per check with PASS/FAIL and evidence) before scheduling. The channel's own long-video gate refuses to build the upload sheet without `REVIEW: PASSED`.
