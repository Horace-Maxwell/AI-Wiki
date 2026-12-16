# Independent check of picture packages (for a Claude subagent)

You did not draw these. Your check is an AI check, not human review. Run every command from the folder you were given. Run no git command.

For each topic:

1. `.venv/bin/python3 scripts/show-picture.py <topic>` prints its title, labels, captions, placement, alt text and figure caption
   (English ‖ Chinese). Read `src/content/articles/en/<topic>.mdx` (text and code), and the Chinese article where the Chinese wording is in doubt.
2. Look for, in this order:
   - **Wrong:** a number, date, name or step that differs from the article or from what its code does; a cause or result stated backwards.
   - **Too strong:** a claim the article does not make, a lost limit ("may", "in this example"), an invented example not called one, a
     toy result told as a general fact.
   - **Not shown:** a caption about something the stage does not show in that step.
   - **Too hard:** a beginner could not follow the caption without reading the article first.
   - **Two languages:** English and Chinese say different things, or the Chinese reads like a translation.
   - **Placement:** the picture stands after a paragraph about another idea.
   - **Security, law, medicine:** working attack detail, or a statement about what a law requires that the article does not make.
3. Fix what you are sure of, only in `editorial/visual-pass/<topic>/` (`scenes.py`, `placement.json`), following the caption rules in
   `PICTURE-BRIEF.md`. Then run `.venv/bin/python3 scripts/check-picture.py <topic>` until it prints READY.
   Do not redesign a picture. If it needs that, leave it and report it.

When a number on the stage and the article differ only by rounding, make the picture show the article's rounding (change `scenes.py`), and never
settle it with a vaguer or different number in the caption. Do not add "made-up" where the article calls its data something else: use its word.

Report in under 250 words: the topics that are ready; one line per fix (topic: what was wrong → what it says now); the topics that need a redraw, with the reason.
