# Batch 31 round 1

Claude already fixed these; keep the edits exactly:
- lightgbm: bar "No global-optimum guarantee; low SSE ≠ fewer updates"; zh card rows "SSE=…，更新 N".
- catboost: step 4 keeps the article's full caveat (identical train/test feature distributions, low estimation variance or good predictions); prefix step 1 "with the same zero start and unit step" (zh 同样从零出发、步长为 1).
- svm: card "infeasible witness (1,0)" / 不可行见证 (1, 0).

Standing rules: a highlight lasts one step, and every element a caption names is highlighted. Use the standard placement.json format.

## lightgbm
1. In the goss scene, the hat in `Ĝ` renders detached at normal size (in "weighted sum Ĝ", "E[Ĝ]", "E[Ĝ²]" and "Var(Ĝ)"). Write "estimate" and "E[est²]", or use a plain G̃-free notation.

## catboost
1. ordered-vs-full: the dashed "full 5/8" line runs through the "1/2" labels, and the "7/8" line runs through both "3/4" labels. Move the labels or the lines.

## stacking
1. meta-weight: the bars start at y = 8, which exaggerates 11 vs 12.6. Start them at 0, or use dots.
2. The stage shows "12.6" and "14.5", but the captions give 467/37 and 537/37. Use the fractions on the stage.
3. The "Endpoint or mix" label (r5) appears in step 3, but no caption mentions it there. Move it to step 4.
4. Parity:
   - zh adds "或 OOF 必然胜出", "高达" and "仅为"; en has none of these.
   - en omits the article's sentence "The stack selects just the ridge endpoint in this example, so it does not beat that ridge model."
   - Align en and zh, and add that sentence (zh from the zh article) to the final step.

## svm
1. c-path step 3 says "only x = −1 carries α = 1". Highlight pt-1, and build the text from fit_c['alpha'].
2. fixed-intercept step 1 describes the conflict points (1, ±1), but they are not drawn. Draw them. The origin dot appears with no caption; mention it or remove it.
