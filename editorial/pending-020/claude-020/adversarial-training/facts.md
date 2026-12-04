# adversarial-training — fact sheet (batch 020)

## Scope

Training models on adversarial examples so that they resist them: the min–max (saddle-point) formulation and PGD adversarial training (Madry et al.), earlier FGSM-based adversarial training (Goodfellow et al.) and why it was not enough, the robustness–accuracy trade-off (Tsipras et al.; TRADES by Zhang et al.), certified robustness by randomized smoothing in outline (Cohen et al.), and standardized benchmarking (RobustBench, as described in its October 2021 version). Evaluation pitfalls are summarised only as they bear on training (do not test only with the training attack).

Neighbours: `adversarial-examples` (batch-020 sibling written in the same pair; owns the discovery, linearity explanation, threat models, FGSM/PGD as attacks, transfer and obfuscated gradients; link it as inline code until published), `vision-robustness` (published; implements FGSM/PGD candidate pools but explicitly no adversarial training or certification), `regularization`, `weight-decay`, `visual-data-augmentation`, `multilayer-perceptron`, `gradient-descent`, `minimax` (game search, different topic: do not link as the same concept), `calibration-metrics`, `confidence-intervals`, `hypothesis-testing`, `gaussian`. Unpublished batch-020 siblings: `data-poisoning`, `backdoor-attacks`, `ai-red-teaming`.

## Kind and level

concept; advanced.

## Sources actually read (2026-12-04; curl from arxiv.org; pdftotext or HTML-to-text)

- `vision-robust-pgd` (reused row, byte-identical): arXiv HTML 1706.06083v4 (04 Sep 2019). Read §§1–7 in full: abstract; §1 contributions; §2 optimisation view (Eq. 2.1, Wald); §2.1 unified view (FGSM, PGD update, FGSM augmentation as linearised inner problem); §3.1 landscape (restarts; 10^5 restarts; concentrated maxima); §3.2 first-order adversaries (conjecture); §3.3 Danskin's theorem and its unmet assumptions; §4 capacity (Fig. 3 caption; Fig. 4 tables; FGSM training and label leaking; weak models collapse); §5 experiments (MNIST 40 steps, step 0.01, ε=0.3, Table 1; CIFAR10 7 steps of size 2, ε=8, Table 2; Fig. 6 and ℓ2 overestimation); §6 related work; §7 conclusion. Appendices A–D not read.
- `vision-robust-fgsm` (reused row, byte-identical): arXiv HTML 1412.6572v3. Read §§1–10 (for this topic used §5 adversarial logistic regression, §6 adversarial training of deep networks, §10). Appendix A not read.
- `tsipras-robustness-accuracy-2019-scoped-020`: arXiv:1805.12152v5 (9 Sep 2019); arXiv comment "ICLR'19". Read: abstract, §1, §2 (Eqs. 1–2, adversarial training as robust optimisation, data-augmentation view, Fig. 1 caption), §2.1 (data model Eq. 3, f_avg Eq. 4, Theorem 2.1 and footnote 1, Bayes-optimal discussion), §2.2 (Theorem 2.2, transferability, empirical examination), §3 opening, loss-gradient and adversarial-example visualisation paragraphs (Figs. 2–3 captions). Not read: rest of §3, §§4–5, appendices (proofs).
- `zhang-trades-2019-scoped-020`: arXiv:1901.08573v3 (24 Jun 2019); arXiv comment "Appeared in ICML 2019; the winning methodology of the NeurIPS 2018 Adversarial Vision Challenge". Read: abstract, §1 (incl. 1.1–1.2), §2 (robust error, boundary error, Eq. 1 decomposition, toy example Table 1, classification-calibrated losses Table 2, Lemma 2.1), §3 (Theorems 3.1–3.2), §4 (problem (3), name, intuition, comparison with robust optimisation problem (4), ALP, Algorithm 1, multi-class problem (5), acceleration remark), §5 opening, §5.1 (Table 3), §5.2 (Table 4), §5.3 setups and §5.3.1 opening with Table 5. Not read: rest of §5.3, §§6–7, appendices.
- `cohen-randomized-smoothing-2019-scoped-020`: arXiv:1902.02918v2 (15 Jun 2019), footer "Proceedings of the 36th International Conference on Machine Learning, Long Beach, California, PMLR 97, 2019". Read: abstract, §1 (Table 1, Fig. 1–2 captions), §2 related work, §3 (definition Eq. 1; Theorem 1 with Eq. 3; observations; Theorem 2; binary proof sketch; linear base classifier paragraph; §3.2 PREDICT and CERTIFY pseudocode, Propositions 1–2, samples needed, resolution paragraph; §3.3 Gaussian augmentation), §4 (experiments paragraphs, comparison to baselines, prediction, empirical tightness), opening of §5; Appendix C helper-function definitions (Clopper–Pearson). Not read: proofs (Appendix A), Appendices B, D–J beyond the C excerpt.
- `croce-robustbench-2021-scoped-020`: arXiv:2010.09670v3 (31 Oct 2021); arXiv comment: camera-ready accepted at NeurIPS'21 Datasets and Benchmarks Track. Read: abstract, §1, §2, §3.1 (restrictions, overall setup, AutoAttack evaluation, adaptive-attack flag, adding defences), §3.2 (Model Zoo, Table 1), §4 opening, "Progress on adversarial defenses", "Performance across distribution shifts", "Calibration". Not read: rest of §4 (OOD detection, fairness, privacy, smoothness, transferability), §5 onward, appendices. Leaderboard website not opened; no current leaderboard numbers used.
- `carlini-evaluating-robustness-2019-scoped-020` and `athalye-obfuscated-gradients-2018-scoped-020`: shared with `adversarial-examples` (see that fact sheet); here used only for §4.3 "Do not only use attacks during testing that were used during training" and §4.10 (Carlini), and §5.1.1 (Athalye).

