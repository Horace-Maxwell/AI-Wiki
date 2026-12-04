# supply-chain-ai — fact sheet (batch 019)

## Scope

**This article answers:** how prediction and optimization are combined to decide how much to order, stock and ship along a supply chain. It covers (1) the bullwhip effect: orders vary more than sales and the distortion grows upstream, with its four causes and counter-measures; (2) the standard inventory policies that turn a forecast into orders: base-stock (order-up-to) and (s, S), the critical-fractile rule for a base-stock level, and why a fixed ordering cost calls for (s, S); (3) multi-echelon inventory in outline; (4) predict-then-optimize versus training a forecast for the decision it feeds (Smart "Predict, then Optimize", SPO and SPO+); (5) vehicle routing in outline and learned routing heuristics; (6) deep reinforcement learning for inventory as far as Gijsbrechts et al. support it. A synthetic example prints a bullwhip simulation, a base-stock level chosen two ways, an (s, S) search and a two-lane predict-then-optimize toy.

**Neighbouring topics (catalogue IDs):**
- Published, link: `demand-forecasting` (newsvendor, critical fractile, censored sales — do not repeat; this article builds on it), `time-series-forecasting`, `quantile-regression`, `cost-sensitive-learning`, `bayesian-decision-theory`, `constrained-optimization` (linear programs, duality), `markov-decision-processes`, `reinforcement-learning`, `policy-gradients`, `actor-critic`, `planning-uncertainty`, `local-search`, `simulated-annealing` (routing heuristics), `traffic-optimization` is unpublished (inline only if mentioned).
- No published catalogue topic exists for linear programming, integer programming or stochastic optimization by those names; mention them in plain words and link `constrained-optimization` where useful.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `lee-bullwhip-1997-scoped-019` (new) | H. L. Lee, V. Padmanabhan, S. Whang, "Information Distortion in a Supply Chain: The Bullwhip Effect", Management Science 43(4), April 1997, pp. 546–558, DOI 10.1287/mnsc.43.4.546. Read the JSTOR scan as posted on a Bilkent University course page (courses.ie.bilkent.edu.tr/ie102/…/Lee-Padmanabhan-Whang-1997-MS.pdf), pdftotext. Read the whole article: abstract, §1 introduction (Fig. 1, P&G diapers, HP printers, 12.5–25% excess cost estimate attributed to Kurt Salmon Associates), §2 related literature (Forrester 1961, Sterman's beer game, (s, S) papers of Caplin and Blinder), §3.1 demand signal processing (AR(1) model, Theorem 1, Eqs. 3.1–3.5), §3.2 rationing game (Theorem 2), §3.3 order batching (Theorem 3, random/correlated/balanced ordering), §3.4 price variations (Theorems 4–5), §4 managerial implications incl. Table 1, §4.5 summary, references. The two-column text came out interleaved; equations were reconstructed from garbled extraction and checked by re-deriving (3.5). |
| `elmachtoub-spo-2022-scoped-019` (new) | A. N. Elmachtoub, P. Grigas, "Smart 'Predict, then Optimize'", arXiv:1710.08005v5 (19 Nov 2020); published in Management Science 68(1), 2022, pp. 9–26 per the RePEc/IDEAS record (fetched 2026-12-04; the journal version itself was not read). Read: abstract, §1 (incl. vehicle-routing and inventory motivation), §1.1 applications, §1.2 related literature, §2 framework (Eqs. 1–3), §3 SPO loss (Definitions 1–2, Proposition 1, Eq. 4), §3.1 illustrative two-edge example (Figs. 2–3 captions and text), §3.2 SPO+ derivation and Definition 3, Proposition 3, §4 opening (Fisher consistency, Definition 4), §6 computational experiments set-up and §6.1 shortest-path results text, §7 conclusion. Not read: proofs, appendices, §5 algorithms in detail, portfolio results. |
| `gijsbrechts-drl-inventory-2022-scoped-019` (new) | J. Gijsbrechts, R. N. Boute, J. A. Van Mieghem, D. J. Zhang, "Can Deep Reinforcement Learning Improve Inventory Management? Performance on Lost Sales, Dual Sourcing and Multi-Echelon Problems". Read the author preprint in KU Leuven Lirias (lirias.kuleuven.be/retrieve/638853; dated 17 Dec 2018, revised 29 Jul 2019, 6 Oct 2020, 2 Jul 2021; SSRN 3302881). Published in Manufacturing & Service Operations Management 24(3), 2022, pp. 1349–1368 per RePEc/IDEAS (journal version not read). Read: abstract, §1, §2.1–2.4 literature, §5 opening and §5.1 lost-sales results text (Table 2 caption, Figure 2 caption, LP-ADP paragraph), §5.2 opening, §6 dual-sourcing results paragraph (Figure 9 caption), §7 multi-echelon problem setting and results paragraph, §8 conclusions, first two paragraphs of the Online Appendix (consumer-goods application). Not read: §3–4 tutorial and tuning details, §5.2 sensitivity figures, the rest of the online appendix. |
| `xiang-ss-milp-2018-scoped-019` (new) | M. Xiang, R. Rossi, B. Martin-Barragan, S. A. Tarim, "Computing non-stationary (s, S) policies using mixed integer linear programming", arXiv:1702.08820v1 (28 Feb 2017); arXiv journal reference: European Journal of Operational Research 271(2), Dec 2018, pp. 490–500 (journal version not read). Read: abstract, §1 introduction, §2 problem description (Eqs. 1–2), §3 opening (Scarf 1960, Eq. 3, definition of s_t and S_t, K-convexity). Not read: §3 example onward, §§4–8. |
| `kool-attention-routing-2019-scoped-019` (new) | W. Kool, H. van Hoof, M. Welling, "Attention, Learn to Solve Routing Problems!", ICLR 2019, arXiv:1803.08475v3 (7 Feb 2019). Read: abstract, §1, §2 related work, §3 opening, §5 results text for TSP and VRP, Table 1 (TSP, CVRP and SDVRP rows), Appendix C opening (CVRP and SDVRP definitions, C.1 instance generation). Not read: §3–4 model and training details, other appendices. |

Not read (not cited): Clark & Scarf 1960; Scarf 1960; Arrow & Karlin 1958; Forrester 1961; Sterman 1989; Chen, Drezner, Ryan & Simchi-Levi 2000; Toth & Vigo; Dantzig & Ramser 1959; Lee et al. 1997 Sloan Management Review article. Where the article mentions these it is only as the read sources describe them.

Notes consulted for orientation only: none from the user's Obsidian vault.

## Key claims

1. Lee et al. define the bullwhip effect as orders to the supplier having larger variance than sales to the buyer (demand distortion), with the distortion propagating upstream in amplified form (variance amplification). [lee §1]
2. They report examples from practice: Procter & Gamble saw distributors' diaper orders vary more than consumer demand explains; at Hewlett-Packard, resellers' orders to the printer division swung more than customer demand, and orders to its integrated-circuit division swung even more. [lee §1]
3. Trade estimates they cite put the resulting excess costs at 12.5% to 25% (Kurt Salmon Associates 1993); this is a cited estimate, not their measurement. [lee §1]
4. The phenomenon was known before: Forrester (1961) illustrated it in case studies and Sterman (1989) reported it in the "Beer Distribution Game" experiment. [lee §2]
5. Lee et al. name four causes: demand signal processing, the rationing game, order batching and price variations; each can arise from rational, optimizing behaviour. [lee abstract, §1, §4.5]
6. Demand signal processing: with non-stationary demand, a retailer who updates forecasts from observed demand moves her order-up-to level, so a demand surge becomes a larger order; a long lead time aggravates this. [lee §3.1]
7. In their model demand follows D_t = d + ρD_(t−1) + u_t with i.i.d. normal u_t of variance σ²; Theorem 1 says that for 0 < ρ < 1 the variance of retail orders strictly exceeds that of sales and strictly increases with the lead time v. [lee §3.1, Theorem 1, Eq. 3.5]
8. Eq. 3.5 gives Var(z) = Var(D) + 2ρ(1−ρ^(v+1))(1−ρ^(v+2))σ² / ((1+ρ)(1−ρ)²); with v = 0 the excess is 2ρσ², so amplification exists even with zero lead time. Dividing by Var(D) = σ²/(1−ρ²) gives the ratio form used in the article (our algebra). [lee §3.1]
9. The optimal order is z = ρ(1−ρ^(v+1))/(1−ρ)·(D_0 − D_(−1)) + D_0: a correction for the change in expected demand plus one-for-one replacement of last period's demand. The model assumes excess inventory can be returned without cost. [lee §3.1, Eq. 3.3]
10. If every stage processes the order signals coming from below, the effect propagates upward in amplified form; Lee et al. call this "double forecasting" a key driver. [lee §3.1]
11. Rationing game: when retailers expect proportional rationing in a shortage, each orders more than the newsvendor quantity (Theorem 2). Order batching: periodic review with N retailers raises the variance seen by the supplier; correlated ordering is worst, balanced ordering least, and all exceed Nσ² unless perfectly balanced (Theorem 3). Price variations: alternating high and low prices make forward-buying optimal and order variance exceed sales variance (Theorems 4–5). [lee §§3.2–3.4]
12. Counter-measures in their Table 1 and §4 include sharing sell-through (point-of-sale) and inventory data, a single point of control for replenishment (vendor-managed inventory), lead-time reduction, lower ordering costs (electronic ordering), allocating shortages by past sales, and everyday low pricing. [lee Table 1, §4]
13. Lee et al. say that sharing data alone is not enough: different forecasting methods still cause fluctuations, and a single member forecasting and ordering for others allows centralized multi-echelon control, which they describe as superior to site-based control, citing Clark and Scarf (1960). [lee §4.1]
14. Under the (s, S) policy, the decision maker checks the opening inventory each period and, if it is at or below the reorder point s, orders up to S; Scarf (1960) proved such policies optimal for a class of dynamic inventory models with a fixed ordering cost K. [xiang §1, §3]
15. In that model S_t minimises a cost function G_t(y) and s_t < S_t satisfies K + G_t(S_t) = G_t(s_t); computing optimal (s, S) parameters is computationally intensive, especially with non-stationary demand. [xiang §1, §3]
16. In a single-sourcing backlog model with constant lead time, inventory on hand, backorders and outstanding orders collapse into the inventory position and a base-stock policy is optimal (Arrow and Karlin 1958); this no longer holds when excess demand is lost. [gijsbrechts §2.1]
17. Base-stock policies generally perform poorly in lost-sales models except for large penalty costs (as summarised by Gijsbrechts et al. from Zipkin 2008 and Huh et al. 2009). [gijsbrechts §2.1]
18. In Lee et al.'s backlog model the optimal order-up-to level is a fractile of the distribution of demand over the next v + 1 periods (lead time plus one); in our reading of Eq. 3.1 (extracted text partly garbled) the fractile is (π − c(1 − β)/β^v)/(h + π), which reduces to π/(π + h) with no unit ordering cost. Gijsbrechts et al., in their online-appendix application, set a backlog cost b = 98 against h = 1 to reflect a 99% service level via the critical fractile b/(b+h). [lee §3.1 Eqs. 3.1–3.2; gijsbrechts Online Appendix, first paragraph]
19. Multi-echelon models have several stages that hold stock, such as a central warehouse between a plant and retailers; Clark and Scarf (1960) and Federgruen and Zipkin (1984) characterised optimal policies only under strong assumptions (a serial system, or no stock at intermediate points), and there is little hope of finding the optimal policy structure for divergent networks (de Kok et al. 2018, as cited). [gijsbrechts §2.3]
20. Predict-then-optimize: a model predicts unknown parameters (for example travel times on road edges) and a solver then optimises using the predictions; standard ML losses ignore how predictions are used downstream. [spo abstract, §1]
21. The SPO loss is the true cost of the decision induced by the prediction minus the optimal cost under the true parameters: c^T w*(ĉ) − z*(c). It is invariant to positive scaling of ĉ, can be non-convex and discontinuous, and in a special case equals the 0–1 classification loss. [spo §3, Definitions 1–2, Proposition 1]
22. In their two-edge illustrative example, least-squares lines fit the nonlinear data closely but cross far from the optimal decision boundary, while SPO lines fit the data poorly yet have zero decision error; only where the lines intersect matters. [spo §3.1]
23. SPO+ is a convex surrogate derived with duality: ℓ_SPO+(ĉ, c) = max_(w∈S) (c − 2ĉ)^T w + 2ĉ^T w*(c) − z*(c); it upper-bounds the SPO loss and 2(w*(c) − w*(2ĉ − c)) is a subgradient. [spo §3.2, Definition 3, Proposition 3]
24. SPO+ is Fisher consistent with the SPO loss when the conditional distribution of c is continuous and symmetric about its mean; least squares is also consistent under the same conditions, so the advantage of SPO+ appears with misspecified models. [spo §1 contributions, §4, §7]
25. In shortest-path experiments on a 5×5 grid, least squares was comparable or slightly better for near-linear ground truth (deg 1–2), while SPO+ generally performed best as misspecification grew; random forests matched SPO+ only with n = 5000. [spo §6.1]
26. In the capacitated vehicle routing problem (CVRP), each customer has a demand and several routes start and end at a depot, with the total demand on each route within vehicle capacity; the split-delivery variant lets a customer's demand be split across routes. [kool §5, Appendix C]
27. Kool et al. trained an attention model with REINFORCE to construct routes; on 100-customer CVRP instances its greedy decoding was 7.34% above LKH3 (a state-of-the-art heuristic) and sampling 1280 solutions was 3.72% above; LKH3 itself took 13 hours over the test set. Their stated goal was flexibility across problems, not to beat specialised solvers. [kool §1, §5, Table 1]
28. Gijsbrechts et al. modelled lost sales, dual sourcing and a multi-echelon problem as Markov decision processes and applied the A3C deep RL algorithm. [gijsbrechts abstract]
29. On six lost-sales settings, A3C performed in line with the Myopic 1-period policy, better than base-stock and constant-order policies, but worse than Myopic 2-period and Capped Base-Stock; on six dual-sourcing settings it was within 2% of optimal; in the multi-echelon setting it improved about 9% and 12% on a base-stock policy with constant levels. [gijsbrechts §5.1, §6, §7]
30. Their conclusion is nuanced: initial hyperparameter tuning was computationally and time demanding, A3C did not beat all heuristics and remains a black box, and they recommend studying non-stationary, multi-product settings with demand learned from data before practical use. [gijsbrechts abstract, §8]

## Equations

1. Bullwhip ratio under Lee et al.'s AR(1) model (ratio form, our algebra from Eq. 3.5):
$$D_t=d+\rho D_{t-1}+u_t,\qquad \frac{\operatorname{Var}(z)}{\operatorname{Var}(D)}=1+\frac{2\rho\,(1-\rho^{v+1})(1-\rho^{v+2})}{1-\rho}$$
D_t demand in period t, d constant, ρ autocorrelation (0 < ρ < 1), u_t i.i.d. normal noise, z retailer order, v lead time.

2. Base-stock level by critical fractile (backlog, no unit ordering cost, our compact statement):
$$S^{*}=\min\Big\{S:\;P\big(D^{(L+1)}\le S\big)\ge \frac{b}{b+h}\Big\}$$
D^(L+1) demand over lead time L plus one review period, b backorder cost per unit per period, h holding cost.

3. (s, S) rule (Xiang et al. §1):
$$q_t=\begin{cases}S-y_t, & y_t\le s\\ 0, & y_t>s\end{cases}$$
y_t inventory position at review, q_t order quantity.

4. SPO and SPO+ losses (Elmachtoub & Grigas Defs. 1 and 3):
$$\ell_{\mathrm{SPO}}(\hat c,c)=c^{\top}w^{*}(\hat c)-z^{*}(c),\qquad \ell_{\mathrm{SPO+}}(\hat c,c)=\max_{w\in S}\,(c-2\hat c)^{\top}w+2\hat c^{\top}w^{*}(c)-z^{*}(c)$$
c true cost vector, ĉ predicted, w*(·) optimal decision for a cost vector, z*(c) optimal cost, S feasible set.

## Worked example (example.py; numpy only, seed 2019, < 1 s)

1. **Bullwhip.** AR(1) demand with d = 70, ρ = 0.3, σ = 4 (mean 100), 99,000 periods after warm-up. Retailer uses Lee et al.'s optimal order rule. Variance ratio simulated vs formula: v = 0: 1.545 vs 1.546; v = 1: 1.758 vs 1.759; v = 3: 1.847 vs 1.848. Three-stage chain (retailer v = 1; wholesaler and factory use exponential smoothing α = 0.3, lead time 1, order = incoming + 2 × forecast change; our design, orders may be negative as in Lee et al.'s costless-return assumption): ratios to customer-demand variance 1.76, 4.58, 12.39. If wholesaler and factory instead forecast shared customer demand: 1.76, 2.12, 3.23.
2. **Base-stock.** Poisson(20) per period, lead time 2, h = 1, b = 9: fractile 0.90, Poisson(60) quantile gives S = 70 (normal approximation 69.9); best S by simulation over 55..85 is 70. Exact vs simulated expected cost per period: S = 65: 17.43 vs 17.40; S = 70: 13.94 vs 14.10; S = 75: 15.97 vs 16.08. With fixed cost K = 100 per order: best base-stock S = 70 costs 114.1 per period; best (s, S) on the grid = (53, 114) costs 63.7.
3. **Predict-then-optimize.** Two shipping lanes; true mean costs 1 + 3x⁶ and 1.4 + 0.6x, noise sd 0.15; linear models on 400 rows; test on 20,000. True mean curve: MSE 0.023, extra cost 0.34% of optimal. Least squares: MSE 0.122, extra cost 3.52%. SPO+ (subgradient descent from the LS start, 3000 steps): MSE 0.891, extra cost 0.34%. Switch points: true 0.817, least squares 0.680, SPO+ 0.803.

