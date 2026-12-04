# theorem-proving-applications — fact sheet (batch 019)

## Scope

**This article answers:** how AI is applied to mathematical proof. It covers interactive proof assistants (Lean, Coq/Rocq, Isabelle) and the formal libraries they need (mathlib as the worked example); learned guidance inside proof search (a language model that proposes the next proof step, GPT-f; value functions trained on the prover's own output); benchmarks for formal proving (miniF2F) and what their numbers mean; olympiad geometry with a neuro-symbolic system trained on synthetic data (AlphaGeometry); why a formal checker matters when the proof comes from a machine; and one human–machine collaboration in research mathematics as its authors report it (Davies et al. 2021). A synthetic example shows a frequency-based tactic ranker cutting search effort in a tiny natural-deduction prover, with an independent checker verifying every proof and rejecting tampered ones.

**Neighbouring topics (catalogue IDs):**
- Published, link: `automated-theorem-proving` (resolution prover and certificate checker; do NOT re-explain resolution or certificates in depth), `resolution`, `propositional-logic`, `first-order-logic`, `unification`, `logic-theorist` (history), `godel-incompleteness`, `heuristic-search` (best-first), `beam-search`, `mcts`, `alphazero`, `self-play`, `next-token-prediction`, `decoder-only-models`, `verifiable-rewards` (checker defines reward), `process-supervision`, `reasoning-evaluation`, `benchmark-contamination`, `program-synthesis`, `code-generation` (published), `synthetic-data-generation`, `saliency-maps` (attribution used by Davies et al.), `smt`, `sat`, `llm-hallucinations`.
- Batch-019 siblings not yet published, inline code only: `scientific-discovery`, `human-ai-teaming`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `mathlib-community-2020-scoped-019` (new) | The mathlib Community, "The Lean Mathematical Library", CPP 2020 (ACM, doi 10.1145/3372885.3373824), arXiv:1910.09336v2 (16 Dec 2019). pdftotext, read in full: abstract; §1 intro and §1.1 history; §2 Lean; §3 contents and Table 1; §4 type classes (4.1–4.3); §5 linear algebra (skimmed code listings); §6 metaprogramming (6.1 simp, 6.2 tactics and automation, 6.3 lessons); §7 community (7.1 GitHub and Zulip, 7.2 projects); §8 comparison with other libraries (8.1–8.4); §9 conclusion. References only spot-checked. |
| `polu-gptf-2020-scoped-019` (new) | Stanislas Polu, Ilya Sutskever, "Generative Language Modeling for Automated Theorem Proving", arXiv:2009.03393v1 (7 Sep 2020; "Preprint. Under review."). pdftotext, read §§1–7 in full incl. Tables 1–12 and footnotes; references spot-checked. |
| `zheng-minif2f-2022-scoped-019` (new) | Kunhao Zheng, Jesse Michael Han, Stanislas Polu, "miniF2F: a cross-system benchmark for formal Olympiad-level mathematics", ICLR 2022, arXiv:2109.00110v2 (28 Feb 2022). pdftotext, read pp. 1–8 in full (abstract, §§1–5, Tables 1–3, Fig. 1 caption) and Appendix A Table 4 caption. Did not read the rest of Appendix A. |
| `trinh-alphageometry-2024-scoped-019` (new) | Trieu H. Trinh, Yuhuai Wu, Quoc V. Le, He He, Thang Luong, "Solving olympiad geometry without human demonstrations", Nature 625, 476–482 (published online 17 Jan 2024; open access, CC BY 4.0). Nature PDF, pdftotext: read main text in full (pp. 476–481, incl. Figs. 1–6 captions and Table 1) and Methods from "Geometry representation" through "AlphaGeometry framework and applicability to other domains" (incl. traceback, proof pruning, data generation and deduplication, model training, parallel proof search, effect of data and search, larger test set). Not read: Extended Data figures/tables themselves, Supplementary Information, rest of Methods after the four-ingredient list. |
| `davies-guiding-intuition-2021-scoped-019` (new) | Alex Davies et al. (14 authors), "Advancing mathematics by guiding human intuition with AI", Nature 600, 70–74 (published online 1 Dec 2021; open access). Nature PDF, pdftotext: read main text in full (abstract, framework with Fig. 1, Topology incl. Conjecture (1) and Theorem (2), Representation theory incl. theorem and conjecture, Conclusion; Figs. 2–5 captions). Not read: Methods, Supplementary Information, refs. 27 and 32 (the full proofs). |

No other source was read for this topic. Lean 4, Coq/Rocq and Isabelle are named only as systems mentioned in these papers.

## Key claims

1. mathlib is a community-built library of mathematics formalized in the Lean proof assistant; its paper is released under the collective name "The mathlib Community" because it describes a community effort with 73 contributors. [mathlib abstract, p. 1 footnote]
2. The paper characterises mathlib by dependently typed foundations, a focus on classical mathematics, a large hierarchy of structures, small- and large-scale automation, and distributed organisation. [mathlib abstract]
3. mathlib grew from 15k to 140k lines of code (excluding blank lines and comments) in the two years after it was split from Lean's core library in summer 2017; contributions came from 73 people and were managed by 11 maintainers. [mathlib §1.1]
4. Table 1 gives 140,085 lines and 34,168 declarations in the top-level source directories as of 12 December 2019; much of the library was then undergraduate-level mathematics, and analysis was described as a weaker point. [mathlib §3, Table 1]
5. In mathlib, tactics (automation such as simp, ring, linarith, norm_num, tidy) are written in Lean's own metaprogramming language, and the authors treat tactic development as part of library design. [mathlib §6, §6.3]
6. Projects built on mathlib include a formalization of the Ellenberg–Gijswijt cap set result (formalized in 2019), the independence of the continuum hypothesis, a definition of perfectoid spaces, and the sensitivity conjecture formalized within days in under 450 lines. [mathlib §7.2]
7. The mathlib paper compares Lean/mathlib with Mizar, HOL Light, Isabelle/HOL, Coq/SSReflect (Mathematical Components) and Metamath; it judges Isabelle's automation "much more powerful" than Lean's and mathlib's at that time. [mathlib §8, §8.3]
8. GPT-f (Polu & Sutskever, 2020) is an automated prover and proof assistant for the Metamath formal system that uses a decoder-only transformer to generate the next proof step given the current goal. [GPT-f abstract, §4.1–4.2]
9. The authors' motivation: a major limitation of automated provers relative to humans is generating original mathematical terms, which generation from language models might address. [GPT-f abstract]
10. GPT-f's proof search keeps a queue of open goals ordered by cumulative log-probability of the tactics leading to them; each expansion samples e = 32 tactics, and a search allows d = 128 expansions, with a = 4 attempts per statement during model comparison. [GPT-f §4.3.1]
11. A formal verifier (a Metamath kernel written in Python, with export to the official format for external checkers) is coupled to the search; search plus verifier together are what the authors call the GPT-f prover. [GPT-f §4.3.2]
12. Pre-training helped: the 700m-parameter model reached 31.58% of valid-set proofs from scratch, 39.61% after CommonCrawl pre-training and 42.56% after additional WebMath pre-training (GitHub, arXiv math, Math StackExchange). [GPT-f Table 7]
13. A value function trained on whether goals visited by earlier searches were eventually proved (an expert-iteration-style loop) raised the 700m model from 42.56% to 47.21% after two iterations. [GPT-f §4.7, Table 9]
14. The best model closed 56.22% of held-out test proofs (with d = 256, a = 32), versus 21.16% for the previous state of the art MetaGen-IL; on the valid set, doubling attempts from a = 16 to a = 32 still added 2.45 points. [GPT-f §1.1, Table 12]
15. GPT-f contributed 23 shortened proofs that were accepted into the main Metamath library; the authors describe this as, to their knowledge, the first time a deep-learning system contributed proofs adopted by a formal mathematics community. [GPT-f abstract, §6.1]
16. In the GPT-f proof assistant the authors formalized more than 200 theorems and exercises; they report that even mistaken suggestions often picked the right theorem with substitutions that were easy for humans to fix. [GPT-f §6.2]
17. miniF2F is a benchmark of 488 manually formalized Olympiad-type problem statements (AMC, AIME, IMO, plus high-school and undergraduate material including MATH), split into 244 test and 244 validation statements, targeting Metamath, Lean and (partially) Isabelle and HOL Light. [miniF2F abstract, §3, Table 1]
18. miniF2F's authors argue that library-specific train/test splits are not comparable across systems, motivating a cross-system benchmark; formalizing a statement took trained practitioners about 15 minutes on average. [miniF2F §1, §3]
19. Some problems resist faithful formalization: "find all …" problems are formalized with the answer supplied, turning them into proving that the given answer is correct, which can be much easier. [miniF2F §3]
20. On miniF2F-test, GPT-f on Metamath achieved Pass@1 1.3% and Pass@8 1.6%; a non-neural tidy baseline in Lean solved 18.0% (44/244 in its best setting); GPT-f/PACT in Lean achieved Pass@1 24.6% and Pass@8 29.2%. The authors attribute the Lean advantage mainly to access to high-level tactics. [miniF2F §4, Tables 2–3, §4.3.1]
21. miniF2F covers algebra, number theory and inequalities more than geometry and combinatorics, which are hard to formalize in most systems; the authors flag this as a limitation that may skew research. [miniF2F §3, §4.3.3]
22. AlphaGeometry is a neuro-symbolic prover for Euclidean plane geometry: a language model proposes auxiliary constructions and a symbolic deduction engine (deductive database DD plus algebraic rules AR) does deduction. [AlphaGeometry abstract, Fig. 1, "Combining language modelling and symbolic engines"]
23. It was trained without human demonstrations on 100 million unique synthetic theorems and proofs, about 9 million of which involve auxiliary constructions, produced by sampling random premises, running the deduction engine and tracing back dependencies. [AlphaGeometry main text, Methods "Parallelized data generation and deduplication"]
24. On IMO-AG-30 (30 IMO geometry problems from 2000 on that could be translated into its specialised geometry language; 75% of non-combinatorial geometry problems could be represented), AlphaGeometry solved 25, Wu's method 10, DD + AR alone 14, DD + AR with human-designed heuristics 18, and GPT-4 producing natural-language proofs 0. [AlphaGeometry Table 1, "An olympiad-level benchmark for geometry"]
25. The paper notes GPT-4's IMO results may be contaminated by public solutions in its training data, and that AlphaGeometry uses a much lower-level toolkit than humans, limiting readability; human comparison is only approximate because humans read natural-language statements. [AlphaGeometry "Geometry theorem prover baselines", "Proving results", Fig. 2 caption]
26. In the geometry language each proof step is logically and numerically verified; solutions for IMO 2000 and 2015 were translated to natural language and graded by the USA IMO team coach, who recommended full scores. [AlphaGeometry Methods "Geometry representation"; "Human expert evaluation"]
27. Traceback found an unused premise in the translated IMO 2004 P1, yielding a more general version of the translated theorem. [AlphaGeometry Fig. 5]
28. Davies et al. propose a framework in which mathematicians hypothesise a relation between objects, train a supervised model to test whether a pattern exists, and use attribution (gradient saliency) to see which inputs matter, then form and prove conjectures themselves. [Davies "Guiding mathematical intuition with AI", Fig. 1]
29. In knot theory this led to the natural slope and a proved theorem bounding |2σ(K) − slope(K)| by c·vol(K)·inj(K)^−3; the first conjecture (without the injectivity radius) had counterexamples the authors constructed. [Davies "Topology"]
30. In representation theory it led to a conjectured way to compute Kazhdan–Lusztig polynomials from hypercube decompositions of Bruhat intervals, computationally checked for about 3 million intervals up to S7 and more than 130,000 sampled from S8 and S9 but not proved. The authors note the framework needs large computable datasets. [Davies "Representation theory", "Conclusion"]

## Equations

Cumulative log-probability priority used for best-first proof search (GPT-f's ordering; our example uses it):

$$\operatorname{cost}(s)=\sum_{i=1}^{k}-\log p_\theta(t_i\mid g_i)$$

where state $s$ is reached from the root by tactics $t_1,\dots,t_k$, $g_i$ is the goal on which $t_i$ was applied, and $p_\theta$ is the model's probability for that tactic. Lower cost is expanded first.

Frequency-based tactic ranker (ours; a stand-in for a learned model):

$$p(t\mid g)=\frac{n(\phi(g),\kappa(t))+\alpha}{\sum_{\kappa'\in A(g)}\big(n(\phi(g),\kappa')+\alpha\big)}\cdot\frac{1}{m_{\kappa(t)}(g)}$$

where $\phi(g)$ is a coarse feature of the goal (its main connective and whether it is already a hypothesis), $\kappa(t)$ is the tactic's kind, $n$ counts how often that kind was used on goals with that feature in training proofs, $A(g)$ is the set of kinds applicable to $g$, $m_\kappa(g)$ is the number of applicable tactics of kind $\kappa$, and $\alpha=0.5$ is smoothing.

## Worked example (example.py; synthetic, deterministic, < 1 s)

A tiny intuitionistic natural-deduction prover for propositional formulas over p, q, r with connectives →, ∧, ∨. Tactics: assumption, intro, split, left, right, apply h, destruct h (∧ hypothesis), cases h (∨ hypothesis). Best-first search by cumulative −log p, budget 300 expansions, duplicate states skipped. Training theorems: 150 random tautologies (seed 19, truth-table filter); test: 150 others (seed 2019). Training proofs come from the uniform search itself (like GPT-f's iterated training on its own proofs). The checker re-implements each rule independently and replays the script.

Printed numbers to quote:
- training proofs found by uniform search: 119 of 150.
- learned counts: goal → not in hyps: intro 295, destruct 21, cases 10; atom goal already in hyps: assumption 169.
- uniform: solved 110/150, verified 110, total expansions 2478.
- learned: solved 111/150, verified 111, total expansions 1632.
- unsolved: uniform 39 with search space exhausted + 1 with budget used up; learned 39 exhausted + 0 budget.
- solved by both: 110; mean expansions uniform 14.3, learned 8.9; mean proof length uniform 5.82, learned 5.58.
- example theorem (the test theorem with the most uniform expansions among those both solved; chosen by that rule, not by hand): uniform 169 expansions, learned 111; learned proof has 17 steps.
- checker: valid proof True; with step 6 (an apply) replaced by assumption False; with last step deleted False.
- Peirce's law ((p→q)→p)→p: tautology True, proof found False, expansions 4 (space exhausted).

Design note to disclose: the tamper test originally replaced the last step with "assumption"; that step already was "assumption", so the check trivially passed. It was changed to replace the first "apply" step and to add a deleted-last-step test. The "unsolved" breakdown lines were added after the first run. Seeds 19 and 2019 were the first ones tried.

## Exercises (with answers)

1. (Understanding) Why do GPT-f and AlphaGeometry pair a neural model with a verifier or symbolic engine instead of letting the network write the whole proof? — The network proposes steps it cannot guarantee; the verifier/engine checks each step (GPT-f's Metamath kernel; AlphaGeometry's DD+AR with logically and numerically verified steps), so only valid proofs are accepted, and search can try many proposals cheaply.
2. (Hand calculation) A goal has candidates intro (kind count 295), destruct (21), cases (10) on feature (imp, not in hyps), one tactic of each kind, α = 0.5. Compute p(intro) and the cost increments. — Denominator 295.5 + 21.5 + 10.5 = 327.5. p(intro) = 295.5/327.5 ≈ 0.902, cost ≈ 0.103; p(destruct) ≈ 0.0656, cost ≈ 2.72; p(cases) ≈ 0.0321, cost ≈ 3.44. Uniform: each 1/3, cost ≈ 1.10.
3. (Boundary/counterexample) The search exhausts its space on Peirce's law, which is a tautology. Does that show the law is false? — No. The rules are intuitionistic and lack classical reasoning; the truth table says it is classically valid. "No proof found" means no proof in this calculus within the search; it says nothing about truth. Likewise a benchmark failure is not a disproof.
4. (Evidence judgment) miniF2F reports Lean GPT-f/PACT Pass@8 29.2% vs Metamath GPT-f 1.6%. Does this show the Lean model reasons better? — Not by itself. Same methodology, comparable compute, but Lean offers high-level tactics (nlinarith, etc.) that do much of the work; the authors attribute the gap mainly to that. Also "find all" problems are formalized with the answer given, and Pass@N depends on attempts.
5. (Transfer) You want to use AI to help prove lemmas in a new formal library with few existing proofs. What do the sources suggest? — Keep a formal checker in the loop; generate synthetic training data (GPT-f's synthetic arithmetic/ring proofs, AlphaGeometry's random premises with traceback); train on the prover's own verified proofs (value function loop); measure on held-out statements and report attempts and budget; watch for contamination.

## Chinese terminology

| English | 中文 |
|---|---|
| proof assistant / interactive theorem prover | 证明助手 / 交互式定理证明器 |
| formalization | 形式化 |
| formal library | 形式化数学库 |
| kernel / trusted kernel | 内核 / 可信内核 |
| tactic | 证明策略（tactic） |
| goal, subgoal | 目标、子目标 |
| premise selection | 前提选择 |
| proof search | 证明搜索 |
| best-first search | 最佳优先搜索 |
| value function | 价值函数 |
| expert iteration | 专家迭代 |
| auxiliary construction | 辅助构造 |
| symbolic deduction engine | 符号演绎引擎 |
| deductive database | 演绎数据库 |
| traceback | 回溯（traceback） |
| synthetic data | 合成数据 |
| pass rate, Pass@N | 通过率、Pass@N |
| natural deduction | 自然演绎 |
| intuitionistic | 直觉主义的 |
| tautology | 重言式 |
| Peirce's law | 皮尔士定律 |
| attribution / gradient saliency | 归因 / 梯度显著性 |
| conjecture | 猜想 |
| contamination | 数据污染 |

## Pitfalls for the writer

- GPT-f's 56.22% is on held-out Metamath set.mm theorems, not on competition problems. Its miniF2F Metamath result is 1.3%/1.6%.
- The miniF2F Lean numbers are for GPT-f/PACT (Han et al. 2021 methodology), not plain GPT-f.
- AlphaGeometry's 25/30 is on a translated, geometry-only subset in a specialised language, not the full IMO; the human comparison is approximate (paper's own caveat). Its proofs are checked by its own engine, not by Lean.
- "Expert review" in AlphaGeometry was one coach grading 2000 and 2015 solutions; do not generalise.
- Davies et al.: the KL result is a conjecture verified computationally, not a theorem; the knot result is a theorem with proof in a separate reference that was not read.
- mathlib numbers are as of 2019; do not present them as current size.
- The example's checker is ordinary Python, not a verified kernel; the ranker is a frequency table, not a neural network; results are a toy.
- Coq has been renamed Rocq; no source read states this, so write "Coq (now called Rocq)" only as a naming note without citation, or simply "Coq". Decision: write "Coq" as the sources do and mention Rocq only in aliases? Keep to "Coq" in prose.

## Checker corrections (2026-12-04, independent AI check)

- Train/test overlap: seeds 19 and 2019 produced two identical formulas in both the training and the test set. example.py now builds the test set with `exclude=train`. Updated printed numbers: uniform solved 109/150 (total expansions 2486), learned 110/150 (1640); unsolved 40 exhausted + 1 budget (uniform) and 40 + 0 (learned); 109 solved by both, mean expansions 14.5 vs 9.0, mean proof length 5.86 vs 5.62. Training counts, the example theorem (169 vs 111 expansions, 17 steps), the tamper tests and Peirce's law are unchanged.
- "Space exhausted" means no proof exists with these eight rules, not that the formula needs classical logic. The `apply` rule only uses a hypothesis whose conclusion equals the goal exactly, so the rule set is weaker than full intuitionistic logic; a separate checker run (G4ip decision procedure, not printed by example.py and not quoted in the article) found that some of the exhausted test tautologies are intuitionistically valid. The article now says only that they have no proof with these rules.
- Davies et al., Representation theory: the paper proves a theorem (every Bruhat interval has a canonical hypercube decomposition along extremal reflections from which the KL polynomial is computable) and conjectures that any hypercube decomposition works. The conjecture, not the whole result, is the unproved part; it was checked on about 3 million intervals up to S7 and more than 130,000 non-isomorphic intervals sampled from S8 and S9.
- AlphaGeometry: the GPT-4 contamination caveat is in the baselines discussion (search methods), not in "Proving results on IMO-AG-30"; the 75% figure is in "An olympiad-level benchmark for geometry" (main text says 75% of non-combinatorial geometry problems; Methods says 75% of all IMO geometry problems).
