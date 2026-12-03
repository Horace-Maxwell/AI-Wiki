# diffusion-policy — research fact sheet (batch 016)

Catalogue: `diffusion-policy|扩散策略|Diffusion policies` (robotics volume, `src/data/catalogue.txt` line 802).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. All sources are 2020–2026 arXiv versions; the exact version read is named for each, and every number below comes from that version only.

## Scope

**This article answers:** what a diffusion policy is (a visuomotor policy that generates actions by running a conditional denoising diffusion process in action space, conditioned on observations); why it was introduced (multimodal demonstrations, sequential correlation, high-precision actions); the DDPM update and noise-prediction loss as Chi et al. adapt them; the three design decisions that make it work on robots (closed-loop action-sequence prediction with receding horizon: T_o, T_p, T_a; observations as conditioning rather than as part of the generated sample; CNN vs time-series transformer backbone); fast inference with DDIM (100 training steps, 10 inference steps); why it handles multiple modes and commits to one per rollout; its training stability compared with implicit (energy-based) policies; the linear-system sanity check; position vs velocity control; reported results and their limits; action chunking in ACT as a close relative (temporal ensembling); flow matching as a sibling generator used in π0; diffusion policies as a standard backbone in dataset papers (DROID).

**Belongs to neighbours (link, do not re-teach):**
- [diffusion-models](/en/wiki/diffusion-models/), [ddpm](/en/wiki/ddpm/), [ddim](/en/wiki/ddim/), [score-matching](/en/wiki/score-matching/) (published) — the generative-model machinery. Here only the action-space adaptation; one equation block for the DDPM step and loss.
- [flow-matching](/en/wiki/flow-matching/) (published) — π0's continuous action head; one paragraph here, detail in `vision-language-action`.
- [imitation-learning](/en/wiki/imitation-learning/) (published) and `behavior-cloning` (this batch, inline code) — diffusion policy is trained as behaviour cloning; compounding error and the T²ε bound live there. One sentence each.
- [gaussian-mixtures](/en/wiki/gaussian-mixtures/) (published) — the mixture-density alternative (LSTM-GMM baseline).
- [model-predictive-control](/en/wiki/model-predictive-control/) (published) — receding-horizon execution is the same idea; one sentence.
- [transformer](/en/wiki/transformer/) (published) — the time-series diffusion transformer backbone.
- `vision-language-action`, `robot-datasets`, `teleoperation`, `embodied-evaluation` (this batch, inline code) — one-line pointers.

## Kind and level

- kind: `concept`
- level: `advanced` (diffusion-models and imitation-learning are both `advanced` in topic-guides.json)

## Sources actually read

| id | what |
|---|---|
| `chi-diffusion-policy-v5-scoped-016` (new) | C. Chi, Z. Xu, S. Feng, E. Cousineau, Y. Du, B. Burchfiel, R. Tedrake, S. Song, "Diffusion Policy: Visuomotor Policy Learning via Action Diffusion", arXiv:2303.04137 **v5 (14 Mar 2024)**, the extended journal version of the RSS 2023 paper (arXiv comment). PDF read via text extraction: abstract and §1 (pp. 1–2), §2.1–2.3 with Eqs. 1–5 (pp. 2–3), §3.1–3.4 (pp. 3–4), §4.1–4.5 with Eqs. 6–9 (pp. 4–8), §5 opening and §5.1 Robomimic/Push-T descriptions, Tables 1–2 (pp. 8–9), §5.3 key findings (p. 10), §6.1 real-world Push-T result analysis (p. 11), §9 limitations and §10 conclusion (pp. 13–15). Not read: §5.2, §5.4 ablations on architectures and pretraining, §6.2–§7 (other real-world and bimanual tasks), appendix, Table 3 details beyond the header. |
| `diffusion-ddpm-v2-method` (existing ID, reused) | J. Ho, A. Jain, P. Abbeel, "Denoising Diffusion Probabilistic Models", arXiv:2006.11239 **v2 (16 Dec 2020)**. Read pp. 2–4: §2 forward process and Eq. 4 (closed-form q(x_t|x_0)), §3.2 choice σ_t² = β_t or β̃_t ("similar results"), Eqs. 8–11, Algorithms 1 (training) and 2 (sampling). Not read: §4 experiments, appendix. |
| `zhao-act-aloha-v1-scoped-016` (new) | T. Z. Zhao, V. Kumar, S. Levine, C. Finn, "Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware", arXiv:2304.13705 **v1 (23 Apr 2023)** (only version). For this topic: §IV-A action chunking and temporal ensemble (pp. 4–5), §IV-B modelling human data with a CVAE (p. 5), §VI-A/B chunk-size and CVAE ablations, Fig. 8 caption (pp. 9–10). Full reading list in `teleoperation`. |
| `black-pi0-v4-scoped-016` (new) | K. Black, N. Brown, D. Driess, et al. (Physical Intelligence), "π0: A Vision-Language-Action Flow Model for General Robot Control", arXiv:2410.24164 **v4 (8 Jan 2026)**; arXiv comment says published in RSS 2025. For this topic: §IV (pp. 4–5) flow-matching loss, linear-Gaussian path, Euler integration with 10 steps, H = 50 chunk. Full reading list in `vision-language-action`. |
| `khazatsky-droid-v2-scoped-016` (new) | A. Khazatsky, K. Pertsch, et al., "DROID: A Large-Scale In-The-Wild Robot Manipulation Dataset", arXiv:2403.12945 **v2 (22 Apr 2025)**. For this topic only §V-A policy training paragraph (p. 7): diffusion policy (Robomimic implementation), 16-step action sequences, 8 executed open loop. Full reading list in `robot-datasets`. |

