# Verification playbook

## Source ranking (best first)
1. Primary records: government and central-bank archives, court filings, regulator press releases, company filings (SEC EDGAR), original documents.
2. Institutions: universities, museums, libraries, national archives, scientific journals.
3. Established news and reference works with named reporting (major newspapers, encyclopedias with editorial review).
4. Wikipedia: fine to find leads and cited sources; do not use it alone for a KEY claim, and prefer the cited source it links to.
5. Blogs, forums, social posts, AI chat answers: leads only.

Two independent sources for KEY claims. "Independent" means not copying each other: two articles quoting the same press release are one source.

## Procedure per claim
1. Write the claim exactly as the narration says it.
2. Search for the specific number/date plus the entity, not the story.
3. Open the source; find the sentence. Copy the figure as the source states it (units, date, "about", "over").
4. Compare: exact match -> VERIFIED. Different value -> CORRECTED (edit the script). No source found after two honest tries -> REMOVED or soften the wording to what is supported.
5. Record URLs of what you actually read.

## Common failure modes (seen in practice)
- **Merged events:** two similar incidents blended into one claim. Check dates.
- **Rounded or reframed numbers:** "$1.7 billion" vs "close to $1.7 billion"; "over 40" vs "about 42". Use the source's own qualifier.
- **Peak vs close, nominal vs real, intraday vs closing:** finance stats shift by definition; name the definition.
- **"First/largest/only":** superlatives need a source that says it, with scope ("largest US bank failure at the time").
- **Misattributed quotes:** famous lines often belong to someone else or never happened; trace the earliest source.
- **Attribution to people for decisions made by institutions** and vice versa.
- **Anachronisms:** modern terms or currency values in historical scenes.
- **AI-written topic lists:** frequently contain wrong dates and invented details. Expect corrections; dropping a topic is a fine outcome.

## Independent checker brief (for KEY claims)
Give a fresh subagent only this: the list of claims (no script, no narration), and "For each claim, find your own sources and answer CONFIRMED, WRONG (give the correct value and source) or CANNOT CONFIRM. Do not assume the claim is true." Compare answers to your own; any disagreement is resolved toward the more cautious wording.

## Reporting
State: total claims, how many CORRECTED and REMOVED, which rest on one source, which came from the independent checker. A gate that never corrects anything was probably not checking.
