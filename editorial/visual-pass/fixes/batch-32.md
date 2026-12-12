# Batch 30 round 1

Claude already fixed these; keep the edits exactly:
- bagging: "OOB is not an independent final test set" (zh OOB 并非独立的最终测试集…); zh bar no longer adds 也不创造新信息.
- adaboost: zh step 3 不能推广为“第 4 轮通常变差”; figcaption "each stump's vote weight depends on beta".
- gradient-boosting: step 0 "changes half-MSE by …" (zh 使半 MSE 变化…), no 最大降幅.
- xgboost: zh intuition 研究如何将这些计算用于大规模稀疏数据; figcaption "each round applies half its w*".

Remember the standing rule: a highlight lasts one step, and everything a caption names is highlighted.

## bagging
1. Card r3 "(14/27, 20/27)" leaves out 83/27 and has no label. Add both.
2. Row r0-v "cov=1 · 127/32" is missing "MSE=".

## adaboost
1. The legend "x=0(B) 1(T) 2(P)" is cryptic, and the zh version is not translated. Spell it out.
2. The exp-loss curve shows every round at step 0. Reveal each round as its caption reaches it.
3. Step 0 says "(dashed line)", but `half` is not highlighted.

## gradient-boosting
1. Step 1 names the "dashed zero line"; highlight it.
2. Stage 3: the train and validation dots overlap, and the lines have no legend.
3. Step 3: en "keep a separate final test set" and zh 参与选型的验证误差不是最终测试结果 say different things. Use the article's sentence in both languages.

## xgboost
1. Add a legend for w* vs ηw* on the bars.
2. Step 1 cites the root score −59/10, which the stage never shows. Show it.
3. The title "Scaled score" is not the article's term, and the zh title drops the formula. Use the article's term in both.
4. Step 1 mentions the dashed line only in zh. Match en and zh.