## Key claims

1. Madry et al. frame robustness as robust optimisation: choose an allowed perturbation set S per input (here an ℓ∞ ball) and minimise the expected worst-case loss, a saddle-point problem; such formulations go back to Wald. [pgd §2, Eq. 2.1]
2. The inner maximisation is the attack problem; the outer minimisation is adversarial training; a nearly vanishing value of the objective would mean the model is robust to every attack in the attack model. [pgd §2, §3]
3. FGSM training corresponds to linearising the inner problem; Madry et al. view stronger methods as better approximations of the inner maximisation. [pgd §2.1]
4. Madry et al. report that PGD restarted from many random points in the ℓ∞ ball finds local maxima whose loss values are well concentrated (checked with 10^5 restarts), which motivates PGD as a "universal" first-order adversary; this is stated as a conjecture supported by experiments, and does not rule out isolated better maxima. [pgd §3.1–3.2]
5. Training on the loss at an inner maximiser is justified by Danskin's theorem for continuously differentiable functions; its assumptions do not hold exactly (ReLU, max-pooling, approximate maximisers), but in their experiments the adversarial loss decreased consistently. [pgd §3.3, Fig. 5]
6. Robustness needs capacity: in their experiments FGSM-trained networks overfit to FGSM examples (label leaking) and showed no robustness to PGD at large ε, and small networks trained against PGD collapsed to predicting one class. [pgd §4]
7. Their MNIST model (PGD 40 steps, step 0.01, ε = 0.3) had 98.8% natural accuracy and 89.3% under the strongest white-box attack in their table (PGD 100 steps, 20 restarts); their CIFAR10 model (7 steps of size 2, ε = 8 on the 0–255 scale) had 87.3% natural and 45.8% under 20-step PGD. [pgd §5, Tables 1–2]
8. Madry et al. note PGD overestimated their MNIST model's ℓ2 robustness, possibly because learned threshold filters masked gradients; a decision-based attack showed the model was more brittle. [pgd §5, Fig. 6]
9. Goodfellow et al. trained with α·J(x) + (1−α)·J(FGSM(x)), α = 0.5; a maxout network's test error went from 0.94% to 0.84%, and its error on FGSM examples from 89.4% to 17.9%; misclassified adversarial examples were still predicted with 81.4% average confidence. [fgsm §6]
10. For logistic regression, training on the worst case gives E ζ(y(ε‖w‖₁ − wᵀx − b)), resembling L1 regularisation but subtracted from the activation; in underfitting it worsens underfitting. [fgsm §5]
11. Goodfellow et al. found control training with random ±ε or uniform noise much less effective (86.2% and 90.4% error on FGSM examples). [fgsm §6]
12. Athalye et al. did not find obfuscated gradients in Madry et al.'s adversarial training, noted it had been hard to scale to ImageNet, and that training only on ℓ∞ examples gives limited robustness under other metrics. [athalye §5.1.1]
13. Carlini et al. warn that a defence can overfit to the attack used in training, so evaluating with the same attack is dangerous and likely overestimates robustness. [carlini §4.3]
14. Tsipras et al. show that adversarial training can act as data augmentation and help standard accuracy with few training samples, but with more data robust models' standard accuracy fell below standard models'. [tsipras §2, Fig. 1]
15. In their toy distribution (one feature equal to y with probability p, d weak features N(ηy,1)), any classifier with standard accuracy at least 1−δ has robust accuracy at most pδ/(1−p) against an ℓ∞ adversary with ε ≥ 2η (Theorem 2.1); with p = 0.95, standard accuracy ≥ 99% means robust accuracy ≤ 19%. [tsipras §2.1, footnote 1]
16. In that toy the trade-off holds even with infinite data: the Bayes-optimal classifier is non-robust; robust training learns different features (robust vs non-robust). [tsipras §2.1]
17. Theorem 2.2: for their model, standard soft-margin SVM training gives >99% standard and <1% adversarial accuracy at ε ≥ 2η, while minimising the adversarial loss gives a classifier with standard and adversarial accuracy p. [tsipras §2.2]
18. Tsipras et al. report that loss gradients of adversarially trained networks look more aligned with perceptually relevant features than those of standard networks, and call these experiments exploratory. [tsipras §3]
19. Zhang et al. decompose robust error into natural error plus boundary error (correctly classified points within ε of the decision boundary), R_rob = R_nat + R_bdy. [trades §2.3, Eq. 1]
20. They bound R_rob − R*_nat by a calibrated-surrogate term plus a boundary term (Theorem 3.1), shown tight in their sense (Theorem 3.2), and propose TRADES: minimise a natural loss plus a regulariser max over x′ in the ball of L(f(x), f(x′))/λ. [trades §3, §4, Eqs. 3, 5]
21. In their CIFAR10 sensitivity study (ResNet-18, ε = 0.031), raising 1/λ from 0.1 to 5.0 lowered natural accuracy from 91.31% to 81.72% and raised robust accuracy from 26.53% to 50.64%. [trades §5.2, Table 4]
22. They report 56.61% robust accuracy for TRADES on CIFAR10 under their white-box PGD setting, where Madry et al.'s model gets 47.04%; they also note adversarial training is typically more than 10x slower than natural training. [trades §5.3.1, §4]
23. Randomized smoothing defines g(x) as the class the base classifier f most likely returns on x + N(0, σ²I); Cohen et al. prove g is constant within ℓ2 radius R = (σ/2)(Φ⁻¹(p_A) − Φ⁻¹(p_B)) (Theorem 1), and that this radius is tight given only those probabilities (Theorem 2). [cohen §3, §3.1]
24. Theorem 1 assumes nothing about f; R grows with σ, with p_A and as p_B falls; for a linear base classifier the smoothed classifier equals the base classifier and the bound recovers the exact distance |wᵀx + b|/‖w‖. [cohen §3.1]
25. In practice p_A is estimated: CERTIFY guesses the top class with n0 samples, lower-bounds p_A with n samples using a one-sided Clopper–Pearson bound at level α, sets p_B = 1 − p_A, and abstains unless the bound exceeds 1/2; with probability at least 1 − α a returned radius is correct. [cohen §3.2.2, Prop. 2, App. C]
26. Even if all n samples agree, the certifiable radius is σΦ⁻¹(α^{1/n}); certifying 4σ at 99.9% confidence would need about 10^5 samples. [cohen §3.2.2, Fig. 5]
27. The base classifier is trained with Gaussian data augmentation at variance σ²; σ controls a robustness/accuracy trade-off, which the authors link to Tsipras et al. [cohen §3.3, §4]
28. Cohen et al. report, e.g., 49% approximate certified top-1 accuracy on ImageNet at ℓ2 radius 0.5 (σ = 0.25), and that certifying one example took about 110 s on ImageNet (ResNet-50) and 15 s on CIFAR-10. [cohen abstract, Table 1, §4]
29. RobustBench evaluates with AutoAttack, an ensemble of four attacks (two automatic-step-size PGD variants with different losses, targeted FAB and black-box Square Attack); budgets ε∞ = 8/255 and ε2 = 0.5 for CIFAR-10/100 and ε∞ = 4/255 for ImageNet; it excludes models with zero input gradients, randomised forward passes or optimisation loops at inference. [robustbench §1, §3.1]
30. RobustBench flags an entry when Square Attack lowers robust accuracy by more than 0.2% beyond the white-box attacks; for one model, more Square restarts cut robust accuracy from AutoAttack's 18.50% to 7.40%, against 52.4% originally reported. [robustbench §3.1]
31. In the October 2021 version the authors observed that many published defences had highly overestimated robust accuracy, that extra data eased the trade-off, that all highly robust ℓ∞ models (ε = 8/255) still lost noticeable clean accuracy, that the best entries were still variants of PGD adversarial training (with extra data, early stopping, weight averaging), and that most ℓ∞-robust models were underconfident. [robustbench §1, §4]
32. RobustBench reports upper bounds on robust accuracy from attacks; certified methods give lower bounds that often underestimate. [robustbench §2]

