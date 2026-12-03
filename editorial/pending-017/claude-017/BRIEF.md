# Writer brief — batch 017 (Claude, 2026-12)

You are writing complete bilingual (zh + en) encyclopedia articles for the AI-Wiki repo at
`<repo>`. Read before writing (in this order, skim where long):
`AGENTS.md`, `docs/governance/CHARTER.md`, `docs/governance/BILINGUAL.md`, `docs/STYLE.md`,
`docs/governance/RESEARCH.md`, `docs/governance/CONTENT-QUALITY.md`. Then study ONE published pair end to end as the
quality and format reference: `src/content/articles/en/rl-evaluation.mdx` and `src/content/articles/zh/rl-evaluation.mdx`
(also look at `hierarchical-rl` for a second example). Look at how `rl-evaluation` appears in
`src/data/sources.ts`, `src/data/topic-guides.json`, `src/data/checks.ts`, `src/data/aliases.json`,
`src/data/relationships.ts` and `src/data/reviews.json` — you must produce the same kinds of entries.

## Hard rules
- Fact cutoff is **2026-09-04**. Do not describe events, versions or products after that date.
- Every article cites ≥2 sources you ACTUALLY read (use WebFetch on official PDFs / arXiv / official docs / fixed-commit
  GitHub files). Record exactly which pages/sections/lines you read in the source note and the review locator. Never claim
  to have read more than you did. Prefer original papers, standards, official docs. Do not invent papers, dates, numbers.
- Do not copy upstream text or code. Quotes ≤ 15 words, rarely.
- No fabricated anecdotes; label synthetic examples as synthetic. Small toy results are not industry performance.
- Agent topics: do NOT call any real LLM or network in code. Use deterministic, original simulations (scripted policies,
  toy environments) and say so plainly.
- Written by an AI. Never describe checks as human or expert peer review.

## Article format (validator: `scripts/validate-content.ts`)
- File frontmatter is a single JSON object between `---` lines, fields like rl-evaluation:
  `topic, locale, title, description, kind (concept|history|engineering), level (match topic-guides level vocabulary),
  sources[], version: 1, review: "written"` — leave `review` as `"written"`; the integrator flips it to checked
  after an independent check and adds reviewedAt/reviewMethod/reviewRecord.
- Body must contain `<h2 id="...">` sections with these anchors, same order in both languages:
  `intuition`, `theory`, `implementation`, `limitations`, `exercises`, `research` (you may add others, identical in both).
- Exactly one or more ```python fenced blocks. The code must be **byte-identical** between zh and en (comments too —
  write code comments in English, or avoid comments). It must run with CPython 3.12 + numpy 1.26 only (stdlib preferred),
  finish in < 5 s, be deterministic (fixed seeds), and print the numbers the article quotes. Run it yourself and make
  every number in the prose match the actual output.
- Display equations `$$...$$` must be identical between languages (whitespace-insensitive).
- Same source ID set in both languages. Inline citation links use the reference-link style seen in the examples.
- ≥4 exercises with explained answers (basic understanding, hand calculation/evidence judgment, boundary/counterexample,
  transfer/method choice), same in both languages; follow the answer-label convention used in existing zh/en articles.
- MDX pitfalls: in Chinese text a bare `<` followed by a letter breaks MDX — write `&lt;` or put it in math. Avoid `{`/`}` in
  prose outside math/code. Do not put `TODO`, `FIXME`, `Lorem ipsum` anywhere.
- Length: comparable to existing articles (roughly 15–25 KB per language). Chinese must be a full translation, not a summary.
- No figures are required (do not create SVGs).

## Output — write ONLY inside `editorial/pending-017/claude-017/<topic>/`
Do not edit anything under `src/`, `docs/`, `scripts/`, `tests/` or other topics' folders. Per topic produce:
- `en.mdx`, `zh.mdx`
- `data.json` with:
  ```json
  {
    "sources": [ [id, title, authors, url, kind, year, "YYYY-MM-DD accessed", {"zh": "...", "en": "..."}] ],
    "guide": {"level": "...", "objectives": [{"zh": "...", "en": "..."}, {"zh": "...", "en": "..."}], "sources": [ids]},
    "check": {"question": {...}, "options": [{...},{...},{...}], "answer": 0, "explanation": {...}},
    "aliases": ["English name", "中文名", "..."],
    "prerequisites": ["existing-topic-id", "..."],
    "related": [["this-topic", "other-existing-topic"]],
    "sourceChecks": [{"source": id, "locator": "exact pages/lines read and what was checked; what was NOT read"}],
    "authorNotes": "what the code demonstrates, its limits, and anything a checker should look at hard"
  }
  ```
  Source IDs: lowercase kebab, unique, suffix `-scoped-017` (check `src/data/sources.ts` that the ID is new; you may reuse
  an existing source ID instead of creating a duplicate if you actually read it). `kind` ∈ paper|book|course|documentation|archive|project.
  Accessed date = today's real date. Prerequisites/related must be existing catalogue IDs (`src/data/catalogue.txt`),
  must not create cycles, and should mostly point to already-written topics.
- `example.py` = exact copy of the python block, and `example.stdout.txt` = its actual output.

When done, reply with: topics finished, sources used (id + what was read), anything unverified or weak. Keep the reply short.

## Python environment (batch 017)
Run every example with the pinned interpreter `/private/tmp/claude-501/-Users-horacedong-Desktop-Github/7f85e552-8489-4a34-a544-f902fa3031c1/scratchpad/np126/bin/python` (numpy 1.26.4, as CI pins in requirements-examples.txt). The system python has numpy 2.x, which can print different digits.

## Readability first (user's direction, 2026-12-03; D012)
The wiki's purpose is that anyone can get into AI as fast as possible, so it must be as easy to read as possible. Follow the "Readability first" rules at the end of `docs/STYLE.md`: a two-or-three-sentence plain summary at the very start of the intuition section; short sentences (English average under 20 words, nothing over 30; Chinese under about 50 characters); one new idea per paragraph; every term defined in plain words on first use; example before abstraction and a plain one-sentence reading after every display equation; citations at paragraph ends in the opening, with detailed attributions moved to theory/limitations (caveats that qualify a claim stay next to it). Facts, sources, hedges that matter and bilingual parity are unchanged.

## Chinese bold labels (render rule, added during group D)

In zh.mdx, a bold label that ends in Chinese punctuation and is followed directly by text (for example `**要点。**后文`) does not render: the asterisks show up literally. Write such labels as `<strong>要点。</strong>后文`. Plain `**术语**` surrounded by spaces or ordinary text is fine.
