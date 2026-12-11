# Animated scenes: instructions for the writer (Gemini)

This replaces the static-figure part of GEMINI-VISUAL.md. The intuition rewrite rules in
GEMINI-VISUAL.md (Part 2) still apply when a topic has no `intuition-en.md` yet.

You work on published AI-Wiki topics named in the chat message (`<topic>`). Read first,
in the attached AI-Wiki folder:
- `editorial/visual-pass/ANIMATION-STANDARD.md` — the quality bar. Follow every rule.
- `scripts/animkit.py` — the only drawing tool you may use (read its docstring and helpers).
- `editorial/visual-pass/quantization/scenes.py` and `placement.json` — the finished reference.
  Match its level: concrete numbers first, one change per step, motion that shows the real
  change, highlight (yellow) what the caption names, takeaway on the last step.
- the article: `src/content/articles/en/<topic>.mdx` and `src/content/articles/zh/<topic>.mdx`.

For each topic, write only these files in `editorial/visual-pass/<topic>/`: `intuition-en.md` and
`intuition-zh.md` (rewrite of the first section, following Part 2 of GEMINI-VISUAL.md, when they do not
exist yet), `scenes.py` and `placement.json`. Do not change other files.

## Batches

A message may name several topics. Finish them one at a time, in the order given, each to the full
standard; do not shorten later topics to save effort.

## When not to animate

- Animate only ideas that move: a procedure, a transformation, a trade-off. If the article has nothing
  of that kind (for example a history, policy or governance topic with no mechanism), write
  `placement.json` as `[]`, write no `scenes.py`, and still write the intuition files. One good scene is
  better than two weak ones.
- If the article has no python block, every number must be one the article states; you may still
  animate a mechanism with small, clearly made-up toy values only if the caption says "toy values,
  not from the article". Prefer the article's own numbers.
- Do not repeat what an existing `<figure data-generative-figure=...>` in the article already shows.
- Security topics stay conceptual: no attack steps, payloads or working exploit details in a scene.
- Governance and law topics: no scene that states what a law requires; keep dates and attributions.

## scenes.py

- Style keywords: `color=` (stroke for line/arrow/path/polyline, fill for text/rect/circle), `sw=` (stroke
  width), `dash=` (dash pattern), `size=`, `weight=`, `anchor=`; or the SVG names (`fill`, `stroke`,
  `stroke_width`, `stroke_dasharray`). Unknown attributes raise an error.
- Running scenes.py prints `LAYOUT ...` warnings (estimated text boxes, every step, both languages): text
  hitting text, a line, a dot or the stage edge. Fix every warning before you finish a topic; the
  checker treats a remaining warning as a defect.
- No caption, label or alt may say anything the article does not; keep its hedges and conditions. Any
  value not in the article (a toy value you chose) is labelled "toy value, not from the article".
- Colour roles: inputs BLUE, outputs/results TEAL, the caption's focus YELLOW, everything else GREY.
- Intuition rewrites keep every claim and every step of an argument; add no comparisons.
- Never reveal an answer before the step whose caption explains it.
- Keep every component (e.g. `<TaylorFigure />`) and import that the original intuition section has; the apply script refuses a rewrite that drops one. Keep every hedge word (may, can, often, about, if, 可能, 往往, 等…); it warns when one disappears.
- Every number on stage or in a caption comes from the article's variables (preferably via f-strings). The kit prints `NUMBER` warnings for any it cannot trace to the article text, its code's output, or a scene variable; clear them.
- One change per step; the final frame must show everything the last caption and the alt mention (it is
  the static fallback). Text inside a box: baseline = box centre + 5.
- In every step, the element the caption names is YELLOW. BLUE is input data; PURPLE only parameters/weights.
- Every number in a caption is formatted from the article's variables (f-strings), never typed by hand.
- Axes go through the origin when the caption refers to "the axis". Whenever a scene shows vectors,
  lengths, angles, circles or slopes, create the axes with `Axes(..., equal=True)` so one unit has the
  same length on both axes (otherwise circles become ellipses and right angles look skewed). No label may sit on a line or another label.

- Load the article's code with `ns = article_ns('<topic>')` from animkit (it also runs the article's
  `if __name__ == '__main__':` part) and use its functions and variables for every number. Never add a
  fallback with copied numbers (no `try/except ImportError`): a scene must fail loudly instead. Run it
  with the project's `.venv/bin/python3`, which has numpy; if you cannot run that, say so in your reply.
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
explains the same idea; never inside a list, table, code block, equation or exercise answer, and never
between a lead-in sentence ("This complete Python program…") and its code block.

When you finish, reply with one short line per topic: the topic and the scene names (or "no scenes").

- Axes that show categories or a sweep get ticks labelled with those values (1/2, 1/4, 1/8 or 10⁻⁸, 10⁻¹²), never 0, 1, 2. Write subscripts as x_k or S_{tλ} (one-letter base); the kit draws them as real subscripts. Never write other TeX (\\frac, ^{…}); the lint flags it.
- Never write "exactly" or "to full precision" for a floating-point result. Say what the article's check allows ("to within 1e-12").
- Format every number, count and fraction on stage from the article's computed values (f-strings over its variables). Never type one by hand, even when it is "obvious".
- Avoid combining characters such as x̄ (the macron renders after the letter). Use X̄ or words.
