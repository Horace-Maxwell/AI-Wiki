# Batch 21, round 1

Claude already fixed these; keep the edits:
- expectation-maximization: "local optimum or saddle point" is gone everywhere (the article never says it). It now reads: no global guarantee in general, and boundary starts at 0/1 can become fixed points. That line came from my own brief, not from you.
- markov-random-fields: the Hammersley–Clifford caption is now "for strictly positive finite distributions… equivalent".
- factor-graphs: "at every variable"; bt2 is now "With a cycle, exactness is no longer guaranteed".
- belief-propagation: "in our example" restored; zh 很快 removed; zh step 4 matches en ("may not converge", evidence recycled).

## markov-random-fields
1. potentials-and-partition step 3 says "Dividing every weight by Z = 36…", but Z isn't on stage until step 4 and nothing is yellow. Show Z in step 3 and highlight the 010 and 111 labels.
2. conditional-vs-marginal-independence: add "Observing B separates A and C" to the last caption (zh to match).

## factor-graphs
1. bipartite-tree-messages: the m_{f→B} label crosses the top dashed borders of both subtree boxes, and m_{g→B} sits on the bottom border. Move both outside the boxes.
2. Nothing is yellow in steps 1–2 (circles/squares, then the two subtrees); in step 3 m_{g→B} is not yellow. Highlight what each caption names.
3. Step 4 mentions the parity star, which the stage doesn't show. Show it or cut the clause.

## expectation-maximization
1. `pi1_frac = Fraction(39,70)` and `pi_star = Fraction(5,8)` are typed by hand. Compute them from the responsibilities and from the root of the derivative.
2. Step 2 shows t=10 as 0.625, which looks identical to step 100. Use 4+ decimals.
3. Step 2 claims ℓ climbs, but no ℓ is on stage. Show it.
4. The bars start at a 0.45 baseline, which exaggerates differences. Use dots or a line.
5. Step 4: the gap between ℓ(π₁) and F is about 3 px. Make it visible.
6. The captions mix "pi_0" and "π₀". Use π throughout.

## Batch 19, round 3 (layout only; Claude already fixed the wording)
Claude's wording fixes, keep them:
- permutation-tests: alt text; the ties step caption now matches the card; headings "…, 6 ways" and "(0) vs (1,3): 3 ways".
- entropy: "average code length equals H(X)" instead of "lower bound".
- cross-entropy: "argument order matters" instead of "not a distance".
- sampling-bias: zh card 偏差².

1. sampling-bias:
   - selection step 3: r4 is still yellow from step 2. Reset it.
   - HT steps 1–3: the "2" bar label sits on the E = 10/3 dashed line, so it reads as the line's label. Put "2" inside its bar, or raise the line's label.
2. entropy:
   - surprisal step 3: reset r4 ("0 ≤ H ≤ 2.322") to its normal colour.
   - Step 1: the card says H(p), the caption says H(X). Use H(X).
3. cross-entropy: the bar labels show 3 decimals and the card shows 4. Use 4.
