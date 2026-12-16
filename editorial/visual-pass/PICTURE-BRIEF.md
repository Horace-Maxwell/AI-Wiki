# One picture per article: instructions for the writer

These AI-Wiki articles have no picture at all. Give each one **one** stepped animation that lets a
beginner see the article's main idea. Do not edit the articles or any other file.

Read first, once:

1. `editorial/visual-pass/ANIMATION-STANDARD.md`: the quality bar.
2. `scripts/animkit.py`: the only drawing tool (read its docstring and helpers).
3. `editorial/visual-pass/GEMINI-ANIMATION.md`: the sections "scenes.py" and "placement.json".
   Where it differs from this file, this file wins.
4. `editorial/visual-pass/lasso/scenes.py` and `placement.json`: a finished example.

For each topic, read `src/content/articles/en/<topic>.mdx` and `src/content/articles/zh/<topic>.mdx`,
then write `editorial/visual-pass/<topic>/scenes.py` and `editorial/visual-pass/<topic>/placement.json`.
Write no intuition files.

## What to draw

Choose the one idea a beginner most needs to *see*, and the form that fits it:

- **The article has code or a worked example:** follow its real values through the steps. Load them with
  `ns = article_ns('<topic>')`; never copy results by hand.
- **A method, system or pipeline:** one concrete input goes through the parts, and each part changes it.
- **A comparison or trade-off:** the same small case under both choices, side by side.
- **History:** what was tried, what happened and what came next. Place dated events on a time line at their
  true distance, or show how the machine or program worked on one small case. Only dates, names and
  claims that the article states.
- **Safety, security, law, policy:** who does what and where a check stops a problem. No attack steps.
  No statement about what a law requires unless the article says it in the same words and with the same limits.

A row of text boxes that appear one after another is not a picture. Something must move, grow, fill,
be crossed out, be sorted, be compared or change value, because the idea does.

## Rules

- 4 to 7 steps. Start nearly empty. One change per step. The last step says the lesson in plain words, and its
  frame must make sense alone.
- **Write for someone who has never studied AI.** They see the picture before they read the article. Each caption is one
  or two short sentences in everyday words: English at most 140 characters, Chinese at most 70, at most four numbers.
  Say what happens and why it matters, not every value on the stage.
  Too hard: "Reducing axis=0 with keepdims=True yields (1, 3) means [4, 14, 5] and scales [1.63, 3.27, 1]."
  Good: "Take the average of each column. The short yellow lines mark the three averages."
- No code names, function names or parameter settings in a caption (`keepdims=True`, `best[G]`, `sum(min_count=1)`).
  When an important term is needed, explain it the first time: "a queue: first in, first out".
- No unexplained abbreviations or shorthand on the stage ("bin: 3 | lin: 6"): write "halving: 3 looks", "one by one: 6 looks".
- The title is a plain phrase or question a beginner understands, English at most 48 characters, Chinese at most 22:
  "Why a sorted list is faster to search", not "Halving [lo, hi) & counting preparation cost".
- The figure `caption` in `placement.json` follows the same rules: one plain sentence with the lesson (at most 180 / 90 characters).
- The last caption gives the lesson as you would tell a friend.
- Both languages say the same thing, each in its own natural wording.
- Use the space: a side card that only lists numbers teaches little. Put each number next to the thing it belongs to.
- What the caption names is YELLOW in that step, and goes back to its own colour in the next.
- Say nothing the article does not say. Keep its limits ("may", "in this example", 可能). Numbers come from the
  article or its code. If you need an invented example, the first caption says "made-up example" / "虚构例子".
- At most about six short labels on the stage at once, size 13 or more, none touching another label or a line.
- Never use red and teal alone to tell two things apart; add a label, tick or cross.
- `after_text` must be copied exactly from the article paragraph that explains the idea.

## Mistakes checkers keep finding

- A result from one small run told as a general fact. Say "in this small run" / "在这个小例子里", also in the last caption.
- Invented data not called invented. If the article's own example is made up, the first caption says so too.
- A quantity named wrongly ("keeping 0.6 of the signal" when 0.6 is the signal's share of the variance).
- The alt text holding a number that the stage and the code do not show.
- A last caption about something the stage never showed.

## Check your work

Read your captions alone, in order, as a beginner would. If one needs the article to make sense, rewrite it.

Run this after each topic, and fix every line it prints:

```
.venv/bin/python3 scripts/check-picture.py <topic>
```

The topic is finished only when it prints `<topic>: READY`. Never edit the check, the kit or an article to make
it pass. Work through the topics in the order given and give the last one the same care as the first. At the end, reply
with one line per topic: the topic and READY, or what is still wrong.
