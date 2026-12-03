# dagger — research fact sheet (batch 016)

Catalogue: `dagger|DAgger|Dataset aggregation` (robotics volume, `src/data/catalogue.txt` line 801).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources are 2010–2018; nothing time-sensitive. These sources say nothing about later DAgger variants with human gating, safety filters or large robot datasets — do not describe them.

## Scope

**This article answers:** what DAgger (Dataset Aggregation) does and why: the learner drives, the expert labels the states the learner actually visits, and all labels are aggregated; the β-mixture and its schedules; the predecessors it replaced (forward training, SMILe, SEARN) and why; the reduction to no-regret online learning (Follow-The-Leader); the exact guarantees — Theorem 2.2 (uTε), Theorems 3.1–3.4 (existence of a good policy in the sequence, infinite- and finite-sample), Lemma 4.1 and Theorem 4.1 — with their assumptions; what DAgger needs in practice (an expert who can label arbitrary states, interaction, validation to pick a policy); its original experiments; and its limits.

**Belongs to neighbours (link, do not re-teach):**
- [imitation-learning](/en/wiki/imitation-learning/) (published) — already presents BC vs DAgger on a two-lane tabular toy, the T²ε and uTε bounds, the telescoping identity, the mixture/aggregation equation, the "store the expert's label, not the executed action" point, query accounting, and existence-vs-final-iterate. **Do not repeat its example, exercises or its exact wording**; link to it for the basics and go deeper here on the online-learning reduction, the β schedule and Lemma 4.1, the finite-sample results, predecessors and experiments.
- `behavior-cloning` (this batch, written in parallel — inline code) — BC, the T²ε bound's conditions and tightness, ALVINN, multimodality. Here: one paragraph recap and link.
- [online-learning](/en/wiki/online-learning/) (published) — regret, Follow-The-Leader, online gradient descent; reuse, do not re-derive.
- [inverse-rl](/en/wiki/inverse-rl/), [offline-rl](/en/wiki/offline-rl/), [reinforcement-learning](/en/wiki/reinforcement-learning/) (published) — related.
- `teleoperation`, `robot-datasets`, `robot-safety` (this batch, not yet written) — pointers: an interactive expert is often a teleoperator; dangerous learner states are a safety issue.

## Kind and level

- kind: `concept`
- level: `advanced` (matches imitation-learning; the theorems and online-learning reduction are the core)

## Sources actually read

| id | what |
|---|---|
| `ross-dagger-aistats2011-scoped-015h` (existing ID, reused) | S. Ross, G. J. Gordon, J. A. Bagnell, "A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning", AISTATS 2011, JMLR W&CP 15: 627–635, official PMLR PDF (also arXiv:1011.0686v3, 16 Mar 2011, same text). Read pp. 627–632: abstract, §1, §2 preliminaries (notation, surrogate loss, eqs. 1–2, Theorem 2.1, footnote 1), §2.2 forward training, §2.3 SMILe, Theorem 2.2 with proof and footnote 2, §3 DAgger (Algorithm 3.1, β discussion, Theorems 3.1–3.4, footnote 3), §4.1 online learning (eq. 3), §4.2 Lemma 4.1, Theorem 4.1 with proof, finite-sample Theorem 4.2 with proof, §5 intro and §5.1 Super Tux Kart (Fig. 2, footnote 4). NOT read: §5.2 Super Mario Bros. beyond its heading, §5.3 OCR, §6 and references (pp. 633–635). Note: pdftotext drops the ε glyph; formulas checked with UTF-8 extraction. |
| `ross-bagnell-efficient-reductions-2010-scoped-016` | S. Ross, J. A. Bagnell, AISTATS 2010, JMLR W&CP 9: 661–668. Read pp. 661–665 (see `behavior-cloning`); used here for the interactive setting (p. 662), forward training (§3 p. 663), SMILe (§4 pp. 664–665, Lemma 4.2, Algorithm 4.1) and the SEARN query count (p. 664). |
| `osa-algorithmic-imitation-2018-scoped-016` | T. Osa et al., Foundations and Trends in Robotics 7(1–2) 2018, arXiv:1811.06711v1, printed pp. 59–65 for this topic: §3.4.3 teacher–student interaction, §3.4.3.1 SEARN and resets, §3.4.3.2 confidence-based autonomy (Algorithm 2), §3.4.3.3 DAgger (Fig. 3.3, Algorithm 3, footnotes 1–2), DaD (p. 65). Full reading recorded in `behavior-cloning`. |

