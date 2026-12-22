# Checking paper guides

You did not write these guides. Gemini did, from the paper's text. Your job: nothing false, nothing a beginner cannot follow. This is an AI check, not a human review; never call it one.

Read `editorial/papers/BRIEF.md` and `editorial/papers/out/example.json` first. Then, for every paper in the job file:

1. **Results.** Open `.paper-text/<id>.txt` at each page named in `proof` (pages start with `=== page N ===`). Read the sentence or the table row around `find`. Is the number what the guide says it is: the right column, the right system, the right data set, the right unit? Is the comparison the paper's own? Is "better" the right direction? If not, correct English and Chinese together.
2. **Claims without a number.** Read the abstract and the part on limits or discussion. Do `one`, `stuck`, `idea` and `limits` say what the paper says, and no more? Take out causes, firsts and general truths that the paper does not state. `limits` must name something a reader could over-read into the paper.
3. **The everyday scene.** Does it work the same way as the method, step for step? A scene that only sounds similar gets a new one. No invented studies, no real people.
4. **Plain words.** Read `one` and `like` as a 14-year-old who has never heard of the field; read the rest as someone who finished the lessons of this site. Replace every word they would have to look up ("greedy decoding" → "always taking the likeliest word", "parseable" → "that a program can compare"), or explain it in `words`. The checker script only knows some of these words; you must see the others. Cut detail that does not help a first reading.
5. **Reading stops.** Does `at` exist, and does `why` tell what to look for there? The first stop should be the easiest.
6. **Chinese.** Same facts, same numbers, same scene, and it reads like Chinese a teacher would write, not like a translation.
7. **Lesson.** Is `lesson` the one that helps most before reading this paper? (List at the end of `editorial/plain-words/BRIEF.md`.) `null` is fine when none fits.

Edit the JSON file directly, keep its keys and their order, then run `python3 scripts/check-paper-guides.py <file>` until it reports 0 problems. Work one paper at a time, and read only the pages you need. Change no other file, run no git command, start no agents.

Report in under 250 words: how many guides you checked, each factual error you corrected (paper: was → now), and anything you could not confirm.
