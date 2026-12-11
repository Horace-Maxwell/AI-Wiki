# Batch 1: fixes from the independent check

The kit was fixed. `color=`, `sw=` and `dash=` now work: `color` sets the stroke on lines, paths and polylines and the fill on text, rects and circles. An arrowhead takes the colour of its line, and an unknown attribute raises an error. The colours in your scenes therefore now render, so check that each highlight really lands where the caption points.

Rules that apply to every topic, this batch and later ones:
- In every step, show the element the caption names in YELLOW.
- Use BLUE for input data and PURPLE only for parameters or weights.
- Build the numbers in every caption from the article's variables (f-strings), never type them in by hand.
- Draw axes through the origin when the caption talks about "the axis". Use equal x and y scales when angles or slopes matter.
- Move every label off the lines and off the other labels.

## scalars-vectors
1. In intuition-en.md, change the sentence to "AI models often pack each observation into a vector" and drop "so math can run on it cleanly".
2. vector-addition: move the `lx` and `ly` labels off the dashed guide `gx` at x = 4, or end `gx` below them.
3. linear-combination: move `lny` to the right of its arrow, for example x = X(6)+6, y = Y(2.5). Raise `lr` or shift it left so it does not touch the red arrowhead.
4. Make `y` BLUE, since it is input data, and highlight in yellow what each caption names (vector-addition steps 1, 2 and 4; linear-combination steps 1, 3 and 4).
5. Change the last caption of vector-addition to "matching slots only: apples with apples, bread with bread", or show the swap on stage.
6. Format "5 apples and 0 loaves" from `res`.

## matrix-multiplication
1. In the placement caption and alt, say that x = (1, 1) is a toy value, not from the article. Replace "shear H then horizontal stretch S" (zh 切变) with "H (add x₂ to x₁) then S (double x₁)".
2. Move `lbl-hs` clear of `vec-sh`, for example below and left of its dot.
3. order-matters step 4: reset `vec` to (1, 1) first, or split it into two steps.
4. Build the caption arithmetic from `A` and `B`. Reveal A and B before AB in row-by-column.

## linear-transformations
1. kernel-and-image: `diff_pt` must be `v_pt - u_pt` so that it equals (1, −1), matching its label, the caption and the article.
2. kernel-and-image: draw the axes through the origin (or show the line x₂ = 0 from step 1), so that (5, 0) sits on the visible horizontal axis.
3. kernel-and-image: draw the input (3, 2) in a blue shade, not purple.
4. In intuition-zh.md, use `**` for bold instead of `<strong>`.

## vector-spaces
1. closure-test step 5: the claim is wrong, since 2p − q also has sum 1. Say convex averages "stay valid (sum 1 and nonnegative)", in both en and zh.
2. In the zh figcaption, change "只有取平均才留在 1" to "而取平均仍留在 1".
3. closure-test zh stage labels: change "(sum = 2)" to "（总和 = 2）", and do the same for sum = 1.
4. subspace-vs-simplex: use equal x and y scales with the axes through the origin. Move `lbl-sub`, `lbl-aff` and `lbl-q` off the lines and keep the dots clear of the labels.
5. subspace-vs-simplex step 5: split it into two steps (p + q leaves the set; the average stays in), then add a final takeaway step.
6. In intuition-en.md, restore the hedge: "helps you judge whether…", not "tells you whether…".
7. In intuition-zh.md, use `**` for bold instead of `<strong>`.
