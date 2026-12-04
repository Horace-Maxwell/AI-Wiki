# Gemini writer brief — batch 020 article prose

You (Gemini, Neon model) write the English and Chinese article files for ONE topic at a time. The research is already done: a fact sheet, a runnable example and its exact output are in the topic folder. You turn them into two complete, readable encyclopedia articles. An independent Claude agent will afterwards check every claim, number, formula and link against the sources, so accuracy matters more than polish: write only what the fact sheet supports.

## For topic `<topic>`, read these files

1. `editorial/pending-020/claude-020/BRIEF.md` — the full article rules (format, section anchors, exercises, MDX pitfalls, Chinese bold-label rule, length). Follow it exactly, except the parts about researching, running code and writing data.json, which are already done.
2. `docs/STYLE.md` — section "Readability first" (D012): plain 2–3 sentence opening summary, short sentences, every term defined on first use, citations at paragraph ends in the opening, a plain-language reading after each display equation.
3. `editorial/pending-020/claude-020/<topic>/facts.md` — the ONLY source of facts. Do not add facts, numbers, dates, names, quotes or claims that are not in it. Keep every hedge and qualifier ("about", "in their experiments", "the authors argue", "synthetic", "in this toy").
4. `editorial/pending-020/claude-020/<topic>/data.json` — source IDs (`sources[].0`), aliases, level, prerequisites and related topics. Use exactly these source IDs.
5. `editorial/pending-020/claude-020/<topic>/example.py` and `example.stdout.txt` — the program and its exact output. Every number you quote from the example must appear in example.stdout.txt.
6. One published pair as the format model: `src/content/articles/en/data-poisoning.mdx` and `src/content/articles/zh/data-poisoning.mdx`.

## Write exactly two files

- `editorial/pending-020/claude-020/<topic>/en.mdx`
- `editorial/pending-020/claude-020/<topic>/zh.mdx`

If either file already exists, overwrite it completely. Do not create or change any other file.

## Rules that are easy to get wrong

- Frontmatter: one JSON object between `---` lines with `topic, locale, title, description, kind, level, sources, version: 1, review: "written"`, exactly like the model pair. `level` must equal the level in data.json if present, otherwise match the model's vocabulary.
- Sections, in this order, with these exact anchors, identical in both languages: `<h2 id="intuition">`, `<h2 id="theory">`, `<h2 id="implementation">`, `<h2 id="limitations">`, `<h2 id="exercises">`, `<h2 id="research">`.
- In `implementation`, include the program as ONE fenced block starting with ```python and its output as ONE fenced block starting with ```text. Copy them from example.py and example.stdout.txt; they will be replaced by an exact copy afterwards, so do not edit them.
- Display equations `$$...$$` must be identical in both languages.
- Citations use reference links like `[§3.1][biggio]` with `[biggio]: https://...` definitions at the end, taken from facts.md / data.json source URLs. Same sources in both languages.
- Links to other wiki articles: only to articles that exist in `src/content/articles/en/` (format `[text](/en/wiki/<slug>/)` and `/zh/wiki/<slug>/`). Topics that do not exist yet: write their id as inline code, e.g. "See also `ai-audits`." Never write "a later article will cover …".
- Chinese: a full translation of the same content, not a summary; natural Chinese, short sentences (mostly under 50 characters). A bold label that ends in Chinese punctuation and is followed by text must be written `<strong>要点。</strong>后文`, never with `**`. Never write a bare `<` followed by a letter (use `&lt;` or math). Avoid the phrase "至关重要".
- No `{` or `}` in prose outside math or code. No bare dollar signs for money (write "USD 60").
- At least 4 exercises with explained answers, same in both languages, following the model pair's answer-label convention.
- Security topics: conceptual only — no working attack prompts, payloads, suffixes or harmful step-by-step instructions. Governance and contested topics: attributed, dated, neutral.
- Length: about 15–25 KB of prose per language plus the code.

When done, reply with one line: the two file paths you wrote.
