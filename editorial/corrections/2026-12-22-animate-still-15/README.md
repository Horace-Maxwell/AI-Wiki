# Stepped animations for 16 articles that had only a still picture (2026-12-22, thirteenth batch)

- **What.** One stepped animation per article, in both languages, placed in a section of its own away from the
  still picture. Every number in it is computed by the package's `scenes.py` or read from the article's program.
- **How it was made.** Drafted by Gemini, then drawn again by a separate Claude subagent; each had to pass
  `scripts/check-picture.py`; every step was then drawn and looked at in both languages by the main session.
  This is an AI check, not a human review.
- **Why they were drawn again.** The first drafts repeated the still picture or used words the article had not explained.
  The new ones show the main idea with a small made-up example.
- **What did not change.** No sentence of any article; `exact.patch` holds the inserted figures only.
