# ranking-metrics — fact sheet (batch 018)

## Scope

**Framing decision.** The published `retrieval-metrics` article already defines precision@k, recall@k, AP/MAP, RR/MRR, DCG/IDCG/nDCG with exponential gain, the Järvelin–Kekäläinen 2002 research-note variant of DCG, gain conventions, unjudged documents and macro/micro averaging, all for document search with a judgment table. The overlap would be large if this article re-derived those metrics, so this article is narrowed to four things the retrieval article does not cover:

1. **Comparing two rankings with each other** (rank correlation): Kendall's τ, Spearman's ρ, the top-weighted AP correlation τ_ap, and their use for comparing leaderboards and checking whether two metrics agree.
2. **The cutoff k as a design choice**: a one-paragraph nDCG recap that links `retrieval-metrics`, then a worked case where the better system changes as k grows.
3. **Sampled metrics in item recommendation** and why they mislead (Krichene & Rendle).
4. **Beyond-accuracy recommender metrics** (hit rate, catalogue coverage, novelty, popularity bias via GAP/ΔGAP) and **offline versus online** evaluation.

Gain/discount details, AP/MAP, MRR, unjudged documents and query averaging are linked to `retrieval-metrics` and not repeated.

**Neighbouring topics (catalogue IDs):**
- Published, link: `retrieval-metrics` (definitions of P@k, R@k, AP, MRR, nDCG; gain and discount), `learning-to-rank`, `ranking-objectives` (training losses, not evaluation), `recommendation-systems` (pipeline; mentions coverage only in passing), `recommendation-diversity` (MMR, intra-list similarity, category coverage; defines catalogue exposure coverage but does not compute it), `collaborative-filtering`, `covariance-correlation` (Pearson correlation; Spearman is Pearson on ranks), `roc-auc` (AUC as pairwise ranking probability), `model-evaluation`, `embodied-evaluation` (uses rank correlation to compare simulators with reality), `off-policy-evaluation` (estimating online value from logs), `randomized-experiments` (online A/B tests), `information-retrieval`, `search-relevance-judgments`, `sequential-recommendation`.
- Not published, inline code only: `benchmark-design`, `evaluation-reporting`, `effect-sizes`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `krichene-rendle-sampled-ijcai2021-scoped-018` (new) | W. Krichene and S. Rendle, "On Sampled Metrics for Item Recommendation (Extended Abstract)", Proceedings of IJCAI-21, Sister Conferences Best Papers Track, pp. 4784–4788 (5-page PDF from ijcai.org/proceedings/2021/0651.pdf), pdftotext, read in full: abstract, §1, §2 (Eqs. 1–5, Fig. 1), §3.1 (Definition 1, Table 1, Table 2, Fig. 2), §3.2 (Eqs. 7–8, Fig. 3), §4.1 (Eq. 9), §4.2 (Eq. 10), §5, §6, reference list. It summarises the full KDD 2020 paper (pp. 1748–1757), which I did **not** read: the ACM Digital Library refused the automated download. |
| `herlocker-cf-evaluation-2004-scoped-018` (new) | J. L. Herlocker, J. A. Konstan, L. G. Terveen, J. T. Riedl, "Evaluating Collaborative Filtering Recommender Systems", ACM TOIS 22(1), Jan 2004, pp. 5–53; 49-page PDF hosted by GroupLens, pdftotext. Read: abstract, §1 (pp. 5–8 incl. six contributions), §3.1 Live user experiments vs offline analyses (pp. 12–13), §4.1.3–4.1.4 ranking metrics and prediction–rating correlation incl. Eqs. 5–7 and the weaknesses of Kendall/Spearman (pp. 29–31), the empirical comparison of metrics on MovieLens (pp. 33–38: 432 variants, 100,000 ratings, three equivalence classes, per-user vs overall), §4.2 summary (p. 38), §5 Beyond accuracy intro (p. 39), §5.1 Coverage (pp. 40–41), §5.3 Novelty and serendipity (pp. 42–44). Not read: §2 user tasks, §3.2 onward except the synthesized-data paragraph, §4.1.1–4.1.2 details, half-life utility and NDPM details, §5.2 beyond its first paragraph, §5.4–5.5, §6–7, references. |
| `yilmaz-ap-correlation-2008-scoped-018` (new) | E. Yilmaz, J. A. Aslam, S. Robertson, "A New Rank Correlation Coefficient for Information Retrieval", SIGIR '08 (8-page PDF on J. A. Aslam's Northeastern University page), pdftotext. Read: abstract, §1 (Kendall's τ as standard, the 0.9 "effectively equivalent" convention citing earlier work, the 8-system example with τ = 0.6429 for both lists, TREC 8 depth-1 pooling τ = 0.733 while the best 10 systems are nearly reversed), §2 Kendall's tau (definition, probabilistic reading p = C/[N(N−1)/2], τ = 2p − 1), §3 AP probabilistic interpretation, §4 AP correlation definition, §4.1 Theorem 1 (equal in expectation under uniform errors) and the statement of Theorem 2; Figs. 1–3 through captions. Not read: the rest of the proof of Theorem 2 (text extraction garbled the statement's second sentence), §5 experiments, §6, references. |
| `abdollahpouri-popularity-unfairness-2019-scoped-018` (new) | H. Abdollahpouri, M. Mansoury, R. Burke, B. Mobasher, "The Unfairness of Popularity Bias in Recommendation", arXiv:1907.13286v3 (19 Sep 2019), presented at the RMSE workshop at RecSys 2019; 7 pages, read in full (figures through captions and text): abstract, §1–§7 incl. popular = top 20% of items, niche/diverse/blockbuster groups, 10-item lists with precision tuned to about 0.1, GAP (Eq. 1) and ΔGAP (Eq. 2). |

Not read and not cited: Järvelin & Kekäläinen's 2002 ACM TOIS article (the published `retrieval-metrics` article uses their 2002 Tampere research note; I link that article rather than re-cite); Kendall 1938 and Spearman 1904 originals; Voorhees 2000 (the 0.9 convention is attributed only as Yilmaz et al. describe it); the KDD 2020 full paper of Krichene & Rendle; any online-experiment paper.

Notes consulted for orientation only: none from the user's Obsidian vault.

## Key claims

1. In item recommendation evaluation, a recommender ranks n items for an instance (user, context or query); the predicted rank r of a withheld relevant item is turned into a quality value by a metric and averaged over instances. [Krichene–Rendle §2]
2. With one relevant item, Recall@k = 1[r ≤ k], Precision@k = 1[r ≤ k]/k, AP@k = 1[r ≤ k]/r, NDCG@k = 1[r ≤ k]/log2(r+1), AUC = (n − r)/(n − 1). [Krichene–Rendle Eqs. 1–5]
3. Top-heavy metrics weight early ranks: under AP rank 1 is worth twice rank 2, under NDCG about 1.58 times; AUC decays linearly, so moving from rank 101 to 100 is worth as much as from 2 to 1. [Krichene–Rendle §2, Fig. 1]
4. Sampled evaluation ranks the relevant item only against m randomly sampled irrelevant items; recent papers adopted it to save computation. [Krichene–Rendle §1, §3]
5. A metric is "consistent under sampling" if the order of any two recommenders on the exact metric is preserved in expectation on the sampled metric; the paper shows sampled AP, NDCG and Recall are inconsistent, while AUC is consistent. [Krichene–Rendle Definition 1, §3.1, Tables 1–2]
6. With uniform sampling the sampled rank satisfies r̃ − 1 ~ Binomial(m, (r − 1)/(n − 1)); the expected sampled metric is Σ p(r̃ = i) M(i). [Krichene–Rendle §3.2, Eqs. 7–8]
7. As m shrinks, all metrics move towards a linear (AUC-like) function of rank; even m = 1000 of n = 10,000 shows large bias. [Krichene–Rendle §3.2, Fig. 3]
8. In their toy example the relative order of recommenders on sampled metrics depended on the sample size m. [Krichene–Rendle §3.1, Fig. 2]
9. The observed sampled rank under-estimates the true rank; r̂ = 1 + (n − 1)(r̃ − 1)/m is an unbiased estimate of r and motivates a corrected metric M(r̂) (they round down); a bias–variance variant needs a tuning constant. [Krichene–Rendle §4.1–4.2, Eqs. 9–10]
10. In the summarised experiment on MovieLens, uncorrected sampled metrics had low standard deviation, so the problem is bias rather than variance; corrected metrics identified the true order more often despite higher variance. [Krichene–Rendle §5]
11. The authors conclude sampling should be avoided where possible; if used, corrected metrics and reruns with different seeds help, but the bias is only removed by not sampling. [Krichene–Rendle §6]
12. Rank correlations (Spearman's ρ, Kendall's τ) measure how far two rankings agree regardless of the underlying values; Spearman's ρ is Pearson correlation computed on ranks. [Herlocker §4.1.4, Eq. 6]
13. Herlocker et al. give a tie-aware approximation of Kendall's τ, (C − D)/√((C + D + T_R)(C + D + T_P)), with T counting tied pairs. [Herlocker Eq. 7]
14. Kendall's τ weights an interchange equally wherever it occurs, so swapping ranks 1 and 2 costs as much as swapping 1000 and 1001; both ρ and τ penalise a system for ordering items the user rated equally (weak orderings), τ less so. [Herlocker §4.1.4]
15. Kendall's τ is (C − D)/(N(N − 1)/2); equivalently τ = 2p − 1 where p is the probability that a randomly chosen pair is ordered the same way in both lists. [Yilmaz §2]
16. Kendall's τ is widely used in IR to compare system rankings (for example a cheaper evaluation method against a gold standard); τ ≥ 0.9 is often treated as "effectively equivalent", a convention Yilmaz et al. report from earlier work. [Yilmaz §1]
17. Two rankings of eight systems, one with the top four reversed and one with the bottom four shuffled, both have τ = 0.6429 against the truth. [Yilmaz §1]
18. On TREC 8, depth-1 pooling gave τ = 0.733 against the full ranking although the best 10 systems were ranked almost in reverse among themselves. [Yilmaz §1, Fig. 1]
19. AP correlation τ_ap = (2/(N − 1)) Σ_{i=2..N} C(i)/(i − 1) − 1 compares each item only with items ranked above it, so errors near the top cost more; when errors are uniform over the list it equals τ in expectation. It is not symmetric: one list is treated as the truth. [Yilmaz §4, Theorem 1]
20. Offline analysis predicts withheld values from a dataset; it is quick and cheap and can replay timestamped data, but is limited by sparsity (unrated items cannot be judged) and cannot tell whether users will prefer a system; live user experiments (controlled or field studies) can measure satisfaction and behaviour. [Herlocker §3.1]
21. In an empirical comparison on MovieLens data (432 variants of one nearest-neighbour algorithm), accuracy metrics fell into roughly three equivalence classes; metrics averaged per user ranked algorithms differently from metrics computed overall. The authors caution that this is one algorithm family on one dataset. [Herlocker §4.1, §4.2]
22. Accuracy alone is not enough: a system recommending very popular items can promise users will like them, but a simple popularity list would do the same. [Herlocker §5]
23. Prediction coverage is the share of items for which predictions can be formed; catalogue coverage is the share of catalogue items ever recommended, e.g. the union of every user's top 10; coverage must be reported together with accuracy. [Herlocker §5.1]
24. Obvious recommendations (bananas in a grocery store) can be accurate yet useless; novelty means the user did not know the item, serendipity means it is also surprising; accuracy measured by rediscovering held-out past purchases rewards obvious recommendations, and good novelty/serendipity metrics were an open problem. [Herlocker §5.3]
25. Rating data are long-tailed; many algorithms over-recommend popular items, a rich-get-richer loop. [Abdollahpouri §1, §3]
26. They define popular items as the top 20% by popularity, item popularity φ(i) as the share of users who rated i, Group Average Popularity GAP(g) as the mean over users of the mean popularity of their items, and ΔGAP = (GAP_r − GAP_p)/GAP_p; ΔGAP = 0 means recommendations match users' profiles in popularity. [Abdollahpouri §3.2, §5.1, Eqs. 1–2]
27. With algorithms tuned to a similar precision (about 0.1) on MovieLens 1M, all except random recommended items more popular than users' profiles, and niche users had the largest ΔGAP. [Abdollahpouri §5, §5.1]

## Equations

Rank correlation between two complete rankings of N items without ties (C concordant pairs, D discordant pairs, d_i difference between item i's two positions):
$$\tau=\frac{C-D}{N(N-1)/2},\qquad \rho=1-\frac{6\sum_{i=1}^{N}d_i^{2}}{N(N^{2}-1)}$$

AP correlation (C(i): items above position i in the evaluated list that the reference list also places above that item):
$$\tau_{\mathrm{ap}}=\frac{2}{N-1}\sum_{i=2}^{N}\frac{C(i)}{i-1}-1$$

One relevant item at rank r among n items:
$$\mathrm{Recall@}k(r)=\mathbf 1[r\le k],\qquad \mathrm{nDCG}(r)=\frac{1}{\log_2(r+1)},\qquad \mathrm{AUC}(r)=\frac{n-r}{n-1}$$

Sampled rank and its expected metric (m sampled irrelevant items):
$$\tilde r-1\sim\mathrm{Binomial}\Big(m,\frac{r-1}{n-1}\Big),\qquad \mathbb E[M(\tilde r)]=\sum_{i=1}^{m+1}P(\tilde r=i)\,M(i)$$

Corrected rank (Krichene–Rendle Eq. 9; floored in their experiments and in our code):
$$\hat r=1+\frac{(n-1)(\tilde r-1)}{m}$$

Catalogue coverage and popularity bias (L_u: list for user u; I: catalogue; GAP_r over recommendations, GAP_p over profiles):
$$\mathrm{Coverage}=\frac{\lvert\bigcup_u L_u\rvert}{\lvert I\rvert},\qquad \Delta\mathrm{GAP}=\frac{\mathrm{GAP}_r-\mathrm{GAP}_p}{\mathrm{GAP}_p}$$

## Worked example (example.py; synthetic; numpy + stdlib; < 1 s)

1. **Two leaderboards** of ten models A–J: offline order A…J; online order C A B D E F G H J I. 3 discordant pairs of 45; Kendall τ 0.867; Spearman ρ 0.952; AP correlation (online against offline) 0.642; winner offline A, online C. Lesson: high τ and ρ yet a different winner.
   Yilmaz check: top four reversed — τ 0.6429, ρ 0.7857, τ_ap 0.2381; bottom four shuffled — τ 0.6429, ρ 0.7857, τ_ap 0.7660.
2. **Cutoff k** (one query; judged grades 3,2,2,2,2,1,1 and five zeros; exponential gain as in `retrieval-metrics`): ranker A returns the grade-3 item then nine zeros; ranker B returns 2,2,2,2,1,1,0,0,0,0. nDCG@1 A 1.000 B 0.429; @2 0.787 vs 0.550; @3 0.674 vs 0.615; @5 0.545 vs 0.628; @10 0.517 vs 0.623. A wins for k ≤ 3, B for k ≥ 5.
3. **Sampled metrics** (n = 10,000, m = 99, five users each, exact expectation over the binomial):
   - "steady" ranks 40,40,40,40,40: exact Recall@10 0.000, nDCG 0.187, AUC 0.996; sampled Recall@10 1.000, nDCG 0.874, AUC 0.996; corrected Recall@10 0.679.
   - "hit-or-miss" ranks 1,3,6000,7000,8000: exact Recall@10 0.400, nDCG 0.347, AUC 0.580; sampled Recall@10 0.400, nDCG 0.496, AUC 0.580; corrected Recall@10 0.396.
   Exact top-heavy metrics prefer hit-or-miss; sampled ones prefer steady; AUC is the same either way and prefers steady. The correction reduces but does not remove the bias here.
4. **Coverage and popularity bias** (200 items in 10 genres, Zipf weights, 2000 users with 20 interactions each, half drawn from global popularity and half from a favourite genre; one held-out item per user): most-popular list hit rate@10 0.460, coverage 0.050, popular share 1.000, GAP_r 0.411, ΔGAP +0.409; genre-popular list hit rate@10 0.464, coverage 0.500, popular share 0.403, GAP_r 0.109, ΔGAP −0.628; profile GAP_p 0.292; popular = top 40 items by user count.

## Exercises (with answers)

1. (Understanding) Why can two leaderboards have Kendall τ = 0.867 and still disagree about the winner? — τ counts discordant pairs equally wherever they are; 3 of 45 pairs flip, two of them involve the top model. Use τ_ap or report top-k agreement when the top matters.
2. (Hand calculation) Online order C A B D vs offline A B C D. C = ? D = ? τ = ? ρ = ? — Pairs: (A,B) concordant, (A,C) discordant, (A,D) conc., (B,C) disc., (B,D) conc., (C,D) conc.: C = 4, D = 2, τ = 2/6 = 0.333. Positions offline A0 B1 C2 D3; online C0 A1 B2 D3; d = 1,1,2,0 → Σd² = 6; ρ = 1 − 36/(4·15) = 0.4.
3. (Boundary) A paper reports that model X beats model Y on HR@10 computed with 99 sampled negatives. What can you conclude about full-catalogue Recall@10? — Nothing reliable about order; sampled Recall@10 is not consistent (toy: steady 1.000 vs hit-or-miss 0.400 sampled, 0.000 vs 0.400 exact). AUC would be consistent, but AUC is not top-heavy. Ask for full ranking or corrected metrics with several seeds.
4. (Hand calculation) With n = 10,000 and m = 99, a relevant item at true rank 40: what is the probability that it lands at sampled rank 1? — p = 39/9999 ≈ 0.0039; P = (1 − p)^99 ≈ 0.679 (matches the corrected Recall@10 0.679, because only r̃ = 1 maps to r̂ ≤ 10).
5. (Transfer) Two recommenders have hit rates 0.460 and 0.464. Which to ship? — Hit rate cannot decide; coverage 0.05 vs 0.50, popular share 1.000 vs 0.403, ΔGAP +0.934 vs −0.489. Neither matches profiles (ΔGAP ≠ 0). Decide by goal (catalogue exposure, novelty), then run an online test because offline metrics cannot tell whether users prefer it (Herlocker §3.1).

## Chinese terminology

| English | Chinese |
|---|---|
| ranking metric | 排序评测指标 |
| rank correlation | 秩相关 |
| Kendall's tau | 肯德尔 τ（Kendall's τ） |
| Spearman's rho | 斯皮尔曼 ρ（Spearman's ρ） |
| concordant / discordant pair | 一致对 / 不一致对 |
| AP correlation | AP 相关系数（τ_ap） |
| leaderboard | 排行榜 |
| cutoff k | 截断位置 k |
| gain / discount | 增益 / 折扣 |
| item recommendation | 物品推荐 |
| sampled metric | 抽样指标 |
| full ranking / exact metric | 全量排序 / 精确指标 |
| consistent under sampling | 在抽样下保持一致 |
| corrected metric | 校正指标 |
| hit rate | 命中率 |
| catalogue coverage | 目录覆盖率 |
| prediction coverage | 预测覆盖率 |
| novelty / serendipity | 新颖性 / 意外惊喜（serendipity） |
| popularity bias | 流行度偏差 |
| long tail | 长尾 |
| group average popularity (GAP) | 组平均流行度（GAP） |
| offline evaluation / online (live) experiment | 离线评测 / 在线实验 |

## Pitfalls for the writer

- Do not re-derive nDCG, AP, MRR; link `retrieval-metrics`.
- The 0.9 τ threshold is a convention reported by Yilmaz et al., not a theorem.
- Krichene & Rendle's KDD paper was not read; cite the IJCAI extended abstract and say it summarises the KDD paper.
- "Hit rate" in recommendation usually means Recall@k with one held-out item; say so; the sources here use Recall@k.
- The toy's genre recommender has negative ΔGAP: it is not "fair", just differently biased.
- Herlocker's empirical results come from one algorithm family on one dataset (2004).
- Popularity share and GAP depend on the popularity definition (top 20% by user count here, following Abdollahpouri).
- All example data are synthetic; the rankings in part 1 are hand-written.
