# Batch 20, round 1

Claude already fixed these; keep the edits:
- bayesian-networks: "not automatically causal" in the intuition, the figcaption and collider step 4 (en and zh); "(explaining away)" added to en step 3.
- mutual-information: "symmetric in X and Y" dropped from step 4.
- kl-divergence: "weighted red/blue term" in step 1 (en and zh); the reference point "compared with a predictor that knows the target probabilities" restored in the intuition.

## kl-divergence
1. directed-kl-asymmetry: the bar labelled "red" is teal and the bar labelled "blue" is red. Colour each outcome's bar to match its name.
2. Placement: triangle-inequality-failure sits after the tolerance paragraph in the implementation section. Move it to the theory section, after the triangle-inequality paragraph (en and zh).

## mutual-information
1. nonlinear-and-xor-dependence, zh card: "1 = 0 + 1 bit" should read "1 = 0 + 1 比特".
2. Placement: that figure sits in implementation after "The tables encode…". Move it to after the chain-rule/XOR paragraph in theory (en and zh).
3. Card "mis PMI = −1" should read "mismatch PMI = −1".

## maximum-entropy
1. exponential-weights step 4 (boundary means 0 and 2 need point masses): nothing changes on stage. Highlight the asymptotes at E[f]=0 and E[f]=2.
2. `var_q = F(26,49)` is typed by hand. Compute it from q.
3. feasible-segment step 3: KL 0.2728 is in the caption but not on stage. Label the gap line.

## bayesian-networks
1. The d-separation takeaway bar "d-sep guarantees indep; active path only permits dep": spell out independence and dependence.

## Batch 17 leftovers, round 3 (layout only)
1. confidence-intervals, step 1: the Wald label sits at x 92. Moving it to x 70 would put the p = 0.05 line through it, so give it a short leader line to its dot instead. The "nominal 0.95" line and label stay yellow in all steps; make them grey after step 2.
2. concentration-inequalities, step 1: the dashed guide v1 rises to the Hoeffding height before Hoeffding is drawn. End it at the exact-tail value in step 1, or show it only in step 3.
3. hypothesis-testing, type1-error-vs-power, steps 3–4: the "q = 3/4" label runs into the rejection box and sits on the k=9 peak. Right-anchor it at about X(8.2). Make the rejection-box outline grey after step 1.
