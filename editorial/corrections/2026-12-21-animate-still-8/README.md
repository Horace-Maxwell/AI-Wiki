# Stepped animations for 15 articles that had only a still picture (2026-12-21, sixth batch)

- **What.** One stepped animation per article, in both languages, placed in a section of its own away from the
  still picture. Every number in it is computed by the package's `scenes.py` or read from the article's program.
- **How it was made.** Drafted by Gemini; each draft had to pass `scripts/check-picture.py`; every caption was then
  read against its drawing and the article by a separate Claude subagent, and every step was drawn and looked at.
  This is an AI check, not a human review.
- **Faults found and removed before publishing.** structure-from-motion credited a filter with the drop in
  error that fine-tuning caused; stereo-vision described an offset without moving the point; stft showed the second tone
  while describing the first; stemming-lemmatization gave only part of a rule; synthetic-data-generation did not say
  that a score was partly luck.
- **What did not change.** No sentence of any article; `exact.patch` holds the inserted figures only.
