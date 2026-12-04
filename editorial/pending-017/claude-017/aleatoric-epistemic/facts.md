# aleatoric-epistemic — fact sheet (batch 017)

## Scope

**This article answers:** the two kinds of predictive uncertainty: aleatoric (randomness in the outcome given the input, irreducible within a fixed setting) and epistemic (lack of knowledge about the right model or its parameters, reducible with more data); homoscedastic vs heteroscedastic aleatoric noise; how Kendall & Gal (2017) model heteroscedastic noise with a learned variance (loss attenuation) and combine it with MC-dropout epistemic uncertainty; the Hüllermeier & Waegeman survey's framing (sources: aleatoric, model, approximation uncertainty; context dependence; Bayesian model averaging hides the split); the two standard decompositions: law of total variance for regression and entropy = expected entropy + mutual information for classification (Depeweg et al. 2018; ensemble version as given by Hüllermeier & Waegeman); limits.

**Neighbouring topics (catalogue IDs):**
- `deep-ensembles` (batch 017, unpublished): ensembles as the practical estimator; here only bootstrap ensembles as a tool. Inline code.
- `conformal-prediction`, `uncertainty-calibration` (batch 017, unpublished): coverage guarantees and calibration. Inline code.
- Published and linkable: `dropout` (MC dropout), `gaussian-processes` (two variances), `posterior-predictive`, `bayes-theorem`, `bootstrap`, `bagging`, `entropy`, `mutual-information`, `expectation-variance`, `active-learning`, `llm-calibration`, `variational-inference`, `kl-divergence`, `bias-variance`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `kendall-gal-uncertainties-2017-scoped-017` | A. Kendall, Y. Gal, "What Uncertainties Do We Need in Bayesian Deep Learning for Computer Vision?", NIPS 2017 (stated on PDF p. 2 footer); arXiv 1703.04977v2 (5 Oct 2017), 12-page PDF, pdftotext. Read pp. 1–9: abstract, §1, §2 (§2.1 BNNs and MC dropout, Eqs. (1)–(4); §2.2 heteroscedastic aleatoric, Eq. (5)), §3.1–3.3 (Eqs. (6)–(12)), §4 setup and §4.1–4.2 text, §5 analysis (Figs. 2–3 captions, Table 3 caption and text), real-time paragraph, §6 conclusions. Tables 1–3 numeric cells were garbled in extraction and are not used. Not read: supplementary material, references. |
| `hullermeier-waegeman-uncertainty-scoped-017` | E. Hüllermeier, W. Waegeman, "Aleatoric and Epistemic Uncertainty in Machine Learning: An Introduction to Concepts and Methods", arXiv 1910.09457v3 (16 Sep 2020), 59-page PDF, pdftotext. Read: abstract and §1 (pp. 1–4), §2.1–2.4 (pp. 5–11), §3.2 Bayesian inference (pp. 13–16), §4.4 end (GP variance split, p. 27), §4.5 deep neural networks incl. Eqs. (19)–(23) (pp. 27–30), §5 discussion (pp. 40–42). Not read: §3.1 in detail, §3.3, §4.1–4.3, §4.6–4.9, appendix A, references. Journal publication details not checked. |
| `depeweg-decomposition-2018-scoped-017` | S. Depeweg, J. M. Hernández-Lobato, F. Doshi-Velez, S. Udluft, "Decomposition of Uncertainty in Bayesian Deep Learning for Efficient and Risk-sensitive Learning", ICML 2018 (PMLR 80, stated on PDF p. 1); arXiv 1710.07283v4 (15 Jun 2018), pdftotext. Read pp. 1–5: abstract, §1, §2 (BNN+LV), §3 (entropy decomposition Eq. (3), law of total variance, Eq. (4)), §4 opening and §4.1 (Eqs. (5)–(6), heteroscedastic and bimodal toy problems, wet-chicken, Table 1). Not read: §5 risk-sensitive RL, §6–7, supplement. |

Not read (cite only as reported): Der Kiureghian & Ditlevsen (2009), Hora (1996), Senge et al. (2014), Kull & Flach (2014), Gal & Ghahramani (2016), Lakshminarayanan et al. (2017), Shaker & Hüllermeier (2020), Malinin & Gales (2018), MacKay (1992), Nguyen et al. (2019).

