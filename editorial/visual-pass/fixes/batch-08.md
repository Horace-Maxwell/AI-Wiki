# Batch 7 (taylor-expansion, integration) and batch 8: fixes from the independent check

New automatic checks:
- `apply-visual-pass.py` now refuses a rewrite that drops a component, such as `<TaylorFigure />`, from the original intuition section.
- It also prints `HEDGE` warnings when a hedge word (may/can, often, about, if/when, 可能, 往往, 等, 若…) appears fewer times in the rewrite than in the original. Clear every one: restore the hedge, or keep the same limit in other words.

## taylor-expansion
1. Put the `<TaylorFigure … />` component back into the intuition section, exactly as in the original, in both languages.
2. In `l-q`, write "q(x) = exp(−1/x²)". The current form reads as e⁻¹ divided by x².
3. flat-function-counterexample: use at least 4 steps. Show the gap at 0.5 first, then the takeaway bar.
4. Move `l-ts` "Taylor series ≡ 0" next to its line.
5. Intuition paragraph 2: split the long sentence joined by semicolons into short sentences.

## integration
1. Step 3: the article never says "Simpson's rule fits parabolas". Write "Simpson's rule is exact for x², so it gives 1/3 at n = 2".
2. In the last step, state the takeaway: the trapezoid error quarters with each doubling, and Simpson is already exact.
3. Write "Trapezoid error", not "Trap error".
4. density step 2: drop "loss" from "Multiply loss x²".
5. Move `l-w` and `l-sq` next to their curves.
6. Intuition: restore "of a model" and "related" in en, and remove the added 只 in zh.

## convexity
1. chord-above-curve step 3: a function is not "positive semidefinite". Write "bowl is a sum of squares, so gap = θ(1−θ)·bowl(x−y) ≥ 0".
2. saddle-counterexample: use at least 4 steps. Show the curve first, then the chord and gap.
3. Intuition: in en write "precise inequality", not "sharp". In zh write 精确的不等式, not 严格的. Restore "can have" in the circle sentence. Return "local checks give global guarantees" to the original "local optimization conditions imply global conclusions".

## lagrange-multipliers
1. Intuition: in en "can create"; in zh "却可能比平摊更大". The original says "may".
2. gradient-meets-line step 3: make `vgc` yellow.
3. Step 4 en: "proving the unique global minimum".

## kkt
1. box-kkt-cases steps 2–3: show the gradient (e.g. a card row "x−a = −2"), or drop the phrase.
2. zh `bt`: write （并非严格为正）.
3. kkt-four-checks `bt` en: "global-min certificate needs convexity".
4. Steps 1 and 3: make the named elements yellow.
5. Intuition: restore "can" in en and 等 in zh.

## duality
1. `lpp`: write "f(3)=2", not "p*=2"; p* is not known yet in step 1.
2. Clip the curve `cp` at about x = 4.1 so it stays inside the axes.
3. Step 2: say "dashed line = upper bound 2", because `pstar` appears in that step.
4. Intuition: return "sharp lower bound" to "useful", and 也常常能算出 to 仍可能算出.

## derivatives (left over from batch 6)
1. secant-to-tangent: show the tangent (dashed) from the first step, so the secants are seen closing in on it. Or add an inset at x = 4 that makes the h = 0.01 secant visible.
