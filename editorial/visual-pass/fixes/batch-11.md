# Batch 11, round 1

A general rule from this round: when an axis shows categories or a sweep (h = 1/2, 1/4, 1/8, or 4, 8, 16 steps), label its ticks with those values, never with 0, 1, 2.

## log-sum-exp
1. The zh stage labels say ln 2; the zh captions and the article say log 2. Use log 2 everywhere.
2. log-softmax-shifted-coords: s3a says "Exact" and the step 3 caption says "to full precision", but the article's assert allows 1e-15. Write "Correct" and "keeps −log 2".
3. shift-avoids-overflow, step 3: it subtracts 1001, sums, and adds it back in one step. Split it into two steps.

## finite-differences
1. Data error: at h = 10⁻¹⁶ the estimate collapses to 0, so the error jumps to e ≈ 2.718 (the highest point). Fix the caption (en and zh), the alt text and the stage label ("estimate = 0").
2. The sweep from 10⁻² to 10⁻¹⁵ is not in the article. Say in the caption that it is computed with the article's own function over that range, and say it uses forward differences.
3. Remove the dead floor max(e, 1e-16).
4. forward-vs-central-error: label the x ticks 1/2, 1/4, 1/8.
5. en caption: "roughly halves", to match zh 约减半.
6. Intuition rewrite: restore "diagnostics" (zh 诊断), not "gradient checks".

## fourier-transform
1. placement: put time-samples-and-parseval after the Parseval $$…$$ block, not between "energy satisfies:" and its equation (en and zh).
2. signal-to-spectrum, step 4: write "IFFT restores x[n] to within 1e-12", and highlight bins 3–5, which the caption names.
3. y label: "Re/Im Xₖ", not "X_k".
4. zh legend: "2cos(2πn/8)" and "sin(4πn/8)", as in en.
5. Make the en and zh placement captions say the same thing about energy.

## differential-equations
1. placement: put explicit-vs-implicit-T1 after the "Error and stability answer different questions" paragraph (en and zh).
2. T1: label the x ticks 4, 8, 16.
3. T1 step 4: write "removes the kh < 2 stability limit for this decay test" (zh to match).
4. explicit-euler-regimes, step 3: split h = 1 and h = 5/4 into two steps, and make each one yellow in its own step.
5. The label "h=3/4" sits at y = −1.25, but that line ends at 1/16. Move it next to its line. Use "yₙ", not "y_n".
6. Make the en and zh placement captions match (zh adds 81/16).
7. Intuition rewrite: restore "differential-equation-based generative methods" (it covers SDEs as well) and "independent variables".
