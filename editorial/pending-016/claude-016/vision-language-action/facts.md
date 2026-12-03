# vision-language-action — research fact sheet (batch 016)

Catalogue: `vision-language-action|视觉语言动作模型|Vision–language–action models` (robotics volume, `src/data/catalogue.txt` line 803).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources: RT-2 (2023), Open X-Embodiment / RT-X (2023–2025 versions), OpenVLA (2024), π0 (2024; v4 dated 8 Jan 2026). This area moves fast: model sizes, data sizes and success rates differ between papers and versions — quote numbers only with their paper and version, and never present them as a current leaderboard.

## Scope

**This article answers:** what a vision–language–action model (VLA) is (a vision–language model trained to also output robot actions, so one network maps camera images plus a language instruction to low-level actions); where the term comes from (RT-2); the two main ways to output actions — discretise each action dimension into tokens and decode them like text (RT-2, RT-1-X/RT-2-X, OpenVLA), or attach a continuous generative head that outputs a chunk of actions (π0's flow-matching "action expert"); how robot data are mixed with web data (co-fine-tuning) or a VLM is fine-tuned on robot data; cross-embodiment training via a coarsely aligned action space; what the reported gains are (generalisation to unseen objects/instructions, emergent cross-robot skills) and what they are not; inference cost and control frequency; open limitations (skills limited to the robot data, reliability, single-image inputs, compute).

**Belongs to neighbours (link, do not re-teach):**
- [vision-language-models](/en/wiki/vision-language-models/), [clip](/en/wiki/clip/), [vision-transformers](/en/wiki/vision-transformers/) (published) — the backbone models. One sentence each.
- [tokenization](/en/wiki/tokenization/), [next-token-prediction](/en/wiki/next-token-prediction/) (published) — reused for action tokens.
- [flow-matching](/en/wiki/flow-matching/) (published) — π0's head; only the action-space use here.
- [mixture-of-experts](/en/wiki/mixture-of-experts/) (published) — π0 calls its two weight sets "analogous to" a two-element mixture of experts; one sentence.
- [lora](/en/wiki/lora/) (published) — OpenVLA's parameter-efficient fine-tuning; one sentence.
- [transfer-learning](/en/wiki/transfer-learning/), [supervised-finetuning](/en/wiki/supervised-finetuning/), [data-mixtures](/en/wiki/data-mixtures/) (published) — co-fine-tuning and mixture weights.
- `diffusion-policy` (this batch) — continuous generative action heads and action chunking; pointer.
- `robot-datasets` (this batch) — Open X-Embodiment and DROID as data; here only what the models consume.
- `behavior-cloning`, `teleoperation`, `embodied-evaluation`, `robot-safety` (this batch, inline code) — pointers.

## Kind and level

- kind: `concept`
- level: `advanced` (vision-language-models is `advanced`)

## Sources actually read

| id | what |
|---|---|
| `brohan-rt2-v1-scoped-016` (new) | A. Brohan, N. Brown, J. Carbajal, Y. Chebotar, X. Chen, K. Choromanski, et al. (54 authors), "RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control", arXiv:2307.15818 **v1 (28 Jul 2023)** (only version). Read through the arXiv HTML rendering with a fetch tool (the 13.7 MB PDF exceeded the tool limit); characters 0–100 000 of about 103 800 were covered, i.e. abstract, §1–§6 and appendices up to part of Appendix I. Checked in two passes with exact short quotations: §1 VLA definition; §3.1 model sizes; §3.2 action representation, token mapping, co-fine-tuning and output constraint; §3.3 cloud TPU deployment and 1–3 Hz / ~5 Hz; §4 evaluation scale; Table 6 seen/unseen averages; §5 limitations; Appendix B mixture shares; Appendix E hyperparameters. Not read: the last ~3 800 characters (end of Appendix I); figures as images. |
| `kim-openvla-v3-scoped-016` (new) | M. J. Kim, K. Pertsch, S. Karamcheti, T. Xiao, A. Balakrishna, S. Nair, et al., "OpenVLA: An Open-Source Vision-Language-Action Model", arXiv:2406.09246 **v3 (5 Sep 2024)**. Read through the arXiv HTML with a fetch tool, characters 0–100 000 of about 172 000: abstract, §1, §3.1–3.3 (architecture, action discretisation, data), §3.4 design decisions (27 epochs), §3.5 infrastructure (64 A100s, 14 days, ~6 Hz on an RTX 4090), §5.1–5.3 experiment summaries, §6 discussion and limitations, start of the appendix. Checked with exact short quotations. Not read: the rest of the appendix (from B.1.2 on) and most references. |
| `black-pi0-v4-scoped-016` (new) | K. Black, N. Brown, D. Driess, A. Esmail, M. Equi, C. Finn, N. Fusai, L. Groom, K. Hausman, B. Ichter, et al. (Physical Intelligence), "π0: A Vision-Language-Action Flow Model for General Robot Control", arXiv:2410.24164 **v4 (8 Jan 2026)**; arXiv comment: published in RSS 2025. PDF read via text extraction: abstract and §I (pp. 1–3), §II related work on autoregressive discretisation (p. 3), §III overview, §IV model (pp. 4–5), §V-A pre-/post-training and data mixture incl. n^0.43 weighting (pp. 5–6), §VI-A comparison paragraph with OpenVLA/Octo (p. 7), §VII limitations (p. 12). Not read: §V-B/C robot descriptions in detail, other §VI experiments, appendices (architecture details, inference timing). |
| `oxe-rtx-v9-scoped-016` (new) | Open X-Embodiment Collaboration (A. O'Neill, A. Rehman, A. Gupta, et al.), "Open X-Embodiment: Robotic Learning Datasets and RT-X Models", arXiv:2310.08864 **v9 (14 May 2025)**. PDF read via text extraction: abstract (p. 1), §I, §III dataset, §IV-A data-format consolidation, §IV-B architectures (RT-1 and RT-2 summaries), §IV-C training/inference (pp. 3–5), §V-A/B results incl. Table I, emergent-skills evaluation, §V-C design decisions, §VI discussion (pp. 5–6). Not read: figure details, per-dataset list on the website, references. |

Not read: the RT-1 paper (arXiv:2212.06817; the PDF exceeded the fetch tool's size limit) — RT-1 facts below come from the RT-X paper's summary and are labelled so; PaLI-X, PaLM-E, PaliGemma, Llama 2, DINOv2, SigLIP papers; Octo; the FAST tokenizer or any later π model.

## Key claims

Abbreviations: R2 = RT-2 v1; OV = OpenVLA v3; PI = π0 v4; OX = Open X-Embodiment v9.

**Definition and origin**
1. RT-2 trains vision–language models to output robot actions directly and names this class "vision-language-action (VLA) models". [R2 §1]
2. RT-2 represents robot actions as text tokens so that action prediction becomes the same next-token task as vision–language data; training on robot data with next-token prediction corresponds to behaviour cloning. [R2 §3.2]

**Actions as tokens**
3. RT-2's action space is the 6-DoF positional and rotational displacement of the end effector, the gripper extension, and a discrete episode-termination command; the continuous dimensions are discretised uniformly into 256 bins, so an action is 8 integers, e.g. "1 128 91 241 5 101 127". [R2 §3.2]
4. For PaLI-X, integers up to 1000 already have their own tokens, so bins map to those; for PaLM-E, the 256 least frequently used tokens are overwritten as the action vocabulary. When prompted for a robot action, decoding is constrained to valid action tokens. [R2 §3.2]
5. RT-1 and RT-2 in the RT-X study both output an action tokenised into 256 uniform bins along 8 dimensions (one termination, seven end-effector dimensions) and are trained with categorical cross-entropy. [OX §IV-B/C p. 4]
6. OpenVLA discretises each action dimension separately into 256 bins whose range spans the 1st to 99th percentile of the training actions (instead of min–max) to reduce the influence of outliers, and overwrites the 256 least-used tokens of the Llama tokenizer; the loss is cross-entropy on action tokens only. [OV §3.2]

**Models and training**
7. RT-2 instantiations: RT-2-PaLI-X at 5B and 55B parameters and RT-2-PaLM-E at 12B. [R2 §3.1, §4]
8. RT-2 co-fine-tunes on robot data together with the original web vision–language data, balancing the ratio per batch; the robotics data are about 50% of the mixture for RT-2-PaLI-X and about 66% for RT-2-PaLM-E. [R2 §3.2; Appendix B]
9. RT-2's robot data are RT-1 demonstrations collected with 13 robots over 17 months in an office kitchen. [R2 §4]
10. RT-1, as summarised in the RT-X paper, is a 35M-parameter transformer that takes a history of 15 images and the instruction (ImageNet-pretrained EfficientNet, USE embedding, FiLM), producing 81 vision–language tokens fed to a decoder-only transformer. [OX §IV-B p. 4] (secondary for RT-1)
11. OpenVLA has 7B parameters: DINOv2 and SigLIP visual features concatenated channel-wise, projected into a Llama 2 7B language model; trained on 970k real-world robot demonstrations from Open X-Embodiment (vs 350k for RT-2-X), on 64 A100 GPUs for 14 days, 27 epochs. [OV abstract; §3.1; §3.3; §3.4; §3.5; §5.1]
12. OpenVLA reports outperforming RT-2-X (55B) by 16.5% absolute task success across 29 tasks on two robot embodiments (WidowX, Google robot), with 7× fewer parameters (abstract; "an order of magnitude smaller" in §2); fine-tuned, it beat from-scratch Diffusion Policy by 20.4%, and LoRA training only 1.4% of parameters matched full fine-tuning. It runs at about 6 Hz on one RTX 4090. Checkpoints, fine-tuning notebooks and the PyTorch codebase are released. [OV abstract; §1; §3.5; §5.1–5.3]
13. π0 starts from PaliGemma (3B) and adds a 300M-parameter "action expert" (separate weights for robot state and action tokens) for 3.3B parameters; the design follows Transfusion and is analogous to a two-element mixture of experts. [PI §IV pp. 4–5]
14. π0 models p(A_t | o_t) for an action chunk A_t of H = 50 future actions, with observations made of 2–3 images, a language command and joint angles; actions are trained with conditional flow matching (noisy A^τ = τA + (1 − τ)ε, target A − ε, τ drawn from a beta distribution favouring noisy levels) and generated with 10 forward-Euler steps (δ = 0.1); the prefix's attention keys/values are cached across steps. [PI §IV p. 5]
15. π0 states that prior VLAs used autoregressive discretisation of actions, and attributes OpenVLA's poor results in its comparison to the lack of action chunks and high-frequency control. [PI §II p. 3; §VI-A p. 7]
16. π0 pre-trains on over 10,000 hours of robot data, then post-trains on smaller task-specific sets (from about 5 hours to 100+ hours), mirroring LLM pre-training/post-training. [PI §I p. 3; §V-A pp. 5–6]

**Cross-embodiment**
17. RT-X uses a coarsely aligned observation/action space: one canonical camera view resized to a common resolution, and a 7-D end-effector action (x, y, z, roll, pitch, yaw, gripper) normalised per dataset before discretisation; coordinate frames are not aligned and values may be absolute or relative positions or velocities, so the same action vector can mean different motions on different robots. [OX §IV-A p. 4]
18. RT-2-X outperformed RT-2 by about 3× on emergent-skill tasks for the Google robot whose objects/skills appear only in another robot's (WidowX, Bridge) data; removing Bridge data reduced this. [OX §V-B p. 6]
19. Larger capacity matters: RT-1-X underfit the large Bridge and RT-1 datasets, while the 55B RT-2-X outperformed both the original methods and RT-1; the 55B model transferred more emergent skills than 5B; web pre-training and a short image history were critical. [OX §V-A p. 5; §V-C p. 6]

**Evidence and limits**
20. RT-2 reports about 6,000 evaluation trials; on unseen-generalisation evaluations, RT-2-PaLI-X-55B and RT-2-PaLM-E-12B average 62 vs RT-1 32 and MOO 35 (roughly 2×), while on seen tasks RT-1 (92) is on par with RT-2 (91 and 93). [R2 abstract; §4; §4.1, Table 6]
21. RT-2-PaLI-X-55B ran at 1–3 Hz and the 5B model at about 5 Hz, served from a multi-TPU cloud service; RT-X inference ran at 3–10 Hz with RT-2 hosted in the cloud. [R2 §3.3; OX §IV-C p. 5]
22. RT-2's limitations: physical skills remain limited to the distribution seen in the robot data (new motions are not learned from the web), compute cost is high for real-time control, and few suitable VLMs are available. [R2 §5]
23. OpenVLA's limitations: only single-image observations, inference throughput too low for high-frequency control such as ALOHA's 50 Hz, and reliability typically below 90% on tested tasks. [OV §6]
24. π0's authors say the composition and weighting of pre-training data, how much data is needed for near-perfect performance, and how far positive transfer extends across very different robots remain open. [PI §VII p. 12]
25. The RT-X authors note their experiments do not cover robots with very different sensing/actuation, do not test generalisation to new robots, and give no criterion for when positive transfer happens. [OX §VI p. 6]

## Equations (identical in both languages)

Uniform binning of one action dimension into N bins over [l, h] (RT-2 uses the data range; OpenVLA sets l, h to the 1st and 99th percentiles and clips):
$$b(a)=\min\Big(N-1,\ \Big\lfloor N\,\frac{\operatorname{clip}(a,l,h)-l}{h-l}\Big\rfloor\Big),\qquad \hat a=l+\big(b+\tfrac12\big)\frac{h-l}{N}$$

Round-trip error for a value inside the range (uniform within a bin, standard result):
$$|a-\hat a|\le\frac{h-l}{2N},\qquad \mathrm{RMSE}\approx\frac{h-l}{N\sqrt{12}}$$

Token-level training objective (cross-entropy over the D action tokens of one step):
$$\mathcal L(\theta)=-\sum_{d=1}^{D}\log p_\theta\big(b_d\mid \text{image},\ \text{instruction},\ b_{<d}\big)$$

π0's flow-matching objective and sampler:
$$\mathcal L^\tau(\theta)=\mathbb E\,\big\|v_\theta(A_t^\tau,o_t)-(A_t-\epsilon)\big\|^2,\quad A_t^\tau=\tau A_t+(1-\tau)\epsilon;\qquad A_t^{\tau+\delta}=A_t^\tau+\delta\,v_\theta(A_t^\tau,o_t)$$

Symbols: a one action dimension; l, h bin range; N number of bins (256); b bin index (token); D action dimensions per step (7 or 8); A_t action chunk of H steps; ε standard Gaussian noise; τ flow time (0 = noise, 1 = data); δ Euler step (0.1 in π0).

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy only, deterministic, < 0.5 s; identical under numpy 1.26.4 and 2.x. 20 000 synthetic 7-D actions: six end-effector deltas drawn as 0.01 × Student-t(3) (heavy tails, like occasional large corrections) and one gripper value near 0 or 1. Bins are fitted on 15 000 and tested on 5 000.

Printed numbers to quote:
1. 256 bins over the **min–max range**: bin width 0.002652, RMSE 0.003657, RMSE for values in range 0.000778, max error 0.5735, clipped 0.0001.
2. 256 bins over the **1st–99th percentile range**: bin width 0.000359 (7.4× finer), RMSE 0.007308, RMSE in range 0.000103, max error 0.7075, clipped 0.0177 (1.77% of values).
   Reading: the percentile range makes bins about 7× finer for 98% of the data, but the clipped tail values carry large errors, so overall RMSE doubles. Which is better depends on whether the rare large actions matter (OpenVLA chose percentiles "to reduce the impact of outliers"; RT-2 used uniform bins).
3. Bin sweep (percentile range), in-range RMSE vs the uniform-error formula width/√12: 16 → 0.001671 (0.001659); 64 → 0.000416 (0.000415); 256 → 0.000103 (0.000104); 1024 → 0.000026 (0.000026). Each 4× more bins → 4× smaller error.
4. One action [0.022, −0.016, −0.0053, −0.0104, 0.0265, −0.0278, 0.9737] becomes the token string "192 86 114 102 197 51 249 0" (last token = terminate flag 0), mimicking RT-2's format.
5. Decoding load with one token per dimension (8 tokens per step): 24 tokens/s at 3 Hz, 40 at 5 Hz, 400 at 50 Hz. A 50-step chunk of 7-D actions needs 350 sequential token-decoding passes, versus 10 passes for a continuous head integrated with 10 Euler steps (simple arithmetic, ignoring caching and per-pass cost differences).

Writer: label this as a synthetic tokenizer study; it measures discretisation error only, not any model's task success.

## Exercises (with worked answers)

1. **Understanding.** What makes a model a VLA rather than a VLM plus a separate controller?
   *Answer:* The same network that reads images and language is trained to emit the low-level action itself (as tokens or through an action head), end to end (R2 §1, §3.2). A VLM-plus-controller pipeline would have the VLM output a plan or a skill name and a separately trained policy produce the motion.

2. **Hand calculation.** An action dimension ranges over [−0.05, 0.05] m. (a) What are the bin width and the worst-case rounding error with 256 bins? (b) What is the approximate RMSE? (c) How many action tokens per second are produced for 8 tokens per step at 5 Hz, and how many for a 7-D action at 50 Hz?
   *Answer:* (a) Width 0.1/256 = 0.000391 m ≈ 0.39 mm; worst case half a bin ≈ 0.195 mm. (b) 0.000391/√12 ≈ 0.000113 m ≈ 0.11 mm. (c) 40 tokens/s; 350 tokens/s (7 × 50). This is why OpenVLA lists throughput as a limitation for 50 Hz control (OV §6).

3. **Boundary / counterexample.** "RT-2 is better than RT-1 at everything because it is 1,500 times larger." Correct this.
   *Answer:* On seen tasks RT-1 scored 92 against RT-2's 91 (PaLI-X-55B) and 93 (PaLM-E-12B) — essentially equal (R2 Table 6). The gain is on unseen objects, backgrounds and instructions (62 vs 32). RT-2 also cannot learn new physical motions from the web: its skills stay within the robot data (R2 §5). And the larger model runs at only 1–3 Hz in the cloud (§3.3). (Size ratio: 55B / 35M ≈ 1,570, using the RT-X paper's 35M figure for RT-1.)

4. **Transfer / method choice.** Pick a token-based VLA (RT-2/OpenVLA style), a flow-matching VLA with action chunks (π0 style), or a small task-specific policy, and justify: (a) a tabletop pick-and-place at 5 Hz where instructions name unseen objects; (b) 50 Hz bimanual laundry folding; (c) a single fixed task on an embedded computer with 100 demonstrations; (d) a lab that must audit and modify every weight.
   *Answer:* (a) Token-based VLA: low frequency is acceptable and web knowledge helps with unseen objects (R2 §4.1). (b) Flow-matching VLA with chunks: π0 targets up to 50 Hz dexterous tasks and outputs 50-step chunks with 10 integration steps; per-token decoding would need 350+ tokens per second (example). (c) A small task-specific policy (e.g. a diffusion policy or ACT): a 3B–55B model is unnecessary and too slow; `diffusion-policy`. (d) An open-weight model such as OpenVLA (checkpoints and codebase released, OV abstract and §1), not a closed model like RT-2.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| vision–language–action model (VLA) | 视觉语言动作模型（VLA） | catalogue |
| vision–language model (VLM) | 视觉语言模型（VLM） | catalogue |
| action token, action vocabulary | 动作词元，动作词表 | 词元 as used site-wide |
| tokenizer | 分词器 | site-wide |
| discretisation, bin | 离散化，分箱（区间） | |
| quantile / percentile | 分位数 / 百分位数 | |
| clipping | 截断（裁剪） | |
| co-fine-tuning | 协同微调 | |
| end effector | 末端执行器 | |
| degrees of freedom (DoF) | 自由度 | |
| embodiment, cross-embodiment | 具身形态，跨具身 | |
| emergent skills | 涌现技能 | |
| action expert | 动作专家 | |
| action chunk | 动作块 | as in diffusion-policy |
| flow matching | 流匹配 | catalogue |
| forward Euler integration | 前向欧拉积分 | |
| next-token prediction | 下一词元预测 | catalogue |
| cross-entropy | 交叉熵 | catalogue |
| parameter-efficient fine-tuning (LoRA) | 参数高效微调（LoRA） | |
| control frequency | 控制频率 | |
| positive transfer | 正迁移 | |

## Pitfalls for the writer

- **Versions and numbers.** RT-2 v1, OpenVLA v3, π0 v4, OXE v9. Do not mix in numbers from blogs or later papers. Do not call any model "state of the art" today.
- RT-2's "≈2×" is on the unseen-generalisation suite only; on seen tasks RT-1 is equal. Do not generalise.
- RT-2's PDF was not opened; its numbers come from the arXiv HTML read through a fetch tool with quotation checks. A checker should re-verify Table 6 values and Appendix B shares against the HTML.
- OpenVLA's "16.5%" is absolute success-rate difference vs RT-2-X across 29 tasks; "20.4%" is vs Diffusion Policy in its fine-tuning experiments. Keep the comparison sets attached.
- RT-1 numbers (35M, 15 images, 81 tokens) are from the RT-X paper's summary; label them as such.
- The RT-X "coarse alignment" explicitly does **not** align coordinate frames; do not describe the action space as standardised.
- π0's flow time runs from noise (τ = 0) to data (τ = 1); π0 is a VLA with a continuous head, not a token-based VLA.
- π0's "10,000 hours" is the authors' description of their pre-training mixture; 9.1% of it (by timesteps) is open-source data. Keep "over" and attribute it.
- Example 2's percentile vs min–max trade-off is a property of the synthetic heavy-tailed data; with light-tailed data the overall RMSE ordering can flip. Say so.
- Inference speeds are hardware- and setup-specific (cloud TPU for RT-2, RTX 4090 for OpenVLA).
- Do not imply VLAs remove the need for robot data; every source trains on robot demonstrations.
