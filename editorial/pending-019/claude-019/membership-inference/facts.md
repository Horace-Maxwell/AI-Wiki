# membership-inference — fact sheet (batch 019)

## Scope

**This article answers:** what a membership inference attack (MIA) is — deciding from a trained model whether a given record was in its training set — and why it matters as a measurement of privacy risk; the security game and membership advantage; shadow models and attack models (Shokri et al. 2017); the link to overfitting, and why overfitting is sufficient but not necessary (Yeom et al. 2018); why average accuracy and AUC mislead and TPR at low FPR is the right summary, and the per-example likelihood-ratio attack LiRA (Carlini et al. 2022); membership inference as an empirical audit of differential privacy (Jagielski, Ullman and Oprea 2020); and defences (regularization, output coarsening, DP). Framing: an auditing and measurement tool, at the conceptual level of the papers; no recipes against deployed systems.

**Neighbouring topics (catalogue IDs):**
- Published, link: `privacy-engineering` (k-anonymity, re-identification, Carlini extraction, canary exposure — do not repeat), `roc-auc` (ROC curves, AUC, partial AUC — link for TPR/FPR), `confusion-matrix`, `overfitting`, `regularization`, `generalization`, `logistic-regression`, `hypothesis-testing`, `likelihood`, `benchmark-contamination` (already has a relation to membership-inference), `generative-memorization`, `federated-learning`, `bootstrap`.
- Batch-019 siblings, inline code only: `differential-privacy`, `ai-privacy`. Catalogue but unpublished: `model-inversion`, `data-poisoning` (inline code if mentioned).

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `shokri-membership-inference-2017-scoped-019` (new) | R. Shokri, M. Stronati, C. Song, V. Shmatikov, "Membership Inference Attacks Against Machine Learning Models", arXiv:1610.05820v2 (31 Mar 2017); arXiv comment: in the proceedings of the IEEE Symposium on Security and Privacy, 2017. pdftotext. Read: abstract; §I; §II; §III (A population inference, B training-set inference); §IV; §V (A–D: overview, shadow models, generating shadow data incl. Algorithm 1, training the attack model; Figs. 1–3); §VI-C experimental setup; §VI-D opening (balanced sets, precision/recall); §VI-E opening; §VI-G; §VII; §VIII (A mitigation strategies, B evaluation, and the DP paragraph); §IX (model inversion and DP paragraphs); §X opening. Not read: §VI-A–B dataset/model details beyond skims, figures' numeric values, Table I–III numbers. |
| `yeom-overfitting-privacy-2018-scoped-019` (new) | S. Yeom, I. Giacomelli, M. Fredrikson, S. Jha, "Privacy Risk in Machine Learning: Analyzing the Connection to Overfitting", arXiv:1709.01604v5 (4 May 2018); footnote: unabridged version of the CSF 2018 paper. pdftotext. Read: abstract; §1; §2 (2.1–2.2, Defs. 1–3); §3 in full (Exp. 1, Def. 4, Eq. 2, Theorem 1, Adversaries 1–2, Theorems 2–3, §3.3, §3.4 with Theorem 4, Algorithm 1, Adversary 3); §6.2 CNN paragraphs and Table 1 comparison with Shokri; §6.4 colluding results and Fig. 4 caption; §7 related-work paragraphs on Shokri and DP–generalization. Not read: §4–5 attribute inference, §6.1, §6.3, appendices. |
| `carlini-lira-2022-scoped-019` (new) | N. Carlini, S. Chien, M. Nasr, S. Song, A. Terzis, F. Tramèr, "Membership Inference Attacks From First Principles", arXiv:2112.03570v2 (12 Apr 2022). pdftotext. Read: abstract; §I; §II (A, B); §III (A definitions incl. Def. 1, LOSS attack, Def. 2; B evaluation: balanced accuracy critique, ROC, AUC critique, TPR at low FPR); §IV (A hypothesis testing, B per-example hardness, C parametric LiRA, Algorithm 1, offline variant); §V opening, §V-A, §V-B, §V-C opening, §V-D; §VI opening (Table II summary); §VII-A opening; §VIII; Appendix A "Attacking DP-SGD" (text and Fig. 14/Table IV captions). Not read: §VI-A–E details, Appendices B–E. No venue is stated in the PDF or arXiv record read; the article cites it as an arXiv paper. |
| `jagielski-auditing-dpsgd-2020-scoped-019` (new) | M. Jagielski, J. Ullman, A. Oprea, "Auditing Differentially Private Machine Learning: How Private is Private SGD?", arXiv:2006.07709v1 (13 Jun 2020). pdftotext. Read: abstract; §1 (incl. auditing DP-SGD, novel poisoning, role of auditing, related work); §2 (Def. 2.1, Lemma 1 group privacy, DP-SGD Algorithm 1, §2.2 statistical measurement with Algorithm 2, Theorem 2 and the 500-trial example); §3 opening, §3.1, §3.2 (ClipBKD); the experiment-setup opening of §4; §5 conclusion. Not read: §4 results figures in detail, appendices. No venue claimed. |