Not read: Daumé III et al. 2009 (SEARN); Kakade & Langford 2002 (CPI); Kakade & Tewari 2009; Cesa-Bianchi et al. 2004; Hazan 2016; Chernova & Veloso 2009; Laskey et al. 2017; Venkatraman et al. 2015; Ross et al. 2013; AggreVaTe — known only through the citing texts.

## Key claims

Abbreviations: R11 = Ross, Gordon & Bagnell 2011 (journal pages 627–635); R10 = Ross & Bagnell 2010; OS = Osa et al. 2018.

**Problem and predecessors**
1. In sequential prediction such as imitation learning, future observations depend on earlier actions, violating the i.i.d. assumption of statistical learning; a classifier with error ε under the expert's state distribution can make as many as T²ε mistakes over T steps under its own distribution. [R11 abstract p. 627; §1 p. 627]
2. The ideal objective is to minimise the surrogate loss under the learner's own state distribution, π̂ = argmin_π E_{s∼d_π}[ℓ(s, π)]; because d_π depends on π and can only be sampled by running π, this is a non-i.i.d. problem whose objective is non-convex even when ℓ(s, ·) is convex. [R11 §2 eq. (1) p. 628]
3. The surrogate loss ℓ can be the 0-1 loss with respect to π*, or a squared or hinge loss; in some tasks ℓ and the task cost C coincide. [R11 §2 p. 628]
4. Forward training (Ross & Bagnell 2010) trains one policy per time step, each on the state distribution induced by the previously trained ones; it needs T iterations, cannot be stopped early, and is impractical when T is large or undefined. [R11 §2.2 p. 629; R10 §3 p. 663]
5. SMILe trains a stochastic mixture: at iteration n, π_n = π_{n−1} + α(1 − α)^{n−1}(π̂_n − π_0), so the probability of using the queried expert's action is (1 − α)^n; Ross & Bagnell showed α = O(1/T²) and N = O(T² log T) give near-linear regret for some problems. Its drawbacks: a stochastic policy, some mixture components worse than others, many iterations. [R11 §1 pp. 627–628; §2.3 p. 629; R10 §4 pp. 664–665]
6. SEARN-style methods need cost-to-go estimates from repeated resets to the same state; Ross & Bagnell estimate O(mAkT⁴ log T) expert queries over O(T³ log T) iterations, and note resets are impractical in the physical world. [R10 §4 p. 664; OS §3.4.3.1 p. 61]

**The cost bound that DAgger uses**
7. Theorem 2.2: let ℓ be the 0-1 loss (or an upper bound on it) and C ∈ [0, 1]. If E_{s∼d_π}[ℓ(s, π)] = ε and Q^{π*}_{T−t+1}(s, a) − Q^{π*}_{T−t+1}(s, π*) ≤ u for all actions a, all t ∈ {1, …, T} and all s with d_π^t(s) > 0, then J(π) ≤ J(π*) + uTε. Here Q^{π′}_t(s, π) is the t-step cost of executing π in s and then following π′. [R11 Theorem 2.2 p. 629]
8. The proof telescopes over policies that run π for the first t steps and the expert afterwards: J(π) = J(π*) + Σ_t E_{s∼d_π^t}[Q^{π*}_{T−t+1}(s, π) − Q^{π*}_{T−t+1}(s, π*)]. [R11 proof p. 629]
9. u can be O(T) in the worst case (then nothing is gained over BC); it is O(1) if the expert recovers within a few steps — e.g. for a rapidly (α-)mixing Markov chain with exponential decay rate δ, u = O(1/(1 − exp(−δ))); if C is the 0-1 loss with respect to the expert, u ≤ 1. [R11 p. 629 and footnote 2]

