# Batches 25 and 27, round 3

Claude has already made these fixes. Keep each edit exactly as it is:
- multinomial-logistic: both intuition files are now the article's original text, including `<strong>`. Leave them alone.
- generalized-linear-models, zh step 4: 泊松似然可直接接受 y = 0.
- bias-variance zh: 预知真值 replaces 神谕.
- bayesian-decision-theory: the zh alt text uses 1−p.

## Rule for every scene, including future batches
A highlight lasts one step. When a step's caption moves on, return the previous step's yellow elements to their normal colour. The element the caption names is the one that is yellow. When a caption names several values, highlight all of them.

## Items
1. On every bar chart with an x-axis title ("class k", "model setting", "data split", "action or value"), the title sits directly under the middle tick label and reads as a second line of it. Add more space, or move the title.
2. multinomial-logistic:
   - zh legend: "softmax 概率" ends about 4px before the red swatch. Move it.
   - three-class step 4: orig and r3 are still yellow. Highlight ch ("400 steps") instead.
   - The "λ=0.05" in ch is hand-typed. Format it from the penalty variable.
3. generalized-linear-models: poisson step 4, p21 is still yellow from step 3.
4. linear-discriminant-analysis:
   - Ridge scene: the "0.545" and "0.455" labels touch.
   - prior-shift step 3: the shifted boundary passes about 3.5px from the (1.5, 1) query, so the flip to B can't be seen. Add a side label (e.g. "→ B").
   - Step 4: qry is still yellow.
5. quadratic-discriminant:
   - circular step 4: the caption says the boundary is gone, so grey out the circle. q1 is still yellow.
   - "+3/8", "8/9" and "0.733273" are hand-typed (scenes.py:79, 188, 208). Format them.
6. bias-variance:
   - decomposition step 2: the caption names all three totals and Bias²+Var. Highlight all of them.
   - zh intuition: add 四个等概率训练序列, matching en.
7. ridge-regression: step 3, the dashed l2-ball appears but no caption mentions it. Mention it, or show it later.
8. bayesian-decision-theory:
   - perfect-info step 4: the caption is bt2's content. Highlight bt2, not bt1.
   - Use one term, "net benefit", rather than "Net gain".
9. supervised-learning:
   - Step 4 of both scenes: highlight bt2.
   - train-val-test step 3: "2.5 (y=1) missed" runs onto the y-axis line.
   - Step 1: the caption lists the training points; highlight them.
10. mcmc:
    - diagnostics: highlight the c1 column values the captions name (2941 in step 1, P(1,1)=2/3 in step 2, the IID SE in step 3), and bt2 in step 4.
    - Balance step 3: the bar and bt are still yellow from step 2.
11. variational-inference:
    - mean-field step 1: the caption names off-diagonal 1/6 and covariance 1/12. Highlight those, or move the clause to step 3, where covariance appears.
    - ELBO step 4: mention bt2 in the caption.
