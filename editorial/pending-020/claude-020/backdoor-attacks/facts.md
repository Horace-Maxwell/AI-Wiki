# backdoor-attacks — fact sheet (batch 020)

## Scope

**This article answers:** what a backdoor (trojan) in a machine-learning model is (a hidden behaviour that appears only when an input carries an attacker-chosen trigger, while accuracy on normal inputs stays high), the threat models (poisoned training data, outsourced training, backdoored pretrained models in the model supply chain, transfer learning), why ordinary validation cannot see it, how backdoors relate to and differ from data poisoning and adversarial examples, what the survey literature says about backdoors in language and code models (only as Goldblum et al. describe them), and how defenders detect and remove backdoors: spectral signatures in learned features (Tran, Li and Mądry), trigger reverse engineering with an outlier test (Neural Cleanse), pruning, fine-tuning and unlearning, and supply-chain integrity. Conceptual level, toy synthetic example, emphasis on threat models and defences.

**Neighbouring topics (catalogue IDs):**
- Published, link: `federated-learning` (backdoors by clients; mention only), `secure-aggregation`, `transfer-learning`, `multilayer-perceptron`, `svd`, `pca`, `model-registry` (where models come from), `data-labeling`, `dataset-documentation`, `cybersecurity-ai`, `ml-testing`, `differential-privacy`, `mechanistic-interpretability`, `supervised-finetuning`.
- Unpublished batch-020 siblings, inline code only: `data-poisoning` (general training-data corruption; the sibling covers availability, label flipping, clean-label targeted poisoning and web-scale poisoning), `adversarial-examples`, `adversarial-training`, `prompt-injection`, `ai-red-teaming`, `model-extraction`, `provenance-watermarking`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `gu-badnets-2017-scoped-020` (new) | T. Gu, B. Dolan-Gavitt, S. Garg, "BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain", arXiv:1708.06733 v2 (11 Mar 2019; v1 22 Aug 2017; the v2 PDF carries a 2019 IEEE copyright line). pdftotext; read the whole body: abstract, §1, §2 (2.1 background, 2.2 threat model: outsourced training and transfer learning attacks), §3 related work, §4 MNIST (Table 1–2, Figs. 3–6), §5 traffic signs (5.2 outsourced, Tables 4–5, Fig. 8; 5.3 transfer learning, Tables 6–7), §6 model supply chain and 6.1 recommendations, §7 conclusions. References not read. |
| `tran-spectral-signatures-2018-scoped-020` (new) | B. Tran, J. Li, A. Mądry, "Spectral Signatures in Backdoor Attacks", NeurIPS 2018 (footer: 32nd NIPS, Montréal), arXiv:1811.00636 v1 (1 Nov 2018). pdftotext (layout mode checked for superscripts); read §1 (1.1, 1.2, Fig. 1), §2 (2.1 threat model, Fig. 2, 2.2 Algorithm 1, Fig. 3), §3 (Def. 3.1, Lemmas 3.1–3.3, proof sketch), §4 (4.1–4.5, Tables 1–3), conclusion. Not read: supplementary material (proofs, VGG Table 5, Fig. 4). |
| `wang-neural-cleanse-2019-scoped-020` (new) | B. Wang, Y. Yao, S. Shan, H. Li, B. Viswanath, H. Zheng, B. Y. Zhao, "Neural Cleanse: Identifying and Mitigating Backdoor Attacks in Neural Networks", 2019 IEEE Symposium on Security and Privacy (venue and pages 707–723 as given in Goldblum et al.'s reference list; not printed in the PDF). Author-hosted PDF (people.cs.uchicago.edu/~ravenben, 17 pp.), pdftotext. Read §I–§VI (background, attack model, defence assumptions, intuition and Eq. 1, detection methodology Eqs. 2–3 and MAD outlier test, experiments Tables I–III and Figs. 3–7, mitigation: filter, pruning, unlearning, Table IV), the list of advanced variants at the start of §VII, §VIII related work and §IX conclusion. Not read: §VII-A to VII-E details and the appendix. |
| `goldblum-dataset-security-2020-scoped-020` (new, shared with `data-poisoning`, identical row) | Survey arXiv:2012.10544 v4 (31 Mar 2021). Whole body read; for this topic used §1, §3 (3.1 applications incl. generative and language models, 3.2 basic attacks, 3.3 model-specific, clean-label, transfer learning, federated, 3.4 open problems) and §4 (4.1.2 latent signatures, 4.1.3 prediction signatures, 4.2 trigger reconstruction and trigger-agnostic detection, 4.3 repair, 4.4 prevention, 4.6 open problems). |

## Key claims

1. Gu et al. describe two outsourcing situations: training outsourced to a cloud or other party, and pretrained models downloaded and fine-tuned (transfer learning); both create a risk of a maliciously trained "BadNet". [gu abstract, §1]
2. A BadNet performs well on the user's training and validation data but misbehaves on inputs carrying a secret attacker-chosen property, the backdoor trigger. [gu §1]
3. In their outsourced-training threat model, the user checks accuracy on a held-out validation set and accepts the model if it reaches a target accuracy; the attacker may change the training procedure arbitrarily, including adding samples with chosen labels (training-set poisoning), changing training settings or setting weights by hand. [gu §2.2.1]
4. In the transfer-learning threat model the user downloads a backdoored model from an online repository and adapts it. [gu §2.2.2]
5. They contrast backdoors with adversarial examples: adversarial inputs are like bugs in non-malicious models, while a backdoor is implanted; they expect backdoors to stay a threat even if adversarial inputs are mitigated. [gu §3]
6. MNIST: triggers were a single bright pixel or a small pattern in the bottom-right corner, which is always dark in clean images; the attack added backdoored copies of a random fraction of training images with attacker-chosen labels and retrained. [gu §4.1.2, §4.1.3]
7. MNIST results: clean-image error of the BadNet was at most 0.17% higher than the baseline (and sometimes lower); in the all-to-all attack the average error on backdoored images (measured against the poisoned labels) was 0.56%, i.e. more than 99% of backdoored images got the attacker's label. Since validation sets hold only clean images, validation testing alone cannot detect the attack. [gu §4.2]
8. The MNIST BadNets learned first-layer filters dedicated to the trigger. [gu §4.2.3]
9. A larger fraction of backdoored training images lowered the error on backdoored images and raised clean error; the attack succeeded even at 10% backdoored images, the smallest fraction in Fig. 6. [gu §4.2.3]
10. Traffic signs (Faster R-CNN, U.S. signs): with a Post-it-sized sticker trigger, clean accuracy stayed comparable to the baseline and more than 90% of triggered stop signs were classified as speed-limit signs; a photographed real stop sign with a yellow Post-it note was labelled speed-limit with 95% confidence. [gu §5.2.3]
11. Transfer learning: a U.S. BadNet retrained (fully connected layers) on Swedish signs had 74.9% clean accuracy (2.2% above the honest baseline) and 61.6% on backdoored images; strengthening backdoor neurons (k = 20) gave a more than 25% drop on backdoored images for a 3% clean drop. [gu §5.3.2, §5.3.3]
12. Model supply chain: in the Caffe Model Zoo, a model's SHA1 did not match the downloaded file without any comment noticing it, and 22 linked gists listed no SHA1 at all. Gu et al. recommend obtaining pretrained models from trusted sources over channels with strong integrity guarantees and requiring digital signatures. [gu §6, §6.1]
13. Neural Cleanse defines a backdoor as a hidden pattern trained into a DNN that produces unexpected behaviour if and only if a specific trigger is added to an input, without affecting normal behaviour; unlike an adversarial perturbation, the same trigger works on arbitrary inputs. [wang §II]
14. Neural Cleanse's attack model: a user obtains an already-infected model; defender assumptions: access to the trained model, a set of correctly labelled samples, and compute. [wang §III-A, §III-B]
15. Key intuition: a trigger creates a shortcut, so the minimum perturbation needed to move all inputs into the infected label is bounded by the trigger size and much smaller than for other labels (Eq. 1). [wang §III-C]
16. Detection: for each label, optimise a mask m and pattern Δ (trigger form Eq. 2) that sends clean images to that label while penalising the L1 norm of the mask (Eq. 3); then run an outlier test on the N mask norms. [wang §IV]
17. Outlier test: Median Absolute Deviation; anomaly index = absolute deviation from the median divided by MAD, normalised by 1.4826; labels with index above 2 (small-norm side) are flagged as infected. [wang §IV]
18. Results: all six infected models had anomaly index above 3 and all clean models below 2; in YouTube Face and Trojan Square the method also flagged 23 and 1 uninfected labels. [wang §V-B]
19. Cost: about 14.6 s per label (5.2 h for 1,283 labels on one GPU); full analysis of the Trojan models could take up to 17 days, hence a low-cost early-termination scheme. [wang §IV, footnote 4]
20. Mitigation: an input filter based on activations of trigger-related neurons, neuron pruning, and unlearning (fine-tuning one epoch on a 10% clean sample with the reversed trigger added to 20% of it, labels unchanged), which cut attack success to below 6.70% with at most a 3.6% accuracy reduction (GTSRB). [wang §VI]
21. Limitations named: the work targets the vision domain, and the space of attacker counter-measures may be large. [wang §IX]
22. Tran et al.'s threat model: the adversary supplies (possibly corrupted) training data and knows the architecture and training algorithm, but the user trains the model. [tran §2.1]
23. With 250 poisoned images (5% of a chosen label) on CIFAR-10 they report about 92–93% clean accuracy and close to 90% of backdoored test images classified as the target; later they note 5% was not enough for the Fig. 2 examples, while 10% was. [tran §2.1, §4.4]
24. Spectral signature: backdoors leave a detectable trace in the spectrum of the covariance of a learned feature representation. Algorithm 1: for each label, centre the representations, take the top right singular vector, score each example by its squared projection, remove the top 1.5·ε scores (ε an upper bound on the number of poisons) and retrain. [tran §1, §2.2]
25. Lemma 3.1 gives a sufficient condition for spectral separability: if the poisoned sub-population's mean is far enough from the clean mean relative to the covariance bound (squared distance at least 6σ²/ε), spectral methods can separate them. [tran §3.1]
26. Running the same tools on raw inputs did not work because of high variance in the data; ℓ2 norms of representations overlapped substantially. [tran §1.1, §4.1]
27. In their experiments, after one removal step the retrained network's accuracy on poisoned test sets was comparable to that of a network trained on clean data (whose clean accuracy is 92.67%). [tran §4.4, Table 2]
28. Goldblum et al. describe backdoor ("trojan") attacks as embedding an exploit at training time that a trigger invokes at test time; the trigger can be a small patch for images or a specific phrase for language. [goldblum §1, §3]
29. For language models, they report that a trigger phrase made generative models produce offensive completions (Zhang et al. 2020), that similar results occur in machine translation (Wallace et al. 2020), and that other objectives include suggesting insecure source code (Schuster et al. 2020); poisoned inputs for language may need to be natural and syntactically valid. None of these papers was read here. [goldblum §3.1]
30. Clean-label backdoor attacks keep poison labels semantically correct (Turner et al. 2019; Saha et al. 2019, not read). [goldblum §3.3.2]
31. When an entire pretrained model is fine-tuned end to end, embedded basic backdoors are virtually eliminated according to the works cited; making backdoors persist is listed as open. [goldblum §3.3.3, §3.4]
32. The same memorisation property is used for model watermarking to prove ownership. [goldblum §3.1]
33. Defence families: identifying poisoned data (input outliers, latent-space signatures such as Tran et al., prediction signatures such as STRIP), identifying poisoned models (trigger reconstruction such as Neural Cleanse; meta-classifiers), repairing models (pruning, fine-tuning, both), and preventing poisoning (randomized smoothing, majority vote, differential privacy, input preprocessing and strong augmentation). [goldblum §4]
34. Pruning dormant neurons alone could not remove backdoors without significant performance loss; pruning plus fine-tuning on clean data could. [goldblum §4.3.2]
35. Open problems include defences needing less clean data and compute, adaptive attacks that bypass outlier-based defences, and detecting poisons that are not anomalous. [goldblum §4.6]

## Equations

Trigger stamping (Neural Cleanse Eq. 2):
$$x'=(1-m)\odot x+m\odot\Delta$$
m: mask with entries in [0, 1] (1 = pixel replaced), Δ: trigger pattern, ⊙: elementwise product.

Attack success rate (standard definition used by Neural Cleanse and in our toy):
$$\mathrm{ASR}=\frac{\#\{x\in X_{\text{src}}:\ f(x')=y_t\}}{\#X_{\text{src}}}$$
X_src: clean test inputs from the source classes; y_t: target label; f: model.

Spectral score (Tran Algorithm 1):
$$\tau_i=\Big(\big(R(x_i)-\bar R\big)\cdot v\Big)^{2}$$
R(x_i): learned representation; R̄: mean over the examples with that label; v: top right singular vector of the centred matrix.

Separability condition (Tran Lemma 3.1):
$$\lVert\mu_D-\mu_W\rVert_2^2\;\ge\;\frac{6\sigma^2}{\varepsilon}$$
μ_D, μ_W: means of clean and poisoned sub-populations; covariances bounded by σ²I; ε: poisoned fraction of the label.

## Worked example (example.py; synthetic, seeds 7 and 0, < 2 s)

6×6 synthetic "images": three class prototypes, pixel noise 0.5, plus a shared three-dimensional nuisance pattern with large variance. Trigger: 2×2 bottom-right corner set to 2.0 (clean corner prototype 0.1). Poisons: class-0 images with the trigger relabelled as class 2. Model: one-hidden-layer MLP (16 ReLU units), full-batch gradient descent. 900 clean training images, 1500 test images (500 per class); ASR measured on the 500 class-0 test images with the trigger.

- Sweep (poisons | share | clean acc | ASR): 0 | 0.000 | 0.967 | 0.016; 5 | 0.006 | 0.964 | 0.494; 10 | 0.011 | 0.965 | 0.604; 20 | 0.022 | 0.967 | 0.748; 45 | 0.048 | 0.962 | 0.920; 90 | 0.091 | 0.957 | 0.962.
- Detailed run, 45 poisons (a fresh draw of poison images): clean accuracy 0.966, ASR 0.938.
- Inside the target class (345 images), flag top 1.5 × 50 = 75: input pixels top singular direction 8/45; hidden features distance from mean 32/45; hidden features top singular direction 36/45.
- Spectral filter on every class: removed 225 images, 36/45 poisons and 189 clean images; retrained: clean accuracy 0.957, ASR 0.320.

Design changes after seeing results (to be stated in the article, qualitatively, since the first run is not printed by example.py): the first version (clipped pixels, noise 0.3, poisons from two source classes, no nuisance) gave clean accuracy 1.000 and the raw-pixel spectral score caught all poisons, unlike Tran et al.'s natural images; we raised noise to 0.5 and added a high-variance nuisance pattern so that, as in natural images, the largest raw-pixel variation is not the poison, and used a single source class as in Tran et al.'s (attack, target) pairs. Seeds were the first values tried.

## Exercises (with answers)

1. (Understanding) Why can validation accuracy not reveal a backdoor? Answer: validation sets hold clean inputs (Gu §4.2.1); toy: clean accuracy 0.966 vs 0.967 for the clean model, ASR 0.938 vs 0.016.
2. (Hand calculation) Neural Cleanse anomaly index for mask norms 20, 22, 25, 24, 6: median 22; deviations 2, 0, 3, 2, 16; MAD = 2; scaled 1.4826 × 2 = 2.965; index of 6 = 16 / 2.965 ≈ 5.40 > 2 → flagged. Lemma 3.1 with σ = 1, ε = 0.1: squared distance ≥ 60, distance ≥ 7.75.
3. (Boundary) Spectral filter caught 36/45; the 9 left still gave ASR 0.320; the sweep shows 5 poisons already gave 0.494. Detection must be nearly complete; also raw pixels caught 8/45.
4. (Transfer) Fine-tuning a downloaded pretrained model. Answer: verify integrity (hashes or signatures from trusted source), keep provenance; scan (trigger reconstruction needs white-box access and clean data, mostly vision); full fine-tuning may erase basic backdoors but persistent backdoors are an open area; for language models triggers are phrases, and defences are less studied (Goldblum open problem: beyond image classification).

## Chinese terminology

| English | Chinese |
|---|---|
| backdoor attack | 后门攻击 |
| trojan | 木马 |
| trigger | 触发器 |
| target label / class | 目标标签 / 目标类别 |
| source class | 源类别 |
| attack success rate | 攻击成功率 |
| clean accuracy | 干净准确率 |
| outsourced training | 外包训练 |
| model supply chain | 模型供应链 |
| pretrained model, fine-tuning | 预训练模型、微调 |
| transfer learning | 迁移学习 |
| spectral signature | 谱签名 |
| learned representation | 学到的表示 |
| top singular vector | 最大奇异值对应的奇异向量（首奇异向量） |
| trigger reverse engineering | 触发器逆向还原 |
| mask | 掩码 |
| anomaly index | 异常指数 |
| median absolute deviation | 中位数绝对偏差 |
| neuron pruning | 神经元剪枝 |
| unlearning | 遗忘训练 |
| fine-pruning | 剪枝加微调 |
| model watermarking | 模型水印 |
| clean-label backdoor | 干净标签后门 |
| digital signature | 数字签名 |

## Pitfalls for the writer

- Gu's MNIST error on backdoored images is measured against the poisoned labels (low error = attack success).
- Gu's 10% is the smallest fraction in their figure, not a minimum required fraction.
- Tran's "5% of a chosen label" statement and "5% not enough for Fig. 2 examples" both appear; report both.
- Neural Cleanse venue and pages come from Goldblum et al.'s reference list; the PDF does not print them.
- Language-model backdoors only as Goldblum et al. report them; no specifics beyond that, no trigger examples.
- Our toy: changes after the first run must be disclosed; nuisance and noise are our choices; the toy MLP is not a CNN; 6×6 synthetic images are not natural images.
- The sweep and the detailed run draw different poison images, so 45 poisons give 0.920 in the sweep and 0.938 in the detailed run.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 11: in Gu et al. Table 6 the honest Swedish baseline scored 70.2% on backdoored images, against 61.6% for the Swedish BadNet; the article now gives both.
- Claim 20: Neural Cleanse used the full training data instead of a 10% sample for PubFig (footnote 7); the article now says so.
- Claim 23: Tran et al. §4.4 say 5% poisons did not "capture the backdoor according to our definition" (about 90% or higher accuracy on the poisoned set) for the two Figure 2 examples; Table 2 shows 74.2% and 83.3% at 5%. The article now states the criterion instead of saying 5% did not install the backdoor.
- Claim 12: the Network in Network model page had 49 stars and 24 comments, none mentioning the SHA1 mismatch; the article no longer says that no user noticed it.
- Neural Cleanse venue: Crossref metadata confirms 2019 IEEE Symposium on Security and Privacy (SP), pp. 707–723, DOI 10.1109/SP.2019.00031.