**The algorithm**
10. Simplest form: the expert's trajectories give a first dataset D and policy π̂₂; at iteration n, π̂_n collects more trajectories, they are added to D, and π̂_{n+1} is the policy that best mimics the expert on all of D. [R11 §3 pp. 629–630]
11. General form (Algorithm 3.1): D ← ∅; π̂₁ any policy; for i = 1…N: π_i = β_i π* + (1 − β_i) π̂_i; sample T-step trajectories with π_i; D_i = {(s, π*(s))} for the states visited by π_i with the expert's actions; D ← D ∪ D_i; train π̂_{i+1} on D; finally return the best π̂_i on validation. [R11 Algorithm 3.1 p. 630]
12. This is Follow-The-Leader: each new policy is the best in hindsight on everything seen so far. [R11 p. 630] Osa et al. call DAgger an "on-policy" approach to imitation (expert provides actions, the learner's behaviour provides the input distribution), crediting the phrasing to Laskey et al. 2017. [OS §3.4.3.3 p. 62 and footnote 1]
13. The mixture lets the expert choose controls part of the time while collecting data, because early policies trained on little data make many mistakes and visit states that become irrelevant as the policy improves. [R11 p. 630]
14. β schedule: typically β₁ = 1 (no initial policy needed); β_i = p^{i−1} gives an exponentially decaying expert probability like SMILe/SEARN; the only requirement is that the average β̄_N = (1/N) Σ_i β_i → 0; the parameter-free choice β_i = I(i = 1) "often performs best in practice". [R11 p. 630]
15. Any no-regret online algorithm can replace naive aggregation (e.g. gradient descent, exponentiated gradient) and keep the guarantees; Osa et al. note this is online, not stochastic, gradient descent because the data are not i.i.d. [R11 §4 p. 630; OS p. 64 and footnote 2; OS Fig. 3.3 caption p. 63]

**Guarantees and their assumptions**
16. Assumptions for the main results: ℓ strongly convex and bounded over Π; β_i ≤ (1 − α)^{i−1} for some α independent of T; ε_N = min_{π∈Π} (1/N) Σ_i E_{s∼d_{π_i}}[ℓ(s, π)], the true loss of the best policy in hindsight; Theorems 3.1–3.2 assume infinitely many sample trajectories per iteration. [R11 p. 630]
17. Theorem 3.1: if N is Õ(T), there exists π̂ in π̂_{1:N} with E_{s∼d_π̂}[ℓ(s, π̂)] ≤ ε_N + O(1/T). [R11 p. 630]
18. Theorem 3.2: if N is Õ(uT), there exists π̂ in π̂_{1:N} with J(π̂) ≤ J(π*) + uTε_N + O(1); if C equals or is bounded by ℓ, J(π̂) ≤ Tε_N + O(1). [R11 p. 630]
19. The guarantees are about some policy in the sequence (e.g. the one with the lowest loss under its own distribution); the same guarantee holds for picking one of π̂_{1:N} uniformly at random and running it for T steps. [R11 p. 630 and footnote 3]
20. Finite samples (m trajectories per iteration, ε̂_N = training loss of the best policy in hindsight on the sampled data): Theorem 3.3 — if N is O(T² log(1/δ)) and m is O(1), then with probability at least 1 − δ some π̂ in the sequence has E_{d_π̂}[ℓ] ≤ ε̂_N + O(1/T); Theorem 3.4 — if N is O(u²T² log(1/δ)), J(π̂) ≤ J(π*) + uTε̂_N + O(1). The authors suggest strong convexity could reduce N to Õ(T log(1/δ)). [R11 p. 630]
21. No-regret: an online algorithm with average regret (1/N)Σ ℓ_i(π_i) − min_π (1/N)Σ ℓ_i(π) ≤ γ_N, γ_N → 0; many algorithms achieve γ_N = Õ(1/N) for strongly convex losses. DAgger uses ℓ_i(π) = E_{s∼d_{π_i}}[ℓ(s, π)]. [R11 §4.1–4.2 p. 631, eq. (3)]
22. Lemma 4.1: ‖d_{π_i} − d_{π̂_i}‖₁ ≤ 2Tβ_i (π_i runs π̂_i on all T steps with probability (1 − β_i)^T); this beats the trivial bound 2 only when β_i ≤ 1/T. [R11 Lemma 4.1 p. 631]
23. Theorem 4.1: with n_β the largest n ≤ N such that β_n > 1/T and ℓ_max an upper bound on the loss, some π̂ in the sequence has E_{d_π̂}[ℓ(s, π̂)] ≤ ε_N + γ_N + (2ℓ_max/N)[n_β + T Σ_{i=n_β+1}^{N} β_i]; for β_i = (1 − α)^{i−1}, (1/N)[n_β + T Σ β_i] ≤ (1/(Nα))[log T + 1], negligible once N is Õ(T). [R11 Theorem 4.1 p. 631]
24. The authors stress this is weaker than reductions that need only a classifier: DAgger's analysis needs a no-regret method or a strongly convex surrogate loss. [R11 p. 631]
25. Theorem 4.2 adds an Azuma–Hoeffding term ℓ_max √(2 log(1/δ)/(mN)), so Nm of order T² log(1/δ) makes the generalisation error O(1/T). [R11 Theorem 4.2 pp. 631–632]

**Practice and experiments**
26. The interactive setting requires that the learner can act in the system and query the expert at any state; Ross & Bagnell note a teleoperated robot fits this setting. [R10 §1 p. 662]
27. Super Tux Kart (R11 §5.1): steering at 5 Hz from LAB colour features of a 25 × 19 resized image, a linear controller fitted by ridge regression (λ = 10⁻³), a human expert providing analog steering in [−1, 1] for each observed image; 1 lap (about 1000 data points) per iteration, 20 iterations; SMILe with α = 0.1, DAgger with β_i = I(i = 1). The supervised baseline did not improve as more expert data were collected; SMILe still fell off the track about twice per lap after 20 iterations; DAgger's policy never fell after 15 iterations and almost never after 5. [R11 §5.1 p. 632, Fig. 2, footnote 4]
28. Osa et al. also describe confidence-based autonomy (Chernova & Veloso 2009), where the learner requests a demonstration when its confidence falls below a threshold and the expert can correct wrong actions — another way to collect labels in learner-visited states. [OS §3.4.3.2 pp. 61–62]
29. Data as Demonstrator (DaD, Venkatraman et al. 2015) applies data aggregation to multi-step prediction, where prediction errors also cascade. [OS p. 65]

## Equations (identical in both languages)

DAgger's mixture and aggregation (R11 Algorithm 3.1):
$$\pi_i=\beta_i\,\pi^*+(1-\beta_i)\,\hat\pi_i,\qquad \mathcal D\leftarrow\mathcal D\cup\big\{(s,\pi^*(s)):\ s\ \text{visited by}\ \pi_i\big\},\qquad \hat\pi_{i+1}=\arg\min_{\pi\in\Pi}\sum_{(s,a^*)\in\mathcal D}\ell(s,\pi)$$
(The argmin form is the Follow-The-Leader reading of "train classifier on D".)

No-regret condition (R11 eq. 3), with ℓ_i(π) = E_{s∼d_{π_i}}[ℓ(s, π)]:
$$\frac1N\sum_{i=1}^{N}\ell_i(\pi_i)-\min_{\pi\in\Pi}\frac1N\sum_{i=1}^{N}\ell_i(\pi)\le\gamma_N,\qquad \lim_{N\to\infty}\gamma_N=0$$

Cost bound with recoverability constant u (R11 Theorem 2.2) and the DAgger guarantee (Theorem 3.2):
$$J(\pi)\le J(\pi^*)+uT\epsilon,\qquad \exists\,\hat\pi\in\hat\pi_{1:N}:\ J(\hat\pi)\le J(\pi^*)+uT\epsilon_N+O(1)\quad(N=\tilde O(uT))$$

Distribution gap caused by mixing (Lemma 4.1) and the general bound (Theorem 4.1):
$$\big\|d_{\pi_i}-d_{\hat\pi_i}\big\|_1\le 2T\beta_i,\qquad \min_{\hat\pi\in\hat\pi_{1:N}}\mathbb{E}_{s\sim d_{\hat\pi}}\big[\ell(s,\hat\pi)\big]\le\epsilon_N+\gamma_N+\frac{2\ell_{\max}}{N}\Big[n_\beta+T\sum_{i=n_\beta+1}^{N}\beta_i\Big]$$

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy only, deterministic, ~3.4 s; identical output under numpy 1.26.4 and 2.5.5. Same environment, expert and table learner as the `behavior-cloning` example: state (y, v), y_{t+1} = y_t + v_t, v_{t+1} = v_t + u_t + w_t, w ~ N(0, 0.02²); 5 steering actions; crash at |y| > 1 is absorbing with cost 1 per step (per-step cost in [0, 1]); 20 × 20 cells; expert constant per cell; table learner with "straight" default in unseen cells. T = 100; each iteration collects 5 trajectories and labels every visited (non-crashed) state with the expert; 8 iterations. Iteration 1 is the same 500 expert labels as the behaviour-cloning example for every method (so its J_test = 9.209 matches). Methods: **bc** (each iteration adds 5 more expert trajectories — equal label budget), **dagger-I** (β_i = I(i = 1)), **dagger-0.5** (β_i = 0.5^{i−1}). The mixture coin uses a separate random stream; labels are always the expert's action at the visited state. J = expected crash-steps per episode.

1. **One data seed (seed 0)**, J_test on 2000 test episodes (seed 200), J_val on 500 validation episodes (seed 5000):

| iter | bc labels / cells / J_test / ε_own | dagger-I labels / cells / J_test / ε_own | dagger-0.5 (β) labels / cells / J_test / ε_own |
|---|---|---|---|
| 1 | 500 / 14 / 9.209 / 0.0419 | 500 / 14 / 9.209 / 0.0419 | (1.0) 500 / 14 / 9.209 / 0.0419 |
| 2 | 1000 / 19 / 1.686 / 0.0074 | 917 / 35 / 1.151 / 0.0056 | (0.5) 1000 / 24 / 1.009 / 0.0053 |
| 3 | 1500 / 22 / 0.658 / 0.0029 | 1417 / 39 / 0.416 / 0.0018 | (0.25) 1500 / 28 / 0.229 / 0.0016 |
| 4–8 | up to 4000 / 22 / 0.658 / 0.0029 | up to 3917 / 39 / 0.416 / 0.0018 | (0.125…0.0078) up to 4000 / 28 / 0.229 / 0.0016 |

   J_val by iteration: bc 8.042, 1.692, 0.798 (then flat); dagger-I 8.042, 0.614, 0.308 (then flat); dagger-0.5 8.042, 0.614, 0.308 (then flat). Picked on validation (lowest J_val, earliest on ties): iteration 3 for all three (J_test 0.658, 0.416, 0.229); the last iterate is the same here. dagger-I has fewer labels (917 at iteration 2) because crashed episodes stop producing states. After iteration 3 nothing changes on this seed: the learner now behaves like the expert on the cells it visits, so it stops discovering new cells.
2. **Five data seeds**, 1000 test episodes, mean J_test (min–max) at equal label budgets:

| iteration (~labels) | bc | dagger-I | dagger-0.5 |
|---|---|---|---|
| 1 (~500) | 9.152 (5.437–12.980) | 9.152 (same data) | 9.152 (same data) |
| 2 (~1000) | 3.949 (1.967–6.479) | 2.406 (0.500–6.584) | 2.673 (0.462–6.584) |
| 4 (~2000) | 1.904 (0.954–4.090) | 1.559 (0.267–4.521) | 1.369 (0.005–4.521) |
| 8 (~4000) | 0.670 (0.198–0.954) | 0.237 (0.005–0.509) | 0.222 (0.005–0.492) |

   dagger-I is lower than bc on 4 of 5 seeds at iteration 2, 3 of 5 at iteration 4, 5 of 5 at iteration 8. Readings: on average DAgger reaches a given cost with fewer expert labels and ends lower, because its labels land in the cells the learner actually reaches (39 vs 22 cells on seed 0); but it is not better on every seed at every budget (worst seed at iteration 4: 4.521 vs 4.090), and on this toy neither β schedule dominates.
3. **Lemma 4.1 term** 2Tβ_i for β_i = 0.5^{i−1}, T = 100: 200, 100, 50, 25, 12.5, 6.25, 3.125, 1.5625, 0.78125 for i = 1…9 — no better than the trivial bound 2 until i = 8.

Writer: label as a synthetic table-learner toy; the multi-seed table is the honest summary (5 seeds is few). Do not claim DAgger is uniformly better.

## Exercises (with worked answers)

1. **Understanding.** Why does DAgger retrain on the union of all datasets rather than only on the newest iteration's data? Relate this to the analysis.
   *Answer:* Training only on the newest data would fit the current policy's state distribution and could forget states earlier policies visited — the next policy may then drift back there. Aggregating and fitting the best policy on everything seen is Follow-The-Leader, a no-regret online algorithm for strongly convex losses (R11 p. 630, §4). The guarantee rests on that no-regret property: the average loss of the sequence approaches that of the best single policy in hindsight across all the visited distributions. Any other no-regret learner (e.g. online gradient descent) would also do (R11 §4; OS p. 64).

2. **Hand calculation.** T = 100, β_i = 0.5^{i−1}, ℓ_max = 1. (a) Find n_β and the first i where Lemma 4.1 is non-trivial. (b) Evaluate (1/N)[n_β + T Σ_{i=n_β+1}^{N} β_i] for N = 100 and compare with the paper's bound (1/(Nα))[log T + 1] (α = 0.5, natural log). (c) What is the extra term in Theorem 4.1 for N = 8?
   *Answer:* (a) β_n > 1/T = 0.01 ⇔ 0.5^{n−1} > 0.01 ⇔ n − 1 < log₂100 ≈ 6.64, so n_β = 7; 2Tβ_i < 2 first at i = 8 (β₈ = 0.0078125, 2Tβ₈ = 1.5625). (b) Σ_{i=8}^{100} 0.5^{i−1} = 0.0078125 × 2 × (1 − 0.5^{93}) ≈ 0.015625; T × that = 1.5625; (7 + 1.5625)/100 = 0.0856. Bound: (1/(100 × 0.5))(ln 100 + 1) = (4.605 + 1)/50 = 0.112 ≥ 0.0856 ✓. (c) Σ_{i=8}^{8} β_i = 0.0078125, so (2/8)(7 + 0.78125) = 1.945 — large; with only 8 iterations the theorem's extra term is not small, which is why N must be of order T (up to logs).

3. **Boundary / counterexample.** A colleague reads Theorem 3.2 as "after N = Õ(uT) iterations, DAgger's final policy costs at most J(π*) + uTε_N + O(1), and since u is a constant, DAgger always beats BC." Find three problems.
   *Answer:* (i) The theorem is existential: some policy in π̂_{1:N} satisfies the bound (or a uniformly random pick, footnote 3), not necessarily the last one; the algorithm returns the best on validation (Algorithm 3.1). (ii) u is not a constant in general: it bounds the extra cost-to-go of one deviating action and can be O(T) — e.g. when a single wrong action leads to an unrecoverable crash, as in the example where a crash costs 1 for every remaining step (R11 p. 629). (iii) The assumptions — strongly convex bounded surrogate loss, infinite samples or the finite-sample conditions of Theorems 3.3–3.4, a decaying β — may not hold; and ε_N is the best-in-hindsight loss over the mixture of visited distributions, which can itself be large if the policy class cannot imitate the expert there. Empirically too: in the toy, DAgger beat BC at iteration 4 on only 3 of 5 seeds.

4. **Transfer / method choice.** For each case, say whether DAgger is applicable and what you would do: (a) the expert is a model-predictive controller in simulation; (b) the expert is a human teleoperator who can watch the robot and give corrective commands; (c) only a fixed log of past demonstrations exists; (d) the learner's early policies can damage the robot.
   *Answer:* (a) Ideal: the expert can label any state cheaply, so run DAgger (e.g. β_i = I(i = 1)) and select the policy on validation runs. (b) Possible — Ross & Bagnell note teleoperated robots fit the interactive setting (R10 p. 662) and Super Tux Kart used a human expert (R11 §5.1) — but labels cost human time; budget them and consider asking only in uncertain states (confidence-based autonomy, OS §3.4.3.2). (c) Not applicable: DAgger needs new labels on the learner's states; use BC (→ `behavior-cloning`) or offline RL. (d) Use the mixture with a larger β early so the expert controls most steps (R11 p. 630 motivates β by early mistakes), add safety limits (→ `robot-safety`), or run the learner in simulation first (→ `sim-to-real`). Note that Lemma 4.1 shows the collected distribution differs from the learner's own by up to 2Tβ_i.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| DAgger (Dataset Aggregation) | DAgger（数据集聚合） | catalogue; 数据集聚合 as in imitation-learning |
| expert / learner | 专家 / 学习者 | |
| mixture policy, mixing coefficient β | 混合策略，混合系数 β | |
| aggregate (datasets) | 聚合（数据集） | |
| query the expert, expert label | 查询专家，专家标签 | |
| interactive imitation learning | 交互式模仿学习 | |
| online learning | 在线学习 | |
| regret, no-regret | 遗憾，无悔（无遗憾） | 遗憾 as in online-learning, 无悔 as in imitation-learning |
| Follow-The-Leader | 跟随领先者（FTL） | |
| best policy in hindsight | 事后最优策略 | |
| strongly convex | 强凸 | |
| surrogate loss | 代理损失 | |
| stationary / non-stationary policy | 平稳 / 非平稳策略 | |
| deterministic / stochastic policy | 确定性 / 随机策略 | |
| forward training | 前向训练 | |
| SMILe (stochastic mixing iterative learning) | SMILe（随机混合迭代学习） | |
| cost-to-go | 剩余代价（代价到达值） | |
| recoverability constant u (our gloss) | 可恢复性常数 u | our gloss of u, not a source term |
| total variation / L1 distance | L1 距离 | |
| validation selection | 用验证集挑选 | |
| finite-sample guarantee | 有限样本保证 | |
| Azuma–Hoeffding inequality | Azuma–Hoeffding 不等式 | |
| on-policy | 同策略（on-policy） | Osa's term |

## Pitfalls for the writer

- All main guarantees are existential over the sequence π̂_{1:N} (or a uniform random pick); the paper returns the best policy on validation. Never write "the final DAgger policy is guaranteed…".
- State the assumptions: strongly convex and bounded surrogate loss over Π, β_i ≤ (1 − α)^{i−1} (or β̄_N → 0), infinite samples for Theorems 3.1–3.2, and the recoverability constant u for cost bounds. The 0-1 loss is not strongly convex — the cost bound links an upper-bounding surrogate to the 0-1 loss (Theorem 2.2 needs ℓ to upper-bound the 0-1 loss).
- "Linear in T" is uTε_N, and u can be O(T) (no gain over BC) — only O(1) when the expert recovers quickly.
- ε_N is the loss of the best policy in hindsight on the mixture of distributions visited during training, not BC's ε under the expert's distribution.
- β_i = I(i = 1) "often performs best in practice" is the authors' empirical remark, not a theorem; our toy shows no clear winner.
- The labels are the expert's actions at visited states, even when the executed action came from the learner (imitation-learning already makes this point — link rather than re-explain at length).
- Experiments: give Super Tux Kart details exactly (linear ridge controller, 25 × 19 LAB features, 1 lap ≈ 1000 points per iteration, 20 iterations, "never falls after 15 iterations"). We did not read the Mario or OCR sections; do not quote their numbers.
- Do not invent claims about human labelling latency or safety from these sources; if mentioned, present them as practical considerations, not sourced results.
- Don't reuse the imitation-learning article's two-lane example, its 416/800 query-count exercise or its "which label should be stored" exercise.
- arXiv v3 and the AISTATS PDF have the same content as far as we compared (abstract, §1); page locators are AISTATS journal pages 627–632.