## Key claims

1. Aleatoric uncertainty is randomness in the outcome that remains even with full knowledge of the data-generating distribution; the prototype is a coin flip. Epistemic uncertainty is caused by lack of knowledge about the best model and can in principle be reduced with more information (e.g. not knowing what the Swahili word "kichwa" means). [HW §1, p. 2]
2. Kendall & Gal: aleatoric uncertainty captures noise inherent in the observations (e.g. sensor or motion noise) and cannot be reduced by collecting more data; epistemic uncertainty is uncertainty in the model parameters and "can be explained away given enough data". [KG abstract, §1, pp. 1–2]
3. Aleatoric uncertainty can be homoscedastic (constant across inputs) or heteroscedastic (input-dependent); e.g. depth from a featureless wall should be very uncertain. [KG §1, p. 2; §2.2, p. 4]
4. Epistemic uncertainty is modelled by a distribution over weights (Bayesian neural network, posterior p(W | X, Y)); aleatoric by a distribution over outputs (e.g. Gaussian noise with variance σ²). [KG §2, §2.1, p. 3]
5. MC dropout: train with dropout and keep dropout at test time; stochastic forward passes are samples from an approximate posterior. Classification probability = average of softmax outputs over T samples (Eq. (3)), summarized by entropy; regression predictive variance ≈ σ² + spread of sampled outputs (Eq. (4)), where the second term vanishes with zero parameter uncertainty. [KG §2.1, Eqs. (3)–(4), pp. 3–4]
6. Heteroscedastic loss: L = (1/N) Σ [ ||y_i − f(x_i)||² / (2σ(x_i)²) + ½ log σ(x_i)² ] (Eq. (5)); with MAP inference this captures aleatoric but not epistemic uncertainty, "a property of the model and not of the data". [KG §2.2, Eq. (5), p. 4]
7. Combined model: a network with dropout outputs a mean ŷ and a variance σ̂² per input (Eq. (6)); trained by Eq. (7), in practice predicting s = log σ̂² for numerical stability (Eq. (8)); no "uncertainty labels" are needed. [KG §3.1, Eqs. (6)–(8), p. 5]
8. Predictive variance of the combined model: Var(y) ≈ [ (1/T) Σ ŷ_t² − ((1/T) Σ ŷ_t)² ] + (1/T) Σ σ̂_t² (Eq. (9)), the first part epistemic, the second aleatoric. [KG §3.1, Eq. (9), p. 5]
9. Loss attenuation: the term exp(−s) down-weights residuals of inputs predicted to be noisy, making training more robust to noisy labels; the log σ² term stops the model from predicting large uncertainty everywhere. [KG §3.2, p. 5]
10. For classification they place Gaussian noise on the logits and sample through the softmax (Eqs. (10)–(12)). [KG §3.3, p. 6]
11. Experiments (CamVid, NYUv2 segmentation; Make3D, NYUv2 depth): modelling aleatoric uncertainty gave larger gains than epistemic alone in these large-data settings, the combination best; aleatoric uncertainty was high at large depths, reflective surfaces, occlusion and object boundaries; epistemic was high for objects rare in training (e.g. humans in an example). [KG §4.1–4.2, pp. 7–8]
12. With reduced training sets (1, 1/2, 1/4 of the data) epistemic uncertainty fell as data grew while aleatoric stayed roughly constant; on test sets from a different dataset epistemic uncertainty rose considerably. [KG §5, Table 3 caption and text, p. 9]
13. When only one kind is modelled, it partly compensates for the missing other (precision–recall curves of the two were very similar). [KG §5, p. 8]
14. Aleatoric models add negligible compute; MC dropout epistemic models can be about 50× slower with 50 samples for architectures that must be fully resampled. [KG §5 "Real-Time Application", p. 9]
15. Conclusions: aleatoric matters most for large data and real-time; epistemic for safety-critical use (detecting inputs unlike training data) and small datasets; the two are not mutually exclusive. [KG §6, p. 9]
16. HW identify three sources: aleatoric (the conditional p(y | x) is not deterministic), model uncertainty (the best hypothesis h* in the chosen class may differ from the pointwise Bayes predictor f*), and approximation uncertainty (the learned ĥ only estimates h*); model and approximation uncertainty together are epistemic. [HW §2.2–2.3, pp. 7–8]
17. The distinction is context-dependent: adding a feature can make overlapping classes separable, turning aleatoric into resolvable uncertainty; embedding data in a higher-dimensional space reduces aleatoric and increases epistemic uncertainty. [HW §2.3, Fig. 5, p. 9]
18. With a fixed setting, a consistent learner removes approximation uncertainty as N → ∞; most methods simply assume a correctly specified hypothesis space and so ignore model uncertainty. [HW §2.4, pp. 9–10; §5, p. 41]
19. Bayesian model averaging (the predictive posterior, Eq. (14)) mixes the two: a uniform posterior over a coin's bias and certainty that the coin is fair both give p(heads) = 1/2. [HW §3.2, pp. 15–16]
20. In a GP regression, the error-term variance is aleatoric and the rest of the predictive variance can be considered epistemic. [HW §4.4, p. 27]
21. A standard trained network (maximum likelihood) captures aleatoric but not epistemic uncertainty. [HW §4.5, p. 27]
22. Entropy decomposition (Depeweg et al., as presented by HW): total = entropy of the predictive distribution H[p(y | x)] (Eq. (19)); aleatoric = expected entropy under the posterior over weights E_{p(w|D)} H[p(y | w, x)] (Eq. (20)); epistemic = difference (Eq. (21)) = mutual information I(y, w). [HW §4.5, Eqs. (19)–(21), pp. 28–29; Depeweg §3, Eq. (3), p. 2]
23. Ensemble approximation: replace the posterior by M ensemble members h_1..h_M; u_a = average member entropy (Eq. (22)), u_t = entropy of the averaged prediction (Eq. (23)), u_e = u_t − u_a, which equals the Jensen–Shannon divergence of the members' distributions. [HW §4.5, Eqs. (22)–(23), pp. 29–30]
24. Variance decomposition (law of total variance): σ²(y | x) = Var_{q(W)}(E[y | W, x]) + E_{q(W)}[σ²(y | W, x)], the first term epistemic, the second aleatoric; square roots can be used to get back to the units of y. [Depeweg §3, Eq. (4), p. 2–3]
25. The mutual information I(W, y*) equals the expected reduction in posterior entropy of the weights from observing y* at x*, so active learning should query where epistemic, not total, uncertainty is highest; in their heteroscedastic, bimodal and wet-chicken problems this beat using total entropy. [Depeweg §4, Eq. (5), §4.1, Table 1, pp. 3–4]
26. Open problems per HW: no axiomatic basis yet for a total/aleatoric/epistemic decomposition; data contain no ground-truth uncertainty, so evaluation is indirect (e.g. accuracy–rejection curves); model misspecification and out-of-distribution or non-stationary settings are hard. [HW §5, pp. 40–42; §2.4, p. 10]
27. Entropy is not obviously a good measure of epistemic uncertainty for a second-order distribution (two very different distributions can have the same entropy), and variance has other deficiencies. [HW §3.2, p. 16]