Not read: Ho et al. beyond pp. 2–4; Song et al. DDIM paper (DDIM is cited here only through Chi §3.4; the DDIM update in the code is the standard deterministic form — link [ddim]); Janner et al. 2022 (Diffuser); Florence et al. 2021 (IBC); Shafiullah et al. 2022 (BET); Mandlekar et al. 2021 (Robomimic); Nichol & Dhariwal 2021 (iDDPM cosine schedule) — all only as cited by Chi et al.

## Key claims

Abbreviations: DP = Chi et al. v5; DD = Ho et al. v2; ACT = Zhao et al.; PI = Black et al. v4; DR = Khazatsky et al. v2.

**What it is and why**
1. Diffusion Policy represents a robot's visuomotor policy as a conditional denoising diffusion process: instead of outputting an action directly, the policy starts from Gaussian noise and refines it over K denoising iterations, conditioned on visual observations. [DP abstract p. 1; §1 p. 1; Fig. 1]
2. Chi et al. argue that predicting robot actions differs from ordinary supervised regression because of multimodal action distributions, sequential correlation and the need for high precision; earlier fixes changed the action representation (Gaussian mixtures, categorical quantized actions) or switched to implicit (energy-based) policies. [DP §1 p. 1]
3. The three claimed advantages are: expressing multimodal action distributions, scaling to high-dimensional outputs (so the policy can predict a whole sequence of future actions), and stable training because no normalisation constant has to be estimated. [DP §1 pp. 1–2]

**Mechanism (DDPM in action space)**
4. A DDPM starts from x^K drawn from Gaussian noise and performs K denoising iterations x^k → x^{k−1}, each subtracting the output of a noise-prediction network ε_θ and adding Gaussian noise (Eq. 1); the step can be read as one noisy gradient-descent step on an energy, with ε_θ predicting the gradient field. [DP §2.1 p. 2, Eqs. 1–2]
5. The noise schedule (α, γ, σ as functions of k) acts like a learning-rate schedule; Chi et al. found the squared-cosine schedule from iDDPM worked best for their control tasks. [DP §2.1 p. 2; §3.3 p. 4]
6. Training draws a clean example, picks a random iteration k, adds noise with the variance for k, and trains ε_θ to predict that noise with a mean-squared-error loss (Eq. 3); Ho et al. showed this corresponds to optimising a variational bound. [DP §2.2 p. 3; DD §3.2 Eqs. 8–11 and Algorithm 1 p. 4]
7. In Ho et al.'s parametrisation, x_t can be sampled in closed form from x_0 as N(√ᾱ_t x_0, (1 − ᾱ_t)I) with α_t = 1 − β_t and ᾱ_t = ∏α_s; sampling (Algorithm 2) applies x_{t−1} = (x_t − β_t/√(1−ᾱ_t) ε_θ)/√α_t + σ_t z, and σ_t² = β_t and σ_t² = β̃_t gave similar results. [DD §2 Eq. 4 p. 2; §3.2 p. 3; Algorithm 2 p. 4]
8. For policies, two changes are made: the output x becomes a sequence of robot actions A_t, and denoising is conditioned on the observation O_t, modelling p(A_t | O_t) rather than the joint p(A_t, O_t) used by Diffuser for planning (Eqs. 4–5). [DP §2.3 p. 3]
9. Excluding observations from the denoised output means the visual features are computed once per inference, regardless of the number of denoising iterations, which speeds inference and makes end-to-end training of the vision encoder feasible. [DP §1 p. 2; §2.3 p. 3]

