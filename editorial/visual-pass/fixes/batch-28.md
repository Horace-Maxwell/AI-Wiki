# Batch 25 round 2

Claude already fixed these; keep the edits exactly:
- bias-variance step 3: "each training label helped set its own fit" (zh 训练标签参与决定了自身的拟合), and zh 这些线.
- linear-regression zh bar: 测试误差可能上升.
- bayesian-decision-theory: "net benefit over the best direct action"; "a costly enough test can net a loss"; alt "1−p".
- supervised-learning: "repeatedly guide choices"; bt2 "N invented points: no reliable accuracy estimate".
- mcmc: "proper share of visits". machine-learning alt "(b − 2)²".

## Layout and highlight items
1. bias-variance: in the tradeoff scene, step 1 highlights nothing although its caption names Bias² and Variance. Make c-bias, lbl-bias, c-var and lbl-var yellow in step 1. Optional: the intuition dropped "across all four equally likely training sequences"; put that phrase back.
2. ridge-regression: the zh card rows "2列λ=2: 4/3" are cramped. Use "2 列，λ=2: 4/3".
3. bayesian-decision-theory: in the risk scene, step 4 keeps step 3's yellow on d-t1, d-t2, t-t1 and t-t2. Reset those and highlight p-ins.
4. supervised-learning: in the split-roles legend, the gaps between swatch and label are uneven (worst in zh). Use anchor='start', as the VI legend does.
5. mcmc:
   - Balance scene, step 3: the "4/11" label for state 2 runs over the right edge of bf-2. Move it.
   - zh legend: the gaps are uneven. Use anchor='start'.
6. variational-inference: in elbo-gap step 2, make the whole elbo polyline yellow, not only the final point.
