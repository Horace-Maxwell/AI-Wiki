# Batch 34 round 1

Claude already fixed these; keep the edits exactly:
- hdbscan: step 4 now follows the article ("cannot form a link cheaper than…"); the bar now names mutual reachability in both languages.
- spectral-clustering: {n_bip} bipartitions "up to complement" (互补视为同一), and "exact" in both languages; the zh step-1 "连续松弛下界" is removed.
- gaussian-mixtures: intuition paragraph 1 is the article's own wording again ("can put", "may still be compatible"; zh 两种成分，强行分到一组); zh bar 初始化会产生影响.
- cluster-evaluation: the zh title no longer says 截然相反; the zh card reads "ARI 分" and "覆盖 N"; zh step 1 adds ≈ 0.72.

## hdbscan
1. In core-distances-and-tied-chain, step 3, the caption describes the equally spaced chain (0, 1, 2, 3) being removed together. Draw that chain.
2. In condensed-tree, step 4, the caption names branches (1, 2) and their labels. Highlight b1 and b2, and show the labels.
3. Some numbers are typed in by hand: "stops 0, 1, 2", "10, 12, 14", "stop 30", "0–2", "10–14", "all −1", and the "(ms=2)" in the title. Build them from the code.

## spectral-clustering
1. Build "weight-3" and "= 18" (two-triangle scene) from the code.
2. Use the same precision for "1.018" (bar) and "1.0180" (card).

## gaussian-mixtures
1. In the soft-responsibilities scene, step 1, the caption names −2 and 2, but −3 and 3 are highlighted too. Highlight only −2 and 2.
2. In step 3, the far-component case is only card text. Draw it.
3. Build "(0.0, 0.0)", "(0, 1000)", "x = (0)" and "0.5 line" from the code.

## cluster-evaluation
1. In the silhouette scene, step 1, show a, b and s for record 0 on the stage. In step 2, show H, P, Q and E, and draw the four points.
2. Build "Same 4 records", "x=(0,1,10,11)", "x=100" and "all −1" from the code.