## Equations

- Min–max: $$\min_\theta\ \rho(\theta),\qquad \rho(\theta)=\mathbb E_{(x,y)\sim\mathcal D}\Big[\max_{\delta\in\mathcal S}L(\theta,x+\delta,y)\Big]$$
- TRADES (multi-class form Eq. 5): $$\min_f\ \mathbb E\Big[L\big(f(X),Y\big)+\max_{X'\in\mathbb B(X,\epsilon)}L\big(f(X),f(X')\big)/\lambda\Big]$$
- Error decomposition: $$R_{\mathrm{rob}}(f)=R_{\mathrm{nat}}(f)+R_{\mathrm{bdy}}(f)$$
- Tsipras bound: $$\text{robust accuracy}\le\frac{p}{1-p}\,\delta\quad\text{when standard accuracy}\ge1-\delta,\ \epsilon\ge2\eta$$
- Smoothed classifier and radius: $$g(x)=\arg\max_{c}\ \mathbb P\big(f(x+\varepsilon)=c\big),\quad \varepsilon\sim\mathcal N(0,\sigma^2I);\qquad R=\frac{\sigma}{2}\Big(\Phi^{-1}(\underline{p_A})-\Phi^{-1}(\overline{p_B})\Big)$$ (with p_B = 1 − p_A this is σΦ⁻¹(p_A)).

