# Research brief — batch 016 (Claude research subagent, 2026-12)

Batch 016 splits the work three ways to save Claude usage (user decision 2026-12-03: "并行,但是节省一点,可以东西多一点给Gemini写然后你检查"):

1. **Research (you):** facts, sources actually read, the runnable example, and metadata.
2. **Drafting (Gemini, run by the main session):** the zh and en articles are written from your fact sheet.
3. **Checking (a separate Claude subagent, per `CHECKER.md`):** re-verifies everything against the sources and code.

So your fact sheet must be complete and precise enough that a writer who cannot browse can produce a correct article.

Repo: `/Users/horacedong/Desktop/Github/AI-Wiki`. Skim first: `AGENTS.md`, `docs/governance/RESEARCH.md`, `docs/governance/CONTENT-QUALITY.md`, `docs/EDITORIAL.md`, and `BRIEF.md` in this folder (the article rules the draft must meet). Look at one published pair as the target: `src/content/articles/en/rl-evaluation.mdx` (and its zh twin), and how it appears in `src/data/sources.ts`, `src/data/topic-guides.json`, `src/data/checks.ts`, `src/data/aliases.json`, `src/data/relationships.ts`.

## Hard rules (same as BRIEF.md)
- Fact cutoff **2026-09-04**. Nothing after it.
- ≥2 sources per topic that you ACTUALLY read with WebFetch (original papers, standards, official docs, fixed-commit files). Record exactly which pages/sections you read; never claim more. No invented papers, authors, dates or numbers.
- No copying of upstream text or code; quotes ≤15 words, rarely.
- Agent topics: no real LLM or network calls in code; deterministic original simulations, labelled as such.
- AI-written; never call anything human or expert review.

## Output — only inside `editorial/pending-016/claude-016/<topic>/`
Do not touch `src/`, `docs/`, `scripts/`, `tests/` or other topics' folders.

1. `facts.md` (English), with these parts:
   - **Scope**: what this topic covers and what belongs to neighbouring catalogue topics (name them by ID).
   - **Kind and level**: `concept|history|engineering`; level from `src/data/topic-guides.json` vocabulary.
   - **Key claims**: numbered, each one sentence, each tagged with `[source-id §/p. locator]`. Include definitions, the main mechanism, history/dates where relevant, limits and failure modes. 15–30 claims.
   - **Equations**: the display equations the article should use, in LaTeX, with symbol definitions (same in both languages).
   - **Worked example**: what `example.py` demonstrates, and the exact numbers it prints that the prose should quote.
   - **Exercises**: ≥4 with full worked answers (1 understanding, 1 hand calculation or evidence judgment, 1 boundary/counterexample, 1 transfer/method choice). Hand calculations must be checkable.
   - **Chinese terminology**: term table (English → Chinese) for every technical term, consistent with existing zh articles (grep `src/content/articles/zh` for prior usage).
   - **Pitfalls for the writer**: claims that are easy to overstate.
2. `example.py`: CPython 3.12 + numpy 1.26 only (stdlib preferred), deterministic, < 5 s, English comments or none. `example.stdout.txt` = its actual output (run it).
3. `data.json`: exactly the schema in `BRIEF.md` (sources rows with `-scoped-016` IDs unless reusing an existing ID you actually read; guide; check quiz; aliases; prerequisites and related that exist in `src/data/catalogue.txt`, mostly already-written topics, no cycles; sourceChecks with exact locators and what was NOT read; authorNotes).

Do not write `en.mdx` or `zh.mdx`. Reply briefly: topics done, sources (id + what was read), anything weak or unverified.

## Python environment (batch 016)
Run every example with the pinned interpreter `/private/tmp/claude-501/-Users-horacedong-Desktop-Github/7f85e552-8489-4a34-a544-f902fa3031c1/scratchpad/np126/bin/python` (numpy 1.26.4, as CI pins in requirements-examples.txt). The system python has numpy 2.x, which can print different digits.