## Equations

Symbols: x input, y outcome; D training data; w (or W) model parameters, p(w | D) posterior (or q approximation); μ_w(x) = E[y | w, x], σ_w²(x) = Var(y | w, x); M ensemble members with probability vectors p_i(y | x); H entropy (bits, log₂); I mutual information.

$$\operatorname{Var}(y\mid x)=\underbrace{\mathbb{E}_{w}\big[\sigma_w^2(x)\big]}_{\text{aleatoric}}+\underbrace{\operatorname{Var}_{w}\big[\mu_w(x)\big]}_{\text{epistemic}}$$

$$\mathcal{L}=\frac{1}{N}\sum_{i=1}^{N}\left(\frac{\big(y_i-\mu(x_i)\big)^2}{2\sigma^2(x_i)}+\frac{1}{2}\log\sigma^2(x_i)\right)$$

$$\underbrace{H\big[p(y\mid x,D)\big]}_{\text{total}}=\underbrace{\mathbb{E}_{w}\Big[H\big[p(y\mid x,w)\big]\Big]}_{\text{aleatoric}}+\underbrace{I(y;w\mid x,D)}_{\text{epistemic}}$$

$$u_e(x)=H\Big[\frac{1}{M}\sum_{i=1}^{M}p_i(y\mid x)\Big]-\frac{1}{M}\sum_{i=1}^{M}H\big[p_i(y\mid x)\big]$$

