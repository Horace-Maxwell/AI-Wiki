# Batch 1, round 2 (re-check after fixes)

Running scenes.py now prints `LAYOUT` warnings. Fix every one of them. Most of the overlaps found in this re-check show up there.

## scalars-vectors
1. intuition-zh.md: drop "，方便统一运算", to match the English fix.
2. Clear all LAYOUT warnings, for example `lx` sitting on arrow `vx` and `lr` touching the dimmed 2x line.
3. Use `Axes(..., equal=True)` in both scenes.

## matrix-multiplication
1. x = (1, 1) does come from the article (Exercise 3 compares SHx and HSx for x = (1, 1)). In the alt text and caption, change "not from the article" / "非正文数值" to "from Exercise 3" / "取自练习 3".
2. Clear all LAYOUT warnings: `lbl-hs` vs `lbl-sh`, `lbl-x` vs `lbl-hx`/`lbl-sx`, and `calc-done` spilling past `calc-bg`. Widen the box or shorten the text.
3. In step 6, build "1 unit" from `sx[1][0]`. In step 7, the caption names SHx and HSx, so make them yellow.

## linear-transformations
1. kernel-and-image: use `equal=True`, so that the kernel line x₁ + x₂ = 0 is drawn at 45°.
2. Clear all LAYOUT warnings: `lbl-out` on the dashed tracks, `lbl-ker` crossed by the y-axis, `lbl-e2` and `lbl-te2` crossing lines.
3. basis-to-output: make the element each caption names yellow (`v2t1` in step 5, `ve1` in step 3). Show the answer `lbl-tx` in yellow when the caption names it.

## vector-spaces
1. Clear all LAYOUT warnings in subspace-vs-simplex. Suggested positions:
   - `lbl-sub`: lower left along its line.
   - `lbl-aff`: left of its line, at the top.
   - `lbl-q`: right of q.
   - `lbl-p`: below and right of p.
   - `lbl-avg`: below and left of its dot.
2. Mention u in the step-1 caption, and highlight in yellow what the final step names.
