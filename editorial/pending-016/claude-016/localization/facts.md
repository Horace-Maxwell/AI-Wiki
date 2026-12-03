# localization — research fact sheet (batch 016)

Catalogue: `localization|机器人定位|Robot localization` (robotics volume, `src/data/catalogue.txt` line 787).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (sources are 1999–2001 papers; nothing time-sensitive).

## Scope

**This article answers:** how a mobile robot estimates its pose in a map it already has, why the problem comes in three difficulty levels (position tracking, global localization, kidnapped robot), how the choice of belief representation (Gaussian, grid/histogram, particles) decides which of these can be solved, and how Monte Carlo localization (MCL) works and fails in practice. It covers: problem definition (pose x, y, θ; known map; odometry and sensor data); localization as a Bayes filter over pose with a motion model and a sensor model; why dead reckoning drifts; probabilistic motion model as noisy kinematics, sampling form; range-sensor model as a mixture (correct reading with noise, random readings, max-range) and the beam-independence assumption; Kalman / multi-hypothesis Kalman / Markov (topological, grid) / MCL compared; MCL algorithm and global-localization behaviour (symmetry ambiguity); accuracy vs number of samples under real-time constraints; adaptive sample-set size; kidnapped robot and random-sample injection; the "too-accurate sensor" failure and the noise-inflation fix; Mixture-MCL (one paragraph); evaluation (error threshold, time lost).

**Belongs to neighbours (name, do not cover in depth):**
- `state-estimation` (this batch) — Bayes filter derivation, Markov assumptions, observability; reuse.
- `particle-filter` (this batch) — SIS/SIR mechanics, ESS, resampling schemes, degeneracy theory; reuse, do not re-teach. Its example is Gordon's scalar model; do not repeat.
- `kalman-filter`, `extended-kalman-filter` — EKF localization with landmarks; name only.
- `occupancy-maps` — how the map is built/represented; MCL here assumes a given map.
- `slam` — map unknown; one line.
- `sensor-fusion` — combining GPS/IMU etc.; one line.
- `robot-kinematics` (published) — deterministic kinematics underlying the motion model.
- `robotics-overview` (published) — context.

## Kind and level

- kind: `engineering`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `thrun-robust-mcl-2001-scoped-016` | S. Thrun, D. Fox, W. Burgard, F. Dellaert, "Robust Monte Carlo localization for mobile robots", preprint marked "To appear in Artificial Intelligence, Summer 2001" (dated 28 Feb 2001), 49 pp., author copy robots.stanford.edu/papers/thrun.robust-mcl.pdf. PDF page = printed page. Read: abstract and §1 pp. 1–5; §2.1–2.3 pp. 5–13 (Bayes filtering, motion and sensor models, particle approximation; equations garbled in extraction, prose read); §2.5–2.7 text pp. 14–19; the problem analysis pp. 19–21 (too-accurate sensors, Fig. 10–11); §4 opening ideas p. 21 (skimmed); §6.1–6.3 pp. 33–36 (Mixture-MCL results, kidnapping); related-work section pp. 40–41 (skimmed). Not read: §3–§5 derivations of dual MCL, kd-trees, importance factors (pp. 21–33), timing section beyond p. 39, conclusion. |
| `dellaert-mcl-1999-scoped-016` | F. Dellaert, D. Fox, W. Burgard, S. Thrun, "Monte Carlo Localization for Mobile Robots", 1999, 7-page author PDF hosted by CMU RI (ri.cmu.edu/pub_files/pub1/dellaert_frank_1999_2/). Read in full, PDF pages 1–7. Venue is not printed in this PDF; we did not verify it. |
| `fox-mcl-aaai-1999-scoped-016` | D. Fox, W. Burgard, F. Dellaert, S. Thrun, "Monte Carlo Localization: Efficient Position Estimation for Mobile Robots", 1999, 7-page author PDF cs.cmu.edu/~thrun/papers/fox.aaai99.pdf (filename indicates AAAI-99; not printed in the PDF). Read in full, PDF pages 1–7. |

