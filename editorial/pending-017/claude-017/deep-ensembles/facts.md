# deep-ensembles — fact sheet (batch 017)

## Scope

**This article answers:** what a deep ensemble is (Lakshminarayanan, Pritzel & Blundell 2017): several neural networks trained independently from different random initialisations on the same data, each outputting a predictive distribution and trained with a proper scoring rule (for regression, a Gaussian likelihood head with mean and variance), combined as a uniformly weighted mixture; the optional adversarial-training step; how the mixture variance splits into average member variance plus disagreement; what the original paper and the Ovadia et al. (2019) benchmark found in-distribution, out of distribution and under dataset shift, including comparisons with MC dropout, temperature scaling and variational methods as reported there; and the loss-landscape explanation of why random initialisation gives diverse members (Fort et al. 2019). Limits: cost (M full trainings and M forward passes), no coverage guarantee, overconfidence far from data, quality still degrading under shift.

**Neighbouring topics (catalogue IDs):**
- `aleatoric-epistemic` (batch 017 sibling, unpublished) — owns the two kinds of uncertainty and their formal decomposition (law of total variance, entropy/mutual information). Here only the mixture-variance identity is used and the reading "average noise + disagreement" is stated with LE's own wording ("captures ambiguity in targets" vs "model uncertainty"). Inline code.
- `uncertainty-calibration` (later in batch 017, unpublished) — calibration metrics (ECE, reliability diagrams), temperature scaling in depth. Inline code. `llm-calibration` is published and linkable for the calibration idea.
- `conformal-prediction` (this pair) — distribution-free intervals; an ensemble's spread can serve as the heuristic score that conformal prediction calibrates (A&B §2.3.2 list). Link inline code (unpublished).
- Published and linkable: `bagging`, `bootstrap`, `random-forests`, `stacking`, `dropout`, `multilayer-perceptron`, `maximum-likelihood`, `gaussian`, `gaussian-mixtures`, `cross-entropy`, `kl-divergence`, `loss-landscapes`, `variational-inference`, `posterior-predictive`, `bias-variance`, `llm-calibration`, `vision-robustness`, `domain-adaptation`, `mixture-of-experts` (already related in relationships.ts).
- Unpublished catalogue IDs mentioned as inline code: `adversarial-training`, `adversarial-examples`, `out-of-distribution`, `calibration-metrics`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `lakshminarayanan-deep-ensembles-2017-scoped-017` | B. Lakshminarayanan, A. Pritzel, C. Blundell, "Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles", NIPS 2017; arXiv 1612.01474v3 (4 Nov 2017), PDF via pdftotext. Read main text pp. 1–9 in full: abstract, §1 (Bayesian NNs, MC dropout, BMA vs ensembles, contributions), §2.1–2.4 (recipe, proper scoring rules incl. Brier, Eq. (1) Gaussian NLL, footnote 2 softplus and 10^-6 floor, §2.3 FGSM adversarial training, VAT, §2.4 randomisation vs boosting, bagging 63% footnote, Algorithm 1, mixture and its Gaussian approximation), §3.1 (metrics, ε = 0.01 × range), §3.2 (toy y = x³ + ε, 20 points, Fig. 1 caption), §3.3 (Table 1 numbers), §3.4 (MNIST/SVHN/ImageNet, Fig. 2 caption, ImageNet table in Fig. 4), §3.5 (NotMNIST, SVHN→CIFAR-10, dogs/non-dogs, footnote 9 disagreement), §3.6 (accuracy vs confidence, Fig. 6 caption), §4 discussion. Not read: appendix pp. 13+ (Table 2, Figs. 7–12), references in detail. Figures not inspected as images. |
| `ovadia-dataset-shift-2019-scoped-017` | Y. Ovadia, E. Fertig, J. Ren, Z. Nado, D. Sculley, S. Nowozin, J. V. Dillon, B. Lakshminarayanan, J. Snoek, "Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift", NeurIPS 2019; arXiv 1906.02530v2 (17 Dec 2019). Read pp. 1–9: abstract, §1, §2 (setup, shifted vs OOD inputs), §3 (method list, NLL/Brier/ECE definitions and drawbacks), §4.1 MNIST, §4.2 CIFAR-10/ImageNet text (80 corruptions = 16 types × 5 intensities, double-capacity control, ensemble size note), §4.3 text (20newsgroups), §4.4 Criteo, §5 take-home messages. Not read: appendices (tables, Figs. S4–S9, Table S1 costs), figures as images. |
| `fort-loss-landscape-2019-scoped-017` | S. Fort, H. Hu, B. Lakshminarayanan, "Deep Ensembles: A Loss Landscape Perspective", arXiv 1912.02757v2 (25 Jun 2020). Read pp. 1–8: abstract, §1, §2 background, §3 setup, §4.1–4.2 (weight cosine similarity, prediction disagreement, t-SNE, subspace methods, Fig. 3 caption), §4.3 diversity–accuracy plane, §5 (ensembles vs subspace methods, weight averaging, CIFAR-10-C, JS divergence, ImageNet), §6 discussion. Not read: appendices (cyclic SGMCMC comparison, Appendix A/D), exact numbers in figures, author list beyond the first page header (authors as printed: Stanislav Fort, Huiyi Hu, Balaji Lakshminarayanan). |

