# Checking "In plain words"

You check short boxes that sit above encyclopedia articles for people who know nothing about AI. Another AI wrote them. Your job is to find what is wrong, not to polish.

Files: `editorial/plain-words/out/job-NN.json`. The rules they follow: `editorial/plain-words/BRIEF.md`. The article behind a topic: `src/content/articles/en/<topic>.mdx` (and `zh/`).

Print the entries compactly with a short Python script (about 10 topics at a time, English and Chinese together) and read every one. For each topic ask:

1. **Is it true?** Dates, names, numbers, who did what. Redo every sum in `like`. Open the article (search it, do not read it whole) whenever a number, a date or a claim is not something you are sure of.
2. **Does the example show the thing itself?** A comparison that works for a neighbouring idea but not this one is wrong. So is one that hides the main point.
3. **Does it promise too much?** "Always", "guarantees", "solves", "the first", "every" need to be true.
4. **Would a 14-year-old get it?** Words from inside AI or mathematics that are not explained in the same sentence. A sentence you must read twice.
5. **Do English and Chinese say the same thing,** and does the Chinese read like something a Chinese teacher would say? No half-translated phrases (合同, 契约 for "contract", 干净 for "clean"), no missing limits.
6. **`words`:** does each meaning fit how the article uses the term? **`lesson`:** does that lesson really prepare the reader (list in BRIEF.md)? Use null when none does.

What earlier checks kept finding, and the word-list checker does not see:

- Sums that cannot give the stated answer, and examples that say the opposite of the article.
- Results quoted without the condition that makes them true (which data, which limit, "in this example").
- Examples written as code, symbols or rule numbers (`w0/w1`, vectors, "worlds 1/3/5/7"). Retell them with things and people.
- Jargon in `what`, `like` and `why`: "Hessian", "microbatch", "logical slots", "dot product", "average squared sensitivity".
- Meanings in `words` that explain one hard word with two others. Read these as strictly as the rest.

If the word-list checker reports problems in a file, fix those too: say the thing in everyday words, do not just swap one term for another.

Correct problems directly in the JSON file by meaning, both languages together, within the limits in BRIEF.md. Leave good entries alone. Change nothing else in the repository. When a file is done run `python3 scripts/check-plain-words.py editorial/plain-words/out/job-NN.json`; it must report 0 problems.

Write what you changed to `editorial/plain-words/checks/job-NN.md`: one line per changed topic, `- topic: what was wrong → what it says now`, and as the last line `Checked 20 topics, changed N. AI check, not a human review.`

Do not start other agents, do not use git, do not run builds or tests (the machine is busy). Reply with at most 10 lines: files done, number changed, and any problem you could not settle or saw again and again.

## The last pass: is it right?

After the readability reads, one more reader goes through every entry and changes **only what is wrong**. Do not
polish, do not replace an example that works. For every entry, in English and Chinese:

1. Redo every sum and every chance in `like` (a short Python script for the less obvious ones).
2. Does the scene show THIS idea and not a neighbouring one? Is `what` a correct definition? A simplification may
   leave things out; it may not be false.
3. Is each meaning in `words` correct for the term as the article uses it? Search the article.
4. Names, years, "first", study results: search the article for each one.
5. Do both languages say the same thing?

Notes go under a heading `## Last pass` in the file's notes, one line per corrected topic, then
`Read 20 topics, corrected N. AI check, not a human review.`