Also reused for one-line pointers: `state-estimation` sources (Särkkä, Barfoot) are not cited here. Not read: Thrun–Burgard–Fox *Probabilistic Robotics* (augmented MCL, KLD sampling, likelihood-field models), Fox et al. 1999 JAIR "Markov localization", Burgard et al. 1996 position probability grids, Leonard & Durrant-Whyte, Lenser & Veloso sensor resetting [43], Engelson & McDermott (origin of the kidnapping test). Do not describe those methods as if read.

## Key claims

Abbreviations: T = Thrun et al. 2001 (preprint pages); D = Dellaert et al. 1999 (PDF pages); F = Fox et al. 1999 (PDF pages).

1. Mobile robot localization is estimating a robot's pose (location and orientation) relative to its environment; Thrun et al. quote it being called "the most fundamental problem" for autonomous mobile robots (quoting reference [8]). [T §1 p. 1]
2. In position tracking the initial pose is known and the task is to compensate incremental odometry errors; in global localization the robot is not told its initial pose and must handle multiple distinct hypotheses; in the kidnapped robot problem a well-localized robot is teleported without being told and may firmly believe it is elsewhere — a test of recovery from catastrophic failure. All are harder in dynamic environments, e.g., people corrupting sensor readings. [T §1 pp. 1–2]
3. Dellaert et al. define global position estimation (find the pose in a known map knowing only that the robot is somewhere on it) and local position tracking (keep track once localized), and say both are needed for tasks like office delivery or museum tours. [D §1 p. 1]
4. The state is typically the 3-D pose (x, y, θ); localization is an instance of Bayesian filtering: predict with a motion model p(x_k | x_{k−1}, u_{k−1}) assuming Markov dynamics, then update with the likelihood p(z_k | x_k) assuming the measurement is conditionally independent of earlier ones given x_k. [D §2 p. 2, eqs. (1)–(2)]
5. Thrun et al. derive the same recursion with alternating perception data o and odometry data a; they call the posterior over poses the belief, and note that a uniform initial belief corresponds to global localization. [T §2.1 pp. 5–7]
6. Strictly, the update rules apply only if the environment is Markovian (past readings independent of future ones given the true pose); Fox et al. assume this and point to extensions for non-Markovian environments. [F p. 2]
7. Usual point estimates are the mode (MAP) or the mean when the belief is unimodal; during global localization the belief is multimodal and a single position estimate is not appropriate. [D §2 p. 2]
8. The motion model is a probabilistic generalisation of kinematics: zero-mean Gaussian noise is typically added to the translation and rotation components of odometry, so uncertainty grows with distance travelled; MCL needs only a sampling routine, not a closed-form density. A robot using only odometry sees its sample cloud spread over time. [T §2.2 pp. 7–8, Figs. 1–2; F p. 3, Fig. 1]
9. For range finders Thrun et al. compute the noise-free expected distance by ray tracing in the map and model each beam as a mixture: a Gaussian around the expected distance, an exponential for random short readings (e.g., people), and a narrow uniform at maximum range; the beam densities are multiplied assuming conditional independence, which people blocking several beams can violate (then subsampling beams may help). [T §2.2 pp. 8–11, eqs. (10)–(11), Fig. 3]
10. Kalman-filter localization is robust and accurate for tracking but cannot represent ambiguities, cannot handle multimodal densities in global localization and cannot recover from tracking failures in its pure form. [D §1 p. 1; §3 p. 2; T §1 p. 2]
11. Multi-hypothesis Kalman filters (Gaussian mixtures) can follow several hypotheses but keep the Gaussian-noise assumption, so practical systems extract features from sensor data and may lose information. [T §1 p. 2; related work pp. 40–41]
12. Markov localization represents the belief with piecewise-constant functions: topological (landmark/corridor structure) or fine metric grids; grids can represent arbitrary densities but are costly in computation and memory, and their resolution and extent must be fixed in advance. [D §3 p. 2; T §1 p. 2]
13. MCL represents the belief by N samples (particles); in each step it samples a new pose for each particle from the motion model, weights it by the measurement likelihood, and resamples; this is the bootstrap filter / Monte Carlo filter / condensation algorithm applied to localization, with an O(N) resampling algorithm available. [D §4 pp. 2–3; F p. 3; T §2.3 pp. 11–13]
14. Claimed advantages of MCL over earlier methods: represents multimodal beliefs (hence global localization), far less memory than grid Markov localization, can integrate measurements at a higher rate, more accurate than fixed-cell grids because states are not discretised, and easy to implement. [D §1 p. 1; F p. 2]
15. Global localization example: 20,000 samples drawn uniformly over free space; after the robot enters a room the samples concentrate around two positions due to corridor symmetry (plus a few scattered survivors); the ambiguity is resolved once the room looks different to the sonars. [D §5.1 p. 5, Figs. 3–5; similar sequence with 10,000 samples in T §2.6 p. 16, Fig. 6]
16. Under real-time constraints accuracy first improves with more samples, then declines because processing time causes measurements to be discarded; Thrun et al. put the best fixed size at roughly 1,000–5,000 samples in their test, and grid localization needed a 4 cm resolution to match, infeasible in real time. [D §5.2 pp. 5–6, Figs. 7–8; T §2.6 p. 17, Fig. 7]
17. Tracking: in a museum run lasting 75 minutes and over 2200 m, MCL with 5000 samples never lost track; far fewer samples are needed for tracking than for global localization. [D §5.3 p. 6]
18. Fox et al. adapt the sample-set size online: sampling stops once the sum of unnormalised weights exceeds a threshold, so surprising readings (global uncertainty, lost track) produce large sets and well-predicted readings small ones. [F "Adaptive Sample Set Sizes" p. 4]
19. Fox et al. add a small number of uniformly distributed random samples after each step; they argue this is formally allowed by SIR as long as the sampling distribution is non-zero wherever the target is, and say these samples are essential to re-localize after losing track, because a finite sample set may contain no sample near the true pose. [F p. 3]
20. Thrun et al. call such fixes (random samples, sampling poses from the latest reading, inflating sensor noise) effective but mathematically questionable: the resulting sample set no longer approximates the correct posterior. [T §1 pp. 3–4; pp. 20–21]
21. Kidnapping test (Fox et al.): at random times the robot was "tele-ported" by changing its heading by 180 ± 90 degrees and shifting it 200 cm, with probability 0.01 per metre travelled; errors over 1 m counted as lost; adaptive sampling beat every fixed sample size. [F "Adaptive Sampling" p. 6, Fig. 10]
22. In Thrun et al.'s simulation, regular MCL failed entirely to recover after a kidnapping at step 100 (no samples near the new pose); adding random samples fixed this but inefficiently; Mixture-MCL recovered fastest. On the museum robot data, Mixture-MCL reduced the time-lost rate by up to 70% versus plain MCL and 32% versus MCL with 5% random samples. [T §6.1 p. 34, Fig. 16; §6.2 p. 35, Fig. 18]
23. Counter-intuitively, basic MCL degrades when sensors are too accurate and fails with noise-free sensors; in their simulated object-localization task it worked best at 10–20% perceptual noise, and one failure run ended with 394 cm error. A sensor model that overestimates noise partially helps but throws away information and no longer yields a posterior. [T §1 p. 3; pp. 18–20, Figs. 10–11]
24. Mixture-MCL combines regular MCL sampling (guess a pose from odometry, weight by the sensor) with "dual" sampling (guess poses from the current reading, weight by consistency with odometry and the previous belief); it needs a sensor model from which poses can be sampled, which Thrun et al. learn with kd-trees. [T §1 p. 4]
25. Most earlier localization methods addressed only position tracking and could not recover from failures, so the position often had to be entered manually; approaches solving global localization and kidnapping rely on Bayes filters with multimodal beliefs. [T related work p. 40]
26. MCL ran on real robots (RHINO, MINERVA) with sonar, laser and ceiling-camera data in an office and in the Smithsonian museums; with vision only, grid localization lost track while MCL kept multiple hypotheses and recovered, although errors were sometimes above 1 m. [D §5 p. 4–6; F "Vision-based Localization" p. 6]

