# Visual sourcing (pluggable asset modes)

The profile's `visuals.mode` picks the mode. Whatever the mode, two rules are universal:
1. **Visual-first gate**: NEVER write a script until at least `formats.<kind>.min_visuals` high-resolution, aspect-ratio-safe assets for the topic are collected AND verified. Scripts are written around the assets that exist, not the other way round. Run `validate_batch.py --stage assets` before scripting.
2. **Provenance**: every asset has a recorded source URL, creator and licence (`credits.json`, plus `credits_manual.txt` for hand-added files). An asset without a record does not ship.

"Verified" means a human or Claude looked at it (contact sheet) and confirmed: right subject, right era or style, usable crop for the video's aspect ratio (9:16 needs a subject that survives a tall centre crop; avoid wide group shots and text scans), no watermark, no modern colour photo in a period scene, no diagram posing as a photo.

## Modes

### public_domain_archive (history, economics, biography)
Order of trust: Openverse (licence `pdm` / `cc0` filter only), Wikidata P18 image of the exact entity, Wikipedia `File:` exact lookups, Smithsonian Open Access (CC0), Internet Archive / Flickr Commons ("no known restrictions"), National Archives, NYPL, then images used in the matching Wikipedia article.
- Accept: public domain, CC0, "no known restrictions".
- Reject: CC BY and CC BY-SA (attribution/share-alike obligations make them unsafe for a template pipeline), stock-licence photos for period scenes, anything whose licence you cannot read.
- Named people, firms and buildings: use exact lookups only (Wikidata / `File:` titles). Fuzzy keyword search returns the wrong person.
- A lead image that is CC BY-SA is correctly refused; add plain-word fallback queries so other sources get searched.
- Do not scrape sites that serve bot checks (e.g. loc.gov) or bypass blocks. Fetch those pages with the browser tool only if the profile allows it.
- Recent events (post-1990s) often have no public-domain photos: plan on text/graphic cards for those scenes and keep the graphics share under the profile cap, or choose a topic with better assets.

### sec_data_charts (finance, economics)
- Data from primary sources (SEC EDGAR, FRED, BLS, company filings); the chart IS the visual. Record the series id, date range and URL.
- Charts must be drawn from the real series, never invented; label units and dates.

### stock_broll (tech, lifestyle, rankings)
- Free-licence stock (Pexels, Pixabay, Coverr). Their licences are free but not public domain: record the licence and obey its restrictions (no standalone redistribution). Never use stock for scenes presented as real historical footage.

### ai_render / local_3d (animated explainers, 3D history)
- Locally rendered scenes (Blender, etc.) or AI stills. Realistic AI imagery of real people or real events presented as genuine is forbidden; stylised/diorama content is fine.
- Tell the owner which uploads need YouTube's "altered or synthetic content" box ticked.
- Render at the final aspect ratio; verify frame composition on a still before rendering the whole video.

### screen_capture (software, tech breakdowns)
- Only capture apps and sites you may show; blur private data; record the product and version.

### custom_folder
- The owner supplies `assets/<topic>/`; the gate still counts files and the credits file records where each came from.

## Review loop (every mode)
1. Fetch.
2. Build contact sheets (labelled grids) and look at them.
3. Reject mismatches, then re-count: the gate is on the count AFTER rejections.
4. Only then write the script, naming each scene's visual from the surviving assets.

## Graphics share
Motion graphics (stat cards, charts, maps, quote cards) fill gaps but may not lead. Enforce `max_graphics_share`; if a scene has no real asset, shorten the scene or drop it instead of padding.
