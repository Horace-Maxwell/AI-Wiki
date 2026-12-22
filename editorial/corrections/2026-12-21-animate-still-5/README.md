# Stepped animations for 15 articles that had only a still picture (2026-12-21, third batch)

- **What.** One stepped animation per article, in both languages, placed in a section of its own away from the
  still picture. Every number in it is computed by the package's `scenes.py` or read from the article's program.
- **How it was made.** Drafted by Gemini; each draft had to pass `scripts/check-picture.py`; every caption was then
  read against its drawing and the article by a separate Claude subagent, and every step was drawn and looked at.
  This is an AI check, not a human review.
- **Faults found and removed before publishing.** reinforcement-learning said the average climbs to 5.00 when it
  fell from 5.79; reparameterization said a yes/no sample never changes when it only stayed 0 in this draw;
  relation-extraction never said that the fact itself stays the same, and its Chinese tags sat under the wrong words;
  question-answering gave the added page a rank the program does not give it; relative-position said "arbitrarily long".
  In ranking-objectives a number lay on the dashed line and was moved into its bar.
- **What did not change.** No sentence of any article; `exact.patch` holds the inserted figures only.
