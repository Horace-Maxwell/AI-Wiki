# neurosymbolic-ai — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read. Nothing here is dated after 2026-09-04.

## Scope

**This article answers:** what "neurosymbolic AI" (neural-symbolic integration) means: combining neural networks, which learn from data with distributed (vector) representations and gradient descent, with symbolic knowledge representation and reasoning (logic, rules, programs); why its proponents want it (data efficiency, extrapolation, explanation), as attributed positions; the main ways to combine them (knowledge compiled into network weights, knowledge as a loss or constraint, a network feeding a symbolic reasoner), including Kautz's six-type taxonomy as reported by Garcez & Lamb; two concrete systems — DeepProbLog (neural predicates inside a probabilistic logic program) and Logic Tensor Networks (first-order logic with fuzzy semantics turned into a differentiable objective) — with what each paper claims and states as a limit; and the MNIST-addition task both papers use, which the toy example imitates in miniature.

**Neighbouring topics (catalogue IDs):**
- Published, link these:
  - `symbolic-connectionist-debate` (the history of the dispute; this article only says Garcez & Lamb frame neurosymbolic AI as moving past "symbols versus neurons") — it already links to this topic.
  - `connectionism`, `distributed-representations` (Garcez & Lamb's localist vs distributed distinction).
  - `propositional-logic`, `first-order-logic` (Garcez & Lamb: networks can represent propositional logic and fragments of first-order logic but not full first-order logic).
  - `prolog` (DeepProbLog extends ProbLog, a probabilistic Prolog; Prolog conventions for atoms/rules).
  - `inductive-logic-programming` (Garcez & Lamb's "ancestor" example; DeepProbLog's program induction tasks).
  - `automated-theorem-proving` (neural theorem proving mentioned by both DeepProbLog and Garcez & Lamb).
  - `bayesian-networks` (ProbLog's alarm example is a variant of a Bayesian network; one sentence).
  - `alphago-history` (Kautz Type 2 example, as reported).
  - `knowledge-graphs`, `knowledge-graph-embeddings` (Garcez & Lamb list knowledge-base completion and relational embeddings; one sentence in research).
  - `out-of-distribution` (extrapolation beyond the training distribution is a motivating claim).
  - `multinomial-logistic` (the toy's perceptor is a softmax classifier), `multilayer-perceptron` (the toy's baseline).
  - `interpretable-models` (knowledge extraction and fidelity, one sentence).
- Batch-020 siblings, inline code only: `fuzzy-logic` (LTN's Real Logic uses fuzzy-logic semantics; t-norms are defined there — here only the four LTN operators), `rough-sets` (optional, name only).
- Do not duplicate: `program-synthesis` (optional link for program induction, one clause at most).

## Kind and level

`concept`, level `advanced`.

## Proposed titles and descriptions

- en title: "Neurosymbolic AI"
- zh title: "神经符号 AI"
- en description: "Combining neural learning with symbolic logic: why researchers want it, the main ways to connect the two, and what DeepProbLog and Logic Tensor Networks claim on tasks such as learning digits from their sums."
- zh description: "把神经网络学习与符号逻辑结合起来：研究者为什么需要它，二者有哪些主要连接方式，以及 DeepProbLog 和逻辑张量网络在“只看和学数字”等任务上的主张。"

## Sources (all read 2026-12-06)

| ID | What | URL (use for reference links) |
|---|---|---|
| `garcez-lamb-3rd-wave-2020-scoped-020` | Artur d'Avila Garcez and Luís C. Lamb, "Neurosymbolic AI: The 3rd Wave", arXiv:2012.05876v2 (16 Dec 2020; v1 10 Dec 2020), 37 pages, position/survey paper. Cited by PDF page. | https://arxiv.org/abs/2012.05876v2 |
| `manhaeve-deepproblog-2018-scoped-020` | Robin Manhaeve, Sebastijan Dumančić, Angelika Kimmig, Thomas Demeester, Luc De Raedt, "DeepProbLog: Neural Probabilistic Logic Programming", arXiv:1805.10872v2 (12 Dec 2018); arXiv comment: accepted for spotlight at NeurIPS 2018. The v2 PDF carries the footer "Preprint. Work in progress." Cited by PDF page. | https://arxiv.org/abs/1805.10872v2 |
| `badreddine-ltn-2021-scoped-020` | Samy Badreddine, Artur d'Avila Garcez, Luciano Serafini, Michael Spranger, "Logic Tensor Networks", arXiv:2012.13635v4 (23 Dec 2021); arXiv lists the related DOI 10.1016/j.artint.2021.103649 (Artificial Intelligence journal; journal text not read). Cited by PDF page of v4. | https://arxiv.org/abs/2012.13635v4 |

Not read (do not cite as read): Kautz's AAAI 2020 Engelmore lecture (known only through Garcez & Lamb); Marcus's "next decade" paper and the Bengio–Marcus debate (only as quoted by Garcez & Lamb); Rocktäschel & Riedel's Neural Theorem Provers (only as described in DeepProbLog §7); the later DeepProbLog journal paper whose numbers LTN's Table 2 reports (LTN cites it as [41]); the 2023 journal version of Garcez & Lamb.

## Key claims

### What it is and why (attributed positions)

1. Garcez & Lamb describe neural-symbolic computing as a long-running research area that seeks to combine robust learning in neural networks with reasoning and explainability via symbolic representations; their paper relates 20 years of results to the "next wave" of AI. [garcez-lamb p. 1 abstract; p. 2 §1]
2. They introduce "neurosymbolic" as a single word to mark "the coming of age" of the area, using "neural-symbolic" for the combination of paradigms. [garcez-lamb p. 4 footnote 2]
3. They summarise criticisms of deep learning as brittleness (adversarial attacks), lack of explainability and lack of parsimony (data, compute, energy), citing Marcus. These are presented as criticisms reported in the debate, not measurements. [garcez-lamb p. 3 §2]
4. They frame the AAAI-2020 discussion with Kahneman's "System 1 / System 2" analogy (deep learning ~ fast intuitive, symbolic reasoning ~ slow deliberate) and say the analogy has been drawn many times by AI researchers. Attribute; it is a metaphor, not a result. [garcez-lamb p. 2 §1; pp. 23–24 §6]
5. The LTN paper says sub-symbolic models are known to be data inefficient and to struggle at out-of-distribution generalisation, while purely symbolic systems struggle with incomplete knowledge, large amounts of inaccurate data and outliers, and can have high computational complexity. [ltn pp. 1–2 §1]
6. Garcez & Lamb's example of why symbols help: if a network has learned to add two handwritten digits, or the function f(x) = x, one would prefer the calculation to be precise and to extrapolate to any x, which "is easily achieved symbolically". [garcez-lamb p. 5 §2(a)]
7. They distinguish localist representations (each concept has an identifier, typically discrete; symbolic ML) from distributed ones (concepts are continuous vectors; neural networks), and argue the integration needs a bridge between the two. [garcez-lamb p. 7; p. 10 §3]
8. They argue a duality: universally quantified statements (∀x P(x)) are easy to reason with but hard to learn (in theory all instances are needed), while existential ones are easy to learn (one example) but harder to reason from. [garcez-lamb p. 10; p. 17 §5]

### Ways of combining (as reported)

9. Garcez & Lamb list forms of integration: translating symbolic knowledge into a network's weights, translating it into the network's loss function, and (proposed by others) a factor-graph intermediate representation; the "neural-symbolic cycle" acts like a compiler (knowledge into the network) and a decompiler (rules extracted from a trained network). [garcez-lamb pp. 7–8]
10. They summarise known expressiveness results: current neural networks can represent propositional logic, nonmonotonic logic programming, propositional modal logic and fragments of first-order logic, but not full first-order or higher-order logic (McCarthy's "propositional fixation", footnote). LTN, they say, answers this by putting first-order statements into the loss function, using a many-valued logic in [0, 1]. [garcez-lamb p. 6]
11. They place recent systems on a range from loosely coupled hybrids to integrated ones: image classification combined with reasoning from text (the neuro-symbolic concept learner), a ProbLog node replaced by a neural network (DeepProbLog), a differentiable many-valued logic in the loss (LTN, where theorem proving is left to the symbolic side), and differentiable unification and theorem proving inside the network. [garcez-lamb p. 7]
12. Kautz's taxonomy (AAAI 2020), **as described by Garcez & Lamb, not read in the original**: Type 1 standard deep learning with symbolic inputs/outputs (e.g. translation); Type 2 a neural core loosely coupled with a symbolic solver such as Monte Carlo tree search (AlphaGo); Type 3 a network for one task interacting through its inputs and outputs with a symbolic system for another (neuro-symbolic concept learner, DeepProbLog); Type 4 symbolic knowledge compiled into the training data of a network; Type 5 tightly coupled distributed systems where rules become soft constraints/regularisers on the loss (LTN, Tensor Product Representations); Type 6 true symbolic reasoning inside a neural engine, which Garcez & Lamb say does not yet exist as a fully fledged system for combinatorial reasoning. [garcez-lamb pp. 12–13 §3]
13. Garcez & Lamb add that "a tension exists between effective learning and sound reasoning", which may favour hybrid Types 3 to 5 in practice. [garcez-lamb p. 13]
14. They describe two options: (1) translate symbols into a network and reason inside it; (2) let a network interact with a symbolic reasoner; and a third case needing no neurosymbolic approach when expert knowledge is given and exact reasoning is wanted. They note distributed approximate reasoning (differentiable neural computers, neural theorem proving) is "only starting to be investigated" and early efforts "did not prove to be promising" in practical efficiency. [garcez-lamb p. 16 §4]
15. Their practical "recipe" (their proposal): learn from data with gradient descent; let the network do efficient propositional reasoning; do rich first-order reasoning symbolically on descriptions extracted from the trained network; feed symbols back as constraints for further learning. They name five ingredients: gradient-based optimisation, modularity, a symbolic language, reasoning, constraint satisfaction. [garcez-lamb pp. 25–26 §6]

### DeepProbLog (Manhaeve et al. 2018)

16. DeepProbLog extends the probabilistic logic programming language ProbLog with "neural predicates": a neural network's softmax output over possible values is used as the probabilities of an annotated disjunction, so the logic program keeps ProbLog's semantics and inference. [deepproblog pp. 1–3 §1, §3]
17. ProbLog background used there: probabilistic facts p :: f are independent Boolean random variables; a query's success probability is the sum of the probabilities of all possible worlds in which it holds; in their alarm example one world has probability 0.1 × 0.5 × (1 − 0.2) × (1 − 0.4) = 0.024. [deepproblog p. 3 §3]
18. Inference grounds the program for the query, rewrites it as a propositional formula, compiles it into a Sentential Decision Diagram and evaluates it bottom-up; in DeepProbLog the network is run whenever a neural predicate is met during grounding. [deepproblog p. 4 §4]
19. Learning: minimise a loss between the program's predicted query probability and the target, using gradient descent; gradients through the logic are computed with algebraic ProbLog and the gradient semiring, and the gradient with respect to the network's output starts ordinary backpropagation into the network. The logic and neural sides treat each other as black boxes. [deepproblog pp. 4–6 §5, Eqs. 2–9]
20. MNIST addition (task T1): train on pairs of MNIST images labelled only with the sum, using the rule addition(X,Y,Z) :- digit(X,X2), digit(Y,Y2), Z is X2+Y2; the digit classifier is never trained on single-digit labels ("latent"). Baseline: a CNN classifying the concatenated images into the 19 possible sums. [deepproblog p. 2 §1; p. 6 §6]
21. Reported T1 result (from learning curves, no table): DeepProbLog reaches a higher F1 than the CNN after a few thousand iterations while the CNN converges much more slowly; a second baseline with shared convolutional layers per image converged faster and more accurately than the first but was still slower and less accurate than DeepProbLog. T2 (multi-digit numbers, trained on single-digit numbers): somewhat lower accuracy than T1 "due to the compounding effect of the error", but it generalises; the CNN "does not generalize" to this variable-length setting. [deepproblog p. 7, Fig. 3]
22. Program induction: on differentiable-Forth tasks DeepProbLog reports 100% on Forth addition and sorting, and on sorting it generalises to training length 4–6 where differentiable Forth (as reported by its authors) degrades at length 4 (49.22% at test length 8); word algebra problems 96–97%, similar to the reported 96%. [deepproblog p. 7, Table 1]
23. The MNIST network was small (two conv layers, three dense layers, about 44k parameters); they integrate ProbLog2 with PyTorch and use gradient accumulation instead of real mini-batching. [deepproblog p. 8 implementation details]
24. Their related-work positioning: earlier neural-symbolic approaches encode logic in Euclidean space but, the authors say, support neither probabilistic reasoning nor perception and are often limited to non-recursive, acyclic programs; Rocktäschel & Riedel's differentiable theorem prover (as described by DeepProbLog) re-implements Prolog's proving procedure differentiably and learns subsymbolic representations of symbols. [deepproblog p. 8 §7]
25. Limits stated or visible in DeepProbLog: v2 is marked "Preprint. Work in progress."; experiments are small tasks; the paper reports no runtime scaling of exact inference beyond the Forth sorting timings. Do NOT add a claim that exact inference is intractable in general — the paper does not say it in the read text. Garcez & Lamb's general note that combining first-order logic and probabilities raises computational complexity issues in symbolic AI may be cited instead. [deepproblog p. 1 footer; garcez-lamb p. 18 footnote 7]

### Logic Tensor Networks (Badreddine et al. 2021)

26. LTN introduces "Real Logic", a fully differentiable first-order language in which constants, functions and predicates are grounded onto data by neural computational graphs, with first-order fuzzy-logic semantics: truth values lie in [0, 1]. [ltn p. 1 abstract; pp. 2–4 §1–2.2]
27. The authors say LTN uniformly expresses many tasks: multi-label classification, relational learning, clustering, semi-supervised learning, regression, embedding learning and query answering, illustrated "with several simple explanatory examples" in TensorFlow 2. [ltn p. 1 abstract]
28. Stable Product Real Logic: conjunction is the product t-norm ab, disjunction a + b − ab, negation 1 − a, implication (Reichenbach) 1 − a + ab; ∃ uses the generalised mean and ∀ the generalised mean of the errors (Eqs. 11–12), with p as a hyperparameter; for p = 2 the ∀ aggregator equals 1 − RMSE to the all-ones vector. [ltn p. 11 §2.4, Eqs. 7–12]
29. The authors report gradient problems of these operators at edge cases (vanishing or exploding gradients) and fix them by squeezing inputs away from 0 and 1 by a small ε; they note the resulting conjunction is then "not a T-norm". [ltn pp. 11–12 §2.4, Eqs. 13–20]
30. Learning = choosing parameters θ to maximise the aggregated satisfaction of all formulas in the knowledge base (optionally minus a regulariser). [ltn p. 15 §3.2]
31. LTN's MNIST addition: the axiom says for each (image x, image y, label n) there exist digits d1, d2 with d1 + d2 = n such that digit(x, d1) ∧ digit(y, d2); a guarded quantifier restricts d1, d2 to pairs that add up to n (for n = 3: (0,3), (3,0), (1,2), (2,1)), so gradients reach only those values. A two-number version uses 10d1 + d2 + 10d3 + d4 = n. [ltn pp. 28–29, Eqs. 39–40]
32. LTN's reported accuracies (Table 2, test, %): single digits with 30,000 / 3,000 training examples — baseline 95.95 / 70.59, LTN 98.04 / 93.49, DeepProbLog (as reported in its own paper) 97.20 / 92.18; multi digits with 15,000 / 1,500 — baseline 47.19 / 2.07, LTN 95.37 / 88.21, DeepProbLog 95.16 / 87.21. The authors caution that direct comparison is "difficult" because the frameworks use different libraries. [ltn p. 32 Table 2]
33. LTN's stated caveats on that experiment: the neurosymbolic optimiser "gets stuck in a local optimum at the initialization in about 1 out of 5 runs", so they report the average of the 10 best of 15 runs for every method including the baseline; starting the ∃ exponent at p = 2 gave poor results and a schedule from p = 1 to p = 6 worked best. [ltn p. 30]
34. Time per step (one V100 GPU, batch 32): LTN about 5.36 ms train / 3.44 ms test on single digits versus 2.72 / 1.45 ms for the baseline — "same order of magnitude". [ltn p. 32 Table 1]
35. LTN's reasoning is semantic: to check whether φ follows from the knowledge base it searches for a counterexample by gradient descent (refutation); the statement φ must be given, and the authors list automatically choosing φ as future work. They list differences from fuzzy first-order logic (typed real-valued domains, variables as fixed-length sequences, relations as functions). [ltn p. 47 §6]

### General limits and open problems (attributed)

36. Garcez & Lamb state "no agreement exists" on the best way to combine language and structure, call for proofs of which logics different architectures can represent (first-order and higher-order still missing), and set three challenges: sound, efficient first-order and higher-order knowledge extraction from very large networks; goal-directed commonsense and combinatorial reasoning over what a large network learned; and human–network communication. [garcez-lamb pp. 26–27 §6]
37. They say neurosymbolic AI "is in need of standard benchmarks" and comprehensibility tests for fair comparison (fewer data, extrapolation, complexity, energy). [garcez-lamb p. 28]
38. On explanation: they argue extracted knowledge must be judged by fidelity to the network (not only to data) and say many local XAI methods (e.g. LIME) can show very low fidelity (their claim, citing their own work). [garcez-lamb p. 22]
39. Unification (computing symbolic substitutions) is "notoriously difficult" to implement in neural networks, so a hybrid that does it symbolically may be most practical "at present". [garcez-lamb p. 6 footnote 4]

## Equations

Use identical displays in en and zh.

Probability of a sum under the addition rule (the DeepProbLog T1 program; the LTN axiom expresses the same constraint with fuzzy operators):

$$
P(s \mid x, y) = \sum_{i + j = s} p_\theta(i \mid x)\, p_\theta(j \mid y)
$$

Symbols: p_θ(i | x) is the perceptor's softmax probability that image x shows digit i; the sum runs over digit pairs (i, j) with i + j = s. Plain reading: the probability of a sum is the total probability of all digit pairs that add up to it. (Note for checker: this equals ProbLog's success probability for the query when the two neural annotated disjunctions are independent, per claim 17; the example implements it by enumerating the 100 digit pairs, not by ProbLog.)

Training loss used by the toy (cross-entropy on the query, as DeepProbLog's experiments optimise, claim 19/23):

$$
\mathcal{L}(\theta) = -\frac{1}{n} \sum_{k=1}^{n} \log P(s_k \mid x_k, y_k)
$$

Plain reading: make the observed sums as probable as possible; digit labels never appear.

LTN's product-based connectives (claim 28):

$$
\neg a = 1 - a, \qquad a \wedge b = ab, \qquad a \vee b = a + b - ab, \qquad a \to b = 1 - a + ab
$$

Plain reading: truth values are numbers in [0, 1], and each connective is a smooth formula, so a whole formula's truth can be differentiated.

LTN's universal quantifier aggregator (claim 28, Eq. 12):

$$
\forall:\ A_{pME}(a_1, \dots, a_n) = 1 - \left( \frac{1}{n} \sum_{i=1}^{n} (1 - a_i)^p \right)^{1/p}, \quad p \ge 1
$$

Plain reading: "for all" is near 1 only if every instance is near true; larger p punishes the worst instances more.

## Worked example (example.py → example.stdout.txt)

Synthetic and original, numpy only, deterministic, runs in about 3 s with one BLAS thread (CI pins threads to 1; output was checked under that setting). It is a toy in the spirit of MNIST addition, **not** a reproduction of DeepProbLog or LTN and says nothing about their real performance.

Setup: ten "digit prototypes", each a random 16-number vector (seed 2026); an "image" of digit d is its prototype plus Gaussian noise (σ = 1.0). Training sets of 25, 100, 400, 1600 pairs; 5 seeds each; fixed test set of 2000 pairs (seed 99). All models use full-batch Adam, learning rate 0.05, 150 epochs.
- **A, end-to-end neural:** one-hidden-layer MLP (64 ReLU units) on the two concatenated images → 19 sum classes, trained on sum labels.
- **B, neural + symbolic, sum labels only:** a linear softmax "perceptor" maps one image to 10 digit probabilities; training maximises P(s | x, y) from the equation above; prediction = perceptor's top digit for each image, then the symbolic rule adds them. Digit labels are never used.
- **C, neural + symbolic, digit labels:** same perceptor trained on the 2n single-digit labels, then the same rule. A reference with more supervision.

**Must disclose in the article:** the settings were changed after seeing early runs: the noise level was lowered from 1.6 to 1.0, baseline A was changed from a linear softmax to the stronger MLP, and epochs were reduced (400 → 150) to keep the runtime under 5 s. No other tuning. The earlier runs are not printed and give no numbers.

Printed numbers to quote (test sum accuracy, mean over 5 seeds, min–max):

| pairs | A end-to-end | B rule, sum labels | C rule, digit labels |
|---|---|---|---|
| 25 | 0.128 (0.12–0.14) | 0.273 (0.15–0.47) | 0.754 (0.68–0.83) |
| 100 | 0.163 (0.14–0.18) | 0.871 (0.85–0.91) | 0.873 (0.86–0.90) |
| 400 | 0.324 (0.29–0.35) | 0.907 (0.90–0.92) | 0.914 (0.91–0.92) |
| 1600 | 0.615 (0.60–0.62) | 0.940 (0.94–0.94) | 0.940 (0.94–0.95) |

- B's perceptor read as a digit classifier (it never saw a digit label): 0.372 at 25 pairs (per seed 0.32, 0.01, 0.69, 0.43, 0.42), 0.938 at 100, 0.954 at 400, 0.973 at 1600.
- Reuse without retraining (B's perceptor + rule on two two-digit numbers, 4 images, sums 0–198): 0.083 at 25 pairs, 0.752 at 100, 0.814 at 400, 0.873 at 1600. A has 19 outputs (0–18) and no output for larger sums.
- Chance level for the 2-image sum: 0.10 (always guess 9).

Readings (toy only):
- With 100 pairs, B is at 0.871 while A is at 0.163; A reaches 0.615 at 1600 pairs, still below B's 0.871 at 100. The built-in rule is prior knowledge that A has to learn from data — this is the data-efficiency argument of claims 5–6, in miniature.
- From 100 pairs on, B (sum labels only) nearly matches C (digit labels): the rule turns sum labels into usable digit supervision. At 25 pairs B is far behind C (0.273 vs 0.754).
- One seed at 25 pairs produced a perceptor that reads almost no digit correctly (0.01) — a bad local optimum when learning from sums with few examples; compare LTN's report that its optimiser got stuck in about 1 of 5 runs (claim 33). Do not claim the same cause; the toy does not analyse it.
- Two-digit reuse works because the perceptor is a separate module (claims 20–21, 31); its accuracy is lower than the single sum because four digit readings must all be right (0.973^4 ≈ 0.90 at 1600 pairs would be the rough expectation if errors were independent; printed 0.873 — the writer may mention the compounding effect DeepProbLog describes, claim 21, but should not present 0.90 as printed).
- The comparison is not fair in every respect: B and C get the true rule for free; A's architecture is one arbitrary choice; "images" are 16 numbers, not pictures.

## Exercises (≥4, with full answers)

1. **Understanding.** In DeepProbLog's MNIST addition, the digit network never sees a digit label. Where does its training signal come from?
   *Answer:* From the sum label through the rule. The program computes P(sum = s) by adding P(digit(x) = i)·P(digit(y) = j) over pairs with i + j = s. The loss on that probability is differentiated through the logic (with the gradient semiring) down to the network's softmax outputs, and backpropagation continues inside the network. Digit identities stay latent; the rule says which digit pairs could explain each sum.

2. **Hand calculation.** A perceptor gives image x the probabilities 0.6, 0.3, 0.1 for digits 0, 1, 2 (zero elsewhere) and image y 0.5, 0.5 for digits 0, 1. The label is s = 1. Compute P(s = 1 | x, y), the posterior over x's digit, and the gradient of −log P with respect to x's logits (it equals p(x) minus the posterior marginal).
   *Answer:* Pairs summing to 1: (0,1) and (1,0). P = 0.6 × 0.5 + 0.3 × 0.5 = 0.30 + 0.15 = 0.45. Posterior for x: digit 0: 0.30/0.45 ≈ 0.667; digit 1: 0.15/0.45 ≈ 0.333; digit 2: 0. Gradient: (0.6 − 0.667, 0.3 − 0.333, 0.1 − 0) ≈ (−0.067, −0.033, 0.100). A gradient-descent step raises the logits for digits 0 and 1 and lowers digit 2, which cannot explain sum 1. This is the update the example's `train_perceptor_from_sums` performs.

3. **Hand calculation (LTN operators).** With truth values a = 0.9 and b = 0.2, compute a ∧ b, a ∨ b and a → b in product Real Logic. Then compute LTN's ∀ aggregator with p = 2 for the instance values 0.9 and 0.6.
   *Answer:* a ∧ b = 0.18; a ∨ b = 0.9 + 0.2 − 0.18 = 0.92; a → b = 1 − 0.9 + 0.18 = 0.28. ∀: errors 0.1 and 0.4; mean of squares (0.01 + 0.16)/2 = 0.085; square root ≈ 0.2915; result ≈ 0.7085. The poorly satisfied instance (0.6) pulls the value well below the simple average 0.75.

4. **Boundary / counterexample.** "The toy shows that neurosymbolic systems need less data than neural networks." What is wrong with this sentence?
   *Answer:* The toy shows that, on synthetic 16-number "images" with a linear perceptor, giving model B the exact addition rule let it reach 0.871 test accuracy from 100 pairs while one MLP baseline reached 0.163. It does not show this for real images, other tasks, other baselines, or for rules that are wrong or incomplete; B received the rule for free. Settings were also changed after early runs (disclosed). The real papers report their own comparisons (claims 21, 32) with their own caveats (LTN: comparison "difficult"; best 10 of 15 runs).

5. **Transfer / method choice.** You must read handwritten totals on forms and check that line items add up to the total. You have many scanned forms with totals entered by clerks but almost no per-digit labels. Which Kautz-type design (as described by Garcez & Lamb) fits, and what risk should you test for?
   *Answer:* A Type 3-style design: a neural digit reader whose outputs feed a symbolic arithmetic check, trained from the totals as in DeepProbLog's addition task (the rule supplies weak supervision). Risks to test: bad local optima when labels are only sums (one toy seed reached 0.01 digit accuracy; LTN reports getting stuck in about 1 of 5 runs); errors compounding across many digits (DeepProbLog T2; the toy's two-digit accuracy is below its one-digit-pair accuracy); and clerks' totals that are themselves wrong, which the exact rule cannot absorb. Compare against a purely neural baseline on held-out forms.

## Chinese terminology

| English | 中文 |
|---|---|
| neurosymbolic AI | 神经符号 AI |
| neural-symbolic integration / computing | 神经–符号集成 / 神经–符号计算 |
| symbolic reasoning | 符号推理 |
| knowledge representation | 知识表示 |
| distributed representation / localist representation | 分布式表示 / 局部表示 |
| sub-symbolic | 亚符号的 |
| hybrid system | 混合系统 |
| taxonomy (Kautz) | 分类法（Kautz） |
| knowledge extraction | 知识抽取 |
| fidelity | 保真度 |
| extrapolation | 外推 |
| out-of-distribution | 分布外 |
| probabilistic logic programming | 概率逻辑编程 |
| neural predicate | 神经谓词 |
| annotated disjunction | 带注释析取 |
| probabilistic fact | 概率事实 |
| possible world | 可能世界 |
| success probability | 成功概率 |
| grounding | 实例化（逻辑程序）/ 落地（LTN 中符号到数据的映射） |
| Sentential Decision Diagram (SDD) | 句子决策图（SDD） |
| gradient semiring | 梯度半环 |
| Logic Tensor Networks (LTN) | 逻辑张量网络（LTN） |
| Real Logic | 实数逻辑（Real Logic） |
| t-norm / product t-norm | 三角范数（t-范数）/ 乘积 t-范数 |
| Reichenbach implication | Reichenbach 蕴涵 |
| generalised mean | 广义均值 |
| satisfiability (of a knowledge base) | 可满足度 |
| guarded quantifier | 带守卫的量词 |
| refutation | 反驳（反证） |
| universal / existential quantifier | 全称 / 存在量词 |
| unification | 合一 |
| program induction | 程序归纳 |
| perceptor (toy's digit classifier) | 感知器模块（示例中的数字分类器；避免与 perceptron 混淆） |
| latent variable | 隐变量 |
| local optimum | 局部最优 |

## Outline of the six sections

1. **intuition** — Plain summary: neural networks learn patterns from data; logic states rules exactly; neurosymbolic AI tries to get both in one system. Lead with the addition task: if a system must learn digits only from their sums, knowing the rule "sum = digit + digit" turns weak labels into strong ones. Then the motivating positions (claims 3, 5, 6) clearly attributed.
2. **theory** — localist vs distributed (7); forms of integration and Kautz's types as reported (9, 11–13); DeepProbLog: ProbLog worlds, neural predicates, inference and gradient (16–19) with the sum equation and loss; LTN: Real Logic, operators, aggregator, learning as satisfaction (26, 28–31) with the operator and ∀ displays; expressiveness results (10) and the ∀/∃ duality (8).
3. **implementation** — the toy and its output; models A, B, C; the table; digit accuracy of B (including the 0.01 seed); two-digit reuse; disclosures (settings changed after early runs; not a reproduction).
4. **limitations** — from the sources: no agreement on best combination, no standard benchmarks (36–37); Type 6 not achieved (12); local optima (33) and best-of-runs reporting; comparison difficulties (32); DeepProbLog v2 "work in progress" and small tasks (25); LTN's ε-fixed conjunction no longer a t-norm (29); reasoning requires a given φ (35); unification hard in networks (39); complexity of logic + probability (25). From the toy: rule given for free, synthetic data, baseline choice.
5. **exercises** — the five above.
6. **research** — Garcez & Lamb's three challenges (36); knowledge extraction with fidelity (38); neural theorem proving as described by DeepProbLog (24); links: `symbolic-connectionist-debate`, `inductive-logic-programming`, `automated-theorem-proving`, `knowledge-graph-embeddings`, `out-of-distribution`; inline code `fuzzy-logic`.

## Pitfalls for the writer

- Kautz's taxonomy is known here only through Garcez & Lamb; write "Kautz's taxonomy, as described by Garcez and Lamb".
- The "third wave", System 1/System 2 and "next wave of AI" are the authors' framing, not established facts. No claims about current (2026) industry use.
- DeepProbLog's T1 comparison has no numeric table in the read version; describe the learning curves qualitatively (claim 21). LTN's Table 2 numbers include DeepProbLog numbers taken from DeepProbLog's later paper, not from the 2018 preprint; say "as reported in the LTN paper".
- Do not say DeepProbLog or LTN "solve reasoning" or "generalise out of distribution" in general; quote the specific tasks.
- Neural Theorem Provers were not read; one sentence attributed to DeepProbLog's description at most.
- The toy is not MNIST and not DeepProbLog; it reuses the idea of the addition rule and the sum-probability objective. Disclose the post-hoc setting changes in the article text.
- Do not present the 0.90 independence estimate as an output; only 0.873 is printed.
- "Perceptor" in the toy is not the perceptron; in Chinese avoid 感知机 for it.
- No dates after 2026-09-04.

## Checker corrections (independent check, 2026-12-10)

- Claim 32 and the "Not read" list: in LTN v4 the DeepProbLog numbers of Table 2 are attributed to reference [41], which is the NeurIPS 2018 proceedings paper of DeepProbLog (pp. 3753–3763), not a later journal paper. The arXiv v2 read here has no such table. The article now says the numbers are as reported in the LTN paper, which attributes them to DeepProbLog's NeurIPS 2018 paper.
- Claim 12: Garcez and Lamb also say early neural-symbolic work achieved true symbolic reasoning inside a network (p. 13); what does not yet exist is a fully fledged Type 6 system for combinatorial reasoning. The article no longer says Type 6 is "unachieved" in general.
- Claim 33: the p comparison (p = 1, p = 2, schedule) is from the multi-digit experiment (LTN p. 30, Fig. 15). The schedule was "the most promising approach"; p = 1 was also adequate from a learning perspective. The article no longer says the schedule was required.
- Claim 22 (Forth program induction): the differentiable Forth numbers in DeepProbLog's Table 1a are "reported by Bošnjak et al."; these are program-induction tasks, not inductive logic programming tasks. Claim 22 was dropped from the article for length.
