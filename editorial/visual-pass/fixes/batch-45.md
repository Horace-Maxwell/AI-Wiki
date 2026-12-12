# Batch 38 round 1

Where this file gives wording, use it exactly. Leave every other caption as it is.

## learning-to-rank
1. ndcg-vs-pairwise-loss, step 3 caption and figcaption: "J shifts from 0.211 to 0.418". At 2w* almost all of that rise comes from the λ penalty, while the pure pairwise loss falls from 0.1117 to 0.0218. Show the unregularized loss (computed) next to J, and say so:
   - en: "At 2w*, NDCG stays 1.00; the unregularized pairwise loss falls to {…} while the penalty raises J to {…}."
   - zh: "在 2w* 处 NDCG 仍为 1.00；未加正则的成对损失降到 {…}，而惩罚项使 J 升到 {…}。"
2. pairwise-loss step 4:
   - en: "Averaging pairs within each query, then across queries, means a query with many pairs does not automatically dominate."
   - zh: "先在每个查询内平均文档对，再平均查询，避免文档对多的查询自动占主导。"
   Show this on the stage, for example per-query weights.
3. ndcg step 3 makes three changes at once. Move the all-zero-grades case into its own step.
4. Card labels:
   - zh "2w*: 仍=1.00" → "2w*: NDCG 仍为 1.00".
   - en "s+c: J = 0.2108" → "same shift: J = 0.2108" (zh 同一平移).

## online-learning
1. fixed-rate-vs-horizon-tuned-regret: the q=2 curve reaches 4/3 at t=11, above ylim 1.3. Raise ylim to about 1.45. Move the "q=2: 1" label off the t=9 peak.
2. Takeaway bar: "horizon q gives O(√T)" → "O(√T) bound (fixed K)" (zh "O(√T) 上界（K 固定）").
3. pre-update scene:
   - the en x labels "R2 valid" and "lookahead" run together;
   - the zh labels drop "valid" (有效);
   - the "lookahead" tick shows from step 1, before its bar.
   Fix all three.

## active-learning
1. noise-trap step 3: the "1-flip" bar is 3 queries tall but labelled "θ=4!". Label it "3 queries (θ=4)" (zh "3 次查询（θ=4）") and name it in the caption.
2. Figcaption "cuts mean labels from 5 to 3" → "cuts mean labels from 5 to 3 under a uniform prior" (zh 在均匀先验下).
3. halving step 4: the caption says "at most 4 transcripts", but the stage doesn't show it. Show the count.

## imbalanced-learning
1. prevalence-shift step 4:
   - en: "Keep validation and final evaluation data representative of the intended evaluation population, or explicitly report the sampling design and target weighting."
   - zh: "验证和最终评测应代表目标评测总体，或者明确报告抽样设计与目标权重。"
2. Move the prevalence figure after the paragraph that states the calculation is "under a stated prior-change model", in en and zh.
3. pr-vs-roc step 3: show the constant-score baseline (1/2 and 1/20) on the stage, and keep the article's caveat that it is not a claim about every random ranking.
4. Layout and labels:
   - the "0.58" label overlaps the AUC bar;
   - give the AP bar its own tick;
   - zh tick 全负率 → 全负准确率;
   - zh 排序 → "ROC AUC / AP".
5. Bar "hide modest AP", figcaption "AP stays …" and zh 仅 go beyond the article. Use "while AP is 521/900" (zh 而 AP 为 521/900), computed.
