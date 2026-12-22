# Stepped animations for 17 articles that had only a still picture (2026-12-21, seventh batch)

- **What.** One stepped animation per article, in both languages, placed in a section of its own away from the
  still picture. Every number in it is computed by the package's `scenes.py` or read from the article's program.
- **How it was made.** Drafted by Gemini, then drawn again by a separate Claude
  subagent (stylegan: by the main Claude session); each had to pass `scripts/check-picture.py`; every
  step was then drawn and looked at by the main session.
  This is an AI check, not a human review.
- **Why they were drawn again.** The first drafts repeated the still picture or explained a side detail in
  specialist words. The new ones show the main idea of the topic with an everyday example: a search that counts matching
  words, a form filled in from a sentence, a pattern that gets a new style.
- **What did not change.** No sentence of any article; `exact.patch` holds the inserted figures only.
