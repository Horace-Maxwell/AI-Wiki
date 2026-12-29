# P20261229-03 · Open the two selected rows on a phone

Checked on 29 December 2026 UTC by Codex. This is an automated check and a review of the affected code. No paper text, equations, experimental claims, authorship or numerical answers changed.

## Reproduction and cause

At public revision `1658a4f09bd653b9a5806c20672cba4864590cf2`, the Chinese causal diagrams guide at 340 × 900 opened `?rows=3-4#research` on the introduction. An immediate programmatic scroll reached the chart, then the first illustration finished loading. The correction for the section title moved the page back up. The chart started about 1,087 pixels below the top of the window and its controls were still waiting for the lazy loader. A second scroll loaded the same JavaScript successfully. The 320-pixel DETR guide showed the same timing issue with a plain section link. In separate trials, a wheel action or Page Down already cancelled the correction. Focus alone could still be displaced.

## Change and checks

- The URL parser now supplies the same row validation to the landing code and the chart. A valid pair under `#research` opens the figure. A stale value, an absent pair and all other anchors retain their original destination. No numeric data is embedded twice.
- We observe the chart up to 480 pixels before it enters the viewport. The reader still loads figures on demand. A new focus target, pointer, keyboard, touch or wheel input stops pending repositioning. History restoration retains its original guard.
- The bilingual regression follows a shared URL **without** scrolling to the chart, checks the title and both selected values, then runs Python and checks the edited code survives a row change. A stale pair must still open the question. A separate focus move while the animation request is held must survive the diagram replacing the placeholder. The static version still exposes its substitutions and source code when JavaScript is disabled.
- In a 320 × 900 development viewport the shared causal diagram and DETR figure titles both started at y = 153 px. Plain `#research` opened the DETR question at y = 166 px. These positions are observations at that size, not constants in the reader.

## Fitting the equation on a phone

The Chromium job for `1658a4f09` failed the first fit assertion in the Chinese sparse experts guide at 390 × 864. The fixed dialog header could retain its width as the formula area narrowed. With the header still at 372 px and the formula area reduced from 346 to 324 px, the old layout left 19 px of horizontal overflow in a local reproduction. This reproduces the failure mode. The CI log does not record the runner's exact scrollbar width.

The reader now observes the equation slot, reserves space for a classic scrollbar and checks the rendered content after the initial estimate. When the formula cannot fit at 14 px, readers can still scroll it. At the same 324 px width, automatic fit changed from 23.3 to 21.8 px with no measured overflow. After restoring the slot the size returned to 23.3 px. Manual zoom remained at 29.125 px as the slot narrowed again. Tests cover both fitting and maintaining a manual zoom, plus restoring the reading position after closing the formula. No LaTeX, MathML, zoom bounds or source descriptions changed.

## Preservation

The [hash record](record.json) uses the earlier tree shared by the public build and the private backup. The [teaching review](../../learning-studio/paper-reviews/teaching.json) now tracks 189 files, including the two shared URL and navigation helpers. Prior checks remain in [the original report](../../learning-studio/paper-reviews/steps.md).

The offline library also imports the row parser. Only `assets/pack.js` and `SHA256SUMS` changed inside the 1,417-file ZIP. Its updated macOS build is 20,508,709 bytes, SHA-256 `1e303c264538c4f5bdc2878857633dd33f93e58ebb66f82cdf5b8702b83d07b1`. The published build can vary in compressed image bytes. Test the notebooks inside the delivered ZIP against the standalone downloads on the same host.

## Local results for this correction

Codex tested the 29 December build on macOS. Astro checked 1,110 files with two existing hints and no errors or warnings. The static build produced 2,650 pages. Pagefind indexed 2,426 pages in two languages. The link checker covered 12,136 display equations and checked the MathML structure of 57,962 formulas. The two focused unit suites passed 11 cases on the final sources. The earlier 521-test run preceded the final dialog adjustment.

The Chromium pass with `node scripts/check-paper-focus.mjs --shared --all` opened 400 shared pairs at 320 px and inspected 800 equation layouts at 390 px. All titles were visible, both selected values matched and focus returned to the opener. Of those layouts, 221 needed horizontal scrolling inside the formula at the minimum font size. No layout exceeded the dialog. Another 55 browser tests covered paper equations, shared and stale rows, evidence charts, article equations and reading position. All passed. The notation test checked 252 drawing states across three widths. A sample of 50 axe-core audits reported no violations. Automated checks cannot assess how easily a person understands the explanation or replace a manual accessibility review.

The loopback test matched 822 resources, including 400 notebooks against both the local ZIP and their individual URLs. Chromium, WebKit and Firefox each checked 400 offline guides, 10,788 parameter settings and 2,400 paired frames from the revised local archive. The checks compare demonstrations with their documented numbers. They do not reproduce the original research training runs. Remote build and production results belong to the exact deployed commit and must be checked separately.
