# Research brief — batch 018 (Claude research subagent, 2026-12)

Batch 018 workflow (2026-12-03, after the user said to finish everything without asking): **one subagent researches and writes** each pair of topics, then a **separate subagent checks** them per `CHECKER.md`. The main session runs a Gemini style pass on the opening sections between writing and checking when the app is free.

1. **Research (you, first):** facts, sources actually read, the runnable example and metadata, following this file.
2. **Writing (you, second):** zh.mdx and en.mdx from your own fact sheet, following `BRIEF.md` in full (including the readability rules and the Chinese bold-label rule).
3. **Checking (a different subagent):** re-verifies everything against the sources and code.

So your fact sheet must be complete and precise enough that a writer who cannot browse can produce a correct article.

Repo: `/Users/horacedong/Desktop/Github/AI-Wiki`. Skim first: `AGENTS.md`, `docs/governance/RESEARCH.md`, `docs/governance/CONTENT-QUALITY.md`, `docs/EDITORIAL.md`, and `BRIEF.md` in this folder (the article rules the draft must meet). Look at one published pair as the target: `src/content/articles/en/rl-evaluation.mdx` (and its zh twin), and how it appears in `src/data/sources.ts`, `src/data/topic-guides.json`, `src/data/checks.ts`, `src/data/aliases.json`, `src/data/relationships.ts`.

## Hard rules (same as BRIEF.md)
- Fact cutoff **2026-09-04**. Nothing after it.
- ≥2 sources per topic that you ACTUALLY read with WebFetch (original papers, standards, official docs, fixed-commit files). Record exactly which pages/sections you read; never claim more. No invented papers, authors, dates or numbers.
- No copying of upstream text or code; quotes ≤15 words, rarely.
- Agent topics: no real LLM or network calls in code; deterministic original simulations, labelled as such.
- AI-written; never call anything human or expert review.

## Output — only inside `editorial/pending-018/claude-018/<topic>/`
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
3. `data.json`: exactly the schema in `BRIEF.md` (sources rows with `-scoped-018` IDs unless reusing an existing ID you actually read; guide; check quiz; aliases; prerequisites and related that exist in `src/data/catalogue.txt`, mostly already-written topics, no cycles; sourceChecks with exact locators and what was NOT read; authorNotes).

Do not write `en.mdx` or `zh.mdx`. Reply briefly: topics done, sources (id + what was read), anything weak or unverified.

## Python environment (batch 018)
Run every example with the pinned interpreter `/private/tmp/claude-501/-Users-horacedong-Desktop-Github/7f85e552-8489-4a34-a544-f902fa3031c1/scratchpad/np126/bin/python` (numpy 1.26.4, as CI pins in requirements-examples.txt). The system python has numpy 2.x, which can print different digits.

## The user's own notes (permission given 2026-12-03)
The user allowed using their Obsidian notes after desensitizing. Relevant sets for this batch:
- `~/Documents/Obsidian Vault ABCDE/Computer Science/06 Graphics, Robotics and Interaction/Robotics Complete Notes/` (42 notes: estimation, filters, localization, SLAM, planning, grasping, locomotion, robot learning)
- `~/Documents/Obsidian Vault ABCDE/Computer Science/04 Machine Learning and AI/Causal Inference Complete Notes/`
- build kits with source lists: `~/Documents/Obsidian Vault ABCDE/.claude/robotics-notes-kit/README.md`, `.claude/causal-notes-kit/`
Use them only for orientation: structure, which sources exist, example ideas, pitfalls. They are NOT citable sources and not evidence: every factual claim in facts.md still needs a published source you fetched and read yourself, with locators. Do not copy note text; write original material. Never carry personal content (names of people, courses, private details, file paths) into the repo. Record in data.json authorNotes which vault notes you consulted, by title only.

## Thread settings (added during batch 018)
Do not set `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS` or similar inside `example.py`. CI and the integration script pin BLAS threads to 1. If an example is slow on your machine, run it as `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 <pinned python> example.py`; the printed output must not depend on the thread count.

## Fetching sources

Fetch sources only by ordinary means. Never spoof a browser user-agent, rotate headers, or otherwise work around a bot check, paywall or refusal. If a site refuses, look for another legitimate copy (author page, arXiv, institutional repository, PMC); if none exists, leave the source unread and make the article claim only what was read.
