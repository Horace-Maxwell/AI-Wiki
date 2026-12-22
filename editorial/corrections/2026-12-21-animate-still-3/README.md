# Stepped animations for 27 articles that had only a still picture (2026-12-21)

- **What.** One stepped animation per article, in both languages, placed in a section of its own away from the
  still picture. Every number in it is computed by the package's `scenes.py` or read from the article's program.
- **How it was made.** Drafted by Gemini; each draft had to pass `scripts/check-picture.py`; every caption was then
  read against its drawing and the article by a separate Claude subagent, and every step was drawn and looked at.
  This is an AI check, not a human review.
- **Faults found and removed before publishing.** pixelcnn claimed the second row sees the whole row above (it has
  a blind spot); capsule-networks and cold-start gave limits their own numbers broke; chinese-nlp called an average
  over seven characters an average for one; policies-values said a gap shrank while it grew; multiquery-attention
  quoted a gap its bars did not show; general claims were limited to the small example.
- **What did not change.** No sentence of any article; `exact.patch` holds the inserted figures only.