**Action sequences and receding horizon**
10. At time t the policy takes the latest T_o observations (observation horizon), predicts T_p future actions (prediction horizon), and executes T_a of them (action execution horizon) before re-planning; this keeps temporal consistency while staying responsive, and next inference can be warm-started (receding-horizon control). [DP §2.3 p. 3; Fig. 2]
11. Joint sequence prediction gives temporal action consistency: if each step were sampled from an independent multimodal distribution (as in BC-RNN and BET), consecutive actions could come from different modes and jitter between two valid paths. [DP §4.3 bullets, p. 5 in the two-column layout]
12. Sequence prediction also gives robustness to idle actions (pauses in teleoperated demonstrations that single-step policies overfit to; BC-RNN and IBC often got stuck when idle actions were not removed). [DP §4.3 p. 5]
13. Ablation: an action horizon of 8 steps was best for most tasks tested; too long a horizon slows reactions. With simulated latency, performance stayed at peak for latency up to 4 steps; velocity control was more affected by latency than position control. [DP §5.3 p. 10; Fig. 5]
14. ACT (Zhao et al.) independently uses action chunking: every k steps the policy outputs the next k actions, a k-fold reduction of the effective horizon, modelling π(a_{t:t+k} | s_t); to avoid jerky switching it queries every step and averages overlapping predictions for the same timestep with weights w_i = exp(−m·i), w_0 for the oldest. [ACT §IV-A pp. 4–5]
15. In ACT's ablation (temporal ensembling off), success averaged over four simulated settings rose from 1% at k = 1 to 44% at k = 100 and dipped slightly for k = 200 and 400 (near open loop). [ACT §VI-A p. 9; Fig. 8a]

**Backbones, encoders, speed**
16. Two noise-network backbones: a 1-D temporal CNN with FiLM conditioning on observations and k (works well out of the box but poor when actions change quickly, e.g. velocity commands), and a time-series diffusion transformer with causal attention over noisy action tokens and cross-attention to observation embeddings (best on many state-based tasks but more hyperparameter-sensitive). The authors recommend starting with the CNN. [DP §3.1 pp. 3–4; Fig. 2]
17. The visual encoder is a ResNet-18 without pretraining, with spatial-softmax pooling instead of global average pooling and GroupNorm instead of BatchNorm, trained end to end. [DP §3.2 p. 4]
18. Using DDIM to decouple training and inference iterations, 100 training iterations and 10 inference iterations gave 0.1 s inference latency on an Nvidia 3080 GPU in real-world experiments. [DP §3.4 p. 4]

**Why multimodality and stability**
19. Multimodality arises from the random initial sample A_t^K, which selects a convergence basin, and the stochastic perturbations during denoising; in Push-T, Diffusion Policy learned both "go left" and "go right" and committed to one per rollout, whereas LSTM-GMM and IBC were biased to one mode and BET failed to commit. [DP §4.1 p. 4; Fig. 3]
20. Implicit policies (IBC) model p(a|o) = e^{−E(o,a)}/Z(o,θ) and need negative samples to estimate Z with an InfoNCE-style loss, which causes training instability; ε_θ approximates the negative score −∇_a log p(a|o), which does not depend on Z, so neither training nor inference needs Z. [DP §4.4 pp. 6–7, Eqs. 6–8; Fig. 6]
21. Linear sanity check: for s_{t+1} = A s_t + B a_t + w_t with demonstrations from a = −K s, the optimal denoiser is ε_θ(s, a, k) = (a + K s)/σ_k and DDIM converges to a = −K s; predicting a_{t+t′} requires −K(A − BK)^{t′} s_t, so cloning a state-dependent behaviour over a horizon implicitly requires learning a task-relevant dynamics model. [DP §4.5 p. 8]
22. Position-control action spaces consistently outperformed velocity control for Diffusion Policy, while BC-RNN and BET got worse with position control; the authors speculate that position control has more multimodality and less compounding error. [DP §4.2 p. 4; Fig. 4]

