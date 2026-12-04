# adversarial-examples — fact sheet (batch 020)

## Scope

Small, deliberately chosen input perturbations that change a model's output: the discovery (Szegedy et al.), the linearity explanation and FGSM (Goodfellow et al.), threat models (goals, knowledge, capabilities; white-box and black-box; ℓp balls), iterative attacks (PGD as an attack only), transferability, and how attack evaluations go wrong (gradient masking, obfuscated gradients, sanity checks). Taken at the general and theoretical level; physical-world attacks only as Carlini et al. mention them.

Neighbours (do not repeat, link): `vision-robustness` (published; already implements a complete image classifier with corruptions, calibration and a white-box FGSM/PGD candidate pool; this article does not redo that, it explains why adversarial examples exist and how evaluations fail), `stress-testing` (published; contrasts adversarial attacks with contrast sets), `out-of-distribution`, `cybersecurity-ai` (published; mentions evasion and poisoning and already writes "See also `adversarial-examples`"), `logistic-regression`, `multilayer-perceptron`, `gradient-descent`, `backpropagation`. Unpublished batch-020 siblings: `adversarial-training` (training defences, min–max, certification, benchmarks, trade-off: owned there), `data-poisoning`, `backdoor-attacks`, `prompt-injection`, `jailbreak-evaluation`, `ai-red-teaming`, `model-extraction`.

## Kind and level

concept; intermediate.

## Sources actually read (2026-12-04, all fetched with curl from arxiv.org, read as pdftotext or HTML-to-text output in the scratch folder)

- `szegedy-intriguing-2014-scoped-020`: arXiv:1312.6199v4 (19 Feb 2014), 10-page PDF. Read in full: abstract, §§1–5 (units of φ(x); blind spots; §4.1 formal description; §4.2 experiments with Tables 1–4 and Figs. 5–7 captions; §4.3 spectral analysis with Table 5; §5 discussion). Figures seen only through captions. No venue printed in the PDF; cited as an arXiv paper.
- `vision-robust-fgsm` (reused existing row, byte-identical; its note records an earlier narrower reading by another article): arXiv HTML 1412.6572v3 (20 Mar 2015). For this topic read §§1–10 in full (abstract, introduction, related work, §3 linear explanation, §4 FGSM and results, §5 logistic regression, §6 adversarial training of deep networks, §7 model capacity and RBF, §8 why examples generalize, §9 alternative hypotheses, §10 summary). Not read: Appendix A (rubbish class examples). Figures through captions only.
- `vision-robust-pgd` (reused existing row, byte-identical): arXiv HTML 1706.06083v4 (04 Sep 2019). For this topic used §2.1 (FGSM as one-step inner maximisation; PGD update) and §3.1 (random restarts, concentrated local maxima). Read §§1–7 in full for the sibling `adversarial-training`; appendices not read.
- `carlini-evaluating-robustness-2019-scoped-020`: arXiv:1902.06705v2 (20 Feb 2019; "Last Update: 18 February, 2019"), 24-page PDF. Read pp. 1–19: abstract, §§1–6 (principles, threat models, checklist §3, recommendations §4.1–4.14, analysis §5.1–5.7, conclusion, footnotes). Not read: references (spot-checked only).
- `athalye-obfuscated-gradients-2018-scoped-020`: arXiv:1802.00420v4 (31 Jul 2018), 12-page PDF, footer "Proceedings of the 35th International Conference on Machine Learning, Stockholm, Sweden, PMLR 80, 2018". Read: abstract, §1, §2 (preliminaries incl. threat models and attack methods), §3 (three types; §3.1 characteristic behaviours), §4 (BPDA, EOT, reparameterisation), §5 opening, Table 1, §5.1 (adversarial training, cascade), §5.2.1 thermometer encoding, §5.2.2 input transformations, opening of §5.2.3, §6 (6.1–6.3), §7. Not read: rest of §5.2.3 and §§5.3–5.4 details, appendices.

## Key claims