## Equations (identical in both languages)

Localization belief (pose $x_k$, map $m$, controls/odometry $u$, measurements $z$):
$$\mathrm{bel}(x_k)=p(x_k\mid z_{1:k},u_{1:k},m)$$
Recursive update (prediction by the motion model, correction by the sensor model):
$$\mathrm{bel}(x_k)=\eta\,p(z_k\mid x_k,m)\int p(x_k\mid x_{k-1},u_k)\,\mathrm{bel}(x_{k-1})\,dx_{k-1}$$
Monte Carlo localization step for particle $i$:
$$x_k^{(i)}\sim p\!\left(x_k\mid x_{k-1}^{(i)},u_k\right),\qquad w_k^{(i)}=\frac{p\!\left(z_k\mid x_k^{(i)},m\right)}{\sum_{j=1}^{N}p\!\left(z_k\mid x_k^{(j)},m\right)}$$
Mixture sensor model used in the example (distance-to-door $d(x)$ from the map, ring length $L$):
$$p(z\mid x)=(1-\varepsilon)\,\mathcal N\!\left(z;\,d(x),\,\sigma^{2}\right)+\frac{\varepsilon}{L}$$
Random-particle injection: after resampling, each particle is independently replaced with probability $\rho$ by a draw from the uniform distribution over the map.

