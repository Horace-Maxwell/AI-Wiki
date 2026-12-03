# robot-datasets — research fact sheet (batch 016)

Catalogue: `robot-datasets|机器人数据集与采集|Robot datasets and collection` (robotics volume, `src/data/catalogue.txt` line 804).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Dataset sizes and counts change between paper versions and websites; every number below is from the version named.

## Scope

**This article answers:** what a robot learning dataset contains (synchronised observation streams — camera images, depth, proprioception — plus the commanded actions, language annotations and metadata, organised as episodes/trajectories of timesteps); why robot data are harder to scale than web text or images (each sample needs a physical robot, a scene and an operator; actions are embodiment-specific); how data are collected (human teleoperation dominating, with scripted and autonomous collection as alternatives — details in `teleoperation`); two landmark collections and what each optimises — Open X-Embodiment (pooling 60 existing datasets, 22 embodiments, into one format) and DROID (one standardised hardware stack, many scenes, collection protocol); how datasets are measured (trajectories, hours, timesteps, scenes, tasks/skills, embodiments — and why these units are not comparable across papers); how heterogeneous datasets are combined (format unification such as RLDS, coarse action alignment and normalisation, padding to a common action size, per-dataset mixture weights such as π0's n^0.43, 50/50 co-training with in-domain data); what the evidence says about scale and diversity (positive transfer, scene diversity vs size); quality issues (failed episodes, idle actions, calibration, labelling).

**Belongs to neighbours (link, do not re-teach):**
- `teleoperation` (this batch, inline code) — how demonstrations are produced (leader–follower arms, VR controllers), latency.
- `vision-language-action` (this batch) — the models trained on these datasets (RT-X, OpenVLA, π0); here only data-side facts.
- `diffusion-policy`, `behavior-cloning` (this batch) — the policy learners used in dataset evaluations.
- [data-mixtures](/en/wiki/data-mixtures/) (published) — general mixture weighting for language models; reuse the idea, do not re-teach temperature sampling theory.
- [data-formats](/en/wiki/data-formats/), [data-deduplication](/en/wiki/data-deduplication/), [sampling-bias](/en/wiki/sampling-bias/), [scaling-laws](/en/wiki/scaling-laws/), [transfer-learning](/en/wiki/transfer-learning/) (published) — one sentence each where relevant.
- `dataset-documentation`, `embodied-evaluation`, `sim-to-real` (catalogue, inline code) — pointers.

## Kind and level

- kind: `engineering`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `oxe-rtx-v9-scoped-016` (new) | Open X-Embodiment Collaboration, "Open X-Embodiment: Robotic Learning Datasets and RT-X Models", arXiv:2310.08864 **v9 (14 May 2025)**. PDF via text extraction: abstract (p. 1), §I introduction, §III-A dataset and §III-B analysis incl. Fig. 2 caption (p. 3), §IV-A data-format consolidation, §IV-B/C architectures and training mixture (pp. 4–5), §V-A (small- vs large-data domains, Fig. 4, Table I) and §V-B/C (pp. 5–6), §VI discussion and limitations (p. 6). Not read: the per-dataset table on the project website, figures as images, references. |
| `khazatsky-droid-v2-scoped-016` (new) | A. Khazatsky, K. Pertsch, S. Nair, A. Balakrishna, S. Dasari, et al., "DROID: A Large-Scale In-The-Wild Robot Manipulation Dataset", arXiv:2403.12945 **v2 (22 Apr 2025)**. PDF via text extraction: Fig. 1 caption, abstract and §I (pp. 1–2), §II related work and Table I caption (pp. 2–3), §III-A hardware (Franka Panda, Zed cameras, Quest 2, 15 Hz, replicated 18 times) and §III-B collection protocol (pp. 4–5), §V-A setup and policy training (p. 7), §V-B results incl. Fig. 8 caption, §V-C scene diversity incl. Fig. 10 caption (pp. 8–10), §VI discussion (p. 10). Not read: §IV dataset analysis beyond Fig. 4 caption, appendices (calibration details, feature list, labelling), Table I values. |
| `black-pi0-v4-scoped-016` (new) | K. Black et al. (Physical Intelligence), "π0: A Vision-Language-Action Flow Model for General Robot Control", arXiv:2410.24164 **v4 (8 Jan 2026)**. For this topic: §I (p. 3, "over 10,000 hours"), §V-A pre-/post-training, Fig. 4 caption, data mixture, n^0.43 weighting, zero-padding to 18 dimensions (pp. 5–6), §VII limitations on data composition (p. 12). Full reading list in `vision-language-action`. |
| `zhao-act-aloha-v1-scoped-016` (new) | T. Z. Zhao, V. Kumar, S. Levine, C. Finn, arXiv:2304.13705 **v1**. For this topic: abstract (10 minutes / 50 demonstrations), §III hardware cost (pp. 1–3), §V-B data collection (episode length, 50 demonstrations per task at 50 Hz, wall-clock cost, scripted vs human data) and §V-C/Fig. 8c (human data are harder; CVAE 35.3% → 2%) (pp. 8–10). Full list in `teleoperation`. |
| `chi-diffusion-policy-v5-scoped-016` (new) | Chi et al. v5. For this topic only §4.3 "robustness to idle actions" (pauses common during teleoperation, p. 5) and §6.1 (not removing idle actions in real Push-T, p. 11). Full list in `diffusion-policy`. |

Not read: the RLDS paper; Bridge, RT-1, RoboTurk, RH20T or Octo papers (only as cited by OXE/DROID); the OXE and DROID websites; any later dataset (e.g. AgiBot World) — out of scope or not opened.

## Key claims

Abbreviations: OX = OXE v9; DR = DROID v2; PI = π0 v4; ACT = Zhao et al.; DP = Chi et al. v5.

**Why robot data are a bottleneck**
1. Robot learning has conventionally trained a separate model for each application, robot and even environment; OXE asks whether "generalist" cross-robot policies can be trained instead, by providing data in standardised formats. [OX abstract p. 1]
2. DROID argues that collecting manipulation data in diverse environments poses logistical and safety challenges and needs substantial hardware and human labour, so even the most general policies are trained on data from few environments with limited scene and task diversity. [DR abstract, §I p. 1]
3. Prior robot datasets are broadly either collected autonomously (scripted or learned policies) or via human teleoperation. [DR §II p. 2]

**Open X-Embodiment (pooling)**
4. OXE pools 60 existing robot datasets from 34 robotic research labs into one consistent format: 1M+ real robot trajectories spanning 22 embodiments, from single arms to bimanual robots and quadrupeds. The collaboration lists 21 institutions and reports 527 skills (160,266 tasks). [OX abstract p. 1; §III-A p. 3; §VI p. 6]
5. The data are stored in the RLDS format (serialized tfrecord files) which accommodates different action spaces and input modalities (numbers of RGB cameras, depth, point clouds) and supports parallel loading in major frameworks. [OX §III-A p. 3]
6. The Franka robot is the most common embodiment and has the most visually distinct scenes; xArm and Google Robot contribute the most trajectories. [OX §III-B and Fig. 2 caption p. 3]
7. For training, observation/action spaces are only coarsely aligned: one canonical camera, a common image resolution, and a 7-D end-effector action normalised per dataset before discretisation; coordinate frames are not aligned and actions may be absolute or relative positions or velocities. [OX §IV-A p. 4]
8. The RT-X experiments used a robotics mixture from 9 manipulators — fewer than the full 22 embodiments, because the dataset kept growing after the experiments; RT-2-X was co-fine-tuned with roughly a one-to-one split of VLM data and robot data. [OX §IV-C p. 5]
9. Results: on five small-data domains, RT-1-X beat the dataset creators' own methods on 4 of 5 with a mean success 50% higher; on large-data domains (Bridge, RT-1 data) RT-1-X underfit, and only the 55B RT-2-X improved; 3,600 evaluation trials on 6 robots. [OX §V and §V-A p. 5; Fig. 4 caption; §VI p. 6]
10. OXE's stated open problems: no robots with very different sensing/actuation, no tests on new robots, and no criterion for when positive transfer happens. [OX §VI p. 6]

**DROID (standardised collection)**
11. DROID contains 76k demonstration trajectories or 350 hours of interaction data, collected across 564 scenes, 52 buildings and 86 tasks by 50 data collectors in North America, Asia and Europe over 12 months; each episode has three synchronised RGB camera streams, camera calibration, depth information and language instructions. [DR Fig. 1 caption p. 1; abstract; §I p. 2]
12. All DROID data come from one hardware stack: a Franka Panda 7-DoF arm with a Robotiq 2F-85 gripper on a movable desk, two adjustable Zed 2 stereo cameras and a wrist-mounted Zed Mini, actions recorded in joint and end-effector space at 15 Hz, and an Oculus/Meta Quest 2 controller for teleoperation; the setup was replicated 18 times. [DR §III-A p. 4]
13. DROID's protocol: each session starts by moving to a new scene; collectors calibrate cameras, list possible tasks in a GUI which then prompts a randomly sampled task per episode (to avoid bias toward easy tasks), and periodically prompts "scene augmentations" (moving cameras, lighting, adding/removing objects); a collector records up to about 100 trajectories or 20 minutes per scene. [DR §III-B p. 4]
14. Collectors mark success; the 76k count excludes about 16k trajectories labelled "not successful", which are still released. Language instructions were crowdsourced afterwards, up to three per episode. [DR §III-B p. 4]
15. DROID counts a scene as new only for a substantially different workspace (rearranging objects does not count) and reports an order of magnitude more scenes than existing large manipulation datasets. [DR Table I caption p. 3; §IV, Fig. 4 caption]
16. In evaluation, a diffusion policy trained with 50/50 batches of in-domain demonstrations and DROID beat in-domain-only training and 50/50 co-training with an OXE subset; the abstract/§I summarise the gain as 20% on average, and Fig. 8 reports +22% absolute in distribution and +17% out of distribution over the next best method (10 rollouts per task setting). [DR abstract; §I p. 2; §V-A p. 7; §V-B and Fig. 8 caption p. 9]
17. Holding size fixed at 7,362 trajectories, a DROID subset with diverse scenes outperformed a subset from the 20 most-populated scenes out of distribution; the authors conclude DROID's strength lies in its size and especially its diversity. [DR §V-C pp. 8–10; Fig. 10]

**Mixing and weighting**
18. π0 quantifies data in timesteps (one (o_t, A_t) pair per training example); 9.1% of its pre-training mixture is open-source data (OXE subset "Magic Soup", Bridge v2, DROID), typically 2–10 Hz with one or two cameras; its own data are 903M timesteps (106M single-arm, 797M dual-arm) over 68 tasks on 7 robot configurations. [PI §V-A pp. 5–6]
19. π0 weights each task–robot combination by n^0.43, where n is that combination's number of samples, so over-represented combinations are down-weighted. [PI §V-A p. 6]
20. π0 pads state and action vectors to the largest robot's dimensionality (18) and masks missing image slots for robots with fewer than three cameras. [PI §V-A p. 6]
21. π0's authors list how pre-training data should be composed and weighted as an open problem: they "combined all data available". [PI §VII p. 12]
22. π0 separates diverse, lower-quality pre-training data (to learn recovery and varied situations) from consistent, high-quality post-training data (to perform the task fluently); post-training sets range from about 5 to 100+ hours. [PI §V pp. 5–6]

**Quality**
23. Human demonstrations are noisier and more multimodal than scripted ones: in ACT's simulated tasks all methods dropped when switching from scripted to human data, and removing the CVAE objective cut ACT's success on human data from 35.3% to 2% while making almost no difference on deterministic scripted data. [ACT §V p. 9; §VI-B and Fig. 8c p. 10]
24. Idle actions (pauses producing repeated positions or near-zero velocities) are common in teleoperated data; single-step policies can overfit to them and get stuck unless they are removed. [DP §4.3 p. 5; §6.1 p. 11]
25. Small, targeted datasets can suffice for specific tasks: ACT reports 80–90% success on fine tasks from 10 minutes (50 demonstrations) of data. Collection still costs more than the data's duration: each ALOHA episode took 8–14 s (400–700 timesteps at 50 Hz), 50 demonstrations per task (100 for one task) gave 10–20 minutes of data but took 30–60 minutes of wall-clock time because of resets and operator mistakes. [ACT abstract p. 1; §V-B p. 8]

## Equations (identical in both languages)

Mixture weights with exponent α (π0 uses α = 0.43; α = 1 is proportional to size, α = 0 is uniform):
$$w_i=\frac{n_i^{\alpha}}{\sum_j n_j^{\alpha}}$$

Effective number of datasets in a mixture:
$$N_{\text{eff}}=\frac{1}{\sum_i w_i^2}$$

Expected passes over dataset i in a training budget of B sampled timesteps:
$$\text{passes}_i=\frac{w_i\,B}{n_i}$$

Share of padded entries when every action is padded to size D:
$$\rho_{\text{pad}}=\sum_i w_i\,\frac{D-d_i}{D}$$

Symbols: n_i timesteps in dataset (or task–robot combination) i; w_i sampling probability; B training draws; d_i native action size; D shared padded size. N_eff, passes and ρ_pad are standard bookkeeping quantities defined for this article, not from the sources.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy only, deterministic, < 0.1 s; identical under numpy 1.26.4 and 2.x. Six invented datasets (names and sizes are made up): arm-A tabletop 4,000,000 steps (7-D actions); arm-A kitchen 1,200,000 (7); bimanual folding 9,000,000 (14); mobile base 300,000 (10); arm-B lab 60,000 (7); arm-C play 20,000 (8). Total 14,580,000 timesteps; training budget 20,000,000 draws.

Printed numbers to quote:
1. Weights (α = 1 / 0.43 / 0): bimanual folding 0.6173 / 0.3928 / 0.1667; arm-A tabletop 0.2743 / 0.2771 / 0.1667; arm-A kitchen 0.0823 / 0.1651; mobile base 0.0206 / 0.0910; arm-B lab 0.0041 / 0.0455; arm-C play 0.0014 / 0.0284.
2. α = 1: N_eff 2.16, passes over the smallest set 1.4, over the largest 1.37. α = 0.43: N_eff 3.71, smallest 28.4 passes, largest 0.87. α = 0: N_eff 6.00, smallest 166.7 passes, largest 0.37.
   Reading: lowering α spreads the budget across datasets (more effective datasets) but makes small datasets repeat many times (overfitting risk) and leaves part of the big dataset unseen.
3. 50/50 co-training: an in-domain set of 50 demos × 300 steps = 15,000 steps, 2,000,000 draws: each in-domain step seen 66.7 times, each pool step 0.069 times.
4. Padding to the largest action size 14: share of padded zero entries 0.187 at α = 1 and 0.282 at α = 0.43 (down-weighting the big 14-D dataset raises the share of padded 7-D samples).

Hand check for the writer: 9,000,000^0.43 / 20,000^0.43 = (450)^0.43 ≈ 13.8, and 0.3928 / 0.0284 ≈ 13.8; the raw size ratio is 450.

## Exercises (with worked answers)

1. **Understanding.** OXE and DROID both aim at diverse robot data. How do their strategies differ, and what does each buy?
   *Answer:* OXE pools 60 existing datasets from 34 labs and converts them to one format (RLDS): it maximises embodiment variety (22 robots) cheaply but inherits inconsistent cameras, action conventions and frames, so only coarse alignment is possible (OX §III-A, §IV-A). DROID uses one hardware stack and one protocol across 564 scenes: one embodiment, but consistent sensors, calibration and actions, and deliberately diverse scenes and tasks (DR §III).

2. **Hand calculation.** Three task–robot combinations have n = 1,000,000, 100,000 and 10,000 timesteps. (a) Compute the proportional weights. (b) Compute the n^0.43 weights (10^0.43 ≈ 2.69). (c) With 3,000,000 draws, how many passes does the smallest set get under each?
   *Answer:* (a) Total 1,110,000: 0.901, 0.090, 0.009. (b) Ratios between successive sets are 10^0.43 ≈ 2.69, so unnormalised 2.69², 2.69, 1 = 7.24, 2.69, 1; sum 10.93; weights 0.662, 0.246, 0.091. (c) Proportional: 0.009 × 3,000,000 / 10,000 = 2.7 passes; n^0.43: 0.091 × 3,000,000 / 10,000 ≈ 27.4 passes.

3. **Boundary / evidence judgment.** A blog post says "DROID proved that more data always helps by 20%." What do the sources actually support?
   *Answer:* DROID reports that co-training a diffusion policy with DROID improved success over in-domain-only training and over co-training with an OXE subset, on 6 tasks in 4 locations with 10 rollouts per setting (DR §V-A/B); the 20% is the abstract's average, Fig. 8 reports +22% in distribution and +17% out of distribution versus the next best method. Its controlled experiment points to diversity, not size alone: at a fixed 7,362 trajectories, diverse scenes beat 20 scenes (§V-C). OXE also shows more data does not help an under-capacity model: RT-1-X underfit large domains (OX §V-A).

4. **Transfer / method choice.** You have 40 demonstrations of a new task on a lab robot and access to a large multi-robot dataset. Propose a training data plan, and say what to measure.
   *Answer:* Co-train with a fixed share of in-domain data (e.g. 50/50 batches as in DROID §V-A), so the 40 demonstrations are not drowned out; inside the large pool use sub-proportional weights (α < 1, e.g. π0's 0.43) so no single big dataset dominates, and watch repeat counts on small sets (in the toy, α = 0.43 gives 28.4 passes over the smallest set). Normalise actions per dataset and pad or map to a shared action vector (OX §IV-A; PI §V-A). Measure closed-loop success in and out of distribution against an in-domain-only baseline with enough rollouts (→ `embodied-evaluation`), and keep failed and idle segments flagged rather than silently mixed in (DR §III-B; DP §4.3).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| robot dataset | 机器人数据集 | catalogue |
| episode / trajectory | 回合 / 轨迹 | |
| timestep | 时间步 | |
| demonstration | 示范 | as in imitation-learning |
| embodiment, cross-embodiment | 具身形态，跨具身 | |
| teleoperation | 遥操作 | catalogue |
| proprioception | 本体感知 | |
| wrist camera | 腕部相机 | |
| camera calibration (extrinsic) | 相机（外参）标定 | |
| scene diversity | 场景多样性 | |
| data mixture, mixture weight | 数据混合，混合权重 | as in data-mixtures |
| co-training / co-fine-tuning | 协同训练 / 协同微调 | |
| in-domain / out-of-distribution | 域内 / 分布外 | |
| positive transfer | 正迁移 | |
| zero-padding, masking | 零填充，掩码 | |
| normalisation | 归一化 | |
| idle actions | 停顿动作 | |
| data format (RLDS) | 数据格式（RLDS） | |
| crowdsourced annotation | 众包标注 | |
| effective number of datasets | 有效数据集数 | defined in this article |

## Pitfalls for the writer

- **Units differ.** OXE counts trajectories (1M+), DROID counts trajectories and hours (76k, 350 h), π0 counts timesteps and hours (903M own timesteps; "over 10,000 hours"). Do not rank datasets across these units.
- OXE has two institution counts: 21 institutions in the collaboration and 34 labs as data sources. Quote both with their meaning, or only one with its meaning.
- DROID's gain: abstract/§I "20% on average"; Fig. 8 "+22% in-distribution, +17% OOD absolute over the next best". Do not merge into one number without saying which.
- DROID's 76k counts successful episodes only; ~16k failures are released separately.
- The RT-X experiments used a 9-manipulator subset, not all 22 embodiments.
- "Coarse alignment" leaves frames and action semantics unaligned; padding (π0) is a different mechanism. Neither makes embodiments interchangeable.
- n^0.43 is π0's choice for its mixture; there is no claim it is optimal. N_eff, passes and ρ_pad are our bookkeeping quantities.
- The example's datasets are invented; do not map them to OXE components.
- Do not claim "more data always helps"; OXE shows capacity limits (RT-1-X underfitting) and π0 lists data composition as open.
