# Stepped animations for 16 articles that had only a still picture (2026-12-21, eighth batch)

- **What.** One stepped animation per article, in both languages, placed in a section of its own away from the
  still picture. Every number in it is computed by the package's `scenes.py` or read from the article's program.
- **How it was made.** Drafted by Gemini, then drawn again by a separate Claude
  subagent; each had to pass `scripts/check-picture.py`; every
  step was then drawn and looked at by the main session.
  This is an AI check, not a human review.
- **Why they were drawn again.** The first drafts repeated the still picture or stayed with specialist detail; two also
  carried wrong numbers (transformer: 0.81 and 7.98 for 0.80 and 7.92; tree-of-thoughts: a score that did not match the
  cards). The new ones show the main idea: temperature as 100 picks, positions as turning arrows, a vote over nine tries.
  Two examples are invented and say so: the pixel row in unet and the spoken phrase in whisper.
- **What did not change.** No sentence of any article; `exact.patch` holds the inserted figures only.
