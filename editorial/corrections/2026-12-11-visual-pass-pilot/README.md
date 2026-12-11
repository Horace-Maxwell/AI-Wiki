# Visual and readability pass: pilot (2026-12-11)

- **Scope.** Three topics: `quantization`, `overfitting`, `hopfield-networks`, each in en and zh.
- **Changes to each article:**
  - The opening intuition section was rewritten in plainer words, with an everyday analogy. Every fact, number, hedge, citation and link is kept.
  - Two stepped animations were added.
  - Theory, code and exercises are unchanged.
- **Who wrote it.**
  - The Gemini app (Neon model) wrote the rewrites and the overfitting and hopfield scenes (`editorial/visual-pass/<topic>/scenes.py`, `placement.json`).
  - Claude wrote the quantization reference scene, the kit (`scripts/animkit.py`), the player (`src/lib/anim-player.ts`) and the standard (`editorial/visual-pass/ANIMATION-STANDARD.md`).
- **Where the numbers come from.** Every number a scene shows is computed by running the article's own code block with the pinned `.venv` (numpy 1.26.4), or is stated in the article.
- **Check.** One separate Claude subagent per topic checked the change, as an AI check, not human review. The checks covered:
  - numbers against the article's code and output;
  - claims against the article;
  - teaching order, legibility, en/zh parity and placement;
  - preservation of the intuition rewrite.

  All three returned "pass with fixes", and every listed fix was applied before recording.
- **Earlier static figures.** An earlier static-figure version (`figures-static.py`, `placement-static.json`) was rejected in favour of the animation standard. Its SVGs are removed.
- **Preservation.** `preservation-report.json` confirms that every other baseline file is byte-identical to `5bfb7b4f` (main). The eight changed files are exactly `exact.patch`.
