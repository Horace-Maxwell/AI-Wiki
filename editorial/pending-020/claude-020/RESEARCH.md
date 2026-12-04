# Research brief — batch 020 (Claude research subagent, 2026-12)

Batch 020 workflow (2026-12-04, same as batches 018–019; the user said to finish everything without asking): **one subagent researches and writes** each pair of topics, then a **separate subagent checks** them per `CHECKER.md`, then the main session integrates with the full checks. There is no Gemini style pass.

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

## Output — only inside `editorial/pending-020/claude-020/<topic>/`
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
3. `data.json`: exactly the schema in `BRIEF.md` (sources rows with `-scoped-020` IDs unless reusing an existing ID you actually read; guide; check quiz; aliases; prerequisites and related that exist in `src/data/catalogue.txt`, mostly already-written topics, no cycles; sourceChecks with exact locators and what was NOT read; authorNotes).

Do not write `en.mdx` or `zh.mdx`. Reply briefly: topics done, sources (id + what was read), anything weak or unverified.

## Python environment (batch 020)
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

## Lessons from batches 018–019 (writers)

- Name unpublished siblings neutrally as inline code, for example "See also `fairness-tradeoffs`." Do not write "a later article will cover `x`": the end-of-batch correction turns sibling mentions into links, and "later" wording goes stale once they publish.
- If you pick a random seed so a toy result looks representative or makes a point, say so in the article itself next to the number, not only in authorNotes.
- A claim that rests on a run whose output the example does not print (a power simulation you ran on the side, a seed sweep) is dropped by the checker. Print it or leave it out.
- Source rows in src/data/sources.ts come in two formats (one-line double-quoted, and an older multi-line single-quoted one). Search for an ID in both before creating a new row.
- Topics in this batch touch people's credit, health, jobs and legal rights. Describe what the cited sources found and what is contested; do not give advice to individuals, and keep claims about specific companies or products to what a source you read states.

## Scratch files

Keep temporary files in your own subfolder of the session scratchpad, named after your topics (for example `scratchpad/020-<topic1>-<topic2>/`). Other agents run at the same time and share the scratchpad root, so a file there can be overwritten.

- Do not open a refused or bot-checked page in a browser (built-in or otherwise) to get past the check; that is the same workaround. Leave the source unread.

## Additions for batch 020

- Security topics (adversarial examples, poisoning, backdoors, prompt injection, jailbreaks, model extraction and inversion, red teaming, misuse): explain at the conceptual level of the cited papers, with emphasis on evaluation and defence. No working attack code against real systems, no jailbreak prompts, no step-by-step instructions for causing harm. Toy examples on synthetic data are fine.
- Governance and law (EU AI Act, global governance, copyright, consent, accountability, audits): describe only what dated official texts or read sources state, attributed; no legal advice; no current-status claims beyond dated sources; nothing after 2026-09-04.
- Contested or speculative topics (alignment, societal scenarios, AGI, open problems, AI and labour, environmental impacts): present positions as attributed positions and evidence as evidence; separate measured findings from forecasts.
- US dollar amounts as "USD", never bare dollar signs (they render as math).
- If you used a random seed or changed the example after seeing results, say so in the article text; claims resting on runs the example does not print are dropped.

## Change from 2026-12-04: Gemini (Neon) writes the article prose

The user asked that article prose be generated in the Gemini app (Neon model). From now on the Claude research subagent produces ONLY `facts.md`, `example.py`, `example.stdout.txt` and `data.json` (Step 1), and does NOT write en.mdx/zh.mdx. Make facts.md complete enough to write from: every fact with its source locator, every hedge, the en and zh titles and one-sentence descriptions you propose, the article level and kind, the source URLs for reference links, which published articles to link and which sibling topics to name as inline code, and an outline of the six sections with the key point of each. The main session then has Gemini write the articles from these files per `GEMINI-WRITER.md`, injects the exact code and output, and an independent Claude checker verifies everything.
