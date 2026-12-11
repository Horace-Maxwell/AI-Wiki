# Batch 10, round 1

The kit's width estimate now uses character widths measured in Chrome, and it warns when text spills out of the box it sits on. I fixed these myself: the numerical-stability log floor (the stable errors now plot at their real values), and the conditioning hedge "relative to its original norm" in en and zh.

## constrained-optimization
1. simplex-projection-vs-clip: the card text `clip:(8/11,3/11,0)` is wider than the card. Shorten it or widen the card (the lint will confirm).
2. Same scene: r4 (θ=1/20, +1/1936) appears in step 3, but only step 4's caption mentions it. Reveal it in step 4.
3. projected-gradient-path, step 4: the caption names (47/64, 17/64, 0). Make the k=4 dots yellow.
4. Delete the dead code at the top of scene 1 (the first Axes and sc.els.clear()).

## numerical-stability
1. forward-vs-backward-error: label the x ticks 10⁻⁸, 10⁻¹², 10⁻¹⁶ instead of 0, 1, 2.
2. Step 1 caption and alt: the computed error at x = 10⁻⁸ is 3.6×10⁻⁹. Write "from about 4×10⁻⁹ to 1" (en and zh), and fix the alt text the same way.
3. Step 4: its caption is about the 80-digit reference, but the only change on stage is tol-t turning yellow. Add a small reference label, or reword the caption to match what the stage shows.
4. cancellation-vs-conjugate: shorten the bar text ("Same math function, two algorithms: keep x unrounded").

## floating-point
1. binary64-spacing-and-ties, step 4: write "Within a binade [2ᵉ, 2ᵉ⁺¹) the spacing is 2ᵉ⁻⁵²; near 1 that is ε" (en and zh). Drop the red recolour of mid-d/mid-t, or explain it in the caption.
2. Change the box label `gap 2 → 2⁵³` to "spacing 2 → rounds to 2⁵³" (zh: 间距 2 → 舍入到 2⁵³).
3. nonassociative-addition: the zh title adds "a = 2⁵³，b = 1，c = −2⁵³", which the en title lacks. Make both titles match.

## conditioning
1. diagonal-amplification, step 4: drop the clause about equal scaling 10⁻¹²I (the next scene shows it).
2. eigenvalues-vs-singular-values: in the bar text, write "real symmetric invertible: |λ|" (zh: 实对称可逆阵才看 |λ|).
3. zh labels say σ₁/σ₂ while zh captions say σ_max/σ_min. Use one pair in both.