## Worked example (example.py; synthetic, seed 1706 fixed before the first run, about 2.7 s with BLAS threads pinned to 1)

Data modelled on Tsipras et al.'s toy: label y = ±1; x1 = y with probability 0.9 else −y (robust feature); 100 weak features N(0.3y, 1). 1000 train and 1000 test points. Model: MLP with 16 tanh units; training 200 full-batch momentum steps; adversarial training uses a 3-step PGD with one random start in the inner loop; evaluation uses PGD with 20 steps and 3 random starts (stronger than training). Changes after seeing results (disclose): first version trained 300 steps and included ε_train = 0.15 (it barely differed from 0.0: clean 0.997, robust 0.555 at 0.3); to stay fast we dropped it, added ε_train = 0.45, reduced to 200 steps; the smoothing σ was raised from 0.5 to 1.0 because at 0.5 every point hit the sample-size cap; a "share of first-layer weight" metric was replaced by agreement with x1, which reads more clearly.

Printed:
- Rows train ε → clean, PGD at test ε 0.15/0.30/0.60, Tsipras bound at 0.6:
  - 0.00: 0.998, 0.949, 0.549, 0.006, ≤ 0.018
  - 0.30: 0.996, 0.928, 0.637, 0.011, ≤ 0.036
  - 0.45: 0.939, 0.903, 0.824, 0.061, ≤ 0.549
  - 0.60: 0.898, 0.898, 0.898, 0.837, ≤ 0.918
