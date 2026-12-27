# Matrix grid · 27 December 2026 UTC

Codex found this during a bilingual Chromium sweep of the built encyclopedia and checked the repair against base `e8d2f0fcac51cd104933773791f84284ce0243e9`. This is a rendering correction and a self-check. The prior source and article reviews retain their original scope and dates.

## What readers saw

The three determinant panels had polygons and labels but no usable background grid. Each of the four path instructions per panel concatenated the first two coordinates. For example, `M3522V198` supplies only one number to the move command. The grid should start at (35, 22). A space in the shared [component](../../../src/components/MatrixGeometryFigure.astro) restores `M35 22V198`. This affects the English and Chinese pages for `determinants`. The `orthogonal-matrices` pages use a different branch of the same component.

## Checks

- The [browser regression](../../../tests/e2e/reader-access.spec.ts) ran on Chromium, Firefox and WebKit. It reads both languages, checks all twelve paths on each determinant page and recomputes the signed areas directly from the polygon vertices. Every path measures 350 screen units. Each square has side 48. Reversing the screen y coordinate gives areas 1, 6 and −6. There were no path parser errors in this test.
- The orthogonal examples still map (3, 4) to (−4, 3) and (−3, 4). The three vectors have length 5. Their coordinates are read back from the actual lines.
- A byte comparison of all 1,000 records in `src/data/reviews.json` against the base found exactly the two expected dependency digest replacements. The article source files did not change. The [exact patch](exact.patch) isolates these edits with zero context. To compare with Git, use `git diff --no-ext-diff --unified=0 e8d2f0fca -- src/components/MatrixGeometryFigure.astro src/data/reviews.json` on the release checkout.

| File | Previous SHA-256 | Corrected SHA-256 |
| --- | --- | --- |
| MatrixGeometryFigure.astro | `4aaea51907dc4077c0f4dda28a932c54eefffa390287fc8b4ebe4df0d24606e6` | `4a7febb8d4e4b7a15b837412c36c72f1cc45c0eeecef4c4bbeaa837d81b1a5a2` |
| reviews.json | `a87a1541b2e344e83f56974315b6467b837f3c08d75be17669c9a85be2d88a30` | `f001b336c1d6c9d34f86959d9708aa13fcb1031aa2d131e81cedd452ee07a740` |

See also the [reading interface checks](../../learning-studio/RESEARCH.md#notation-and-geometry) and [release file hashes](../../learning-studio/visual-mechanisms.sha256).
