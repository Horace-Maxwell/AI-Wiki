# Batch 34 round 3 (layout only)

Claude has already made these changes; keep them exactly:
- hdbscan zh step 4 no longer starts with 核心距离含自身：.
- gaussian-mixtures zh step 4 now has 固定方差下.
- cluster-evaluation: the silhouette-vs-ari figure now sits after the ARI paragraph ("Against the alternating categories…").

Change no wording.
1. hdbscan, core-distances-and-tied-chain, step 3: the (0, 1, 2, 3) chain is drawn inside the core-distance axes, so it reads as plotted data. Move it to its own strip below the axes (around y 218–240).
2. gaussian-mixtures, soft-responsibilities, step 3: the far-component inset is drawn inside the r₁(x) axes. Its "x=0" and "μ=1000" labels sit over the −3 and 0 ticks. Move the inset outside the plot.
3. cluster-evaluation, silhouette scene: the number-line positions [38, 60, 138, 160] are hand-typed and not to scale. Compute them from xs with one linear scale. A broken axis is fine if you mark it.
