# Checker brief — independent AI technical check (batch 015, Claude)

You did NOT write these articles. Your job is to find errors, not to praise. Repo: `<repo>`.
Read `editorial/pending-015/claude-015k/BRIEF.md` (the writer's rules), `docs/governance/CONTENT-QUALITY.md` and
`docs/governance/BILINGUAL.md` first.

For each assigned topic, in `editorial/pending-015/claude-015k/<topic>/`:
1. Run `example.py` with `python3` and compare to `example.stdout.txt`; confirm the python block in en.mdx and zh.mdx is
   byte-identical to `example.py`, and that every number quoted in the prose matches actual output.
2. Re-derive every display equation and hand-calculation in the article and exercises; check exercise answers.
3. Fetch each cited source yourself (WebFetch) at the pages/sections the writer's `sourceChecks` claims, and confirm the
   article's claims attributed to it are actually supported. Flag any claim beyond what was read, wrong dates/authors/
   venues, or anything after the 2026-09-04 fact cutoff.
4. Compare zh and en section by section: same claims, definitions, numbers, exercises, answers, caveats. Chinese must be a
   full translation, not a summary.
5. Check `data.json`: source rows well-formed, prerequisites/related IDs exist in `src/data/catalogue.txt`, quiz answer correct.

If you find problems, FIX them directly in the staged files (en.mdx, zh.mdx, data.json, example.py/stdout) — keep code
byte-identical across languages — and list each fix. If something cannot be fixed (unsupported claim with no source
you can verify), remove or soften the claim.

Then write `review.json` in the topic folder:
```json
{"verdict": "pass" | "fail",
 "reviewedAt": "<today YYYY-MM-DD>",
 "reviewMethod": "One English paragraph like existing reviewMethod fields: 'Independent AI check (Claude subagent, not the author). ...' — what you ran, which source pages you re-read, what you did not check.",
 "checks": [{"zh": "...", "en": "..."}, {"zh": "...", "en": "..."}],
 "fixes": ["..."]}
```
Say plainly it is an AI check, never a human or expert review. Use "fail" only if the article still has a known
factual or computational error you could not fix. Reply briefly: verdict per topic and the fixes made.