- ε = 0.3 model at ε = 0.3: FGSM 0.770, PGD-20×3 0.636, PGD-40×3 0.636.
- Prediction equals the robust feature: standard 0.900, ε = 0.6 model 1.000.
- Smoothing σ = 1.0, n0 = 100, n = 10000, α = 0.001. Linear base (sum of weak features, the Tsipras f_avg direction): points 0–2 distance 2.980/3.199/2.477; radius with exact p_A equals the distance (by construction, Cohen's linear case); certified radius 2.765/2.750/2.385. MLP base trained with Gaussian noise σ=1: clean 0.998; points 3–7: all smoothed predictions correct; ℓ2 radii 3.056/2.039/3.199/1.580/3.114, i.e. ℓ∞ 0.3041/0.2029/0.3183/0.1572/0.3099 (radius/√101). Cap with n = 10000: 3.199 (σΦ⁻¹(0.001^{1/10000}) = 3.1986; point 1's distance also prints as 3.199, a coincidence of rounding; point 5 is at the cap because all samples agreed).

Readings: small ε_train barely changes anything; at ε_train = 0.45–0.6 robust accuracy rises sharply and clean accuracy drops to about p = 0.9, matching Theorem 2.2's shape (robust model relies only on x1: agreement 1.000). Bounds hold (PGD accuracy is an upper bound on true robust accuracy; the theorem bounds the true one). PGD with doubled steps unchanged; FGSM overstates robustness (0.770 vs 0.636). Smoothing: finite samples cost radius (2.765 vs 2.980); ℓ2 certificates in 101 dimensions translate to ℓ∞ guarantees of only about 0.16–0.32 (since ‖δ‖₂ ≤ √d‖δ‖∞).

## Exercises (with answers)

1. (Understanding) Why did Madry et al. train against PGD rather than FGSM? Answer: FGSM solves a linearised inner problem; at large ε FGSM-trained networks overfit to the narrow set of FGSM examples (label leaking) and were not robust to PGD; PGD approximates the inner maximum better, and by Danskin's theorem the gradient at an (approximate) maximiser is a descent direction for the outer problem.
2. (Hand calculation) A smoothed classifier with σ = 0.5 has a lower bound p_A = 0.9772 (so Φ⁻¹ = 2.0) and p_B = 1 − p_A. Radius? And the largest radius possible with n = 10000, α = 0.001? Answer: R = σΦ⁻¹(p_A) = 0.5 × 2.0 = 1.0 (equivalently (σ/2)(2 − (−2))). With all samples agreeing, p_A ≥ 0.001^{1/10000} ≈ 0.99931, Φ⁻¹ ≈ 3.199, so R ≤ 1.60.
3. (Evidence judgment / hand calculation) In the toy, p = 0.9 and the standard model's clean accuracy is 0.998. What does Tsipras's Theorem 2.1 allow its robust accuracy at ε = 0.6 to be, and does the printed 0.006 contradict it? Answer: δ = 0.002, bound = 0.9/0.1 × 0.002 = 0.018. No contradiction: 0.006 ≤ 0.018; PGD gives an upper bound on true robust accuracy, which the theorem also bounds. (Caveats: the theorem is about the population; 1000 test points carry sampling error; ε = 0.6 = 2η meets the condition.)
4. (Boundary) A smoothed model certifies ℓ2 radius 1.58 for a 101-dimensional input. Does this certify robustness to an ℓ∞ attack with ε = 0.3? Answer: no. An ℓ∞ perturbation of size ε can have ℓ2 norm up to ε√101 ≈ 3.0. The certificate covers only ℓ∞ balls with ε ≤ 1.58/√101 ≈ 0.157.
5. (Transfer / method choice) A team trained with 3-step PGD and reports robustness measured with the same 3-step PGD; they need a guarantee for a safety case. What should they change? Answer: evaluate with stronger, different attacks (more steps and restarts, different losses, black-box attacks, e.g. an AutoAttack-style ensemble), report per-example worst case and clean accuracy, check doubling steps; if a guarantee is needed, an empirical number is not one: use a certified method such as randomized smoothing (an ℓ2 guarantee with probability 1 − α) and state its radius and abstentions.

