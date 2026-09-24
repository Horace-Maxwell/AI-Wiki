<h2 id="intuition">What evidence would justify replacing the current policy?</h2>

A new algorithm has a higher mean score, mostly from one task where scores can become very large. Another is steadier on ordinary tasks. Would the ranking survive four new training seeds? RL evaluation concerns performance and uncertainty under an explicit protocol, not the most attractive training curve.

A real project should fix its comparison set first: random policy, simple rule-based controller, current version and candidate algorithm, under the same environment version, observation/action interface and comparable budgets. Record environment steps, gradient updates, wall-clock time, hardware and tuning costs, and specify checkpoint selection. Different resource measures answer different questions; higher scores do not automatically imply lower cost.

This article supplies <strong>original synthetic evaluation data</strong>, without training any real RL algorithm. A is relatively uniform across six tasks; B scores particularly highly on the last task. Each algorithm has four independent synthetic training outcomes per task, each followed by ten evaluation episodes. We compute normalization, robust metrics, profiles and bootstrap intervals to expose how averages change conclusions. [Evaluation with few runs][statistics]

<h2 id="theory">Identify the random unit before selecting a metric</h2>

Training seeds change the learned policy. Evaluation episodes for one fixed policy reflect environment and execution randomness. Let m index tasks, n training runs and e evaluation episodes. First average episode returns for each training outcome:

$$
x_{m,n}=\frac1E\sum_{e=1}^{E}R_{m,n,e},
\qquad m=1,\ldots,M,\quad n=1,\ldots,N.
$$

Ten episodes share the same trained policy; they are not ten independent training seeds. More episodes reduce measurement noise for that policy but do not replace retraining. A shared multitask model can also create cross-task correlations. Our example explicitly assumes independently trained outcomes for each task, so its resampling scheme is not automatically suitable for that design.

When reward scales differ across tasks, define meaningful references first. For higher-is-better scores, our example uses a random baseline and a reference score:

$$
z_{m,n}=\frac{x_{m,n}-b_m}{h_m-b_m},\qquad h_m>b_m.
$$

A zero denominator is undefined, and a reversed reference changes direction; the program rejects both. It does not silently clip scores above one or below zero. Negative scores can indicate performance below baseline, and values above one exceed the reference. Uncertainty in estimated reference scores would also need analysis; we treat them as known constants here.

For a fixed task set with equal run counts, common aggregates include the overall mean, the median of task means and the interquartile mean, IQM, pooling runs and tasks. Sort K=MN scores and let q be the floor of K/4:

$$
\bar z=\frac1{MN}\sum_{m,n}z_{m,n},\quad
\operatorname{MedTask}=\operatorname{median}_m\left(\frac1N\sum_nz_{m,n}\right),\quad
\operatorname{IQM}=\frac1{K-2q}\sum_{j=q+1}^{K-q}z_{(j)},\quad q=\lfloor K/4\rfloor.
$$

MedTask is not the median of all scores. IQM averages after removing approximately the bottom and top quarters, reducing outlier influence; it is not universally the best business metric. A rare critical task still needs individual inspection. Unequal run counts also require checking task weights rather than pooling every log entry indiscriminately. [Metric definitions and implementation][rliable]

Two other questions are how far performance falls short of a target and how often A beats B on the same task. Below the gap uses target τ and improvement probability assigns half credit to ties:

$$
G_\tau=\frac1{MN}\sum_{m,n}\max(\tau-z_{m,n},0),\qquad
P_{A>B}=\frac1M\sum_m\frac1{N_A N_B}\sum_{i,j}
\left[\mathbf1\{z^A_{m,i}>z^B_{m,j}\}+\tfrac12\mathbf1\{z^A_{m,i}=z^B_{m,j}\}\right].
$$

The gap prevents performance far above target from canceling shortfalls elsewhere; the target needs a reason. Improvement probability ignores the magnitude of gains: frequent small wins can coexist with occasional large losses. The fixed library's docstring abbreviates the quantity as P(A>B), while its Mann–Whitney implementation includes half-tie credit. We state the implemented definition explicitly. [Metric implementation][rliable]