**Results and limits**
23. v5 evaluates 15 tasks from 4 benchmarks and reports an average success-rate improvement of 46.9% over prior state of the art. [DP abstract p. 1; §5 p. 8] (Earlier versions/summaries mention 12 tasks; quote only v5.)
24. Benchmark tables report (max over checkpoints)/(average of last 10 checkpoints), each averaged over 3 training seeds × 50 initial conditions; e.g. state-based Transport-mh: LSTM-GMM 0.62/0.20, DiffusionPolicy-C 0.68/0.46; ToolHang-ph: LSTM-GMM 0.67/0.31, DiffusionPolicy-T 1.00/0.87. [DP Table 1 p. 9]
25. Real-world Push-T (UR5, commands at 10 Hz interpolated to 125 Hz): 95% success and average IoU 0.80 vs 0.84 for humans, against 0% (IBC) and 20% (LSTM-GMM); end-to-end visual training beat pretrained ImageNet/R3M encoders. [DP §6.1 p. 11]
26. Limitations stated by the authors: it inherits behaviour cloning's limits (suboptimal with inadequate demonstrations), and it has higher computational cost and inference latency than simpler methods such as LSTM-GMM; action sequences only partly mitigate this for high-rate control. [DP §9 pp. 13–15]
27. Flow matching is a related generator: π0 trains a velocity field v_θ with noisy actions A^τ = τA + (1 − τ)ε and target A − ε, and samples by 10 forward-Euler steps from noise at τ = 0 to actions at τ = 1, for chunks of H = 50 actions. [PI §IV pp. 4–5]
28. Diffusion policies became a default backbone in later dataset work: DROID evaluates co-training using a Robomimic diffusion policy that generates 16-step action sequences and executes 8 open loop before re-planning. [DR §V-A p. 7]

## Equations (identical in both languages)

Forward noising (Ho et al.) and its reparametrisation:
$$q(x_k\mid x_0)=\mathcal N\!\big(\sqrt{\bar\alpha_k}\,x_0,\;(1-\bar\alpha_k)I\big),\qquad \alpha_k=1-\beta_k,\quad \bar\alpha_k=\prod_{s=1}^{k}\alpha_s$$

Diffusion Policy's conditional training loss (Chi Eq. 5, written in Ho's parametrisation):
$$\mathcal L(\theta)=\mathbb E_{k,\,\varepsilon,\,(O_t,A_t^0)}\Big\|\varepsilon-\varepsilon_\theta\big(O_t,\;\sqrt{\bar\alpha_k}\,A_t^0+\sqrt{1-\bar\alpha_k}\,\varepsilon,\;k\big)\Big\|^2$$