## Chinese terminology

| English | Chinese |
|---|---|
| adversarial training | 对抗训练 |
| min–max / saddle-point problem | 最小–最大（鞍点）问题 |
| inner maximisation / outer minimisation | 内层最大化 / 外层最小化 |
| robust optimisation | 鲁棒优化 |
| first-order adversary | 一阶攻击者 |
| Danskin's theorem | 丹斯金定理 |
| label leaking | 标签泄漏 |
| capacity | 容量 |
| clean (natural / standard) accuracy | 干净准确率（标准准确率） |
| robust accuracy | 鲁棒准确率 |
| robustness–accuracy trade-off | 鲁棒性与准确率的权衡 |
| robust / non-robust feature | 鲁棒特征 / 非鲁棒特征 |
| natural error / boundary error / robust error | 自然误差 / 边界误差 / 鲁棒误差 |
| surrogate loss, classification-calibrated | 替代损失、分类校准的 |
| certified robustness / certificate | 认证鲁棒性 / 证书 |
| randomized smoothing | 随机平滑 |
| base classifier / smoothed classifier | 基分类器 / 平滑分类器 |
| certified radius | 认证半径 |
| abstain | 弃权 |
| Clopper–Pearson interval | Clopper–Pearson 区间 |
| benchmark / leaderboard | 基准 / 排行榜 |
| Gaussian data augmentation | 高斯数据增强 |

## Pitfalls for the writer

- PGD adversarial training gives empirical robustness, not a guarantee; Madry's "universal first-order adversary" is a conjecture.
- Randomized smoothing certifies ℓ2 for the smoothed classifier g, not the base classifier, and only with probability 1 − α over sampling; Monte Carlo PREDICT can be forced to abstain.
- Tsipras's theorem is for a specific toy distribution; whether real datasets must trade off is not settled by it (they say the empirical drop "corroborates" a similar phenomenon; RobustBench says extra data eases it).
- RobustBench numbers: only those in the read version (Oct 2021); never "current state of the art".
- TRADES figures are their reported numbers under their attack settings.
- Do not reproduce Madry's CIFAR ε as "8" without saying it is on the 0–255 pixel scale.
- Security rule: toy synthetic examples only.

## Checker corrections (2026-12-04, independent AI check)

- Claim 16/17: Tsipras et al. do not say a robust classifier "must" use only the robust feature. Theorem 2.2 says minimising the distributional adversarial loss gives a classifier with standard and adversarial accuracy p (against any ε < 1), and the remark after Theorem 2.1 says the bound is attained by the classifier relying solely on the first feature. The article now states this.
- Claim 8: in v4, Madry et al. attribute the finding that PGD overestimated the MNIST model's ℓ2 robustness to subsequent work and a decision-based attack, and say the threshold filters "potentially" masked the gradient. The article now says so.
- Cohen et al. §1 says other certified defences did not then scale to large networks (not "most certification methods"); the article now follows that wording.
- The intuition's "most widely used empirical defence" had no source; it now cites RobustBench §4 (October 2021): the best leaderboard entries were still variants of PGD adversarial training.
- Disclosure added in the article: Madry et al. trained with 40 PGD steps (MNIST) and 7 (CIFAR10); the toy uses 3. The 0.636 versus 0.637 difference for the ε = 0.3 model comes from different random starts in two PGD runs.