A performance profile shows the fraction of runs exceeding each threshold rather than reducing everything to one aggregate:

$$
\widehat F(\tau)=\frac1M\sum_{m=1}^{M}\frac1N\sum_{n=1}^{N}\mathbf1\{z_{m,n}>\tau\}.
$$

The inequality is strict. One extreme run changes the value at any threshold by at most 1/(MN), unlike its unbounded influence on a mean. Crossing curves imply that preferences can depend on the threshold. The paper's main equation on page seven averages tasks with 1/M; nearby prose has a 1/N typographical discrepancy. We use the task-average definition. [Performance profiles][statistics]

Fixed-task stratified bootstrap resamples training outcomes independently <strong>within each task</strong>. Recompute statistic T for each resample and take percentiles:

$$
z^{*(b)}_{m,n}=z_{m,I^{(b)}_{m,n}},\quad
I^{(b)}_{m,n}\sim\operatorname{Uniform}\{1,\ldots,N\},\qquad
\mathrm{CI}_{0.95}=[Q_{0.025}(T^*),Q_{0.975}(T^*)].
$$

For two independent algorithms, we resample each and calculate the IQM difference, rather than replacing difference analysis with overlap of two separate intervals. A genuinely paired design should preserve the relevant association; using the same integer seed does not automatically establish valid pairing. Resampling tasks as well changes the estimand, from run uncertainty on fixed tasks toward sensitivity to the task collection. [Stratification and estimands][rliable]

A nominal 95% interval does not mean this realized interval has a 95% probability of containing a random true parameter. The frequentist interpretation concerns coverage over repeated experiments. Four training outcomes may poorly approximate the population, and bootstrap can miss unseen failure modes. More resamples reduce computational approximation noise, not uncertainty arising from too few independent runs. [Small-sample coverage limits][statistics]

Finally, choosing the highest-scoring checkpoint or best seed introduces selection bias. Even if each fixed candidate is estimated without bias, their maximum satisfies:

$$
\mathbb E[\max_j\widehat J_j]\ge\max_j\mathbb E[\widehat J_j].
$$

This follows from convexity of the maximum and does not require independent candidates. Prespecify selection and separate selection data from final evaluation. Final training performance and the highest test score observed throughout training are not directly comparable ranking protocols.

<h2 id="implementation">See a ranking reversal in the same data</h2>

The code uses only the Python standard library. For each task and training run, it draws a latent performance, then ten evaluation episodes, retaining both raw and normalized scores. Training standard deviations are 0.15 for A and 0.25 for B; episode noise has standard deviation 0.1. B's final-task population mean of five is a deliberate high-score component, not a real algorithm result.

Each seed uses one thousand fixed-task stratified bootstrap replications and retains all statistic draws. As a counterexample, another interval incorrectly treats A's forty episodes per task as independent units: its mean point estimate stays the same while the interval narrows. This comparison uses the mean only, avoiding a simultaneous hidden change of estimand.

{{PROGRAM}}

At seed zero, means are A=0.98728 and B=1.51410, while IQMs are A=0.98828 and B=0.85444. A's half-tie improvement probability over B is about 0.541667; this does not establish that A is unambiguously better overall. The IQM-difference interval crosses zero.

| Seed | IQM difference A−B | Nominal 95% lower bound | Nominal 95% upper bound |
|---|---:|---:|---:|
| 0 | 0.13384 | −0.04031 | 0.29405 |
| 1 | 0.20304 | 0.09914 | 0.30227 |
| 2 | 0.11682 | −0.01572 | 0.21615 |
| 3 | 0.07481 | −0.04827 | 0.20748 |
| 4 | 0.25286 | 0.12065 | 0.38836 |
| 5 | 0.20845 | 0.08617 | 0.34298 |
| 6 | 0.06764 | −0.04139 | 0.17609 |
| 7 | 0.18590 | 0.04221 | 0.33372 |

