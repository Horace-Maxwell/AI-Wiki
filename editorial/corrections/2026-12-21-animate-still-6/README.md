# Stepped animations for 15 articles that had only a still picture (2026-12-21, fourth batch)

- **What.** One stepped animation per article, in both languages, placed in a section of its own away from the
  still picture. Every number in it is computed by the package's `scenes.py` or read from the article's program.
- **How it was made.** Drafted by Gemini; each draft had to pass `scripts/check-picture.py`; every caption was then
  read against its drawing and the article by a separate Claude subagent, and every step was drawn and looked at.
  This is an AI check, not a human review.
- **Faults found and removed before publishing.** dino said the outputs start spread out when each already leans to one slot; edges-corners
  labelled two matrix numbers as shifts down and right; dqn showed the ideal values as if a network had learned them;
  double-dqn said it prevents overestimates; bi-encoders never said which document was meant. In elbo and
  edges-corners a label touched the box above it and was moved.
- **What did not change.** No sentence of any article; `exact.patch` holds the inserted figures only.
