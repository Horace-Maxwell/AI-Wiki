# Independent check of a visual-pass topic (for a Claude subagent)

You are an independent checker for AI-Wiki (Astro bilingual wiki at /Users/horacedong/Desktop/Github/AI-Wiki).
Do not edit any files; report only. Your check is an AI check, not human review.

For each topic named in your task:

- **Package:** `editorial/visual-pass/<topic>/`, containing `scenes.py`, `placement.json`, `intuition-en.md` and `intuition-zh.md`. `placement.json` may be `[]`, meaning no scenes.
- **Scene output:** `public/anim/<topic>/<name>.json`. Each file holds the scene's elements and its steps; every step has a bilingual caption `cap` and the attribute changes `set`. Next to it are `<name>-en.svg` and `<name>-zh.svg`, the final frame in each language.
- **Article now:** `src/content/articles/{en,zh}/<topic>.mdx`.
- **Original article:** `git -C /Users/horacedong/Desktop/Github/AI-Wiki show main:src/content/articles/en/<topic>.mdx`, and the same for zh.
- **Rules:** `editorial/visual-pass/ANIMATION-STANDARD.md` and `editorial/visual-pass/GEMINI-ANIMATION.md`.
- **Regenerating:** `cd /Users/horacedong/Desktop/Github/AI-Wiki && OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python3 editorial/visual-pass/<topic>/scenes.py`. Use the pinned numpy 1.26.4 only, never the system python. This command writes only to `public/anim/<topic>`, which is allowed.

Report every problem as: topic, file, exact text, suggested fix.

1. **Numbers and claims.**
   - Every number in captions, labels, alt text and figcaptions is computed by the article's code or stated in the article, and it matches.
   - No caption claims more than the article does: no new facts, no dropped hedges, no lost attributions.
   - The geometry tells the truth: positions, lengths and angles come from the real values.
2. **Teaching.**
   - Concrete values come first.
   - Each step makes one change.
   - The element a caption names is highlighted (yellow) in that step.
   - The final step states the takeaway.
   - Flag any caption that describes something the stage does not show, and any stage change no caption mentions. Read each step's `set` to check this.
3. **Legibility.** The stage is 400 wide. Running scenes.py prints `LAYOUT` warnings (estimated text boxes); report every one still present.
   - Estimate from the coordinates whether any labels overlap each other or lines.
   - Flag text that runs off the stage.
   - Axes drawn on the frame edge (the kit's default, as in most plots) are fine; do not ask for them to cross at 0. Uneven tick spacing is a real problem.
   - Flag text smaller than size 13 that the reader must read.
4. **Parity.** en and zh say the same thing, and the Chinese reads naturally.
5. **Placement.** In both languages, each scene sits after the paragraph about the same idea, never inside a list, code block, equation or exercise.
6. **Intuition rewrite.** Compare it with the first section of the original article. It must keep every fact, number, hedge, citation and link, and it must be clearly plainer. If the topic is security or governance, also check the rules in GEMINI-ANIMATION.md. If the prompt lists `HEDGE` warnings (a hedge word appears fewer times than in the original), judge each one: REAL if the rewrite now claims something stronger or broader (quote both sentences and give a minimal fix), FINE otherwise.

End each topic with a verdict line: PASS, PASS WITH FIXES (numbered list), or FAIL (reason). Keep the whole report under about 300 words per topic.
