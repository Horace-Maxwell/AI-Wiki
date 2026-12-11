# Batch 12, round 1

## monte-carlo-integration
1. sample-size-vs-se, step 3 and the figcaption (en and zh): only the ideal formula halves exactly; the observed ratio is 2.005. Write "the estimated SE drops to 0.0033, about half".
2. en step 2: "approximate interval", to match zh 近似区间.
3. Bar: "not every single estimate", not "draw".
4. random-average-vs-curve shows 12 dots while step 3 says N = 2000. Add a label "first 12 of 2000" (zh to match).

## probability-axioms
1. set-deduplication-check, step 4 and bar: keep the article's hedge. Write "may become impractical; needs structure or approximation" (zh: 可能变得不可行，需要结构或近似).
2. zh title: 三项检查, not 三条公理检查 (dedup and unknown-outcome checks are not axioms).
3. Figcaptions: drop the zh-only 落实…概率公理, and don't say "the helper" checks normalization (module-level asserts do). Make en and zh say the same.
4. inclusion-exclusion step 4 zh: delete 精确的.
5. Label "A + B = 4/3" → "P(A)+P(B) = 4/3".

## conditional-probability
1. Data: weighted-alarm-rate still types "20/100 = 0.2", "0.18 (18/100)", "0.26", "0.50" by hand, although the variables are computed. Format every one from the computed values.
2. "Group weights matter; always retain denominators" (bar and step 4) is stronger than the article ("should retain"). Use "should".
3. Box labels: use bi() with P(报警|故障) / P(报警|正常) in zh, and "healthy" instead of "ok" in en.
4. Placement: put same-numerator after the theory definition paragraph, and weighted-alarm-rate after the 0.26 paragraph (en and zh).
5. Make the en and zh bar texts say the same thing.

## independence
1. zero-cov step 4: the article gives one counterexample, not a general rule. Write "…but the converse fails, as Y = |X| shows" (zh to match).
2. zh bar: drop 协方差只测线性关联; match the en bar.
3. XOR table: one text element per column (multiple spaces collapse, so the columns misalign).
4. After conditioning, use header P(·|Z=0) and show 0 on the dimmed rows.
5. zh: 不独立 for "dependent" (not 相关), and 相互独立 in the title (not 联合独立).
6. Remove the dashed connector through (0, 1); it suggests a curve that is not |x|.
7. Placement: put the XOR scene after the theory paragraph with the dashboard example (1/8), not after the complexity paragraph.
