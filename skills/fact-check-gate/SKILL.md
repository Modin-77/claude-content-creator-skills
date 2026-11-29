---
name: fact-check-gate
description: Verify every number, date, name and quote in a script against reliable sources before it is narrated, rendered or published. Writes a facts.md in batches of 15-20, uses an independent checker for high-stakes claims, and blocks the script with a script (check_facts.py) until every claim is VERIFIED/CORRECTED/REMOVED with source URLs. Use for documentary, explainer, history, finance, science or any narrated content where accuracy matters.
---

# fact-check-gate

A script does not move on to audio, video or upload until it passes this gate. The gate has two halves: a human-style verification process (the playbook) and a mechanical check (`scripts/check_facts.py`) that proves nothing numeric or quoted was left out of the facts list.

## When to run
After the script is written, before narration. Run again after ANY edit that changes a number, date, name or quote.

## Process
1. **Extract claims.** List every number, date, name, quote and statistic in the narration (digits, amounts, percentages, "first", "largest", rankings). One line each in `facts.md`:
   `- [STATUS] claim text | scene N | https://source1 ; https://source2`
   Use `templates/facts.md`. Mark high-stakes claims (deaths, crimes, accusations, named people, legal or medical or financial outcomes) as `[VERIFIED][KEY]`.
2. **Verify in batches of 15-20 claims.** Smaller batches get real attention. For each claim search for sources (see `references/verification-playbook.md`), compare, and set the status:
   - VERIFIED: sources agree with the claim as worded.
   - CORRECTED: the claim was off; the line states the corrected value AND the script is edited to use it.
   - REMOVED: cannot be confirmed; cut or reword it in the script.
   - UNVERIFIED: not checked yet. This blocks.
3. **Independent check for KEY claims.** Spawn a separate subagent that has NOT seen the script. Give it only the claims and ask it to find its own sources and say CONFIRMED / WRONG (with the right value) / CANNOT CONFIRM. Record disagreement honestly; the more cautious version wins.
4. **Run the gate:** `python scripts/check_facts.py <folder>`. Fix every FAIL line, re-run until PASS.
5. **Report.** Tell the user how many claims were corrected or removed (that number shows the checking was real), and name anything that rests on a single source.

## Rules
- Wording in the narration must match the verified line ("over $40 billion" and "$42 billion" are different claims; write what the source supports).
- Quotes need exact wording, original speaker and date from a primary or reputable source. If you cannot trace a quote, remove it.
- Never pad `facts.md` with claims you did not search. UNVERIFIED stays UNVERIFIED until checked.
- AI-generated research (from any model) is a lead, not a source. Verify it like anything else.
- The gate proves coverage, not truth. Say so when reporting.

## Files
- `scripts/check_facts.py`: the gate (standalone, no dependencies; `--json` for tooling)
- `references/verification-playbook.md`: how to verify, source ranking, common failure modes
- `templates/facts.md`: starting file
- `examples/pass/`, `examples/fail/`: working and failing samples (CI runs both)