Not read (not cited): Homer et al. 2008 (named in Shokri/Jagielski); Long et al., Watson et al., Sablayrolles et al. (named in Carlini's Fig. 1); Feldman & Zhang; label-only attacks; any MIA library documentation; Dwork & Roth (cited in the sibling `differential-privacy`, not here).

Obsidian notes: none consulted.

## Key claims

1. Membership inference: given a model and a record, determine whether the record was used to train the model; Shokri et al. study the black-box setting (query access to outputs only). [shokri §I]
2. They turn membership inference into a classification problem: an attack model learns to tell the target's outputs on training inputs from its outputs on unseen inputs. [shokri §I, §V-A]
3. Shadow training: the attacker trains several shadow models that imitate the target, on data whose membership the attacker knows, labels their outputs "in" or "out", and trains the attack model on those; one attack model per class, taking the true label and the prediction vector. [shokri §V-A, §V-B, §V-D, Figs. 1–3]
4. Shadow training data can come from statistics about the population, from a noisy version of similar data, or be synthesized by querying the target (hill-climbing for high-confidence records). [shokri §V-C]
5. Evaluation used equal numbers of members and non-members, so the baseline accuracy is 0.5, and reported precision and recall. [shokri §VI-D]
6. Against models trained by Google's and Amazon's ML services on 10,000-record retail purchase datasets, median attack accuracy was 94% and 74%; with fully synthetic shadow data, 90% against Google-trained models; over 70% on a Texas hospital-discharge dataset. [shokri §I]
7. More overfitted models leak more, but only within a model type; overfitting is not the only factor — model structure and type also matter. [shokri §VI-G] Success relates to generalizability and the diversity of training data. [shokri §VII]
8. Membership of a record is distinct from what a model reveals about the whole population; a model that captures true population correlations does not breach the privacy of its training members specifically. [shokri §III-A–B]
9. Mitigations tested: restricting outputs to the top k classes, coarsening probabilities, raising softmax temperature, L2 regularization. The attack was robust; even returning only the top label did not fully prevent it; regularization helped and is useful but must not hurt test accuracy. [shokri §VIII-A–B]
10. DP training limits membership inference by construction; the obstacle is reduced accuracy at small ε. The attacks can serve as a metric for leakage. [shokri §VIII, §IX]
11. Yeom et al.'s membership experiment: sample a training set S, flip a fair coin b, draw the challenge from S or from the distribution, the adversary guesses; membership advantage is 2·Pr[correct] − 1, equal to the difference between true- and false-positive rates. [yeom §3, Exp. 1, Def. 4, Eq. 2]
12. If training is ε-DP, any adversary's membership advantage is at most e^ε − 1. [yeom Theorem 1]
13. A simple adversary that guesses "non-member" with probability loss/B (bounded loss B) has advantage equal to the generalization error divided by B; with 0–1 loss, advantage equals generalization error. [yeom Adversary 1, Theorem 2]
14. For CNNs, a threshold adversary that compares a record's loss with the average training loss needs one query and only the average training loss; it matched Shokri et al.'s recall with slightly lower precision while needing far less computation and background knowledge. [yeom §6.2, Table 1]
15. Overfitting is sufficient but not necessary: a subverted (colluding) training algorithm can leak exact membership from a model that generalizes well; in their CNN experiments advantage reached at least 0.9 (0.98 on CIFAR-100) for large networks, with accuracy only 0.014, 0.047 and 0.031 lower on MNIST, CIFAR-10 and CIFAR-100. [yeom §3.4, Theorem 4, §6.4, Fig. 4]
16. Carlini et al.: prior attacks were evaluated with average-case metrics (balanced accuracy, AUC); they argue attacks should report TPR at low FPR (e.g. ≤ 0.1%). [carlini abstract, §I]
17. Fig. 1: Yeom et al.'s attack has 59.5% accuracy but fails at low FPR; Long et al.'s has 53.5% accuracy but does better at low FPR; on a CIFAR-10 model with 92% test accuracy. [carlini §I, Fig. 1]
18. Balanced accuracy is symmetric (equal cost for false positives and false negatives) and average-case: an attack that perfectly identifies 0.1% of users and guesses on the rest has about the same accuracy as one that is right 50.05% of the time on everyone. [carlini §III-B] That perfect-on-0.1% attack has AUC about 51%. [carlini §III-B]
19. LOSS attack on their CIFAR-10 ResNet (92% test accuracy, 25,000 training examples, 8% train–test gap): balanced accuracy 60%, but on the 1% lowest-loss samples it is right only 48% of the time; TPR 0% at 0.1% FPR; no better than chance at any FPR below 20%. [carlini §III-A–B, Fig. 2]
20. They prefer TPR/FPR to precision/recall because TPR/FPR does not depend on the (often unknown) share of members. [carlini §III-B]
21. LiRA casts membership inference as a hypothesis test between models trained with and without the target example; by the Neyman–Pearson lemma the likelihood-ratio test is best at a fixed FPR; they approximate it using the distribution of the target's confidence under IN and OUT shadow models, each fitted as a Gaussian after logit scaling φ(p) = log(p/(1 − p)). [carlini §IV-A, §IV-C, Algorithm 1]
22. Examples differ in hardness: some are outliers that strongly affect the model; a single global loss threshold cannot account for this, per-example distributions can. [carlini §IV-B]
23. Online LiRA trains IN and OUT shadow models; the offline variant uses only OUT models and a one-sided test; offline TPR at 0.1% FPR was at most 20% lower than online with the same number of shadow models. [carlini §IV-C, §V-B]
24. LiRA is 10× more powerful at low FPR than prior attacks and also dominates them on aggregate metrics. [carlini abstract] TPR ranged from 0.1% to 10% at 0.001% FPR across CIFAR-10, CIFAR-100, ImageNet and WikiText. [carlini §V-A]
25. In Carlini's main experiments, shadow and target training sets may partially overlap (a strong assumption); they report the attack works as well with disjoint data. [carlini §V-A]
26. Overfit models are more vulnerable on average, but models with identical train–test gaps differed 100× in vulnerability; more accurate models were more vulnerable. [carlini §V-D]
27. Membership inference attacks are used to measure privacy of trained models by researchers and practitioners; such metrics should use strong attacks at low FPR — "privacy … of the most vulnerable". [carlini §VIII]
28. DP gives an upper bound on the success of any membership attack; recent works use membership attacks to audit DP-SGD bounds. In their CIFAR-10 experiments, clipping alone reduced attack performance significantly, and very small noise brought it to chance while giving very large provable bounds. [carlini App. A]
29. Jagielski et al.: to audit an algorithm A, build datasets D0, D1 differing in k rows and a test; if A were ε-DP, the test's accuracy would be at most e^(εk)/(1 + e^(εk)), so the measured accuracy gives a lower bound on ε. [jagielski §1]
30. Their Algorithm 2 estimates p0 = Pr[A(D0) ∈ O] and p1 = Pr[A(D1) ∈ O] by Monte Carlo with Clopper–Pearson intervals and returns ε_LB = ln(p̂0/p̂1)/k; with 500 trials and α = 0.01 the best possible is 4.54. [jagielski §2.2, Algorithm 2, Theorem 2]
31. Existing membership inference and poisoning attacks performed poorly against DP-SGD and even against SGD with clipping alone, although clipping gives no formal guarantee; their clipping-aware poisoning attack gave lower bounds about 10× better than previous methods and within about 10× of the analytic upper bound. [jagielski §1, §3.2]
32. They stress that empirical auditing cannot definitively measure privacy, since future attacks are unknown; it complements analysis, like cryptanalysis. [jagielski §1]

## Equations

$$\mathrm{Adv}=\mathrm{TPR}-\mathrm{FPR}\le e^{\varepsilon}-1$$
(Yeom Def. 4/Eq. 2 written as TPR − FPR with "member" as the positive class; the bound is Yeom Theorem 1 for ε-DP training.)

$$\Lambda=\frac{\mathcal N\big(\phi_{\text{obs}};\,\mu_{\text{in}},\sigma_{\text{in}}^2\big)}{\mathcal N\big(\phi_{\text{obs}};\,\mu_{\text{out}},\sigma_{\text{out}}^2\big)},\qquad \phi(p)=\log\frac{p}{1-p}$$
(Carlini Algorithm 1: φ_obs is the logit-scaled confidence of the target model in the true label; μ, σ² are fitted from IN and OUT shadow models.)

$$\mathrm{TPR}\le e^{\varepsilon}\,\mathrm{FPR}+\delta$$
(Following Jagielski §2.2: "attack says member" is an output set; the DP definition bounds its probability on neighbouring datasets. The article presents this as the DP definition applied to the attack's decision.)

## Worked example (example.py, numpy 1.26.4, about 2 s)

All synthetic. Logistic regression on 50 Gaussian features (10 informative, true weight norm 3). For each setting a pool of 2n records; 65 models each trained on a random half; each model in turn is the target and the other 64 are shadow models (online LiRA, leave-one-out, per-example means and variances; about 32 IN and 32 OUT per record). Scores pooled over 65 targets (e.g. n = 100: 6,500 members and 6,500 non-members). Shadow and target sets overlap (as in Carlini's main setting).

Printed numbers:
- n = 100 (Newton training, L2 1e-3): train 1.000, test 0.735; LOSS AUC 0.600, TPR@0.1% 0.05%, TPR@1% 1.23%; LiRA AUC 0.737, TPR@0.1% 2.82%, TPR@1% 9.60%.
- n = 400: train 0.873, test 0.802; LOSS 0.524 / 0.12% / 1.00%; LiRA 0.592 / 0.22% / 2.63%.
- n = 1600: train 0.860, test 0.840; LOSS 0.509 / 0.09% / 1.09%; LiRA 0.535 / 0.18% / 1.33%.
- Yeom-style rule (member if loss below the target's average training loss): advantage 0.138 / 0.044 / 0.018; train–test accuracy gap 0.265 / 0.072 / 0.020.
- n = 100: atypical records (label disagrees with the true rule) are 0.69 of LiRA hits at 1% FPR versus 0.12 of the pool.
- DP-SGD at n = 100 (q = 0.1, 300 steps, C = 1, lr 1.0, δ = 1e-5):
  - σ = 0 (clipping only): train 0.975, test 0.750; LOSS 0.621 / 0.06% / 1.05%; LiRA 0.729 / 1.17% / 6.98%; accountant ε = inf; implied ε ≥ 0.97.
  - σ = 0.5: 0.949 / 0.722; LOSS 0.609 / 0.08% / 1.32%; LiRA 0.674 / 0.49% / 3.71%; ε ≤ 140.3; implied ≥ 0.66.
  - σ = 1: 0.883 / 0.685; LOSS 0.595 / 0.14% / 1.25%; LiRA 0.623 / 0.11% / 2.03%; ε ≤ 15.3; implied ≥ 0.35.
  - σ = 2: 0.767 / 0.628; LOSS 0.575 / 0.00% / 1.22%; LiRA 0.570 / 0.12% / 0.85%; ε ≤ 5.2; implied ≥ 0.00.
- "Implied ε" = ln(TPR/FPR)/2 at FPR 1%, a point estimate without confidence interval; halved because IN and OUT training sets differ by swapping one record (two add/remove steps; group privacy). Design change after seeing results, to disclose: the first run printed ln(TPR/FPR) without halving (1.94, 1.31, 0.71, 0.00), which overstated the bound for add/remove ε.

## Exercises (with answers)

1. (Understanding) An attack has 60% balanced accuracy and AUC 0.60, but TPR 0.05% at FPR 0.1%. Is the model leaking membership? — Answer: On average the attack beats chance, mostly by recognizing confident non-members (high loss). At low FPR it is no better than chance (0.05% vs 0.1%), so it cannot confidently pick out any member. Carlini et al.'s point: privacy is about the most exposed records; report the low-FPR end of a log-scale ROC curve.
2. (Hand calculation) Training is ε-DP with ε = 0.1. Bound the membership advantage (Yeom Thm 1). If an attack's FPR is 1%, what TPR is possible at most (δ = 0)? Repeat for ε = 2. — Answer: e^0.1 − 1 ≈ 0.105. TPR ≤ e^0.1 × 0.01 ≈ 0.0111. For ε = 2: advantage bound e² − 1 ≈ 6.39 (vacuous, > 1); TPR ≤ e² × 0.01 ≈ 0.074.
3. (Boundary) A model with almost no train–test gap is declared "safe from membership inference". Counterexample? — Answer: Yeom et al. build a colluding training algorithm whose models generalize well but leak membership with advantage ≥ 0.9 on large CNNs; Carlini et al. find models with identical gaps differing 100× in vulnerability; per-example outliers can be exposed even when average gap is small (toy: atypical records are 69% of LiRA hits at 1% FPR vs 12% of the pool).
4. (Transfer / method choice) You must report the privacy risk of a model trained on patient records before release. What do you measure? — Answer: Strong per-example attack (LiRA-style shadow models matching the training recipe), ROC on log scale, TPR at 0.1% and 1% FPR, not just accuracy/AUC; check which records are exposed (outliers, rare groups); compare to a model trained with DP-SGD and report the accountant's ε alongside an audit lower bound. An audit can show leakage but cannot prove its absence (Jagielski et al.).
5. (Evidence judgment) Toy n = 1600: LiRA TPR@1% = 1.33%. Is the model private? — Answer: It is close to chance (1%) for this attack on this synthetic data; the implied lower bound on ε is small. That is evidence of low measured risk, not a guarantee: stronger attacks, other records, or a different threat model may do better. Only DP gives an upper bound.

## Chinese terminology

| English | 中文 |
|---|---|
| membership inference attack | 成员推断攻击 |
| member / non-member | 成员 / 非成员 |
| target model | 目标模型 |
| shadow model | 影子模型 |
| attack model | 攻击模型 |
| membership advantage | 成员优势 |
| true positive rate (TPR) | 真阳性率（TPR） |
| false positive rate (FPR) | 假阳性率（FPR） |
| balanced accuracy | 平衡准确率 |
| likelihood ratio test | 似然比检验 |
| logit scaling | logit 变换 |
| per-example hardness | 逐样本难度 |
| online / offline attack | 在线 / 离线攻击 |
| generalization gap | 泛化差距 |
| privacy audit | 隐私审计 |
| lower bound on ε | ε 的下界 |
| data poisoning | 数据投毒 |
| machine learning as a service | 机器学习即服务 |
| outlier | 离群样本 |

## Pitfalls for the writer

- Frame MIA as measurement/auditing; no step-by-step attack on real services. Shokri's commercial results are historical (2017) as the paper reports.
- Carlini: do not claim a venue; cite arXiv v2.
- Yeom's "advantage = generalization error" holds for Adversary 1 with 0–1 loss (randomized); the toy uses the threshold variant against average training loss (§6.2) — ratios differ.
- Do not say DP "prevents" MIA; it bounds TPR by e^ε FPR + δ; for large ε the bound is vacuous (e.g. ε = 15.3 in the toy).
- Implied ε in the toy is a point estimate, halved for swap neighbours, not a Clopper–Pearson bound; Jagielski's procedure uses confidence intervals.
- σ = 0 in the toy is clipping only, which has no formal guarantee (Jagielski §1, §3.2).
- Shadow and target overlap in the toy; disclose.
- Do not repeat privacy-engineering's extraction and canary material; link it.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 15 and exercise 3: Yeom et al.'s Theorem 4 shows that an ARO-stable (well-generalizing) learning rule can be modified into a colluding rule whose stability rate stays close to the original's while a colluding adversary reaches near-maximal advantage. In the §6.4 CNN experiment, the Fig. 4 caption reports train–test gaps of up to 0.52 (CIFAR-10) and 0.82 (CIFAR-100), so the tested models did not all "generalize well"; the experiment shows high advantage regardless of generalization, with accuracy only 0.014 to 0.047 lower than the unmodified models. The article now states it this way.
- Carlini et al.'s Definition 1 is inspired by Yeom et al.'s game but differs: the non-member is a fresh point not in the training set, whereas Yeom et al. draw the challenge from the distribution. The article now calls it a closely related game.
- Shokri et al. call theirs the first membership inference attack against machine learning models in §X (Conclusions); the article now cites §I and §X and attributes the "first" claim to the authors.
- The halving of ln(TPR/FPR) is tied to the accountant's add-or-remove adjacency (as in Abadi et al.); Jagielski et al.'s own Definition 2.1 uses replacement and divides by the distance k in Algorithm 2. The article now says why the halving matches the accountant.
- "The true ε lies somewhere in between" was replaced: with point estimates and no confidence intervals, only the accountant's figure is a guaranteed bound.