Symbols: $\mathrm{bel}$ belief; $\eta$ normaliser; $m$ map; $u_k$ odometry/control; $z_k$ measurement; $d(x)$ expected (noise-free) reading at pose $x$; $\sigma$ sensor noise sd; $\varepsilon$ outlier probability; $L$ corridor length; $\rho$ injection rate. The integral form follows D eqs. (1)–(2) / T eq. (9) with map made explicit; the mixture is our 1-D simplification of the idea in T §2.2 (Thrun's beam model has three components, ours two).

## Worked example (`example.py`, output `example.stdout.txt`)

Original synthetic 1-D localization, numpy only, fixed seeds, ~1.7 s, identical output under numpy 1.26.4 and 2.x. Ring corridor L = 20 m, doors at 1, 3, 4, 9, 15 m. Robot commands +0.5 m per step; true motion noise sd 0.05 m; filters assume sd 0.1 m. Sensor: distance to the next door ahead, sd 0.3 m, with probability 0.1 an outlier uniform on [0, 20) (filter uses the same mixture). True start 6.2 m (6.80 m after the first move). At step 50 the robot is teleported +7 m (scripted kidnapping). MCL: N = 1000, systematic resampling every step, estimate = weighted circular mean on the ring. "Mass" = posterior weight within 0.5 m of the truth. "Recovered" = first step with estimate error < 0.5 m and mass > 0.5.

1. **Ambiguity of one reading:** at true x = 6.80 m the noise-free reading is 2.20 m, and exactly three positions give that reading: 6.8, 12.8, 18.8 m. A single reading cannot localize.
2. **Dead reckoning** (odometry only, from the true start, 20 seeds): RMS error 0.044 m after 1 step, 0.148 at 10, 0.234 at 25, 0.364 at 49 — growing roughly like 0.05·√k; nothing ever shrinks it.
3. **Global localization and kidnapping, one world (seed 3):**
   - step 1: error 5.91 m, mass 0.279 (plain), grid 0.271 — multimodal, the mean is meaningless;
   - step 10: plain 2.61 m / 0.518; grid 0.487;
   - step 20: plain 0.09 m / 0.998; +5% random 0.00 m / 0.965; grid 0.996;
   - first "recovered" step before the kidnap: 18 for both MCL variants;
   - step 49: plain 0.14 m / 0.993; +5% random 0.36 m / 0.914 (injection costs a little tracking quality);
   - step 50 (kidnap): plain 6.67 m / 0.000; +5% random 6.59 m / 0.039; grid 0.000;
   - step 60: plain 6.30 / 0.000; +5% random 0.48 / 0.813; step 70: plain 7.95 / 0.000; +5% random 0.12 / 0.932; step 80: plain 6.48 / 0.000; +5% random 0.15 / 0.939; grid 0.970.
   - Recovery after kidnap: plain never (within 30 steps), +5% random at step 60 (10 steps); a 400-cell grid filter (which never drops a cell, thanks to the outlier floor) regains mass > 0.5 only at step 77 (27 steps).
4. **20 synthetic worlds, kidnap at step 50, N = 1000:** injection 0%: recovered 0/20, tracking error (mean over steps 30–49) 0.101 m; 1%: 19/20, median 8 steps, 0.108 m; 5%: 20/20, median 7 steps, 0.163 m; 20%: 20/20, median 7 steps, 0.517 m. Trade-off: a little injection buys recovery; a lot of injection degrades the point estimate (here partly because the circular mean is pulled by spread-out particles).

## Exercises (with worked answers)

1. **Understanding.** Explain why a Kalman filter can do position tracking but not global localization or kidnapped-robot recovery, and what representation each harder problem needs.
   *Answer:* A Gaussian has one mode; global localization needs several hypotheses at once (example part 1: three positions fit one reading; D p. 5: two clusters from corridor symmetry), so the representation must be multimodal (grid, Gaussian mixture, particles) (D pp. 1–2; T p. 2). Kidnapping additionally needs probability mass, or the ability to create it, at poses the filter is confident are wrong: a grid keeps every cell (slow recovery, step 77 in the example), plain particles do not (never recovered), particles with random injection do (T p. 34; F p. 3).

2. **Hand calculation.** Use the example's sensor model: σ = 0.3 m, ε = 0.1, L = 20 m. (a) Compute p(z | x) for a particle whose expected reading equals z, and for particles whose expected reading is off by 1.0 m and by 3.0 m. (b) What are the likelihood ratios of the matching particle to the other two? (c) Repeat with ε = 0.
   *Answer:* Gaussian peak 1/(0.3·√(2π)) = 1.3298. (a) Match: 0.9·1.3298 + 0.1/20 = 1.1968 + 0.005 = 1.2018. Off 1.0 m: exp(−0.5·(1/0.3)²) = exp(−5.556) = 0.003866; 0.9·1.3298·0.003866 = 0.004627; + 0.005 = 0.009627. Off 3.0 m: exp(−50) ≈ 2·10⁻²²; p ≈ 0.005. (b) 1.2018/0.009627 ≈ 124.8; 1.2018/0.005 ≈ 240.4. (c) With ε = 0: ratios 1/0.003866 ≈ 258.7 and exp(50) ≈ 5·10²¹. The outlier floor caps how much one reading can discriminate (≈240×), so one outlier cannot wipe out the true hypothesis; without it a single bad reading can make the true pose's weight essentially zero (compare T §2.2's mixture model and the overconfident-model example in `state-estimation`).