## Exercises (with answers)

1. **Understanding.** Why does a retailer who forecasts from recent demand pass on orders that vary more than demand, and what does sharing point-of-sale data change upstream? *Answer:* A surge raises her forecast, so she orders the surge plus an increase in the order-up-to level (Lee et al. Eq. 3.3); upstream stages that forecast from those orders repeat the step. In the toy, factory variance falls from 12.39 to 3.23 times customer variance when upstream stages forecast customer demand instead of orders; the retailer's own 1.76 is unchanged.
2. **Hand calculation.** (a) ρ = 0.5, v = 0: ratio = 1 + 2(0.5)(0.5)(0.75)/0.5 = 1.75. (b) h = 1, b = 4, lead-time-plus-review demand normal with mean 100 and sd 10: fractile 0.8, z ≈ 0.842, S ≈ 108.4.
3. **Boundary.** When is a base-stock policy the wrong shape? *Answer:* With a fixed cost per order: in the toy the best base-stock costs 114.1 per period against 63.7 for (s, S) (53, 114), because base-stock orders every period. Also in lost-sales models, where base-stock generally performs poorly except at large penalty costs (Gijsbrechts et al. §2.1).
4. **Counterexample / evidence.** Two lanes, true costs (1.2, 1.5); forecast A = (1.6, 1.4), forecast B = (2.0, 2.4). Which is more accurate, which decides better? *Answer:* Squared errors: A: 0.16 + 0.01 = 0.17; B: 0.64 + 0.81 = 1.45, so A is more accurate. A picks lane 2 (SPO loss 1.5 − 1.2 = 0.3); B picks lane 1 (loss 0). This mirrors Elmachtoub & Grigas's point and the toy's 3.52% vs 0.34%.
5. **Transfer.** A company with a divergent two-echelon network and good base-stock heuristics asks whether to adopt deep RL. *Answer:* Gijsbrechts et al. found A3C matched but did not always beat strong heuristics, with heavy initial tuning and black-box policies; it was most promising where good heuristics are lacking. Benchmark against a tuned base-stock baseline by simulation first, and check non-stationary multi-product behaviour.

