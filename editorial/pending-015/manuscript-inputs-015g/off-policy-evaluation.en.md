<h2 id="intuition">A log from a cautious policy can mislead an adventurous one</h2>

Suppose an old policy usually exits a two-stage task early. A proposed policy continues much more often and frequently chooses an action the old policy rarely took. Averaging the old returns answers how the old behavior performed, not how the proposed policy would perform.

Off-policy evaluation (OPE) estimates the return of a target policy from data collected by another behavior. It is a question about a specified policy, not itself a method for discovering a better one. The target can be learned on other data, but using the evaluation sample repeatedly to select it changes the statistical problem. [Fixed-policy evaluation and independence][dr]

Our original finite example has a true target return of −0.752 and behavior return of 0.4945. These truths are available because we constructed the simulator. The estimators only receive logs, their recorded action probabilities and a value model fit on separate logs. Some finite samples look reassuring while missing the rare harmful action entirely.

<h2 id="theory">Reweight actions without changing the environment</h2>

Assume independent complete trajectories, the same initial-state distribution and environment law, sufficient recorded state, and known behavior probabilities $\mu(a\mid s)$. The target $\pi$ and any fitted nuisance models are fixed relative to the evaluation sample. Whenever the target can take an action at a reachable history, the behavior must give that action positive probability. Under these assumptions, environment factors cancel from the trajectory likelihood ratio:

$$
\rho_t=\frac{\pi(a_t\mid s_t)}{\mu(a_t\mid s_t)},\qquad
w_t=\prod_{k=0}^t\rho_k,\qquad
\frac{p_\pi(\tau)}{p_\mu(\tau)}=w_{H-1}.
$$

For a finite common horizon, early terminal paths can be padded by zero rewards and absorbing-state ratios of one. In our code they are simply stopped at their true terminal transition. Changed initial distributions would require an additional correction; hidden information used by the behavior can also invalidate the stated cancellation. Positive probabilities on observed actions alone do not prove coverage of actions that never appear. [Importance sampling setup][tutorial] [Finite-horizon assumptions][dr]

With $N$ trajectories, trajectory importance sampling and per-decision importance sampling (PDIS) use different weights:

$$
\widehat J_{\mathrm{IS}}=\frac1N\sum_i w_{H-1}^{(i)}
\sum_{t=0}^{H-1}\gamma^t r_t^{(i)},\qquad
\widehat J_{\mathrm{PDIS}}=\frac1N\sum_i\sum_{t=0}^{H-1}
\gamma^t w_t^{(i)}r_t^{(i)}.
$$

An early reward does not depend on later sampled actions. PDIS removes those later factors from that reward's weight. Both estimators are unbiased under the fixed-target and correct-probability assumptions, but products of ratios can make variance very large. “Unbiased” describes an expectation over datasets, not the accuracy of this particular estimate. [IS and step-wise IS][dr]

Weighted or self-normalized IS divides by the observed total weight:

$$
\widehat J_{\mathrm{WIS}}=
\frac{\sum_i w_{H-1}^{(i)}G_i}{\sum_i w_{H-1}^{(i)}},\qquad
G_i=\sum_t\gamma^t r_t^{(i)}.
$$

It is generally biased at finite $N$. If there is one trajectory and its weight is positive, the weight cancels and WIS equals that trajectory's observed return. In this example its expectation is then 0.4945 rather than −0.752. Normalization can stabilize estimates, but stability is not unbiasedness. A zero denominator must be reported, not replaced with a fabricated zero estimate. [WIS][dr]

A direct method instead fits an approximate value function. Its state value is the target-policy average of its action values, and its estimate averages initial-state predictions:

$$
\widehat V(s)=\sum_a\pi(a\mid s)\widehat Q(s,a),\qquad
\widehat J_{\mathrm{DM}}=\frac1N\sum_i\widehat V(s_0^{(i)}).
$$

Time-to-go must be part of the state or value index when a finite-horizon problem revisits the same physical state at different times. A direct method can be wrong because of model misspecification or missing data even when its output barely varies between datasets. [Regression estimators][dr]

<strong>Doubly robust does not mean immune to two errors.</strong> In a one-step contextual problem, let $q$ be the true conditional mean reward, $\widehat q$ an independently fitted reward model, and $\widehat\mu$ a positive propensity model. Conditional on the context, the bias of the DR combination is:

$$
\mathbb E_\mu\left[
\sum_a\pi(a)\widehat q(a)+\frac{\pi(A)}{\widehat\mu(A)}(R-\widehat q(A))
\right]-\sum_a\pi(a)q(a)
=\sum_a\pi(a)\left(1-\frac{\mu(a)}{\widehat\mu(a)}\right)
\big(\widehat q(a)-q(a)\big).
$$