3. **Boundary / counterexample.** "Our MCL has thousands of particles all tightly clustered with high, even weights, so the pose estimate is reliable." Construct a counterexample and say what extra mechanism would catch it.
   *Answer:* Right after the kidnapping in the example, plain MCL kept 1000 tightly clustered particles 6–8 m from the truth with zero mass near it for 30 steps; resampling never creates poses that no particle has (F p. 3; T p. 3). Tight clusters and even weights describe the particle set, not the world. Mechanisms: random-sample injection (F p. 3; example: 1% already recovered 19/20 worlds), adaptive sample size driven by how surprising the reading is (F p. 4), or Mixture-MCL's sensor-driven samples (T pp. 4, 34). Each has a cost: injection degrades tracking (0.517 m at 20%) and, per Thrun et al., no longer approximates the true posterior (T p. 4).

4. **Transfer / method choice.** Choose a representation and justify: (a) a warehouse robot that always starts at a charging dock with known pose and drives on a well-mapped floor; (b) a delivery robot powered on at an unknown place in an office with several identical corridors; (c) a robot that may be picked up and moved by people; (d) a small 1-D rail robot with a 400-cell track.
   *Answer:* (a) Position tracking: a Kalman-type filter is accurate and efficient (D p. 1; T p. 2), MCL with few samples also works (D p. 6: fewer samples for tracking). (b) Global localization with symmetric places: MCL (many samples initially, e.g., 20,000 in D p. 5, or adaptive sizing F p. 4) or a grid; the belief stays multimodal until a distinguishing place is seen. (c) Kidnapping risk: MCL with random injection or Mixture-MCL (F p. 3; T p. 34); plain MCL failed in every simulated kidnap (T p. 34; example 0/20). (d) A grid (histogram) filter is exact up to discretisation and cheap at 400 cells (this batch's `state-estimation` example), and it never loses support; but recovery after a kidnap can still be slow (27 steps in the example) because the new pose starts with tiny probability.

5. **Evidence judgment (optional).** A paper reports "MCL localized the robot in 8 of 10 runs". What would you ask before believing a general success rate?
   *Answer:* The definition of success (error threshold — 1 m in F p. 6, 2 m in T p. 35, 0.5 m with a mass condition in our example), time allowed, map symmetry, sensor noise level (T pp. 18–20 shows performance is non-monotonic in sensor noise), sample-set size and whether real-time data dropping was modelled (D p. 6), and the number of runs: 10 runs give only a rough indicator. Our own 20-world table is a toy result for one map and noise setting, not a rate.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| (robot / mobile robot) localization | 机器人定位 / 移动机器人定位 | catalogue |
| pose | 位姿 | |
| heading / orientation | 航向 / 朝向 | |
| map (known map) | 地图（已知地图） | |
| position tracking | 位姿跟踪 | |
| global localization | 全局定位 | |
| kidnapped robot problem | 机器人绑架问题 | |
| relocalization | 重定位 | |
| belief | 信念（belief） | as state-estimation |
| motion model / odometry | 运动模型 / 里程计 | |
| dead reckoning | 航位推算 | |
| sensor model / perceptual model | 传感器模型 / 感知模型 | |
| beam model / ray tracing | 光束模型 / 光线投射 | |
| range finder (sonar, laser) | 测距仪（声呐、激光） | |
| Markov localization | 马尔可夫定位 | |
| grid-based / topological | 基于栅格的 / 拓扑的 | |
| multi-hypothesis Kalman filter | 多假设卡尔曼滤波 | |
| Monte Carlo localization (MCL) | 蒙特卡洛定位（MCL） | |
| Mixture-MCL / dual MCL | 混合MCL / 对偶MCL | |
| random particle injection | 随机粒子注入 | |
| adaptive sample-set size | 自适应样本集大小 | |
| outlier | 离群读数 | |
| symmetry / ambiguity | 对称性 / 歧义 | |
| particle / resampling / ESS | 粒子 / 重采样 / 有效样本量 | as particle-filter |
| occupancy grid map | 占据栅格地图 | catalogue |
| SLAM | 同时定位与地图构建 | catalogue |

## Pitfalls for the writer

- **"Kidnapped robot problem" origin:** Thrun et al. cite [20,24] for it; we did not read those. Do not name an originator; say "as Thrun et al. (2001) describe it".
- **Thrun 2001 is the preprint** ("To appear in Artificial Intelligence, Summer 2001"); page numbers are preprint pages. Don't give journal volume/pages we did not verify.
- **Venues of Dellaert 1999 and Fox 1999** are not printed in the PDFs; call them 1999 papers (Fox's filename suggests AAAI-99). Don't invent page ranges.
- **Random injection** is presented by Fox et al. as formally justified, while Thrun et al. (same group, later) call it mathematically questionable because the sample set no longer approximates the posterior. Present both, attributed.
- **Thrun's 70% / 32%** numbers are reductions in "percentage of time lost" on their data relative to plain MCL / MCL with 5% random samples; not general.
- **"Too accurate sensors hurt"** is a property of the basic sampling scheme in their simulation, not of Bayesian filtering per se; the noise-inflation fix changes the posterior.
- **Our sensor mixture has two components** (Gaussian + uniform), not Thrun's three (Gaussian + exponential + max-range); say it is a simplification.
- **Augmented MCL (short/long-term likelihood averages), KLD sampling, likelihood fields, AMCL software** are not in our sources — do not describe them.
- **Example numbers** are from one invented map and fixed seeds. The 20-world table is a toy comparison; "recovered" is our own criterion. The grid filter's slow recovery depends on its outlier floor and motion noise.
- **The circular mean** is a convenient estimate on the ring but meaningless when the belief is multimodal (step 1 error 5.91 m with mass 0.279 near the truth). Say so; D p. 2 makes the same point.
- **Do not re-teach** ESS, resampling schemes or degeneracy theory (in `particle-filter`), nor the Bayes-filter derivation (in `state-estimation`).
