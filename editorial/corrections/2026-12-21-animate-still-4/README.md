# Stepped animations for 15 articles that had only a still picture (2026-12-21, second batch)

- **What.** One stepped animation per article, in both languages, placed in a section of its own away from the
  still picture. Every number in it is computed by the package's `scenes.py` or read from the article's program.
- **How it was made.** Drafted by Gemini; each draft had to pass `scripts/check-picture.py`; every caption was then
  read against its drawing and the article by a separate Claude subagent, and every step was drawn and looked at.
  This is an AI check, not a human review.
- **Faults found and removed before publishing.** query-expansion said recall was already 0 at a tie;
  flow-matching gave three points the spread of the whole noise; factorization-machines called a changed list a
  flipped one; gans said only the maker changed when the real data changed too; exploration-exploitation stated a
  lucky draw as a fact. flow-matching's axis label lay across a box and was moved.
- **What did not change.** No sentence of any article; `exact.patch` holds the inserted figures only.
