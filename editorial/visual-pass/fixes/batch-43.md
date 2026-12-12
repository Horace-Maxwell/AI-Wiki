# Batch 36 round 1

Claude already restored two intuition caveats verbatim; keep them exactly:
- umap: "Constructing the graph alone does not produce an embedding."
- isolation-forest: "Here the split is sampled, not chosen to improve a supervised loss."

Use the exact wording given below. Keep every other caption unchanged.

## manifold-learning
1. square-cycle, step 3:
   - en: change "makes that same distance 0" to "can make that same distance 0";
   - zh: change 变为 0 to 可能变为 0;
   - zh takeaway: change "…会改变保留子空间与点对距离" to "…可能改变保留子空间与点对距离".
2. Labels:
   - change en "rot 1D d(0,2)=…" to "reordered 1D d(0,2)=…" (the article says rotation preserves geometry; this is a reordering);
   - change zh card "误差 ≈" to "strain ≈" so it matches the caption.
3. u-walkway:
   - step 1 zh: add "，strain 0.0" (computed) to match en;
   - step 3: draw radius 3 and the 21 edges the caption names, and say in the caption that the shortcuts are recoloured;
   - axes: use equal x/y scales (Axes(..., equal=True)), because the scene is about distances.
4. Placement: move u-walkway after the paragraph that states radius 3 / 0.9 (en and zh).

## tsne
1. perplexity, step 3:
   - en: "Valid perplexity needs m < p < n − 1; a row with squared distances (1, 1, 4) has m = 2, so 1.5 is rejected."
   - zh: "有效困惑度需满足 m < p < n − 1；平方距离为 (1, 1, 4) 的行 m = 2，因此 1.5 被拒绝。"
2. Figcaption, rewritten in parallel:
   - en: "Each row's precision search hits perplexity 2.5 (valid because m < 2.5 < n − 1), and the six points form two tight 1D groups; map distances are not calibrated input distances."
   - zh: "每行精度搜索都达到困惑度 2.5（因 m < 2.5 < n − 1 有效），六点形成两个紧凑的一维组；地图距离并非校准后的输入距离。"
3. perplexity, step 4:
   - en: "Changing perplexity changes P itself, so KL values across perplexities are not comparable; map distances are not calibrated input distances."
   - zh: "改变困惑度就会改变目标分布 P，不同困惑度的 KL 不可直接比较；地图距离并非校准后的输入距离。"
4. kl-descent, step 3: the all-zero run stopped at step 0. Draw a single point at step 0, not a dashed line across all 100 steps.

## umap
1. cross-entropy, step 3: 2.539, "irreducible" and "stays above zero" are not in the article.
   - en: "The reported loss need not approach zero."
   - zh: "报告损失不必趋于零。"
   - Remove 2.539 unless the article's code prints it.
2. cross-entropy: the title and alt promise a "1D layout… two separated groups". Draw the 1D coordinates, or drop the claim from the title and alt.
3. fuzzy, step 3 zh: remove 不像 t-SNE 那样. The article makes that contrast only for q's denominator.
4. fuzzy, step 4: the caption describes stage 2, but the stage shows the box "Local memberships ≠ probability table". Make them agree; the simplest fix is to show the box in a step whose caption says it.

## isolation-forest
1. corrected-paths, step 2:
   - en: "(9,9) has corrected path 1 or 2 in every tree." (In tree 3, (9,9) is not in the sample, so "isolates in 1 or 2 cuts across all 7 trees" is false.)
   - zh: "(9,9) 在每棵树中的校正路径都是 1 或 2。"
2. The legend shows "(9,9) & (90,90)" from step 2, which gives away the tie before step 3 explains it. Add (90,90) to the legend in step 3.
3. Step 3 changes only the panel colours. Show something the caption describes, such as highlighting (90,90)'s paths.
4. harmonic, step 2 en: replace the code-like "((4,),)×6 … (same 0.5)" with "six identical training rows (score 0.5)", matching the zh.
