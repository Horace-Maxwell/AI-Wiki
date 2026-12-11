# Batch 2: fixes from the independent check

New kit option: `Axes(..., equal=True)` makes one unit the same length on both axes. Use it in every scene that shows vectors, lengths, angles, circles or slopes. The checks found unequal scales in norms and inner-products, which made b look longer than a, the unit circle look like an ellipse, and right angles look skewed.

General rules, which apply to every later batch as well:
- **Yellow** goes on the element each step's caption names. Dim the rest. Data is BLUE; PURPLE is only for parameters and weights.
- **Numbers** in captions and on-stage text come from f-strings built on the article's variables.
- **One change per step.** If a step reveals three or four things, split it.
- **The final frame stands alone**, because it is the static fallback and the alt text describes it. It must show everything the last caption and the alt mention, so do not hide the labels that explain it.
- **Axis lines** sit at 0 when the ticks say 0. Keep labels and boxes off tick labels and axis labels.
- **Text inside a box** goes at baseline = box centre + 5.
- **Placement:** never between a lead-in such as "This complete Python program…" and its code block. Put the scene after the code block or after the theory paragraph instead.

## basis-rank
1. change-of-basis step 4: make v2b2 yellow and dim v2b1. Steps 1–2 must highlight what they name. Step 5 must keep lbl-b1 and lbl-b2, dimmed.
2. pivot-elimination: split steps 2 and 4 so each step makes one change. Make the pivot boxes yellow when the caption names them.
3. Move lbl-new up about 16 units, clear of lbl-std. Move lbl-b1 off the x-tick "1". Move the matrix digits down 5.
4. In zh, change l-hdr to "两行线性相关的 2×2".
5. Move pivot-elimination so it comes after the code block, not between "This complete Python program counts pivots…" and the code.

## linear-systems
1. three-outcomes step 5 changes nothing on stage, and the final frame shows only the parallel case. Bring back all three cases (for example as three small panels) so the final frame matches the step-5 caption, the alt and the figcaption.
2. In the step-5 caption, replace "rank", which is not defined yet, with "independence and consistency".
3. three-outcomes: draw the x-axis at x₂ = 0 (for example ylim (0, 3)) so that (3, 0) sits on it. Move eq-l1 off the blue line and u-lbl off u-l1.
4. residual-vs-error: move x̂ = (1, 0) off the tick "1". Move the bottom bar clear of the x₁ and (Ax)₁ axis labels, and move hdr-r clear of "(Ax)₂".
5. Highlight in yellow what each caption names.
6. In zh, change "纵轴被压缩 ε 倍" to "纵坐标乘以 ε".
7. intuition-en: change "both lines say the exact same thing" to "both equations…", and "never tells you" back to "cannot determine".

## norms
1. Use `equal=True` in both scenes (three-norms-compare, norms-and-normalize).
2. Move the `x=(3,-4)` label clear of `‖x / 5‖₂ = 1`, and put `(0.6,-0.8)` on the other side of its vector.
3. Move the three-norms takeaway box off the e₁ axis label.
4. Highlight only the named element in yellow and dim the others. Make b blue (data), not purple. Step 1 needs a highlight.
5. Format every number from `na`, `nb`, `nx` and `ux`. `v2a` shows 5, not 5.0.
6. Change the step-5 caption to "None of the three is wrong". In zh step 4, use "小于", not "远小于".

## inner-products
1. Use `equal=True` in both scenes, so that perpendicular really looks perpendicular and the right-angle mark is square.
2. dot-vs-cosine step 3: the arrow labelled 10x = (10, 20) is drawn at (1.6, 3.2). Mark it "not to scale" or use an axis break. Move that label off the dot-product card.
3. weighted-orthogonality: move the badge off the x tick labels and x₁, and move `y' = (4, -1)` off its arrow.
4. Name v in step 1 before step 2 uses it. Show on stage the "dividing by both lengths" from step 5. Make y blue. Highlight in yellow what each caption names.
5. Build caption numbers from variables.
6. Move dot-vs-cosine after the code block, or after the theory paragraph "Cosine compares directions…", and not between the lead-in and the code.
7. In the zh title and card, drop "：长度与方向", and make the card read "点积" to match the English.
8. Intuition: restore the hedge, "can be large simply because a vector is longer" (zh "也可能只是因为向量更长"). Cut the extra "weighted scorecard… decision number" sentence.
