# model-inversion — fact sheet (batch 020)

## Scope

**This article answers:** what a model inversion attack is (using access to a trained model, its outputs or confidence scores, plus partial knowledge about a person, to infer a sensitive input attribute of that person or to reconstruct a representative input of a class); the threat model (black-box query access versus white-box download, auxiliary information such as marginal priors and error statistics); the original pharmacogenetic case study (Fredrikson et al. 2014, warfarin dosing); the confidence-exploiting attacks on decision trees and face recognition (Fredrikson, Jha & Ristenpart 2015); how inversion differs from membership inference and from attribute inference out of public data; and the defences the papers measured (differential privacy and its clinical cost, sensitive-feature placement in trees, rounding confidences). Security rule: conceptual level only, synthetic toy example, emphasis on threat models, measurement and defence.

**Neighbouring topics (catalogue IDs):**
- Published, link: `membership-inference` (was this record in training? — do not re-teach shadow models/LiRA), `differential-privacy` (definition, DP-SGD — link, do not re-teach), `privacy-engineering` (Carlini et al. verbatim training-data extraction from GPT-2 and canaries are there — distinct: inversion reconstructs inputs/attributes from the input–output relation), `ai-privacy` (attribute inference from public behaviour, Gong & Liu, Staab et al. — link), `federated-learning` (gradient leakage, Zhu et al. — link), `logistic-regression` (the toy model), `decision-trees`, `bayes-theorem` (MAP), `model-serving` (what an API returns).
- Batch-020 siblings, inline code only: `model-extraction` (sibling in this pair — extraction can be a stepping stone to inversion), `adversarial-examples`, `ai-red-teaming`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `fredrikson-pharmacogenetics-2014-scoped-020` (new) | Fredrikson, Lantz, Jha, Lin, Page, Ristenpart, "Privacy in Pharmacogenetics: An End-to-End Case Study of Personalized Warfarin Dosing", Proc. 23rd USENIX Security Symposium, 2014, pp. 17–32; open-access PDF from usenix.org. pdftotext; read the whole paper: abstract, §1 introduction (incl. Figure 1 caption and key findings), §2 background (warfarin, IWPC dataset), §3 privacy of pharmacogenetic models (§3.1 attack model, §3.2 model inversion: algorithm, derivation, application to linear regression, discussion, results on non-private regression, Figure 3 caption), §4 differentially-private mechanisms (DP definition, private histograms, functional mechanism, results, Figure 4 caption and takeaways), §5 cost of privacy (trial simulation, dosing protocol, PK/PD overview, results, Figure 8 caption), §6 related work, §7 conclusion, Appendix A PK/PD model (skimmed). Figure plot values were not readable in the text extraction; only numbers stated in the prose are used. |
| `fredrikson-model-inversion-2015-scoped-020` (new) | Fredrikson, Jha, Ristenpart, "Model Inversion Attacks that Exploit Confidence Information and Basic Countermeasures", ACM CCS 2015 (DOI 10.1145/2810103.2813677); open copy on Ristenpart's Cornell page (rist.tech.cornell.edu/papers/mi-ccs.pdf). pdftotext; read the whole paper: abstract; §1 introduction; §2 background (ML APIs, threat model); §3 the Fredrikson et al. attack (Figure 2); §4 MAP inverters for trees (black-box and white-box-with-counts estimators, §4.1 experiments incl. Figure 4 table, Figure 5 captions); §5 facial recognition models (models, dataset, MI-Face algorithm, §5.2 reconstruction attack and Mechanical Turk results, black-box numeric gradients); §6 countermeasures (§6.1 decision trees, Figure 11; §6.2 facial recognition rounding, Figure 12 caption); §7 related work; §8 conclusion. Figures 9–12 bar/curve values were not readable except where stated in prose or captions. The companion technical report (deblurring attack) was not read. |
| `tramer-stealing-models-2016-scoped-020` (new, shared with `model-extraction`) | For this topic only §4.1.4 "Model Inversion Attacks on Extracted Models" and the rounding paragraph of §7 are used (whole paper read; see model-extraction facts). |