At seed zero, the appropriate-unit A-mean interval is approximately [0.93838,1.03165], versus [0.96756,1.00697] under false episode independence. The narrower interval is not stronger evidence; its independence model is wrong. The synthetic A population mean is known to be 0.966667. Even the training-unit intervals miss it for seeds two, three and six. Eight experiments do not estimate actual coverage reliably, but they demonstrate why a nominal small-sample interval is not a guarantee.

Each algorithm has twenty-four synthetic training units and 240 evaluation episodes; together there are forty-eight units and 480 episodes, with no actual RL training. One IQM sort costs O(K log K), giving approximately O(BK log K) for B bootstrap replications. The program additionally resamples for the false-independence example and retains all draws, using O(B) statistic storage. Larger datasets can use streaming summaries while preserving inputs, protocol and seeds.

<h2 id="limitations">An interval cannot choose the business objective</h2>

If one task is the business priority, uniformly averaging six tasks may answer the wrong question. If outcomes share training across tasks, independent column resampling destroys correlation. Specify task weights, budgets and the estimand before discussing interval algorithms.

Nearly equal normalization references amplify noise. Environment versions, termination rules and time limits also affect returns. Define failed-run handling in advance rather than silently discarding NaNs or training crashes and treating survivors as the algorithm's full behavior. Our example rejects nonfinite scores; real reporting should also describe failure frequency and causes.

Profiles can have per-threshold intervals, but pointwise 95% bands are not simultaneous 95% coverage of the entire curve. This program computes profile points at the listed thresholds without full confidence bands. Statistical uncertainty, distribution changes, tuning selection and implementation errors are distinct issues.

These tasks are synthetic and cannot evaluate actual algorithms or announce leaderboard changes. The fixed rliable version's random-state interface differs from its internal global random calls. We use independent Random instances for this program's declared seed scope, without claiming to have executed upstream code.

<h2 id="exercises">Which experiment are you repeating?</h2>

1. What happens if four training seeds with ten evaluation episodes each are treated as forty independent training runs?

   <strong>Answer:</strong> Correlation from sharing a trained policy is underestimated, potentially producing overly narrow intervals. There are still four independent training outcomes. More episodes measure those four policies more precisely, rather than creating another thirty-six policies.

2. Across six tasks, A always scores one, while B scores 0.7 on the first five and five on the last. Which has the higher mean and IQM? Assume four repetitions per task.

   <strong>Answer:</strong> B's mean is (5×0.7+5)/6≈1.416667, exceeding A's one. Removing six scores from each end of the twenty-four pooled scores leaves B with only 0.7s, so its IQM is 0.7 versus A's one. The ranking differs because the metrics treat an exceptional task differently.

3. All scores of two algorithms are identical. What is their half-tie improvement probability, and does it represent a half-sized performance gain?

   <strong>Answer:</strong> It is 0.5, reflecting symmetric credit for ties, not a gain magnitude. Improvement probability does not measure how large a score difference is.

4. Can increasing bootstrap replications from one thousand to one hundred thousand make four original seeds as informative as one hundred thousand training runs?

   <strong>Answer:</strong> No. It more precisely approximates resampling from the same four outcomes. Unseen failures or behavioral modes may remain absent. More independent training, or stronger defensible modeling assumptions, is still needed.

<h2 id="research">Attach the conclusion to its protocol</h2>

The statistical-precipice paper shows how few runs, aggregates and selection protocols affect inference. Its particular Atari rankings and run requirements depend on those tasks and protocols, not a universal threshold. [Paper scope][statistics] rliable provides metric and stratified-resampling references; inspect matrix axes, task weighting, ties, random streams and interval interpretation when reading it. [Fixed implementation][rliable]

A useful report includes every task and seed, environment and budget, checkpoint selection, normalization references, aggregates and uncertainty methods. Letting readers recompute results and change reasonable assumptions is more useful than a highest score without context.