This identity shows why an exact propensity model or exact reward model cancels the bias in this fixed-nuisance setting. Estimated functions are not automatically exact; consistency statements need their own conditions. Correlation with the evaluation sample can also invalidate this simple calculation. The cited sequential paper distinguishes the unknown-propensity asymptotic motivation from its known-probability variance analysis. [Bandit DR and independence][dr]

For sequential decisions, correct each predicted action value with a weighted temporal residual:

$$
\widehat J_{\mathrm{DR}}=\frac1N\sum_i\left[
\widehat V(s_0^{(i)})+
\sum_t\gamma^t w_t^{(i)}
\left(r_t^{(i)}+\gamma(1-d_t^{(i)})\widehat V(s_{t+1}^{(i)})
-\widehat Q(s_t^{(i)},a_t^{(i)})\right)
\right].
$$

With correct ratios, the predicted-value terms cancel in expectation even if the independent Q-model is inaccurate. With an exact target Q-function, the residuals have conditional mean zero even under a fixed incorrect positive propensity model. Those observations do not recover an unknown action's reward from a structurally unsupported log. The equivalent backward recursion, with zero continuation at the terminal boundary, is:

$$
D_H=0,\qquad
D_t=\widehat V(s_t)+\rho_t\left[
 r_t+\gamma(1-d_t)D_{t+1}-\widehat Q(s_t,a_t)
\right].
$$

Setting $\widehat Q=0$ makes DR equal PDIS. A good Q-model can reduce action-selection variance, but cannot remove all transition or reward randomness. Independent exact-path checks for our stochastic task give single-trajectory variances of about 17.0981 for DR with the true Q-function and 84.6596 for PDIS. These are analytic finite-distribution calculations, not variances estimated from eight runs. [Sequential DR and variance][dr]

Two diagnostics answer narrower questions than “is the estimate trustworthy?” For final trajectory weights, and for per-trajectory IS, PDIS or DR values $Z_i$:

$$
\mathrm{ESS}=\frac{(\sum_iw_i)^2}{\sum_iw_i^2},\qquad
\widehat{\mathrm{SE}}(\bar Z)=\frac{s_Z}{\sqrt N},\qquad
s_Z^2=\frac1{N-1}\sum_i(Z_i-\bar Z)^2.
$$

ESS measures concentration among observed weights; it does not inspect unseen actions. The standard error is a sample estimate under the independence assumptions. Heavy weights and a small sample make an automatic normal confidence interval unreliable; rigorous bounds also need bounds or tail assumptions on the estimator itself. Counting correlated transitions as independent trajectories would shrink an error bar without creating information. [Confidence intervals and remaining variance][dr]

<h2 id="implementation">Fit the value model on different trajectories</h2>

The target action probabilities are `[0.2, 0.8]` at the entrance and `[0.3, 0.7]` at the second decision. The behavior uses `[0.7, 0.3]` and `[0.95, 0.05]`. Exiting earns 0.4. Unlike the deterministic example in the offline-RL article, continuing costs 0.05, and the final reward is a mean of 1 or −2 plus equiprobable noise −1 or +1. Discount is 0.9.

These numbers give target value $0.2\times0.4+0.8[-0.05+0.9(0.3\times1+0.7\times(-2))]=-0.752$. The rare final action has ratio $0.7/0.05=14$; after the continuing entrance action its trajectory weight is $(0.8/0.3)\times14\approx37.3333$. A single such trajectory can dominate 64 samples.

Each run fits a tabular target Q-model on 256 independently generated trajectories, then evaluates on a separate set of 64. Two backward fitting passes suffice for this two-stage graph. An unobserved pair retains a declared zero prior, not a claim that its true value is zero. The target is fixed throughout; the evaluation set does not choose the model or policy.

The program calculates DM, IS, PDIS, DR, WIS, trajectory ESS, plug-in standard errors, and an IS variant that caps the final weight at 5. Capping changes the estimator and generally introduces bias. Full per-trajectory values remain in `experiment()`; the CLI omits them from its summary. The check of population overlap uses the simulator's known behavior table. Real logs cannot always certify that condition merely from their observed propensities.

For $N$ trajectories of length at most $H$ and a supplied Q-model, these estimators use $O(NH)$ time and $O(N)$ stored per-trajectory summaries. This small implementation's value fitting repeatedly scans the logged transitions for each table cell, so its cost also includes the number of states and actions; it is not a scalable fitting library. No new target-policy rollout is used to produce an estimate. `exact_value` is a separate teaching oracle for comparison.

{{PROGRAM}}

All eight runs use the same fixed target and behavior, with new fitting and evaluation streams. The true target value is −0.752 in every row; displayed numbers are rounded to five decimals.