1. Szegedy et al. (arXiv 2013/2014) reported that applying an imperceptible, non-random perturbation found by maximising prediction error can change a state-of-the-art network's prediction; they named such inputs "adversarial examples". [szegedy §1, abstract]
2. Szegedy et al. found adversarial examples by approximating the smallest ℓ2 change r with f(x+r)=l and x+r in [0,1]^m, using box-constrained L-BFGS with a line search on a penalty constant c. [szegedy §4.1]
3. For every network studied (MNIST models, QuocNet, AlexNet) and every sample, they report always finding very close, visually hard-to-distinguish adversarial examples; AlexNet examples had average distortion 0.006508 over 64 randomly chosen examples. [szegedy §4.2 item 1, Fig. 5 caption]
4. The same examples were often misclassified by networks with different hyperparameters (cross-model) and by networks trained on a disjoint half of MNIST (cross-training-set): e.g. examples made for a 100-100-10 net trained on P1 caused 26.2% error on a 123-456-10 net (also P1) and 5.9% on a 100-100-10 net trained on P2; amplified to stddev 0.1 the rates were 98% and 43%, against 2.6–2.8% for Gaussian noise of stddev 0.1. [szegedy §4.2, Tables 3–4]
5. On MNIST, images distorted by Gaussian noise of stddev 1 were still classified correctly about half the time (51%), while the minimal adversarial examples (stddev ≈0.06) were never classified correctly by the model they were made for. [szegedy Fig. 7 caption]
6. Szegedy et al. bounded per-layer instability with operator norms (upper Lipschitz constants); they note that large bounds do not imply adversarial examples exist, but small bounds guarantee none can appear. [szegedy §4.3]
7. Their tentative explanation: adversarial negatives may have very low probability yet be dense, like rational numbers, so they sit near virtually every test case; they say the issue needs future research. [szegedy §5]
8. Goodfellow, Shlens and Szegedy (2015) argued instead that the primary cause is the models' linear nature: for a weight vector w with n dimensions and average element magnitude m, a perturbation η = ε·sign(w) with ‖η‖∞ ≤ ε raises the activation by εmn, which grows with dimension while ε does not. [fgsm §3]
9. They motivate the ℓ∞ budget by feature precision: 8-bit images discard information below 1/255 of the range, so a classifier should not respond differently to changes smaller than that. [fgsm §3]
10. Linearising the cost gives the fast gradient sign method, η = ε·sign(∇x J(θ,x,y)); for logistic regression it is exact, not an approximation. [fgsm §4, §5, Fig. 2 caption]
11. With ε = 0.25 FGSM gave a shallow softmax classifier 99.9% error (average confidence 79.3%) on MNIST and a maxout network 89.4% error (confidence 97.6%); with ε = 0.1 a convolutional maxout network reached 87.15% error on preprocessed CIFAR-10; the GoogLeNet panda figure used ε = 0.007. [fgsm §4, Fig. 1]
12. Goodfellow et al. explain transfer by the direction mattering more than the exact point: adversarial examples occupy broad, contiguous subspaces (Fig. 4), and models trained on the same task learn similar weights. [fgsm §8, §10]
13. In their test, on examples a maxout network got wrong, softmax regression predicted maxout's (wrong) class 84.6% of the time when both erred, and an RBF network 54.3%. [fgsm §8]
14. They report that an ensemble of 12 maxout networks still had 91.1% error on FGSM examples made against the ensemble (ε = 0.25), and 87.9% on examples made against one member; a generative model (MP-DBM) had 97.5% error at ε = 0.25; a shallow RBF network had 55.4% error but only 1.2% confidence on its mistakes. [fgsm §9, §7]
15. Carlini et al. (2019) define a threat model as the adversary's goals, knowledge and capabilities, and call it an integral part of the defence; without it, defence claims are not falsifiable or trivially falsifiable. [carlini §2.2]
16. Goals can be untargeted misclassification or targeted (source-target) misclassification; some domains care only about one direction, e.g. malware classified as benign. [carlini §2.2.1]
17. A common capability is D(x,x′) ≤ ε with an ℓp distance; an ℓ∞ bound of ε means no pixel changes by more than ε; the authors call the ℓp model highly limited and not matching real threats, but argue that a lack of ℓp robustness almost certainly implies a lack of robustness under more realistic threats. [carlini §2.2.2]
18. White-box means complete knowledge of the model and parameters; black-box means no knowledge, with varying query access. Following Kerckhoffs' principle, a defence should assume the attacker knows how it works; robustness to white-box attacks implies robustness to black-box ones, not the reverse. [carlini §2.2.3]
19. Worst-case robustness is usually intractable to compute exactly, so evaluations approximate it with attacks; an attack result is an upper bound on robust accuracy. [carlini §2.2.2, §2.5 checklist]
20. Random testing cannot separate a system failing once in a billion from one that never fails: a million random trials have just under 0.1% chance of seeing a failure. [carlini §2.1]
21. Carlini et al. say FGSM was proposed to demonstrate linearity, was never intended as a strong attack, and should never be the only attack in an evaluation; weak adversarial training can defeat it by gradient masking. [carlini §4.3]
22. Their sanity checks include: iterative attacks should beat single-step ones; success should rise with the budget; unbounded attacks should reach 100% success; white-box attacks should beat black-box and transfer attacks; doubling iterations should not raise success; report success per example (mean over examples of the min over attacks). [carlini §3.1–3.2, §4.8, §5.2–5.6]
23. They recommend transfer attacks from a similar substitute model, because transfer is particularly successful at bypassing defences that rely on gradient masking. [carlini §4.5]
24. Athalye, Carlini and Wagner define obfuscated gradients as a special case of gradient masking in three forms: shattered (non-differentiable or numerically unstable), stochastic (test-time randomness) and vanishing/exploding gradients. [athalye §1, §3]
25. For a preprocessor g with g(x) ≈ x, BPDA computes the forward pass exactly but replaces g by the identity on the backward pass; EOT averages gradients over random transformations. [athalye §4.1–4.2]
26. In their case study, 7 of 9 non-certified white-box defences at ICLR 2018 relied on obfuscated gradients; their attacks circumvented 6 completely and 1 partially, within each paper's own threat model; Madry et al.'s adversarial training was not found to obfuscate gradients. [athalye abstract, §5, §5.1.1]
27. Example: thermometer encoding reported 80% accuracy at ℓ∞ ε = 0.031 on CIFAR-10 against its own attack; with BPDA they reduced it to 30%. [athalye §5.2.1]
28. Athalye et al. note the asymmetry that breaking a defence needs one working attack, while a defender must show no attack succeeds; and that artificially limiting an attacker's computation does not make a model more robust. [athalye §5, §6.1]
29. Carlini et al. mention road-sign misrecognition for self-driving cars as an often-repeated threat model and add, in a footnote, that it may have limited real-world impact because attackers may have little financial motive. [carlini §2.1 and footnote 2]
30. Carlini et al. note that, for every ten defence papers on arXiv, there is about one that re-evaluates earlier defences. [carlini footnote 13]

