# Checker brief — independent AI technical check (batch 020, Claude)

You did NOT write these articles. Your job is to find errors, not to praise. Repo: `<repo>`.
Read `editorial/pending-020/claude-020/BRIEF.md` (the writer's rules), `docs/governance/CONTENT-QUALITY.md` and
`docs/governance/BILINGUAL.md` first.

For each assigned topic, in `editorial/pending-020/claude-020/<topic>/`:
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

## Batch 020 note
There is no Gemini style pass this batch (`gemini-edits-020.json` stays empty). Research and writing were done by one writer subagent (`facts.md` is its research record); you are the independent checker.

## Python environment (batch 020)
Run every example with the pinned interpreter `/private/tmp/claude-501/-Users-horacedong-Desktop-Github/7f85e552-8489-4a34-a544-f902fa3031c1/scratchpad/np126/bin/python` (numpy 1.26.4, as CI pins in requirements-examples.txt). The system python has numpy 2.x, which can print different digits.

## Readability (D012, from group C on)
Before writing review.json, make the intuition section and the first paragraph of each other section meet the "Readability first" rules in `docs/STYLE.md` (plain 2–3 sentence summary at the start, short sentences, terms defined on first use, citations at paragraph ends in the opening, a plain reading after each display equation). Edit both languages in parallel, change no fact, number, formula, code or claim-qualifying hedge, and list "readability edits (D012)" in `fixes`. Then do the factual check on the edited text.

## Chinese bold labels (render rule, added during group D)

In zh.mdx, a bold label that ends in Chinese punctuation and is followed directly by text (for example `**要点。**后文`) does not render: the asterisks show up literally. Write such labels as `<strong>要点。</strong>后文`. Plain `**术语**` surrounded by spaces or ordinary text is fine.

## Aliases and stock phrases (added during group F)

Before passing a topic, check that `data.json` aliases are unique ignoring case (the site validator rejects "DAgger" next to "DAGGER"), and that the Chinese text avoids the lint list's stock phrases such as "至关重要". Fix these in the topic folder.

## Lessons carried over from batch 016 (check every one)
- Links only to published articles (check `src/content/articles/<locale>/<slug>.mdx` exists); unpublished topics stay inline code.
- `data.json` aliases unique ignoring case and not already owned by another topic in `src/data/aliases.json`.
- No lint stock phrases (for example "至关重要"); run `node scripts/check-draft-prose.mjs` if unsure.
- zh bold labels ending in Chinese punctuation use `<strong>…</strong>`, never `**…**`.
- Shared source IDs already in `src/data/sources.ts` are reused unchanged; put this topic's locators in `sourceChecks`.
- The research and the writing were done by the same subagent this batch, so check facts.md claims against the sources themselves, not only against the article.
- In `review.json` check and fix text, never write literal Markdown such as two asterisks or backticked patterns: the site's review panel shows that text raw, and the link check fails on stray emphasis markers. Describe such issues in words ("unrendered bold labels").

## Lessons carried over from batches 018–019 (check every one)
- facts.md is committed with the article. If a fix contradicts facts.md, append a short "Checker corrections" section at the end of facts.md stating the corrected fact (do not rewrite the research record above it).
- If a source row in src/data/sources.ts is reused, the draft's row must be byte-identical to it (rows may be in the one-line or the older multi-line format; JSON null equals TypeScript undefined).
- A seed chosen to make a toy look typical must be disclosed in the article text. Claims resting on unprinted runs are dropped.
- Unpublished siblings should appear as neutral inline code ("See also `x`."), not "a later article will cover `x`"; reword if needed.
- Fetch sources only by ordinary means: never spoof a browser user-agent or work around bot checks, paywalls or refusals.
- Sensitive domains (credit, health, employment, law, public services): no advice to individuals; claims about named companies or products only as a read source states them; contested findings presented as contested.

## Scratch files

Keep temporary files in your own subfolder of the session scratchpad, named after your topics (for example `scratchpad/020-<topic1>-<topic2>/`). Other agents run at the same time and share the scratchpad root, so a file there can be overwritten.
- Do not open a refused or bot-checked page in a browser to get past the check.

## Additions for batch 020
- Security topics: no working attack code against real systems, no jailbreak prompts, no harmful step-by-step instructions; remove any you find.
- Governance/law and contested topics: attributed, dated, neutral; forecasts separated from measured findings.
- Bare dollar signs in prose render as math: use "USD".

## Change from 2026-12-04: prose generated by Gemini (Neon)
From this point the en.mdx/zh.mdx prose is generated by the Gemini app (Neon model) from the researcher's facts.md, per `GEMINI-WRITER.md`; the code and output blocks were injected verbatim from example.py / example.stdout.txt afterwards. Check the prose against facts.md AND the sources themselves (Gemini may add claims that are in neither — remove them), check en/zh parity closely, and say in `reviewMethod` that the prose was generated by Gemini (Neon) and checked by you.
