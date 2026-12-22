# Add a stepped animation to articles that have only a still picture

These articles already have a picture, but a still one: a computed figure (`<figure><picture>…`) or a
component. Give each article **one** stepped animation. Follow `PICTURE-BRIEF.md` in full, with these changes:

1. **Read the article's existing picture first** (its alt text and caption). Animate an idea a beginner needs to
   *see happen*: either the same main idea, built up one step at a time, or the next most important idea the still
   picture does not show. Do not just redraw the still picture with steps that only reveal its parts.
2. **The title must differ** from the existing figure's caption, so the two pictures do not read as duplicates.
3. **Placement:** put the animation after a paragraph that is not directly before or after the existing picture,
   in a section where its idea is explained. Never between a code lead-in and its code.
4. Leave the existing picture and the article exactly as they are. Write only `scenes.py` and `placement.json`
   in `editorial/visual-pass/<topic>/`.

5. **Something must change because of a cause the reader can follow**: a number is updated, an item moves, a wrong
   answer becomes right, two cases come out differently. Six earlier drafts (`gpt`, `long-context`,
   `double-descent` and others) were thrown away because every step only faded in one more part of a finished
   diagram. Test yourself: if the last step alone tells the reader everything, start again.

The topic is finished when `.venv/bin/python3 scripts/check-picture.py <topic>` prints `<topic>: READY`.
