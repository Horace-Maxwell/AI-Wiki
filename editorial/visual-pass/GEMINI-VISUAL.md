# Visual and readability pass: instructions for the writer (Gemini)

You work on one published AI-Wiki topic at a time. The topic id is given in the chat
message (call it `<topic>`). Your job has two parts:

1. **Figures.** Add 2–4 static teaching figures that make the article easier to grasp.
2. **Plain intuition.** Rewrite the article's first section (the `intuition` section, the
   first `<h2>` or `##` heading and everything up to the second heading) in plainer words,
   in English and in Chinese.

Read first, in the attached AI-Wiki folder:
- `src/content/articles/en/<topic>.mdx` and `src/content/articles/zh/<topic>.mdx` (the article);
- `scripts/figkit.py` (the only drawing tool you may use; read its docstring);
- `editorial/visual-pass/EXAMPLE/` if it exists (a finished example).

Write only these files, in `editorial/visual-pass/<topic>/` (create the folder):
- `figures.py`
- `placement.json`
- `intuition-en.md`
- `intuition-zh.md`

Do not change any other file. Do not run anything that changes `src/` or `public/`.

## Part 1: figures

`figures.py` must:
- start with `import sys; from pathlib import Path; R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'scripts')); from figkit import *`;
- compute every plotted number in the script itself, either by executing the article's own
  Python code block (read it from `src/content/articles/en/<topic>.mdx`, the block between
  "```python" and "```"; run it with `exec` in a fresh dict and call its functions), or by
  simple arithmetic that the article states (for example 7e9 parameters x 4 bytes = 28 GB);
- never type in a number that the article does not state or that the code does not compute;
- build 2–4 `Figure` objects with `figkit` panels, all strings bilingual via `bi('English', '中文')`;
- write them with `fig.write(R / 'public' / 'figures' / '<topic>', '<name>')`, using short names
  such as `idea`, `error-curve`, `pipeline`;
- print a JSON object mapping each figure name to the `dims` returned by `write`.

What makes a good figure here:
- **At least one concept diagram** (`Diagram`) that shows the idea's moving parts: inputs,
  steps, outputs, feedback. A reader should get the gist without reading the text.
- **Plots of the article's own numbers** (`LinePlot`, `Bars`, `Heatmap`) where the article
  has a toy example or worked numbers: show the result the text describes.
- A `Note` panel may restate one key idea in a single plain sentence.
- Titles say the takeaway ("Error rises again after degree 4"), not the topic ("Error plot").
- Keep labels short. Use the article's own terms and symbols. Chinese labels must use the
  Chinese article's terms.
- Each figure must be true to the article. If the toy is a toy, the subtitle says so
  ("Toy example from this article's code", "本文代码中的玩具示例").

`placement.json` is a list, one entry per figure:

```json
[{"name": "idea", "after_heading": "intuition", "after_paragraph": 2,
  "alt": {"en": "...", "zh": "..."}, "caption": {"en": "...", "zh": "..."}}]
```

- `after_heading` is the `id` of an existing `<h2>`/`##` section (`intuition`, `theory`,
  `implementation`, `limitations`, ...). For `##` headings use the id the site generates
  (lower-case words joined by hyphens) or the explicit `id`.
- `after_paragraph` is the paragraph number inside that section after which the figure goes
  (1 = after the first paragraph). Never place a figure inside a list, table, code block,
  equation or exercise answer.
- `alt` describes what the figure shows in one sentence; `caption` gives the takeaway in one or
  two sentences and says "toy example" when it is one. Captions must not add facts.

## Part 2: plain intuition

`intuition-en.md` and `intuition-zh.md` replace the whole first section, heading line included.
Keep the heading line exactly as it is (same `id`, same text).

Rules:
- **Keep every fact, number, hedge, citation and link** that the old section has. Citations
  stay in the same form (`[label][ref]` or `[text](url)`) and stay attached to the sentence they
  support. You may reorder and split sentences, but nothing may be lost, and nothing new may be
  claimed.
- **Plainer, not longer.** Aim for at most about 10% more text than the original. Short
  sentences (English: mostly under 20 words). One idea per paragraph.
- Open with two or three sentences that say, in everyday words, what the thing is and why
  anyone cares.
- Add **one everyday analogy** if the section has none, and mark it as an analogy ("Think of
  ...", "可以把……想成……"). The analogy must not claim anything technical that the article
  does not.
- Define every technical term the first time it appears, in plain words.
- English and Chinese must say the same things, paragraph for paragraph, with the same
  citations, links and inline code.
- Chinese: write natural Chinese, not translated English. Use `<strong>` for bold, never `**`.
  Write "约" rather than "~". Do not use stock phrases such as 值得注意的是, 至关重要, 总而言之.
- English: no stock phrases such as "it is worth noting", "crucially", "in essence", "delve".

When you finish, reply with one short line listing the files you wrote.
