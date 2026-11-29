# Research, outliers and hooks (any niche, channels under 10k subs)

## 1. Find outliers, not averages
An outlier is a video that beat its OWN channel's typical views by a wide margin. For a small channel, copy the structure of videos from channels of a similar size, not mega channels (their reach comes from the audience, not the video).

Method (free, repeatable):
1. List 15-25 channels in your niche with under about 50k subs, plus a few mid-size ones. Prefer channels started in the last 2 years.
2. For each, open the Videos tab sorted by Popular and compare to the channel's median recent video. Flag anything at 5x the median or more.
3. If a YouTube Data API key is available (kept in `.env`, never printed), batch this: `search.list` costs 100 quota units per call of a 10,000/day budget, so plan about 50-60 searches a day; `videos.list` is cheap (1 unit) and returns views, likes, duration.
4. Record each outlier as: topic, title structure, thumbnail idea (describe it, never copy it), length, views vs channel median, upload age. Save in `research/outliers.md`.
5. Look for repeats: the same topic or title shape winning on 3+ unrelated channels is a pattern. One-off hits are luck.
6. Check search demand too: YouTube search autocomplete and "people also ask" for the topic. Search titles (specific, keyword-first) and browse titles (curiosity, no keyword) behave differently; Shorts mostly live in the feed (browse), so lead with the hook, not the keyword.

Honest limits: outlier lists describe what already worked for someone else. They raise the odds, they do not guarantee views. Treat creator advice about "the algorithm" as folklore unless YouTube itself (Creator Insider, Help Center) says it.

## 2. Topic scoring (1-5 each, pick the top of the batch)
- Stakes: money, power, survival, a reversal
- Specific number or date you can put in the first line
- Familiar name or object the audience already knows (a brand, a person, a disaster)
- Visual availability: can you find at least the profile's `min_visuals` verified assets? If not, the topic is not ready (see visual-sourcing.md)
- Provable: every claim can be sourced (facts gate)
- Distinct angle from your last 10 videos (avoid template-identical episodes; repetitive formulas risk YouTube's inauthentic-content policy)

## 3. Hooks
Rules that held across Batch 1:
- Line one is mid-action or a hard number. Never "Welcome", "In this video", or a title card.
- First visual within the profile's `first_visual_seconds`.
- Promise a payoff that the video actually delivers (titles and thumbnails must match the video: misleading metadata is a policy risk).

Hook shapes (pick one per video, vary them across a batch):
1. **Number collision**: "$1 million. That's all Xerox asked for in return."
2. **Date + consequence**: "March 9, 2023. Over $40 billion left one bank in a single day."
3. **Inversion**: "The biggest bank failure of the year started with a good news press release."
4. **Open question**: pose a question the video answers at the end.
5. **Cold scene**: drop into a moment already in progress ("The engines were already on fire when the crew...").
6. **Countdown / ranking** (list niches): state the stakes of #1 before starting #10.

## 4. Loops and retention
- **Open loop**: promise something to come ("and the third mistake nearly ended the company") and pay it off later.
- **Turn every 60-90 s (long) / every 2-3 sentences (Shorts)**: a reversal, a new number, a new character.
- **Loop ending (Shorts)**: the last line echoes the first so autoplay feels seamless. Validate by checking that the last sentence shares a key word with the opening (validate_batch.py does this when the profile enables it).
- **Long ending**: point to the next video as a continuation of the story, not "like and subscribe".
- Shorts feed viewers rarely convert to subscribers on their own; link each Short to its matching long video (Related video) once that video is public or unlisted.

## 5. Script rules that make validation easy
- Numbers and dates as digits.
- One idea per scene; the first line of each scene names its visual.
- Write to the profile's word window, then measure; do not guess seconds (see quality-and-duration-gates.md).
