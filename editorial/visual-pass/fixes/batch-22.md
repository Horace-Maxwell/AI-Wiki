# Batch 20 leftovers and batch 22, round 1

Claude already fixed these; keep the edits:
- mutual-information: H(Y), PMI and I(Y;Z|X) are now computed from the tables.
- maximum-entropy: KL is computed with the article's divergence expression.
- bayesian-networks: "marginally independent" and the d-sep bar.
- kl-divergence: figure order swapped.
- mcmc: all diagnostics wording now uses the article's own words ("can reveal problems but are not universal proofs"; burn-in, thinning or a high acceptance rate "do not certify mixing"); "not independent"; "the IID standard error ignores these autocorrelations".
- importance-sampling: "q > 0 wherever p·h contributes (full target support is sufficient)"; zh intuition says the correction relies on coverage.
- variational-inference: no "true posterior" claim; "in exact arithmetic"; "more sweeps cannot represent a dependence that the family forbids".
- markov-chains: the detailed-balance clause is in the en caption; the service chain says why it is irreducible and aperiodic (all entries positive).

## Batch 20 leftovers (layout)
1. kl-divergence triangle card: "c = (0.4, 0.6)" is purple like the "sum" bar. Make it grey.
2. maximum-entropy:
   - Step 4: label gap-r with KL ≈ 0.3574, the way gap-l is labelled.
   - Step 4: the yellow line as-lo lies on the x-axis and is barely visible. Lift it or mark it.
   - Step 3: show "Var = 26/49" on stage.

## markov-chains
1. Format the flip chain's "(1/2,1/2)" and "1/2" from computed values.

## mcmc
1. detailed-balance step 4: the irreducibility clause has nothing on stage, and nothing is highlighted. Highlight what the caption names.

## importance-sampling
1. ordinary step 4 has an empty set, and step 3 highlights nothing. Highlight what each caption names.
2. The "3/4" labels touch at paths 01 and 10 and read "3/43/4" (en and zh). Separate them.
3. Format "(each prob 1/4)" from rows[0][1].

## variational-inference
1. ELBO scene:
   - The sweep-0 ELBO (about 0.78) is below the y-axis floor of 1.15, so the curve dives 70 units under the x-axis, through the "0" tick and into the takeaway bar.
   - Extend ylim to include history[0]. pt-0 is hidden under the bar in step 4.
2. Format the hand-typed values from computed ones: q_fracs = [F(1,4)]*4, var_frac = F(1,4), "(0.1, 0.9)", and "Means 0.5" (the article writes 1/2).
3. Nothing is yellow in ELBO step 1 (log Z), ELBO step 3 (gap) and mean-field step 4 (bt2). Highlight what each caption names.
4. Intuition: the rewrite is more technical than the original (q(A)q(B), covariance 1/12). Make it plainer and keep every fact.