| Seed | IS | DR | WIS | ESS |
|---|---:|---:|---:|---:|
| 0 | −1.40501 | −1.33109 | −1.43721 | 2.78205 |
| 1 | −0.23490 | −0.21931 | −0.22248 | 3.23222 |
| 2 | 0.30714 | −0.89656 | 0.69458 | 48.48364 |
| 3 | −1.34862 | −1.32063 | −1.30964 | 3.07861 |
| 4 | 0.26466 | −0.75230 | 0.62301 | 48.42475 |
| 5 | −2.94724 | −1.80166 | −1.86234 | 3.66020 |
| 6 | 0.29323 | −0.70742 | 0.71972 | 48.53207 |
| 7 | −2.45320 | −0.22622 | −1.13499 | 4.56001 |

In seed 0, PDIS is −1.39646, while capped IS is −0.01569; the smoother-looking capped result is far from the truth. The logged entrance counts are 50/14 and final-action counts 13/1. Seeds 2, 4 and 6 see no rare harmful final action, yet their empirical ESS values are near 48. The absence of a large observed weight does not prove the absence of a coverage problem.

The independent tests enumerate all five possible paths and their probabilities, including reward noise. They verify exact expectations with deliberately wrong Q-models, correct Q with wrong propensities, failure when both are wrong, residual variance, normalization bias and clipping bias. Eight random runs illustrate finite-sample behavior; they cannot by themselves prove unbiasedness.

<h2 id="limitations">An estimate and a deployment decision are different objects</h2>

The example has known propensities, complete short trajectories, a fixed initial state and a stable fully observed environment. In practice, action probabilities may not be recorded, observations may omit variables used by the behavior, and logging conditions may change. Replacing a missing propensity with an empirical frequency does not automatically restore the likelihood-ratio assumptions.

Separate model fitting, policy selection and final evaluation. Cross-fitting nuisance models can help use data efficiently while holding the target fixed. If each fold instead evaluates a different newly trained target, the average need not estimate the final policy trained on all data. Repeatedly picking the best noisy OPE score also creates selection bias.

WIS and clipping trade variance against bias; DR can still have enormous variance with good nuisance models. Report the estimand, overlap assumptions, data split, weight distribution and uncertainty method together. A plausible score or narrow heuristic error bar is not a guarantee of safe deployment.

<h2 id="exercises">Which part of the estimate deserves doubt?</h2>

1. The target takes a rare action with probability 0.7 and the behavior with probability 0.05. The preceding action has target/behavior probabilities 0.8/0.3. What weight applies to the final reward, and why should an earlier reward use less history?

   <strong>Answer:</strong> The final prefix weight is $(0.8/0.3)(0.7/0.05)=37.3333\ldots$. PDIS uses only $0.8/0.3$ on the preceding reward because that reward arrives before the second action. Multiplying by the later ratio adds irrelevant sampling variation to it.

2. With a single trajectory and a positive target weight, WIS gives its observed return. Is it unbiased for the new policy in this experiment?

   <strong>Answer:</strong> No. The ratio cancels, so its expectation is the behavior value 0.4945 rather than target value −0.752. This is an explicit finite-sample counterexample; consistency as sample size grows is a different statement.

3. An estimated Q-function is exactly correct. Must every DR sample equal the true policy value? What does Q equal to zero produce?

   <strong>Answer:</strong> No. Real rewards here still fluctuate by ±1; their weighted residuals do not vanish sample by sample. Exact enumeration gives positive DR variance about 17.0981. With Q identically zero, the DR expression reduces to PDIS, not to an accurate direct model.

4. A run has ESS near 48 out of 64, but no rare harmful action in its evaluation set. Can it establish good target-policy performance? What should happen when every final target weight is zero?

   <strong>Answer:</strong> The ESS only describes the weights that appeared, so it cannot certify coverage or performance; this pattern actually occurs in seeds 2, 4 and 6. When all final weights are zero, WIS is undefined: the code reports `None` and ESS zero. More relevant data or explicitly justified assumptions are needed, not a fabricated estimate of zero.

<h2 id="research">The correction is statistical, not a substitute for evidence</h2>

The 2016 paper extends the bandit DR idea to sequential decisions and makes the independence requirement explicit. The offline-RL tutorial places these estimators alongside other ways of using a fixed dataset. Their mathematical statements apply under the assumptions actually supplied; neither source makes finite logged data reveal every unobserved consequence. [Sequential DR paper][dr] [Offline tutorial][tutorial]

Read [importance sampling](/en/wiki/importance-sampling/) for the basic change of distribution, [policy evaluation](/en/wiki/policy-evaluation/) for Bellman-based values, and [offline reinforcement learning](/en/wiki/offline-rl/) for the separate problem of learning a policy. The two teaching programs share a two-stage structure but intentionally differ in continuing cost and reward noise.