Conditional denoising step (Chi Eq. 4) and Ho's concrete coefficients:
$$A_t^{k-1}=\alpha\big(A_t^{k}-\gamma\,\varepsilon_\theta(O_t,A_t^{k},k)\big)+\mathcal N(0,\sigma^2 I),\qquad \alpha=\tfrac{1}{\sqrt{\alpha_k}},\ \ \gamma=\tfrac{\beta_k}{\sqrt{1-\bar\alpha_k}}$$
(Chi writes the noise inside the bracket; with σ rescaled the two forms are the same. Writer: present this as "Ho's choice of the coefficients", not as Chi's notation.)

Noise predictor as a score (Chi Eq. 8):
$$\varepsilon_\theta(a,o)\approx-\nabla_a\log p(a\mid o)\quad(\text{up to a scale }\sqrt{1-\bar\alpha_k}\text{ at level }k)$$
(Chi Eq. 8 writes ≈ −ε_θ without the scale; the √(1−ᾱ_k) factor is the standard relation and is what the code uses.)

Receding horizon: predict A_t = (a_t, …, a_{t+T_p−1}) from O_t = (o_{t−T_o+1}, …, o_t); execute the first T_a, then re-plan.

ACT temporal ensemble:
$$a_t=\frac{\sum_i w_i\,A_t[i]}{\sum_i w_i},\qquad w_i=e^{-m\,i}$$

Symbols: k denoising level (K total); ε standard Gaussian noise; ε_θ noise-prediction network; O_t observation history; A_t^0 clean action sequence; T_o, T_p, T_a observation, prediction and execution horizons; A_t[i] the i-th stored prediction for time t (i = 0 oldest); m ensemble rate.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy only, deterministic, ~0.3 s; identical output under numpy 1.26.4 and the system numpy 2.x. One fixed observation with an obstacle ahead; 200 demonstrations pass left (+1) or right (−1) plus N(0, 0.1²) noise. The "denoiser" is the exact optimal noise predictor for a two-component Gaussian model fitted to the demos (split by sign) — it stands in for a trained network, so the example isolates the sampler and the representation, not learning. Squared-cosine schedule with K = 100 (as in DP §3.3 and §3.4); DDPM sampling uses σ_k² = β̃_k (Ho: similar to β_k); DDIM uses the deterministic update.

Printed numbers to quote:
1. 200 demos, share passing left 0.555. Fitted modes 0.990 / −1.011, mode std 0.104.
2. **Mean-regression action 0.099** — inside the obstacle zone |a| < 0.5 (the conditional-mean failure).
3. Sampling 4000 actions (left = a > 0.5, right = a < −0.5, hit = |a| ≤ 0.5):
   - DDPM, K = 100: left 0.545, right 0.455, hit 0.000, mean 0.079.
   - DDIM, 10 steps: left 0.559, right 0.439, hit 0.003, mean 0.107.
   - DDIM, 2 steps: left 0.351, right 0.264, **hit 0.385** — too few steps collapse toward the middle.
   - Direct mixture draw (reference): left 0.544, right 0.456, hit 0.000.
4. Action chunks, T_p = 8 (7 consecutive pairs), 2000 chunks: independent per-step sampling from the per-step mixture has **3.477 side switches per chunk** and mean |a_t − a_{t−1}| = 1.054; joint 8-D chunk denoising with DDPM has **0.000 switches** and 0.104.

Readings: the mean predictor averages the two modes into a crash; the diffusion sampler reproduces both modes in about the demo proportions (0.545 vs 0.555) and almost never lands between them; ten DDIM steps are nearly as good as 100 DDPM steps, but two are not (the cost/quality trade-off behind DP §3.4 and §9); modelling the whole chunk jointly removes mode-switching jitter (DP §4.3). Writer: the expected switch count for independent fair sampling is 7 × 2 × 0.555 × 0.445 ≈ 3.46, close to 3.477.

## Exercises (with worked answers)

1. **Understanding.** Why does a squared-loss policy fail on the obstacle example, and why does a diffusion policy not?
   *Answer:* Squared loss is minimised by the conditional mean; with demos at about +0.99 and −1.01 in proportions 0.555/0.445 the mean is about 0.099, an action nobody demonstrated and one that hits the obstacle. A diffusion policy learns (through ε_θ) the score of the whole action distribution and samples from it; each sample starts from random noise and is pushed into one of the two basins, so samples are left or right (hit rate 0.000 with K = 100) rather than their average (DP §4.1).

2. **Hand calculation.** (a) With demos +1 with probability 0.6 and −1 with 0.4, what does the mean-regression policy output? (b) With ᾱ_k = 0.36, a clean action a_0 = 1 and noise ε = −0.5, compute the noisy action a_k and the training target. (c) If the policy predicts T_p = 16 actions and executes T_a = 8, and each inference takes 0.1 s, how many inferences per second are needed at a 10 Hz command rate, and what fraction of time is inference?
   *Answer:* (a) 0.6 − 0.4 = 0.2. (b) a_k = √0.36·1 + √0.64·(−0.5) = 0.6 − 0.4 = 0.2; the network is trained to output ε = −0.5 given (O_t, 0.2, k). (c) 8 actions at 10 Hz last 0.8 s, so 1/0.8 = 1.25 inferences per second; 1.25 × 0.1 s = 0.125 s per second, 12.5% of the time. With T_a = 1 it would be 10 inferences per second = 100% — sequence execution is what makes a 0.1 s sampler usable.

3. **Boundary / counterexample.** A colleague says "more denoising steps are always better, and a longer action horizon is always better." Give one counterexample to each from the sources or the example.
   *Answer:* Steps: in the toy, 10 DDIM steps give essentially the same distribution as 100 DDPM steps (hit 0.003 vs 0.000), so beyond some point extra steps only cost latency; DP uses 10 at inference (§3.4). (The opposite direction does fail: 2 steps give hit 0.385.) Horizon: DP's ablation found T_a = 8 best and longer horizons worse because the robot reacts slowly (§5.3); ACT's success dipped at k = 200–400, close to open loop (§VI-A).

4. **Transfer / method choice.** Choose between a deterministic MSE policy, a Gaussian-mixture policy, an implicit (energy-based) policy and a diffusion policy, and justify: (a) a lane-keeping controller whose expert is a single linear feedback law; (b) a pushing task where demonstrators go around an object on either side; (c) a 50 Hz bimanual task on a small onboard computer; (d) a task with a few hundred demonstrations and no time to tune checkpoints.
   *Answer:* (a) MSE regression: the expert is unimodal (a = −Ks); DP §4.5 shows diffusion reduces to this anyway, so its extra cost buys nothing. (b) Diffusion policy (or a mixture): the data are multimodal; DP shows LSTM-GMM tends to one mode and BET jitters (Fig. 3). (c) Diffusion with few DDIM steps and long action chunks, or a single-pass chunking policy such as ACT — check latency (DP §9 lists cost as a limitation). (d) Diffusion policy rather than IBC: DP §4.4 reports IBC's evaluation success oscillates so checkpoint selection is hard, while DP's hyperparameters were mostly consistent across tasks (§5.3).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| diffusion policy | 扩散策略 | catalogue |
| visuomotor policy | 视觉运动策略 | |
| denoising diffusion probabilistic model (DDPM) | 去噪扩散概率模型（DDPM） | catalogue `ddpm` |
| DDIM | 去噪扩散隐式模型（DDIM） | catalogue `ddim` |
| noise-prediction network | 噪声预测网络 | |
| denoising iteration / step | 去噪迭代 / 去噪步 | |
| noise schedule, squared-cosine schedule | 噪声调度，平方余弦调度 | |
| score function | 分数函数 | as in score-matching |
| multimodal action distribution | 多峰动作分布 | 多峰 as in imitation-learning |
| action sequence / action chunk | 动作序列 / 动作块（动作分块） | |
| observation horizon / prediction horizon / execution horizon | 观测时域 / 预测时域 / 执行时域 | |
| receding-horizon control | 滚动时域控制 | as in model-predictive-control |
| temporal ensembling | 时间集成 | |
| implicit policy, energy-based model | 隐式策略，基于能量的模型 | |
| normalising constant | 归一化常数 | |
| conditioning (on observations) | （以观测为）条件 | |
| position control / velocity control | 位置控制 / 速度控制 | |
| idle actions | 停顿动作 | |
| behaviour cloning | 行为克隆 | catalogue |
| flow matching | 流匹配 | catalogue |
| checkpoint selection | 检查点选择 | |

## Pitfalls for the writer

- **Version:** quote "15 tasks from 4 benchmarks" and "46.9%" from v5 only. The arXiv listing summary and the RSS version describe 12 tasks; do not mix.
- The 46.9% is an **average relative improvement in success rate** reported by the authors across their benchmarks; do not turn it into "47 percentage points" or into a general claim about all imitation methods.
- Table entries are (max checkpoint)/(average of last 10 checkpoints); say which one you quote.
- DP §4.4 says diffusion is "more stable to train" than IBC — a comparison with implicit policies, not a guarantee.
- Chi Eq. 1 and Eq. 4 put the noise inside α(·); Ho's Algorithm 2 adds σ_t z after scaling. Present the equations block as written above (Ho's coefficients) and say they are equivalent up to the scale of σ.
- The toy denoiser is **exact for a fitted Gaussian mixture**, not a trained neural network. Do not claim the toy shows how well networks learn scores; it shows what the sampler and the representation do.
- DDIM is cited only via Chi §3.4 — we did not read the DDIM paper; link [ddim] for its details.
- The linear sanity check (claim 21) is the authors' argument, not an experiment.
- Do not say diffusion policies solve compounding error; DP itself lists inheritance of BC limitations (§9). Chunking reduces the effective horizon (ACT), it does not remove distribution shift.
- π0 uses flow matching, not DDPM; its time convention is τ = 0 noise → τ = 1 data, the reverse of DDPM's k = K noise → k = 0 data.
- ACT is a CVAE-transformer chunking policy, not a diffusion policy; present it as a close relative, not as an instance.