## Chinese terminology

supply chain 供应链; bullwhip effect 牛鞭效应; demand distortion 需求失真; variance amplification 方差放大; order-up-to level 订货至水平（补货目标水平）; base-stock policy 基础库存策略; (s, S) policy (s, S) 策略; reorder point 再订货点 (as in demand-forecasting zh); inventory position 库存位置; lead time 提前期 (as in demand-forecasting zh); backlog 积压（缺货待补）; lost sales 销售损失; holding cost 持有成本; critical fractile 临界分位 (as in demand-forecasting zh); newsvendor 报童; fixed ordering cost 固定订货成本; multi-echelon inventory 多级库存; vendor-managed inventory 供应商管理库存; point-of-sale data 销售点数据; rationing game 配给博弈; order batching 批量订货; forward buying 提前囤货; predict-then-optimize 先预测后优化; SPO loss SPO 损失; surrogate loss 替代损失; Fisher consistency 费希尔一致性; misspecified model 设定错误的模型; vehicle routing problem 车辆路径问题; capacitated VRP 带容量约束的车辆路径问题; depot 车场; heuristic 启发式; deep reinforcement learning 深度强化学习; Markov decision process 马尔可夫决策过程; dual sourcing 双源采购.

## Pitfalls for the writer

- The 12.5–25% excess-cost figure is a trade estimate cited by Lee et al., not their measurement; P&G/HP examples are their reported observations.
- Theorem 1 holds in their specific AR(1), backlog, costless-return model; do not generalise the formula to all chains.
- The three-stage chain and the shared-data variant are our design, not Lee et al.'s model; only the retailer stage matches their formula.
- Gijsbrechts et al. read as preprint (revised 2 Jul 2021); journal details from RePEc. A3C did not beat the best lost-sales heuristics.
- Kool et al.'s gaps are on random uniform instances of the stated sizes; times are totals over their test sets.
- "Decision-focused" is used in the article only as a plain description; the read source names its method SPO/SPO+.
- No claims about specific companies' current AI systems.

## Checker corrections (2026-12-04)

- Claim 15: Xiang et al. §1 say computing optimal (s, S) parameters is computationally intensive; their paper targets non-stationary demand and computes near-optimal parameters with an MINLP reformulated as an MILP (abstract). The article now says this rather than "formulate it as a mixed integer linear program".
- Claim 18: in Gijsbrechts et al.'s Online Appendix the fractile b/(b+h) is used to choose the backlog cost (b = 98 for a desired 99% service level) in a dual-sourcing application, not to set a base-stock level. The article now says the fractile is used the other way round.
- Lee et al. §3.1 state the costless-return assumption and note that Kahn (1987) also makes it implicitly; they do not discuss it further. The article no longer says the authors "discuss" the simplification.
- Claim 24: Fisher consistency (Elmachtoub and Grigas §4) needs the conditional distribution of c to be continuous and centrally symmetric about its mean; the article now states these conditions instead of "mild conditions".