Not read (cite only as reported): Gal & Ghahramani (2016) MC dropout; Goodfellow et al. (2015) FGSM; Nix & Weigend (1994) mean–variance networks ([47] in LE); Gneiting & Raftery (2007); Breiman (1996, 2001); Lee et al. (2015); Guo et al. (2017) temperature scaling; Hendrycks & Dietterich (2019) corruptions; Blundell et al. (2015) SVI; Garipov et al. (2018), Draxler et al. (2018).

## Key claims

1. LE's recipe has three parts: (1) train each network with a proper scoring rule, (2) optionally use adversarial training to smooth predictive distributions, (3) train an ensemble of M networks. [LE §2.1, p. 3]
2. A scoring rule S(p, (y, x)) rewards a predictive distribution; it is proper if its expected value under the true distribution q is maximised by p = q (S(p,q) ≤ S(q,q), equality iff p = q). Training minimises L(θ) = −S. [LE §2.2, p. 3]
3. Log-likelihood is proper (by Gibbs' inequality), so softmax cross-entropy is proper; the Brier score (mean squared error between predicted probabilities and the one-hot label) is also proper. [LE §2.2, p. 3]
4. For regression, MSE gives only a mean; LE follow Nix & Weigend ([47], not read) and have the network output a mean μ(x) and a variance σ²(x) > 0, minimising the heteroscedastic Gaussian NLL (Eq. (1)). [LE §2.2.1, p. 3]
5. Positivity of the variance is enforced with softplus log(1 + exp(·)) plus a small minimum variance (e.g. 10^-6). [LE footnote 2, p. 3]
6. Adversarial training: the fast gradient sign method creates x′ = x + ε sign(∇x ℓ(θ, x, y)); training on (x′, y) as extra examples; LE interpret it as smoothing the predictive distribution in an ε-neighbourhood of the training points; they set ε to 1% of the input range per dimension. [LE §2.3, p. 4; Algorithm 1 and §3.1, p. 5]
7. Ensemble members are trained independently (in parallel); LE use the whole training set for every network and rely on random initialisation and random shuffling for diversity; bagging deteriorated performance in their experiments. A bootstrap sample contains on average about 63.2% unique points. [LE §2.4 and footnote 4, p. 4]
8. The ensemble is a uniformly weighted mixture p(y|x) = M⁻¹ Σ p_θm(y|x): averaged probabilities for classification, a mixture of Gaussians for regression. For convenience LE approximate the regression mixture by a Gaussian with the mixture's mean μ* = M⁻¹ Σ μ_m and variance σ*² = M⁻¹ Σ (σ_m² + μ_m²) − μ*². [LE §2.4, p. 5]
9. Recommended defaults: M = 5 networks and ε = 1% of the input range. [LE Algorithm 1, p. 5]
10. On the 1-D toy y = x³ + ε (20 points, ε ~ N(0, 3²)) the heuristic of using the spread of 5 MSE-trained networks as uncertainty was worse than learning the variance with NLL, and ensembling improved results especially far from the training data. [LE §3.2 and Fig. 1, pp. 5–6]
11. On the UCI regression benchmarks (5 networks, 1 hidden layer of 50 or 100 ReLU units, 40 epochs), deep ensembles matched or beat PBP and MC dropout in NLL, and were sometimes slightly worse in RMSE, which LE attribute to optimising NLL rather than MSE (e.g. Energy NLL 1.38 vs 1.99 for MC dropout; Naval −5.63 vs −3.80; Boston RMSE 3.28 vs 2.97). [LE §3.3, Table 1, p. 6]
12. On MNIST (3×200 MLP) and SVHN, ensembles beat MC dropout with the same M on classification error, NLL and Brier score; adversarial training helped on MNIST for all M but on SVHN only for M = 1, the effect shrinking as M grows. [LE §3.4, Fig. 2 caption, pp. 6–7]
13. On ImageNet (Inception network, single crop) top-1 error went from 22.166% (M = 1) to 19.104% (M = 5) and 18.675% (M = 10); NLL from 0.959 to 0.809 and 0.789. [LE §3.4, Fig. 4 table, p. 8]
14. Trained on MNIST and tested on NotMNIST letters, the entropy of ensemble predictions on unseen classes rose much faster with M than MC dropout's, and MC dropout gave some high-confidence predictions on unseen classes; similar for SVHN → CIFAR-10. [LE §3.5, Fig. 3, pp. 7–8]
15. LE's disagreement measure is Σ_m KL(p_θm(y|x) ‖ p_E(y|x)), where p_E is the ensemble average. [LE footnote 9, p. 7]
16. In the accuracy-vs-confidence test on a mix of MNIST and NotMNIST, MC dropout produced overconfident wrong predictions while ensembles were more robust. [LE §3.6, Fig. 6, pp. 8–9]
17. LE's own reading: proper-scoring-rule training captures ambiguity in y given x, while ensembling captures "model uncertainty"; adversarial training is "not strictly necessary in all cases". [LE §4, p. 9]
18. LE argue Bayesian model averaging does soft model selection within the hypothesis class whereas ensembles combine models, and that even exact BMA is not guaranteed to be robust to domain shift; they also note MC dropout can be read as an ensemble with shared parameters. [LE §1, p. 2]
19. Ovadia et al. benchmark vanilla softmax, temperature scaling, MC dropout, deep ensembles (M = 10), SVI, and last-layer SVI/dropout on images, text and ad-click data, evaluating under increasing covariate shift (e.g. 16 corruption types × 5 intensities for CIFAR-10/ImageNet) and on fully OOD data. [OV §3, §4.2, pp. 3, 6]
20. Uncertainty quality degrades with shift along with accuracy for all methods; better calibration on the i.i.d. test set does not usually translate to better calibration under shift. [OV §5, p. 9]
21. Temperature scaling is well calibrated on the i.i.d. test set and small shifts, but its ECE rises significantly with shift; on Criteo it even had a worse Brier score than the vanilla model under shift. [OV §4.2, p. 7; §4.4, p. 9]
22. Deep ensembles performed best across most metrics and were the most robust to shift on CIFAR-10, ImageNet, text and Criteo; on MNIST SVI did best, and on Criteo dropout beat ensembles in Brier score above 60% randomisation. Doubling the filters of single models did not give the same robustness. [OV §4.1–4.4, pp. 5–9]
23. Ovadia et al. found that ensemble sizes up to 50 helped, but most of the gain came with 5 models; the best methods also cost more compute and memory. [OV §4.2, p. 7; §5, p. 9]
24. Most methods, ensembles included, still had room for improvement under shift; most methods gave low entropy and high confidence on entirely OOD MNIST data. [OV §4.1, p. 5; §5, p. 9]
25. Fort et al.: networks from different random initialisations reach essentially orthogonal weight vectors and their predictions disagree about as much as any pair, whereas checkpoints along one trajectory, and samples from subspaces around one solution (dropout, diagonal and low-rank Gaussian, random subspace), stay in the same mode in function space. [FO abstract, §4.1–4.2, Fig. 3 caption, pp. 1, 3–5]
26. Fort et al. propose this as an explanation of why ensembles beat variational Bayesian methods, which tend to concentrate on a single mode; in the diversity–accuracy plane random initialisation gives more diverse accurate solutions than subspace sampling, and the gap grows on harder problems; subspace sampling and ensembling are complementary. [FO abstract, §4.3, §5, pp. 1, 6–8]
27. Under CIFAR-10-C corruptions the Jensen–Shannon divergence between members is highest for independent initialisations and the difference grows with shift, which Fort et al. offer as an explanation of Ovadia et al.'s finding. [FO §5, pp. 7–8]
28. A&B list "the variance of f̂(x) across an ensemble of models" as a heuristic uncertainty scalar that conformal prediction can turn into a valid interval. [AB §2.3.2, p. 9] (cross-reference; source belongs to the conformal topic and is not cited here unless also in data.json.)

## Equations

Symbols: x input, y target; M number of members; θ_m parameters of member m; μ_m(x), σ_m²(x) mean and variance from member m; p_θm(y|x) member predictive distribution; ε adversarial step; ℓ loss; q true distribution; S scoring rule.

$$-\log p_\theta(y\mid x)=\frac{\log\sigma_\theta^2(x)}{2}+\frac{\big(y-\mu_\theta(x)\big)^2}{2\sigma_\theta^2(x)}+\text{const}$$

$$p(y\mid x)=\frac{1}{M}\sum_{m=1}^{M}p_{\theta_m}(y\mid x)$$

$$\mu_*(x)=\frac{1}{M}\sum_{m=1}^{M}\mu_m(x),\qquad \sigma_*^2(x)=\frac{1}{M}\sum_{m=1}^{M}\sigma_m^2(x)+\frac{1}{M}\sum_{m=1}^{M}\big(\mu_m(x)-\mu_*(x)\big)^2$$

(The second form equals LE's M⁻¹ Σ (σ_m² + μ_m²) − μ*²; the program checks it.)

$$x'=x+\epsilon\,\operatorname{sign}\!\big(\nabla_x \ell(\theta,x,y)\big)$$

## Worked example (example.py, numpy only, about 2 s with one BLAS thread)

Synthetic data: y = sin(x) + noise with sd 0.15 + 0.1|x|. 200 training points with x ~ U(−3, 3). Test sets: 5000 points in [−3, 3]; 5000 points with 3 < |x| < 5 (a covariate shift outside the training range; the true function continues). Each member: MLP with one hidden layer of 32 ReLU units, two outputs (mean, softplus variance + 10^-6), full-batch Adam, 2000 steps, lr 0.01. Five seeds. Variants: NLL heads; NLL heads + FGSM adversarial training (ε = 1% of the training-input range ≈ 0.06); MSE nets using the spread of their five means as the variance.

Printed numbers to quote:
- Test NLL (nats/point), in range / shifted: one NLL net (average of 5) 0.226 / 1.234; ensemble of 5 NLL nets 0.219 / 0.919; one adversarial net 0.207 / 0.990; adversarial ensemble 0.205 / 0.931; MSE nets with spread-of-means variance 1199.934 / 401.821.
- Gaussian approximation of the mixture: NLL 0.220 vs exact mixture 0.219; the identity "mixture variance = mean member variance + variance of member means" holds (True).
- Predictive sd at x = 0, 2, 3, 4, 5, 6: true noise 0.150 0.350 0.450 0.550 0.650 0.750; one member 0.177 0.388 0.419 0.463 0.525 0.592; ensemble 0.198 0.388 0.413 0.484 0.634 0.823; spread of means 0.041 0.011 0.034 0.240 0.461 0.683; ensemble mean −0.006 0.965 0.162 −0.584 −1.324 −2.063; true mean 0.000 0.909 0.141 −0.757 −0.959 −0.279.
- Nominal 90% Gaussian interval coverage: in range one member 0.868, ensemble 0.877; shifted one member 0.839, ensemble 0.868.

Readings: (a) inside the data the ensemble improves NLL only a little (0.226 → 0.219), outside much more (1.234 → 0.919); (b) disagreement (spread of means) is small inside (0.011–0.041) and grows outside (0.683 at x = 6), which is what raises the ensemble sd above one member's; (c) at x = 6 the ensemble mean is off by 1.78 while its sd is 0.823 — still overconfident; (d) adversarial training helped single nets more than the ensemble here and slightly hurt the shifted ensemble NLL (0.919 → 0.931), consistent with LE's "not strictly necessary"; (e) spread of MSE means alone ignores noise, so NLL explodes; (f) intervals undercover a little even in range (0.877), no guarantee.

## Exercises (with answers)

1. (Understanding) Why does LE's recipe add a variance output instead of using the spread of members as the uncertainty? — Spread of means measures disagreement between models only; it ignores the noise in y at a given x. A mean–variance head trained with a proper scoring rule (Gaussian NLL) learns the noise level. In the example, using only the spread of 5 MSE means gives NLL 1199.934 in range, versus 0.219 for the NLL ensemble.
2. (Hand calculation) Three members predict at one x: (μ, σ²) = (1.0, 0.04), (1.2, 0.04), (0.8, 0.09). Compute μ*, σ*², and split σ*² into average variance and disagreement. — μ* = 1.0. Average variance = (0.04 + 0.04 + 0.09)/3 = 0.0567. Disagreement = (0 + 0.04 + 0.04)/3 = 0.0267. σ*² = 0.0833, σ* ≈ 0.289. Check with LE's form: mean of σ² + μ² = (1.04 + 1.48 + 0.73)/3 = 1.0833; minus μ*² = 1 → 0.0833.
3. (Boundary/counterexample) An ensemble reports sd 0.823 at x = 6 in the example. Is a 90% Gaussian interval there trustworthy? — No. The ensemble mean is −2.063 and the truth is −0.279, an error of 1.78, more than two sds. Disagreement grows away from data but has no guarantee of growing fast enough; all members may extrapolate in a similar wrong direction. Ovadia et al. likewise find uncertainty quality degrading with shift for every method.
4. (Transfer/method choice) You have a fixed budget equal to five training runs and expect deployment data to drift. Deep ensemble of 5, one model with temperature scaling, or one model with MC dropout? — Evidence from Ovadia et al.: temperature scaling calibrates well i.i.d. but degrades with shift (even worse than vanilla on Criteo Brier); ensembles were most robust in most settings and 5 members gave most of the gain; dropout was second on images and beat ensembles on one Criteo regime. So an ensemble of 5 is the default choice, but cost at inference is 5×, and if you need a coverage guarantee, add conformal calibration (inline `conformal-prediction`) on held-out data, which still assumes no shift.
5. (Evidence judgment) In LE's Table 1, deep ensembles have RMSE 3.28 ± 1.00 on Boston versus 2.97 ± 0.85 for MC dropout, and NLL 2.41 vs 2.46. Does this show ensembles are worse predictors? — No clear conclusion: the RMSE gap is smaller than the spread across splits, and LE optimise NLL not MSE, which they suggest explains slightly worse RMSE on some datasets. NLL, which scores the whole predictive distribution, is slightly better.

## Chinese terminology

| English | 中文 |
|---|---|
| deep ensemble | 深度集成 |
| ensemble member | 集成成员 |
| proper scoring rule | 适当评分规则（existing zh usage in llm-calibration） |
| negative log-likelihood (NLL) | 负对数似然（NLL） |
| Brier score | Brier 分数 |
| mean–variance (Gaussian likelihood) head | 均值–方差输出头（高斯似然头） |
| heteroscedastic | 异方差 |
| softplus | softplus |
| uniformly weighted mixture | 等权混合 |
| predictive distribution | 预测分布 |
| disagreement | 分歧 |
| adversarial training | 对抗训练 |
| fast gradient sign method (FGSM) | 快速梯度符号法（FGSM） |
| random initialisation | 随机初始化 |
| bagging / bootstrap | bagging / bootstrap（自助法） |
| MC dropout | 蒙特卡洛 dropout（MC dropout） |
| Bayesian neural network | 贝叶斯神经网络 |
| Bayesian model averaging | 贝叶斯模型平均 |
| variational inference (SVI) | 变分推断（随机变分推断，SVI） |
| temperature scaling | 温度缩放 |
| dataset shift / covariate shift | 数据集偏移 / 协变量偏移 |
| out-of-distribution (OOD) | 分布外（OOD） |
| expected calibration error | 期望校准误差（ECE） |
| loss landscape | 损失曲面 |
| mode (in function space) | 模式（函数空间中的） |
| function space / weight space | 函数空间 / 权重空间 |
| subspace sampling | 子空间采样 |
| weight averaging | 权重平均 |
| diversity–accuracy plane | 多样性–准确率平面 |
| entropy | 熵 |

## Pitfalls for the writer

- Do not say ensembles are Bayesian or approximate the posterior; LE explicitly call the method non-Bayesian (yet probabilistic). Fort et al. offer a loss-landscape *explanation*, not a proof.
- Do not say bagging is part of deep ensembles; LE used the full data per member and found bagging hurt.
- Adversarial training is optional; its benefit was mixed (MNIST yes, SVHN only M = 1).
- MC dropout comparisons are from LE's experiments and Ovadia's benchmark; Gal & Ghahramani was not read.
- Ovadia's result is "best across most metrics", not all: SVI best on MNIST, dropout beat ensembles in Brier on Criteo at high shift.
- No coverage guarantee: a Gaussian interval from the ensemble is a model-based statement.
- "Variance grows away from the data" is an observation in toy settings and in the papers' OOD tests, not a theorem; in our example it is still too small at x = 6.
- The decomposition "average variance = noise, disagreement = model uncertainty" belongs to `aleatoric-epistemic`; keep it short and attribute LE's wording.
- Our example uses ReLU MLPs and 1-D data: a toy; do not generalise numbers.
