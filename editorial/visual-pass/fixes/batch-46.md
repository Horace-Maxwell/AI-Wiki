# Batches 34/36/37 round 2 (re-check findings)

Where this file gives wording, use it exactly. Leave every other caption as it is. hdbscan, gaussian-mixtures, cluster-evaluation, tsne, quantile-regression and survival-analysis have shipped; don't touch them.

## manifold-learning
1. Square-cycle step 4: "yields genuinely different pairwise distances" → "can yield different pairwise distances" (zh 可能产生不同的两两距离). The article says equally optimal embeddings "can have" different distances.
2. Alt text and figcaption: "cyclic row reordering changes …" → "cyclic row reordering can change …" (zh 可能改变).
3. en takeaway "changes the retained subspace" → "can change the retained subspace", to match zh 可能.

## umap
1. The en figcaption ("while staying positive because …") and both alt texts ("above a nonzero floor" / 高于正下界) still carry the claim removed from step 3. Use "the reported loss need not approach zero" (zh 报告的损失不必趋于零) in all of them, so en and zh agree.

## local-outlier-factor
1. Step 4 names centers 1 and 22. Highlight their bars in that step only.
2. Label collisions:
   - the first "7/8, 4/3, 7/8" label starts on the y-axis;
   - the second one touches the 60 bar in steps 3–4;
   - "8/3" touches the purple bar in the ties scene.

## robust-regression
1. The breakpoint figure now separates "…evaluate G at each:" from its $$B=…$$ equation, in en and zh. Move it after the "If some breakpoints have score zero…" paragraph.