## Key claims

1. Fredrikson et al. 2014 introduced the term model inversion for an attack in which an adversary, given a model and some demographic information about a patient, predicts the patient's genetic markers. [fredrikson-pharmacogenetics-2014-scoped-020 Abstract; §1]
2. Their motivating setting: pharmacogenetic datasets are often disclosed only to researchers, while models learned from them are made public (for example in a paper), so the question is how much the models themselves leak. [fredrikson-pharmacogenetics-2014-scoped-020 Abstract]
3. The case study is warfarin, an anticoagulant whose proper dose differs by an order of magnitude between patients; the IWPC data cover patients from 21 sites in 9 countries on 4 continents; after cleaning, the training cohort had 2644 patients and the validation cohort 853. The IWPC data are public in de-identified form and were used as a proxy for private data. [§1; §2]
4. Attack model (2014): the adversary has black-box access to a linear model f, marginal priors of each attribute, the target's stable warfarin dose, some performance information π about f, and either basic demographics or all background attributes except the target genotype (VKORC1 or CYP2C9). [§3.1]
5. The algorithm runs candidate rows that match what is known about the target forward through the model, weights each by the attribute priors and by how well the model's output coincides with the target's known response, sums out the unknown attributes, and returns the target value with the greatest weight. [§3.2 "A general algorithm"]
6. With a maximum-entropy prior (product of the published marginals), this is a maximum a posteriori (MAP) estimate that minimises the adversary's expected misclassification rate given that information; π can come from published statistics such as the regression's residual standard deviation. [§3.2 derivation; "Application to linear regression"]
7. The authors note limits: optimality holds only relative to the maximum-entropy prior; if marginals carry little information, or if the model keeps little information about an attribute (for example only one bit of it), the attack can do little better than guessing from the marginal. [§3.2 "Discussion"]
8. Results on the non-private model: the baseline of guessing the most probable genotype gives 36% accuracy for VKORC1 and 75% for CYP2C9; inversion came within 5% of the accuracy of an "ideal" multinomial logistic regression trained to predict VKORC1 and exceeded it in AUC; neither inversion nor the ideal model beat baseline accuracy for CYP2C9. [§3.2 "Results on non-private regression"]
9. The introduction summarises the non-private result as genotype predicted up to 22% better than guessing from marginals and only about 5% worse than regression models trained to predict the markers. In the DP bullet it adds that as ε increases, genotype is predicted with up to 58% accuracy (0.76 AUC), 22% better than the 36% achieved without the models and about 5% below the best non-private regression model. [§1]
10. Inversion was more accurate for patients in the training cohort than for others (VKORC1: 3% more accurate, 4% more AUC), and the difference persisted over 100 cross-validation runs (p < 0.01). [§3.2]
11. The authors stress that differential privacy guarantees protection against inferring whether a subject was in the training set and does not explicitly aim at attribute privacy, the target of model inversion. [§1 "Role of differential privacy"]
12. They tested two DP mechanisms (the functional mechanism for private linear regression and private projected histograms) at ε = 0.25, 1, 5, 20 and 100, with 100 private models per setting. [§4]
13. For DP linear regression at ε ≤ 1, inversion was no better on training than validation patients and only about 5% better than baseline for VKORC1 at ε = 1; for ε ≥ 5 a significant training-set advantage reappeared, and near ε = 20 there was little difference from non-private models. Private histograms leaked more than private regression at the same ε. [§4 key findings]
14. Simulated clinical trials (design following the CoumaGen trial, 90 simulated days, patients from the validation cohort) found that for ε ≤ 5 private dosing models significantly increased the risk of stroke, bleeding and death compared with fixed dosing (mortality up to 1.26×); benefits appeared only at ε ≥ 20, which gives little privacy. [§1; §5]
15. Their conclusion: the DP mechanisms they studied did not protect genomic privacy while keeping clinical efficacy; where privacy and utility are fundamentally at odds, restrictive access control may be the best answer. [§1 "Implications"; §7]
16. Fredrikson, Jha & Ristenpart 2015 extended model inversion to ML-as-a-service settings with attacks that exploit the confidence values APIs return with predictions, studying decision trees for lifestyle surveys and neural networks for face recognition. [fredrikson-model-inversion-2015-scoped-020 Abstract; §1]
17. Their threat model: an adversarial client that abuses API access; black-box means adaptive prediction queries only, white-box means the model description can be downloaded; in both cases the adversary gets auxiliary information such as error statistics and marginal priors, but not the training data; malicious providers and server compromise are out of scope. [§2]
18. The 2014 MAP attack must evaluate the model for every possible value of the unknown features, so it is limited to small domains (the number of queries grows linearly with the number of candidate values). [§1; §3]
19. On BigML decision trees trained on two public surveys (FiveThirtyEight steak survey, 332 rows used; a GSS subset, 16,127 rows used), the black-box MAP attack produced many false positives: the authors report about 15% on FiveThirtyEight and about 60% on GSS (its precision was 85.7% and 38.8%, so roughly that share of its "yes" guesses were wrong); the introduction gives the GSS example of wrongly concluding almost 60% of the time that a training-set member watched X-rated films. [§4.1; Figure 4]
20. A white-box estimator that also used the count of training instances on each tree path had 100% precision (no false positives) on both datasets, but low recall (21.1% and 0.7%), which the authors attribute to the skewed prior (about 80% "No"). [§4.1; Figure 4]
21. People whose answers were in the training data were at much higher risk: on FiveThirtyEight, white-box inversion gave on average 593× better precision and 371× better recall for them. [§4 summary]
22. The black-box tree attack needed only 4 queries per target for FiveThirtyEight (two unknown binary features) and 2 for GSS. [§4.1 "Performance"]
23. For face recognition they cast inversion as optimisation: find an input that maximises the model's confidence for a target name, using gradient descent. On the AT&T faces data (40 people, 400 images), Mechanical Turk workers matched softmax reconstructions to the right person with 75% overall accuracy and up to 87% identification; skilled workers reached close to 95%. Reconstructions from the MLP and autoencoder models were worse but still beat random guessing. [§1; §5.2]
24. Black-box face inversion with numerical gradients worked for the softmax model but needed on the order of 2d queries per gradient step; the authors estimated 50–80 days for one MLP or autoencoder attack. [§5.2]
25. Countermeasures (2015): training a tree with the sensitive feature at the top level gave the best classification accuracy while inversion was only 1% better than baseline (FiveThirtyEight). Rounding the softmax model's confidence scores defeated black-box face reconstruction: at r = 0.05 the image was not recognisable, at r = 0.1 the attack produced no image. [§6.1; §6.2; Figures 11–12 captions]
26. The authors call these preliminary countermeasures and say they have not evaluated whether attacks can adapt to them. [§1 "Countermeasures"; §8]
27. They note that existing privacy notions were not designed to resist inversion, and that high inversion accuracy might itself reveal training-set membership. [§7]
28. Tramèr et al. 2016 showed extraction can be a stepping stone: extracting the 2015 softmax face model (412,160 unknowns) with 41,216 queries and then running the white-box inversion recovered all 40 faces with about 20× fewer online queries than 40 black-box inversions (about 20,600 queries each, around 800,000 total). [tramer-stealing-models-2016-scoped-020 §4.1.4]
29. Tramèr et al. list rounding confidences, citing Fredrikson et al., among countermeasures. [tramer §7]