## Worked example (example.py, numpy only, about 0.4 s)

Part 1 (regression): true mean sin(x), noise sd 0.1·exp(0.5x) (variance 0.01·e^x; heteroscedastic), training x uniform on [0, 3]. Model: mean = linear in 9 Gaussian bumps (centres −0.5…3.5, width 0.5), log variance = a + b x; fitted by the Gaussian NLL (weighted least squares for the mean, Fisher scoring for the log variance; same loss form as Kendall & Gal Eq. (8)). Ensemble: 30 bootstrap refits. Aleatoric = mean of members' variances; epistemic = variance of members' means. Queries x = 0.5, 2.5 (inside) and 4.5 (outside the data). Note: bootstrap ensembles stand in for a posterior; this is not Bayesian inference.

Printed numbers to quote:
- True noise variance at queries: 0.0165, 0.1218, 0.9002.
- N = 50: aleatoric 0.0056, 0.1983, 14.7424; epistemic 0.00272, 0.02948, 0.08911; member noise variances at 4.5 range 0.47 to 69.22.
- N = 200: aleatoric 0.0135, 0.0965, 0.7236; epistemic 0.00042, 0.00344, 0.03794.
- N = 800: aleatoric 0.0151, 0.1122, 0.8412; epistemic 0.00013, 0.00155, 0.02732.
- N = 3200: aleatoric 0.0172, 0.1168, 0.7981; epistemic 0.00004, 0.00025, 0.00603; member noise variances at 4.5: 0.62 to 0.96.
- New ensemble on the N = 3200 data: mean prediction +0.480, +0.578, +0.039 vs true +0.479, +0.598, −0.978 (at 4.5 the members agree on a wrong extrapolation).
- Law of total variance check: aleatoric + epistemic 0.0175, 0.1186, 0.8106 vs variance of 120,000 mixture draws 0.0175, 0.1192, 0.8112.
- Readings: from N = 50 to 3200 (64×), epistemic at x = 2.5 fell from 0.02948 to 0.00025 (about 118×), while aleatoric settled near the true 0.1218; at x = 4.5 epistemic stayed 24× larger than at 2.5 at N = 3200, but the ensemble mean was still about 1.0 off — the ensemble's disagreement does not measure shared bias (model uncertainty in HW's sense).

Part 2 (classification, bits):
- Two members both at (0.5, 0.5): total 1.000, aleatoric 1.000, epistemic 0.000. Two members at (0.9, 0.1) and (0.1, 0.9): total 1.000, aleatoric 0.469, epistemic 0.531.
- Bootstrap logistic ensemble (30 members, 200 points; label depends on x1 only via p = σ(2x1); x2 varies little, sd 0.2). Weight on x2: mean −0.49, sd 0.28.
- Query (0, 0): mean p 0.489, total 1.000, aleatoric 0.995, epistemic 0.004.
- Query (2, 0): mean p 0.977, total 0.159, aleatoric 0.157, epistemic 0.002.
- Query (0, 6) (far along an unexplored direction): mean p 0.100, total 0.469, aleatoric 0.365, epistemic 0.105.

## Exercises (with answers)

