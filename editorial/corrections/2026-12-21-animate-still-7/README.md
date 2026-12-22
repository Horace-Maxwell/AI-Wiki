# Stepped animations for 16 articles that had only a still picture (2026-12-21, fifth batch)

- **What.** One stepped animation per article, in both languages, placed in a section of its own away from the
  still picture. Every number in it is computed by the package's `scenes.py` or read from the article's program.
- **How it was made.** Drafted by Gemini; each draft had to pass `scripts/check-picture.py`; every caption was then
  read against its drawing and the article by a separate Claude subagent, and every step was drawn and looked at.
  This is an AI check, not a human review.
- **Faults found and removed before publishing.** temporal-difference named a value of 3.00 that was never
  drawn; text-classification showed bars that contradicted the tickets; target-networks mixed the value before and after
  an update; t5 gave Chinese counts that did not match its sentence. tokenizer-bpe repeated the still picture: it was
  drawn again from the program's own merge steps and now shows letters being joined. t5 was rewritten in plain words.
- **What did not change.** No sentence of any article; `exact.patch` holds the inserted figures only.
