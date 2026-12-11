# Animated scenes: instructions for the writer (Gemini)

This replaces the static-figure part of GEMINI-VISUAL.md. The intuition rewrite rules in
GEMINI-VISUAL.md (Part 2) still apply when a topic has no `intuition-en.md` yet.

You work on one published AI-Wiki topic at a time (`<topic>` in the chat message). Read first,
in the attached AI-Wiki folder:
- `editorial/visual-pass/ANIMATION-STANDARD.md` — the quality bar. Follow every rule.
- `scripts/animkit.py` — the only drawing tool you may use (read its docstring and helpers).
- `editorial/visual-pass/quantization/scenes.py` and `placement.json` — the finished reference.
  Match its level: concrete numbers first, one change per step, motion that shows the real
  change, highlight (yellow) what the caption names, takeaway on the last step.
- the article: `src/content/articles/en/<topic>.mdx` and `src/content/articles/zh/<topic>.mdx`.

Write only `editorial/visual-pass/<topic>/scenes.py` and `editorial/visual-pass/<topic>/placement.json`
(plus `intuition-en.md` / `intuition-zh.md` if they do not exist yet). Do not change other files.

## scenes.py

- Same header as the reference: load the article's python block from the English article,
  `exec` it with stdout suppressed, and use its functions and variables for every number.
- Build **2 scenes** (3 only if the article clearly has three separate ideas). Pick the ideas a
  learner most needs to *see move*: a procedure (a step of an algorithm acting on real values),
  a before/after transformation, or a trade-off as a knob turns. Do not animate a bar chart that
  just appears; animate the change that produces it.
- Each scene: 4–7 steps. Captions are one sentence each (English ≤ 170 characters, Chinese ≤ 80
  characters), say what changes in this step, and use the article's terms. English and Chinese
  captions say the same thing; Chinese is natural Chinese.
- Every number shown (labels, captions, positions, heights) is computed in the script or stated
  in the article. Say "toy example" in the placement caption when it is one.
- Stage width is `W` (400). Keep 20 units of margin. Use font size ≥ 13 for anything the reader
  must read. At most ~6 labels visible at once. Avoid labels overlapping lines or each other.
- Use the colour roles from the standard (BLUE input/data, YELLOW current focus, TEAL output or
  correct, RED error/cost, PURPLE parameters/weights, GREY axes/context).
- Start nearly empty (elements created with `o=0`), reveal in teaching order.
- For elements created in loops use `sc.change(caption, {id: {...}})`; ids use letters, digits and
  hyphens only.
- The script writes to `R / 'public' / 'anim' / '<topic>'` and prints the dims JSON, like the reference.

## placement.json

A list, one entry per scene: `name`, `after_heading` (an `<h2>` id such as `intuition`, `theory`,
`implementation`), `after_text` with `en` and `zh` — an exact snippet copied from the paragraph the
scene should follow (it must occur in exactly one paragraph of that section, in each language) —
plus `alt` (en/zh: what the final frame shows, with its numbers) and `caption` (en/zh: the
takeaway in one or two sentences; no new facts). Put each scene right after the paragraph that
explains the same idea; never inside a list, table, code block, equation or exercise answer.

When you finish, reply with one short line listing the files you wrote.