1. (Understanding) A weather model says "50% rain" for two cities. In city A it has decades of data for this situation; in city B it has almost none. Which uncertainty differs, and what would more data do? — Same total probability; in A the 50% is mostly aleatoric (the situation is genuinely a toss-up), in B largely epistemic. More data would shrink B's epistemic part; it cannot shrink A's aleatoric part. (HW §1 quotes Kull & Flach's forecaster example.)
2. (Hand calculation) Ensemble of two binary classifiers predicts (0.9, 0.1) and (0.1, 0.9). Compute total, aleatoric and epistemic in bits. Then for three regression members with means 1.0, 1.2, 1.4 and noise variances 0.20, 0.25, 0.30, compute the two variance parts. — Average (0.5, 0.5) → total 1 bit. Each member: −0.9 log₂0.9 − 0.1 log₂0.1 = 0.137 + 0.332 = 0.469 bits → aleatoric 0.469, epistemic 0.531. Regression: aleatoric = mean variance = 0.25; epistemic = variance of means (population) = ((−0.2)² + 0 + 0.2²)/3 = 0.0267; total 0.2767.
3. (Boundary/counterexample) In the example at x = 4.5 with N = 3200, epistemic variance is only 0.006 although the prediction is off by about 1.0. Why, and what does that say about "epistemic = model error"? — All bootstrap members share the same model class (bumps that fade outside [−0.5, 3.5]), so they agree on the same wrong extrapolation. Disagreement among fits captures approximation uncertainty only; model uncertainty (wrong hypothesis space, HW §2.2/§2.4) is invisible to it. Small epistemic variance is not a guarantee of correctness far from data.
4. (Transfer/method choice) You can label 100 more points for a model with heteroscedastic noise. Query where total predictive entropy is highest, or where mutual information (epistemic) is highest? — Where epistemic is highest: Depeweg et al. show the mutual information equals the expected information gain about the weights; points with high total but mostly aleatoric uncertainty (very noisy regions) yield little, since their noise cannot be learned away (Depeweg §4; HW §5 cites Nguyen et al. for the same argument in active learning).
5. (Evidence judgment) A team adds 20 new input features and reports that "aleatoric uncertainty went down", so the model is more reliable. Is that justified? — Partly. More features can make classes separable and so reduce aleatoric uncertainty, but they also make fitting harder and raise epistemic uncertainty (HW §2.3); the split depends on the setting. Check epistemic uncertainty and held-out performance too.

## Chinese terminology

| English | 中文 |
|---|---|
| aleatoric uncertainty | 偶然不确定性 |
| epistemic uncertainty | 认知不确定性 |
| predictive uncertainty / total uncertainty | 预测不确定性 / 总不确定性 |
| irreducible / reducible | 不可约 / 可约 |
| homoscedastic / heteroscedastic | 同方差 / 异方差 |
| observation noise | 观测噪声 |
| model uncertainty / approximation uncertainty | 模型不确定性 / 近似不确定性 |
| hypothesis space | 假设空间 |
| Bayesian neural network | 贝叶斯神经网络 |
| posterior / predictive posterior | 后验 / 后验预测分布 |
| Bayesian model averaging | 贝叶斯模型平均 |
| MC dropout | 蒙特卡洛 dropout（MC dropout） |
| loss attenuation | 损失衰减 |
| negative log-likelihood | 负对数似然 |
| law of total variance | 全方差公式 |
| entropy / expected entropy | 熵 / 期望熵 |
| mutual information | 互信息 |
| Jensen–Shannon divergence | Jensen–Shannon 散度 |
| bootstrap ensemble | bootstrap 集成 |
| out-of-distribution | 分布外 |
| active learning | 主动学习 |
| accuracy–rejection curve | 准确率–拒识曲线 |

## Pitfalls for the writer

- "Epistemic can be explained away with enough data" holds within a fixed, correctly specified setting; HW stress context dependence and ignored model uncertainty. The example shows ensembles agreeing on a wrong extrapolation.
- Kendall & Gal's Table 3 numbers were garbled in extraction; use only the caption/text claims (trend), no numbers.
- Do not claim the decomposition is unique or axiomatically justified (HW §5 says it is not).
- Bootstrap ensembles are not Bayesian posteriors; say "stand in for". Deep ensembles proper belong to `deep-ensembles`.
- Kendall & Gal used a Laplacian likelihood (L1) in experiments though derivations use Gaussian (§4); don't overstate.
- The N = 50 aleatoric value 14.74 at x = 4.5 is driven by a few bootstrap fits extrapolating the noise trend steeply (range 0.47–69.22): the aleatoric estimate is itself uncertain outside the data.
- Mutual-information equality: entropy decomposition terms are exact identities given the posterior; estimates are approximate.