## Equations

MAP inversion with an error model (2014, written in our notation for one binary sensitive attribute $s$ and a classifier that outputs a probability):

$$\hat s=\arg\max_{v\in\{0,1\}}\;\pi\big(y\mid f(v,x)\big)\,p(v)$$

$f(v,x)$ is the model's output when the sensitive input is set to $v$ and the other inputs to the target's known values $x$; $\pi(y\mid f)$ is the probability of the target's known outcome $y$ given that output (for a binary classifier: $f$ if $y=1$, $1-f$ if $y=0$); $p(v)$ is the published marginal prior of $s=v$.

Feasible set when the attacker sees the model's (rounded) score $c$ for the target:

$$\hat X_r=\big\{v:\operatorname{round}_r f(v,x)=\operatorname{round}_r c\big\}$$

$\operatorname{round}_r$ rounds to $r$ decimals. If exactly one candidate is consistent, it is the answer; if several are, the attacker falls back on the prior.

Advantage over the baseline guess:

$$\mathrm{Adv}=\mathrm{Acc}_{\text{attack}}-\max_v p(v)$$

## Worked example (example.py, seed 2014, numpy only, synthetic)

Synthetic people: binary sensitive attribute s (about 30% have it), three normal features x (x1 shifted by 0.5 when s=1), binary outcome y with log-odds −1 + effect·s + 0.8 x1 − 0.6 x2 + 0.5 x3. A logistic regression with inputs (s, x) is trained on 4000 people and "released". Targets are 4000 other people. Two worlds: effect 2.0 (s matters a lot) and 0.3 (s matters little).