## Equations

- Adversarial example in an ℓ∞ ball: $$x'=x+\delta,\qquad \lVert\delta\rVert_\infty\le\epsilon,\qquad f(x')\ne y$$ (x input, y true label, f classifier, δ perturbation, ε budget).
- Linearity: $$w^\top(x+\eta)=w^\top x+w^\top\eta,\qquad \max_{\lVert\eta\rVert_\infty\le\epsilon}w^\top\eta=\epsilon\lVert w\rVert_1$$ (the maximiser is ε·sign(w); ‖w‖₁ = mn).
- Distance to a linear boundary (our derivation from the line above, i.e. Hölder's inequality; the ℓ2 version is stated in Cohen et al. §3.1): $$\epsilon^*(x)=\frac{\lvert w^\top x+b\rvert}{\lVert w\rVert_1},\qquad r_2^*(x)=\frac{\lvert w^\top x+b\rvert}{\lVert w\rVert_2}$$
- FGSM: $$x'=x+\epsilon\,\operatorname{sign}\big(\nabla_x J(\theta,x,y)\big)$$
- PGD (Madry et al. §2.1 notation, gradient taken at the current iterate): $$x^{t+1}=\Pi_{x+\mathcal S}\Big(x^t+\alpha\,\operatorname{sign}\big(\nabla_x J(\theta,x^t,y)\big)\Big)$$
- Per-example robust accuracy over a set of attacks A (Carlini §5.6; Athalye §6.3): $$\widehat{\mathrm{RA}}=\frac1n\sum_{i=1}^n\min_{a\in A}\mathbf 1\big[f(a(x_i))=y_i\big]$$

## Worked example (example.py; synthetic, seed 1312, about 1.6 s with BLAS threads pinned to 1)

The seed 1312 was fixed before the first run and not tuned. After the first run we shortened MLP training (600 instead of 1500 steps, 2000 instead of 3000 training points, 1000 test points) to keep the script fast, and added the sanity-check line and the second logistic model; the numbers changed slightly, the pattern did not. Disclose this in the article.

1. Logistic regression, d = 100, each feature shifted by 0.30 toward its class (4000 train, 4000 test). FGSM accuracy (exact worst case for a linear score) vs random ±ε signs: ε 0/0.05/0.1/0.2/0.3 → FGSM 0.999/0.995/0.978/0.832/0.487; random signs 0.999 at every ε. ‖w‖₁ = 27.32, ‖w‖₂ = 2.78, median margin 8.08. A second model on fresh data: cosine(w,w2) = 0.974; its accuracy on model 1's ε = 0.2 FGSM examples 0.830 (model 1 itself 0.832).
2. Best linear classifier w = (1,…,1), signal 3/√d per feature, 2000 points: d = 10/100/1000/10000 → clean 0.999/0.998/0.999/0.998; median ε∞ to flip 0.9577/0.2987/0.0947/0.0301; median ℓ2 distance 3.03/2.99/2.99/3.01; accuracy at ε = 0.1 0.997/0.980/0.439/0.000.
3. MLP (50 inputs, 32 tanh units) on two-clusters-per-class data (cluster centres of norm 3; model A trained on 2000 points). Clean 0.904. ε 0.05/0.1/0.2/0.3: random signs 0.905/0.904/0.902/0.900; FGSM 0.832/0.733/0.522/0.365; PGD (20 steps × 3 random starts, step 2.5ε/20) 0.830/0.726/0.418/0.165. Sanity at ε = 0.2: PGD 10/20/40 steps 0.420/0.418/0.417; ε = 1.0 → 0.000.
4. Transfer A→B (B: disjoint 2000 points, different initialisation; B clean 0.914). ε 0.1/0.2/0.3: B white-box PGD 0.748/0.461/0.192; B on A's PGD examples 0.863/0.762/0.605; B on random signs 0.920/0.913/0.907.
5. Gradient-masking trap: "defence" rounds inputs to multiples of 0.5 before model A; ε = 0.2: clean 0.901; naive-gradient PGD (gradient of rounding = 0) 0.896; transfer from B 0.735; BPDA PGD (backward pass treats rounding as identity) 0.449. (Undefended A under PGD at ε = 0.2 was 0.418.)

Readings: random noise of the same ℓ∞ size does almost nothing; the worst-case direction does a lot. For the linear model the worst shift at ε = 0.2 is 0.2 × 27.32 = 5.46 against a median margin of 8.08, while a random-sign shift has standard deviation 0.2 × 2.78 = 0.56. The needed ℓ∞ budget falls like 1/√d while ℓ2 distance stays near 3 (the linearity argument). PGD ≤ FGSM, and the gap grows with ε. Transfer is partial for the MLPs and almost complete for two linear models. In the trap, a transfer attack beats the "white-box" attack, which is a symptom Carlini et al. and Athalye et al. list.

## Exercises (with answers)

1. (Understanding) Why does random ±0.2 noise leave the toy logistic model at 0.999 while FGSM at the same ε drops it to 0.832? Answer: the score change is ε·Σ s_i w_i. For random signs this sum has mean 0 and standard deviation ε‖w‖₂ = 0.56; for FGSM all terms push the same way, giving ε‖w‖₁ = 5.46. Against a median margin of 8.08, only the aligned push flips many points. Goodfellow et al. make the same point about zero-mean noise (§6).
2. (Hand calculation) w = (0.5, −1, 2), b = −0.5, x = (1,1,1), y = +1. Score and smallest ℓ∞ budget that flips it? Is ε = 0.3 enough? Answer: score 0.5 − 1 + 2 − 0.5 = 1.0; ‖w‖₁ = 3.5; ε* = 1/3.5 ≈ 0.286. FGSM with ε = 0.3 moves x to (0.7, 1.3, 0.7), score 0.35 − 1.3 + 1.4 − 0.5 = −0.05 = 1.0 − 0.3 × 3.5, so yes.
3. (Boundary / evidence judgment) A defence paper reports 89% accuracy under its gradient attack, but a transfer attack from an undefended substitute gives 73%. What do you conclude? Answer: a black-box (transfer) attack should not beat a white-box one; this is a listed symptom of gradient masking (Carlini §5.4, Athalye §3.1). Robust accuracy is at most 73% and probably lower; try BPDA/EOT and gradient-free attacks. In the toy: 0.896 naive, 0.735 transfer, 0.449 BPDA.
4. (Transfer / method choice) A team must evaluate a spam filter and, separately, the worst-case robustness of a vision model. What should each evaluation state first? Answer: a threat model: goals (e.g. spam classified as legitimate only), knowledge (white-box vs query access; assume the defence is known), capabilities (what changes keep an email spam vs an ℓp budget for images). Carlini et al. stress the motivation sets the methodology; then use adaptive attacks, multiple attack families, per-example reporting and sanity checks.
5. (Hand calculation, linearity) Under the toy's data model with w = 1 and signal 3/√d, about what ℓ∞ budget flips a typical point at d = 400? Answer: margin ≈ 3√d = 60 against ‖w‖₁ = 400, so ε* ≈ 0.15 = 3/√400; the printed pattern (0.2987 at d=100, 0.0947 at d=1000) agrees.

## Chinese terminology

| English | Chinese |
|---|---|
| adversarial example | 对抗样本 |
| perturbation | 扰动 |
| perturbation budget ε | 扰动预算 ε |
| ℓ∞ ball / ℓp ball | ℓ∞ 球 / ℓp 球 |
| threat model | 威胁模型 |
| white-box / black-box | 白盒 / 黑盒 |
| targeted / untargeted attack | 定向攻击 / 非定向攻击 |
| fast gradient sign method (FGSM) | 快速梯度符号法（FGSM） |
| projected gradient descent (PGD) | 投影梯度下降（PGD） |
| transferability / transfer attack | 可迁移性 / 迁移攻击 |
| substitute (surrogate) model | 替代模型 |
| robust accuracy | 鲁棒准确率 |
| gradient masking | 梯度掩蔽 |
| obfuscated gradients | 混淆梯度 |
| BPDA | 反向传播可微近似（BPDA） |
| expectation over transformation (EOT) | 变换期望（EOT） |
| adaptive attack | 自适应攻击 |
| margin | 间隔（裕度） |
| logistic regression | 逻辑回归 |
| multilayer perceptron | 多层感知机 |
| Kerckhoffs' principle | 柯克霍夫原则 |

## Pitfalls for the writer

- FGSM and PGD are attacks here; adversarial training belongs to `adversarial-training`; mention only as "see also".
- An attack's failure is not a proof of robustness; robust accuracy from attacks is an upper bound.
- The linearity explanation is Goodfellow et al.'s argument with supporting experiments, not a theorem for all networks; Szegedy's "dense like rationals" was a tentative hypothesis that Goodfellow et al. argue against.
- Do not claim physical-world attack results; only Carlini's mention and footnote.
- The toy "defence" (rounding) is ours and only illustrates the pattern Athalye et al. found; it is not one of the ICLR defences.
- 0.031 is the ℓ∞ budget Athalye et al. report (they write it equals 8/256).
- `vision-robustness` already has FGSM/PGD code on images: do not present this article's code as the first implementation; link it.
- Security rule: toy synthetic examples only; no attacks on real systems.

## Checker corrections (2026-12-04, independent AI check)

- Code fix in experiment 5: the PGD routine chose among its random starts by checking whether the undefended model A was fooled, even when attacking the rounding defence. It now takes a `predict` argument, and the naive and BPDA attacks on the defence judge success on the full pipeline (rounding plus model A), as an end-to-end adaptive attack should. Sections 1–4 are unchanged. New line 5: clean 0.901; naive gradient PGD 0.858 (the zero gradient leaves only the random starts, which now count when they fool the defended pipeline); transfer from B 0.735; BPDA PGD 0.416. The figures 0.896 and 0.449 in the worked example and exercise 3 above are superseded.
- Szegedy et al. Fig. 7 shows Gaussian noise (stddev 1), not blur; the article now says "distorted".
- PGD as the standard ℓ∞ attack is now attributed to Carlini et al. §4.3 (they recommend Madry et al.'s attack as the starting point for ℓ∞ evaluations) rather than stated as Madry et al.'s own achievement.
