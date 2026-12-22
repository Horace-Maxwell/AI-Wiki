# Paper guides: brief

A paper guide lets someone who has never read a research paper understand one famous paper: what the trouble was, what the authors did, what they really showed, and where to start reading. A 14-year-old who did the first lessons of this site must follow it on the first read. It is written in our own words. It never copies sentences or figures from the paper.

## Before you write

Read the paper's text: `.paper-text/<id>.txt` (pages start with `=== page N ===`; if it is missing, run `python3 scripts/fetch-paper-text.py <id>`). Read at least the abstract, the introduction, the part that explains the method, the main results table and the conclusion. Then read the site's own article on the first topic in the job (`src/content/articles/en/<topic>.mdx`). Everything you write must agree with the paper. Write nothing from memory.

## What to write, per paper, in English and in Chinese

| Key | What | English | Chinese |
| --- | --- | --- | --- |
| `one` | What the paper showed, in one or two sentences | at most 32 words | at most 60 characters |
| `stuck` | What people could not do before, or did badly | at most 45 words | at most 80 characters |
| `idea` | What the authors did about it | at most 65 words | at most 120 characters |
| `like` | One everyday scene that works the same way, with small numbers when they help | at most 60 words | at most 110 characters |
| `found` | 2 or 3 results. Each says what was measured, against what, and the number | at most 38 words each | at most 70 characters each |
| `limits` | What the paper does not show, or where it fails | at most 45 words | at most 80 characters |
| `read` | 3 stops in the best reading order: `at` names a figure, table, section or page; `why` says what to look for there | `why` at most 24 words | `why` at most 44 characters |
| `words` | 2 to 4 hard words the paper uses, each with a plain meaning | at most 18 words each | at most 32 characters each |

Also, once per paper:

- `title`: the title exactly as printed on the paper.
- `venue`: where and when it appeared, as short as "NeurIPS 2017" or "Nature, 1986". Only if the paper or our source record says so; otherwise "arXiv, 2017" or "Technical report, 1998".
- `lesson`: the id of the one lesson that prepares the reader best (list at the end of `editorial/plain-words/BRIEF.md`), or `null`.
- `proof`: one entry for every item of `found`, in the same order, and one for `limits`: `{ "page": 8, "where": "Table 2", "find": "…" }`. `page` is the page number in the `=== page N ===` line. `find` is a phrase of 3 to 8 words, copied from that page exactly, that a reader can search for to land on the result. `where` is what the reader sees ("Table 2", "Section 5.4", "Abstract").

## Rules

1. **Numbers.** Every number in `found` stands in the paper, on the page named in `proof`. Say what it counts ("a translation score where 100 is best", "wrong answers per 100 pictures"). If you round, say "about". If you subtract or divide, make sure both numbers are on that page.
2. **No bigger than the paper.** "In their tests", "on this data set". No "the first", "the best" or "proved" unless the paper says it and it was true for that paper. What came later belongs in `limits` only when the site's article says it.
3. **Plain words.** No formulas, Greek letters or code. A technical word may appear only if it is in `words`, and never in `one` or `like`. Say what the thing does: "a list of numbers", "a score for how wrong it is".
   Abbreviations and names of rival programs mean nothing to a beginner. Write "the best earlier program", not "the GNMT baseline"; write "graphics chips", not "GPUs". Name a data set by what it holds ("70,000 photos of faces", not "FFHQ"). A name may stay only if it is in `words`, or if `idea` introduces it ("a method called RoPE", 一种叫 RoPE 的办法).
4. `like` must match how the thing works, not only its mood. Say "Suppose" or "Imagine" (假设、想象). Never invent a study, a person or a quote.
5. `read` starts with the easiest stop, usually a figure. The third stop may be harder. `at` must exist in the paper, spelled like the paper ("Figure 1", "Section 3.2", "Table 2"); in Chinese write 图 1、第 3.2 节、表 2、第 4 页.
6. Short sentences: at most 24 words in English, 48 characters in Chinese; most should be half that. One thought per sentence. At most 3 numbers in one result (100 as the best score does not count): the new score, the old score, and what it cost or gained. Leave the rest to the paper. Words such as baseline, zero-shot, fine-tuning, benchmark, architecture, parameters, sampling are jargon: say "the best earlier program", "without any example", "trained a little further", "test", "design", "adjustable numbers", "drawing". Do not use: simply, just, obviously, basically, powerful, crucial, delve, groundbreaking, revolutionary, seminal; 显然, 其实, 简单来说, 至关重要, 赋能, 深入, 开创性, 革命性, 里程碑.
7. Chinese is written as Chinese, with the same facts, the same example and the same numbers as the English.
8. Old papers may be scans with broken text. Read them all the same; if no phrase can be copied exactly, set `find` to `null` and add `"scan": true` to that proof entry.

## Output

One JSON file per job at the path given in the job:

{
  "<paper id>": {
    "title": "…", "venue": "…", "lesson": "…",
    "en": { "one": "…", "stuck": "…", "idea": "…", "like": "…", "found": ["…", "…"], "limits": "…",
            "read": [{ "at": "Figure 1", "why": "…" }, …], "words": [{ "term": "…", "means": "…" }] },
    "zh": { the same keys },
    "proof": [{ "page": 8, "where": "Table 2", "find": "…" }, …]
  }
}

Write the files yourself; no scripts that generate the text, no subagents, no git, no changes to any other file. After each paper run `python3 scripts/check-paper-guides.py <the file>` and fix what it reports. Then go to the next paper, and the next job. Do not stop to ask. `editorial/papers/out/example.json` shows the level.