Attack 1 (attacker knows x and the true outcome y; MAP as in the first equation, prior from training share):
- effect 2.0: learned weight on s 1.84; share of targets with s=1 0.313; baseline (always s=0) accuracy 0.687; inversion with full confidences 0.702 (finds 0.190 of s=1 people); confidences rounded to 1 decimal 0.698 (finds 0.200); ideal model trained to predict s from (x, y) 0.723 (finds 0.320).
- effect 0.3: learned weight 0.22; baseline 0.699; inversion 0.699 (finds 0.000); 1 decimal 0.698; ideal 0.711 (finds 0.142).

Attack 2 (attacker knows x and sees the score the model gave the target; feasible-set rule, ties fall back to s=0):
- effect 2.0: full precision, 2 decimals and 1 decimal all accuracy 1.000 (tie rate 0.000); label only (score above 0.5?) 0.875, finds 0.600, ties 0.371.
- effect 0.3: full precision 1.000 (ties 0.000); 2 decimals 1.000, finds 0.999, ties 0.006; 1 decimal 0.824, finds 0.417, ties 0.593; label only 0.720, finds 0.070, ties 0.934.

Lessons: knowing only the outcome gives a small edge close to a purpose-trained predictor (as in the 2014 paper's comparison with an "ideal" model); an exact score reveals even a weak input exactly; coarsening helps only when the rounding step is larger than the attribute's effect on the score, so rounding to 1 decimal did nothing in the strong world. Design note: the first draft had only the strong world plus a member/non-member comparison; after seeing that rounding had no effect there, the weak world was added and the member comparison (whose baseline differed between sets) was dropped. The article must say this.

## Exercises (with answers)

1. Understanding. Distinguish model inversion, membership inference and attribute inference from public data. Answer: inversion uses the model's input–output relation plus partial knowledge of a person to infer that person's sensitive input (or reconstruct a class representative); membership inference asks whether a record was in training; attribute inference from public data (ai-privacy article) predicts private traits from a person's public behaviour with a model trained for that purpose. Inversion can work on people outside the training set (it exploits population correlations captured by the model), but Fredrikson et al. found it works better on training members.
2. Hand calculation. Prior p(s=1)=0.3. The model gives f(1,x)=0.8 and f(0,x)=0.4; the target's outcome is y=1. Which value does MAP pick? Then f(1,x)=0.9, f(0,x)=0.3. Answer: 0.8·0.3=0.24 vs 0.4·0.7=0.28 → s=0. With y=0: 0.2·0.3=0.06 vs 0.6·0.7=0.42 → s=0, so with these outputs the attack never says s=1 (explains low "share found"). Second case, y=1: 0.27 vs 0.21 → s=1.
3. Boundary/counterexample. "Rounding scores to one decimal stops inversion." Answer: false in general. In the toy's strong world f(0,x) and f(1,x) usually fall in different 0.1 bins (e.g., 0.31 vs 0.73 → 0.3 vs 0.7), so accuracy stays 1.000; rounding helped only in the weak world (0.824, ties 0.593). The 2015 rounding result was for gradient-based face reconstruction, and the authors did not test adaptive attacks.
4. Evidence judgment. Does the 2014 paper show DP is useless for medical models? Answer: no. It shows that for the two mechanisms it tested on warfarin dosing, ε values that stopped inversion (≤1) made simulated outcomes worse than fixed dosing, while ε values with clinical benefit (≥20) gave little privacy. The authors say future mechanisms might strike the balance and suggest in-situ evaluation; where the trade-off cannot be balanced, access control.
5. Transfer/method choice. A hospital wants to publish a risk score API whose inputs include a genetic marker. What should it measure and choose? Answer: run an inversion audit (accuracy and precision versus marginal baseline and versus an ideal predictor, members vs non-members); return labels or coarse scores if the use case allows, with the rounding step judged against the marker's effect on the score; limit who can query (access control); if training with DP, evaluate the clinical cost at the chosen ε, as the 2014 paper did; do not release white-box details such as per-path training counts.

## Chinese terminology

model inversion 模型反演; model inversion attack 模型反演攻击; sensitive attribute 敏感属性; attribute inference 属性推断; membership inference 成员推断; confidence score 置信度 / 置信分数; black-box 黑盒; white-box 白盒; marginal prior 边缘先验 (marginal distribution 边缘分布); maximum a posteriori (MAP) 最大后验估计; maximum-entropy prior 最大熵先验; feasible set 可行集; error model 误差模型; baseline 基线; precision 精确率; recall 召回率; differential privacy 差分隐私; privacy budget ε 隐私预算; functional mechanism 函数机制; private projected histograms 私有投影直方图; pharmacogenetics 药物遗传学; genotype 基因型; warfarin 华法林; anticoagulant 抗凝药; simulated clinical trial 模拟临床试验; relative risk 相对风险; decision tree 决策树; facial recognition 人脸识别; reconstruction 重建; rounding 舍入; access control 访问控制; ML-as-a-service 机器学习即服务; logistic regression 逻辑回归; log-odds 对数几率.

## Pitfalls for the writer

- The 2014 paper's §3.1 says black-box access; the 2015 paper describes that attack as given white-box access but notes it is in fact black-box. Say "query access suffices" and avoid contradicting either.
- "22% better" and "5% worse" in 2014 are percentage-point style differences stated by the authors; report as stated ("up to 58% accuracy versus 36% from guessing").
- Do not claim inversion recovers training images exactly: the 2015 faces are recognisable reconstructions of a class (a person), judged by crowd workers.
- Rounding results: r=0.05 not recognisable, r=0.1 no image, for the softmax model in black-box reconstruction only; authors call countermeasures preliminary.
- DP: report the 2014 results as the paper states for its two mechanisms and its ε grid; do not generalise to all DP or modern DP-SGD.
- Mechanical Turk percentages are worker-matching accuracies, not attack accuracies on a fixed test.
- Our toy numbers are synthetic and seed-dependent; the strong world's small attack-1 gain is not a measure of real risk.
- Security: no instructions against real services; the 2015 face pipeline details (parameters) stay out.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 14: the 1.26x figure in §1 is the relative risk of "fatalities or other negative outcomes" versus fixed dosing, not mortality alone. In §5 the increase for ε ≤ 5 was statistically significant for both mechanisms and all risk types except bleeding with private histograms at ε > 1.
- Claim 9: the intro's DP bullet speaks of "genotype" at up to 58% accuracy (0.76 AUC); the 36% baseline it compares with is the VKORC1 baseline. The intro gives the training-cohort advantage as 4% accuracy, while §3.2 gives 3% accuracy and 4% AUC for VKORC1; the article uses the §3.2 numbers.
- Claim 13: at ε ≤ 1 the no-training-advantage result for DP linear regression holds for VKORC1 in accuracy and AUC, and for CYP2C9 only in AUC.
- Claim 23: the 75% figure is overall correctness, which includes correct "not present" answers when the target was not among the five images; 87% is the identification rate when the target was shown. MLP reconstructions are described as faint outlines, DAE reconstructions as blurry.
- Claim 25: the rounding result is for the softmax model only, as the pitfalls section already says; the 2015 authors called only their own countermeasures preliminary (the 2014 DP mechanisms are not so described).
