# autonomous-driving — research record (batch 019)

## Scope

Covers the self-driving software stack (localization and mapping, perception, prediction/assessment, planning, control) and the end-to-end alternative; the SAE levels of driving automation as described by dated secondary sources; benchmarks (nuScenes); the long tail of rare objects and situations; why mileage-based safety claims need enormous distances (Kalra and Paddock's statistics); simulation and scenario testing; and how far crash-rate comparisons can go.

Belongs elsewhere (link, do not re-teach): `object-detection`, `semantic-segmentation`, `sensor-fusion`, `localization`, `slam`, `kalman-filter`, `particle-filter`, `occupancy-maps` (perception and state estimation); `pid-control`, `lqr`, `trajectory-optimization` (control and planning maths); `imitation-learning`, `behavior-cloning`, `dagger` (learning from demonstrations, compounding error); `reinforcement-learning`; `sim-to-real`, `robot-safety`; `out-of-distribution`, `stress-testing`, `slice-evaluation`, `imbalanced-learning`, `ml-monitoring` (evaluation); `hypothesis-testing`, `confidence-intervals`, `statistical-power` (the statistics used in the mileage argument); `traffic-optimization` (network-level traffic, a batch-019 sibling). Unpublished siblings named neutrally: `human-ai-teaming` (takeover), `ai-risk-management`, `application-failure-analysis`, `public-sector-ai`.

## Kind and level

`engineering`; level `intermediate`.

## Sources actually read (full text via pdftotext)

- `kalra-paddock-driving-to-safety-2016-scoped-019` — Kalra & Paddock, *Driving to Safety*, RAND RR-1478-RC (2016). PDF fetched with the WebFetch tool (plain curl got HTTP 403 from the CDN, so no workaround was tried); all 15 pages read: key findings, pp. 1–12 text, footnotes 1–14, Figures 1–4 captions, Table 1, references skimmed, about-the-authors and disclosure note.
- `bojarski-end-to-end-driving-2016-scoped-019` — Bojarski et al., arXiv:1604.07316v1 (25 Apr 2016), all 9 pages read (§1–§8, Figures 1–8 captions, references).
- `caesar-nuscenes-2020-scoped-019` — Caesar et al., arXiv:1903.11027v5 (5 May 2020; arXiv comment: CVPR 2020 camera ready), main paper pp. 1–8 read (abstract, §1–§5, Tables 1–4). Supplementary material not read.
- `yurtsever-ads-survey-2020-scoped-019` — Yurtsever, Lambert, Carballo, Takeda, arXiv:1906.05113v3 (2 Apr 2020), IEEE Access vol. 8 (2020), DOI 10.1109/ACCESS.2020.2983149. Read: abstract, §I, §II (A social impact, B challenges incl. the SAE level paragraphs), §III-A (system architectures: ego-only, modular, end-to-end incl. Table 2, connected), opening of §III-B, §VI opening, §VII-B local planning with Table 9, end of §VIII, §IX (A datasets with Table 10, B frameworks and simulators), §X. Not read: §III-B sensors beyond the start, §IV, §V, most of §VI, §VII-A detail, most of §VIII, §XI experiments if any beyond the above, references.

Not read: SAE J3016 itself (the SAE pages served only an empty script shell to plain HTTP; the US DOT and NHTSA PDFs returned 403). The Waymo Open Dataset paper (arXiv:1912.04838) was downloaded but not read and is not cited. Blanco et al. (2016) crash comparison is known only through Kalra & Paddock's summary.

## Key claims

1. In 2013 the US had 32,719 traffic fatalities and 2.3 million reported injuries over nearly 3 trillion vehicle miles: 1.09 fatalities and 77 reported injuries per 100 million miles. [kalra p. 2]
2. Reported crashes run at 190 per 100 million miles; adjusting for under-reporting (25% for injuries, 60% for crashes, per Blincoe et al.) gives about 103 injuries and 382 crashes per 100 million miles. [kalra p. 4–5, Fig. 1 note]
3. Kalra & Paddock reframe a per-mile failure rate F as reliability R = 1 − F and use success-run statistics: confidence after n failure-free miles is C = 1 − R^n, so n = ln(1 − C)/ln(R) (their Eq. 1–2). [kalra p. 3]
4. At C = 95%, demonstrating a fatality rate no worse than 1.09 per 100 million miles needs about 275 million failure-free miles, about 12.5 years for 100 vehicles driving 24 hours a day, 365 days a year at 25 mph. [kalra p. 3, Table 1]
5. The same zero-failure bound needs 3.9 million miles for reported injuries and 1.6 million for reported crashes (Table 1: about 2 months and 1 month for the fleet). [kalra Table 1]
6. They call the zero-failure figure a lower bound: real vehicles will have failures, so more miles are needed. [kalra pp. 3, 5]
7. To estimate a rate within a relative precision δ with a normal approximation to the Poisson, one must observe x = (z/δ)² failures, i.e. n = (z/δ)²/λ* miles (Eq. 4–5); for δ = 20% and 95% confidence that is 96 fatalities and about 8.8 billion miles, about 400 fleet-years. [kalra pp. 5–6]
8. To show the fleet rate is significantly lower than the human rate H (one-sided test, H treated as known), n = λ_alt (z_{1−α}/(λ0 − λ_alt))² (Eq. 7); a fleet 20% better (0.872 per 100M) needs about 5 billion miles, "about 225 years" for the fleet. [kalra pp. 7–8]
9. Adding 80% power gives n = λ_alt ((z_{1−α} + z_{1−β})/(λ0 − λ_alt))² (Eq. 9): about 11 billion miles (11,344,141,710), 518 years for the fleet; for a 5% improvement, 215 billion miles, nearly 10,000 years. [kalra pp. 8–9]
10. They argue these numbers are optimistic: the human benchmark is itself an estimate, injuries and crashes are under-reported, and the human rate changes over time (1.73 fatalities per 100M miles in 1994 vs 1.09 in 2013); a two-sample test would need even more miles. [kalra p. 10]
11. Their conclusion: developers and testers "cannot drive their way to safety"; they list accelerated testing, virtual testing and simulation, mathematical modelling, scenario and behaviour testing, pilot studies and focused hardware/software testing as supplements, and say uncertainty will remain and call for adaptive regulation. [kalra pp. 11–12]
12. As reported by Kalra & Paddock (2016): Google's then 55-vehicle fleet drove about 1.3 million autonomous miles and was involved in 11 crashes from 2009 to 2015; Blanco et al. (2016) found it might have fewer property-damage-only crashes but could not draw conclusions on injuries or fatalities because there were too few miles. [kalra p. 2, footnote 4]
13. Kalra & Paddock describe SAE's 2014 taxonomy as defining three levels of automated driving (conditional, high, full automation); their numbers target full automation. [kalra p. 2 footnote 5]
14. Yurtsever et al. (2020) describe SAE J3016 levels: 0 no automation; 1 driver assistance such as adaptive cruise control; 2 partial automation; 3 conditional automation where the driver may do other tasks but must take over on request and operation is limited to operational design domains (ODDs) such as highways; 4 no human attention needed but only within limited ODDs; 5 any road and weather. They state no production vehicle was capable of level 4 or 5 at the time of writing (paper accepted March 2020). [yurtsever §II-B]
15. They report studies finding that takeover from automation increases collision risk with surrounding vehicles. [yurtsever §II-B]
16. Yurtsever et al. describe the modular pipeline: localization and mapping, perception, assessment, planning and decision making, vehicle control, human–machine interface; sensors feed localization and detection, then scene prediction and decisions, then control. [yurtsever §III-A.2]
17. Modular advantages: easier sub-problems with existing robotics/vision/dynamics know-how, and safety constraints can be layered on a planner; disadvantages: error propagation and over-complexity. [yurtsever §III-A.2]
18. End-to-end driving generates ego-motion directly from sensors; three families: direct supervised learning (imitating a driver), deep RL, neuroevolution; main shortcomings: lack of hard-coded safety measures and interpretability. [yurtsever §III-A.3, Table 2]
19. Deep-learning local planners differ from end-to-end drivers in output: a trajectory rather than steering/pedal commands, so they can slot into a modular pipeline. [yurtsever §VII-B]
20. Bojarski et al. (NVIDIA, 2016) trained a CNN mapping raw pixels from a single front camera to steering, with only the human steering angle as training signal; steering represented as inverse turning radius 1/r. [bojarski abstract, §2]
21. Training on human driving alone is not enough: the network must learn to recover, so images are augmented with shifts and rotations (from side cameras and viewpoint transforms), labelled with steering that returns the car to the lane in two seconds. [bojarski §2, §5.2]
22. The network has 9 layers (normalization, 5 convolutional, 3 fully connected), about 27 million connections and 250 thousand parameters; about 72 hours of driving data had been collected as of 28 March 2016. [bojarski §3, §4, Fig. 4]
23. Evaluation: simulation on recorded video (about 3 hours and 100 miles), interventions when off-centre by more than 1 m, autonomy = (1 − interventions × 6 s / elapsed time) × 100 (e.g. 10 interventions in 600 s gives 90%); on-road, about 98% autonomous on a typical drive and 10 miles on the Garden State Parkway with zero intercepts. [bojarski §6, §7]
24. Bojarski et al. say more work is needed to improve robustness, verify it, and visualize internal processing. [bojarski §8]
25. Their predecessor DAVE had a mean distance between crashes of about 20 m in complex environments; ALVINN (Pomerleau, 1989) was an early end-to-end network that steered on public roads. [bojarski §1]
26. nuScenes: 6 cameras, 5 radars, 1 lidar with 360° coverage; 1000 scenes of 20 s; 3D boxes for 23 classes and 8 attributes; Boston and Singapore; keyframes annotated at 2 Hz; "7x as many annotations and 100x as many images" as KITTI. [caesar abstract, §2]
27. nuScenes shows severe class imbalance, about 1:10,000 between the least and most common class annotations (1:36 in KITTI); the authors say this encourages work on the long-tail problem. [caesar §2 annotation statistics]
28. Scenes were hand-picked to include rare classes (ambulances, animals), dangerous situations (jaywalkers) and difficult manoeuvres. [caesar §2 scene selection]
29. The nuScenes detection score combines mAP (matched by 2D centre distance at thresholds 0.5, 1, 2, 4 m) with five true-positive error metrics: NDS = (1/10)[5 mAP + Σ(1 − min(1, mTP))]. [caesar §3.1 Eq. 1–3]
30. On nuScenes, PointPillars (lidar) and MonoDIS (camera) had similar mAP (30.5% vs 30.4%) but different NDS (45.3% vs 38.4%); method rankings changed with the amount of training data; top methods used importance sampling to handle class imbalance. [caesar §4, Table 4]
31. Simulation lets dangerous scenarios (e.g. a collision with a pedestrian) be tested easily; CARLA is an urban driving simulator; SUMO is used for traffic simulation. [yurtsever §IX-B]

## Equations (identical in both languages)

1. Zero-failure bound (Kalra & Paddock Eq. 1–2) with the Poisson shortcut:
   $$n=\frac{\ln(1-C)}{\ln(1-\lambda)}\approx\frac{-\ln(1-C)}{\lambda}$$
   n miles with no failure, C confidence, λ benchmark failure rate per mile.
2. Precision (Eq. 4–5):
   $$x=\Big(\frac{z_{1-\alpha/2}}{\delta}\Big)^{2},\qquad n=\frac{x}{\lambda^{*}}$$
3. Showing improvement with power (Eq. 9):
   $$n=\lambda_{\text{alt}}\Big(\frac{z_{1-\alpha}+z_{1-\beta}}{\lambda_{0}-\lambda_{\text{alt}}}\Big)^{2}$$
4. Bojarski autonomy (Eq. 1):
   $$\text{autonomy}=\Big(1-\frac{N_{\text{int}}\cdot 6\,\text{s}}{T_{\text{elapsed}}}\Big)\cdot 100\%$$

## Worked example (example.py, numpy + stdlib, seed 2016 for part 2)

Part 1 reproduces Kalra & Paddock: fleet 21.9 million miles/year; zero-failure 274.8 million miles (12.55 fleet-years) for fatalities, 3.9 million (0.18) for injuries, 1.6 million (0.07) for crashes; Poisson shortcut identical to one decimal; fatalities at 50/75/99% confidence: 64, 127, 422 million miles; precision ±20%: 96 fatalities, 8.81 billion miles, 402 fleet-years; 20% better: 4.96 billion (227 fleet-years); with 80% power 11.34 billion (518); 5% better with power 216 billion (9842). RAND rounds 4.97 billion to "about 225 years"; our 227 is the same number divided by 21.9 million. Chance of zero fatal crashes for a fleet exactly as safe as humans: 0.989 after 1M miles, 0.897 after 10M, 0.336 after 100M, 0.050 after 275M.

Part 2 (synthetic): four classes (clutter, car, pedestrian, debris), 2D Gaussian features with sd 0.75; training labels 4000/4000/1500/12; road mix 45/40/14.5/0.5%; shared-covariance Gaussian classifier; planner stops for pedestrian and debris. Pedestrians were deliberately placed far from other classes so that the rare class's effect is visible. Results on 200,000 test objects:
- priors from training counts: 1560 missed stops (0.78% of objects), 754 phantom stops; pedestrian recall 0.976 (698 missed, 44.7%); debris recall 0.000 (862 missed, 55.3% of missed stops while 0.5% of objects).
- equal priors: 355 missed (0.18%), 20673 phantom stops; pedestrian recall 0.954 (153, 43.1%), debris recall 0.743 (202, 56.9%).
- 1500 debris labels with equal priors: 355 missed, 19459 phantom; pedestrian 0.949 (135, 38.0%), debris 0.733 (220, 62.0%).
- autonomy example 90%.

## Exercises (with answers)

1. Understanding: Why does a modular stack make it easier to add a hard safety rule than an end-to-end network? Answer: modules have defined interfaces (a list of objects, a planned trajectory), so a rule can check or override the planner's output without retraining (Yurtsever §III-A.2); an end-to-end network has no such internal interface, and Bojarski note one cannot cleanly separate feature extraction from control.
2. Hand calculation: a fleet drives 50 million miles with no fatality. Using the Poisson bound, what fatality rate can be claimed at 95% confidence? Answer: λ ≤ −ln(0.05)/n = 2.996/5×10⁷ ≈ 6.0×10⁻⁸ per mile = 6.0 per 100 million miles, about 5.5 times the human rate of 1.09. Also, a fleet exactly as safe as humans would have zero fatalities in 50M miles with probability exp(−0.545) ≈ 0.58.
3. Boundary: a developer reports zero injuries in 4 million miles and says this proves it is safer than humans. Answer: 4M miles barely clears the 3.9M zero-failure bound for showing injury rate ≤ 77 per 100M at 95% confidence—that only shows "not worse than", not "better than"; showing 20% better with 80% power needs about 161 million miles (Table 1); moreover the miles may come from easier conditions (ODD), reported vs actual injuries differ, and the benchmark is uncertain.
4. Transfer/method choice: in the toy, equal priors cut missed stops from 1560 to 355 but raised phantom stops from 754 to 20673. What would you do? Answer: weigh costs: missed stops are safety-critical, phantom stops cause harsh braking that can itself cause rear-end risk and discomfort; better features (another sensor, cf. nuScenes multimodality) or targeted data on the rare class, then evaluate per class (slice evaluation) and in scenario tests; more labels alone did not help here because debris overlaps clutter and cars in the feature space (355 missed either way).
5. Evidence judgment: a news item compares crash counts of a robotaxi fleet with a city average. List checks. Answer: miles and exposure (where, when, weather—ODD); severity definitions and reporting differences; benchmark uncertainty and changes over time; enough events for a confidence interval (Kalra & Paddock Eq. 3–5); who was at fault is a different question from rate.

## Chinese terminology

autonomous driving 自动驾驶; automated driving system (ADS) 自动驾驶系统; self-driving stack 自动驾驶软件栈; perception 感知; prediction 预测; planning 规划; control 控制; localization 定位; HD map 高精地图; modular pipeline 模块化流水线; end-to-end learning 端到端学习; operational design domain (ODD) 运行设计域; takeover 接管; levels of driving automation 驾驶自动化分级; lidar 激光雷达; radar 毫米波雷达 (use 雷达); long tail 长尾; class imbalance 类别不平衡; rare class 罕见类别; missed stop 漏停; phantom stop / phantom braking 误停（幽灵刹车）; failure rate 失效率; reliability 可靠度; confidence level 置信水平; statistical power 统计功效; Poisson distribution 泊松分布; zero-failure bound 零失效界; fleet-year 车队年; scenario testing 场景测试; simulation 仿真; intervention 干预; disengagement 脱离; benchmark 基准; detection score 检测分数; mean average precision 平均精度均值 (mAP); imitation learning 模仿学习; behaviour cloning 行为克隆; data augmentation 数据增强.

## Pitfalls for the writer

- Do not state current SAE J3016 definitions as if read from the standard; attribute to Yurtsever et al. (2020) and, for the 2014 three-level description, to Kalra & Paddock (2016).
- Do not claim any company's vehicles are safer or less safe; the only fleet data are the 2009–2015 figures as Kalra & Paddock reported them, with Blanco et al.'s caveat.
- No legal-status claims (only: RAND footnote that some states such as California required trained drivers behind the wheel, as of the 2012 vehicle code they cite — optional; better omit).
- Kalra & Paddock's numbers assume full automation compared with all-vehicle human rates; the method transfers but the numbers change with the benchmark.
- "About 225 years" (RAND) vs 227 from our code: same miles, rounding.
- The toy is synthetic; class geometry was chosen to make the point; do not generalize the percentages.
- Bojarski's 98% autonomy excludes lane changes and turns.

## Checker corrections (independent check, 2026-12-04)

- Kalra & Paddock page locators, by the report's printed page numbers: the lower-bound remark is on p. 2 and p. 4 (not p. 5); footnote 8 on benchmark scope is on p. 3 (not p. 4); Eq. 3–5 with 96 fatalities, 8.8 billion miles and about 400 years are on p. 5; Eq. 6–7 and about 225 years on p. 7; Eq. 8–9, 11.3 billion miles, 518 years and 215 billion miles on p. 8; the "optimistic" paragraph with the 1994 rate of 1.73 and the two-sample test is on p. 9 (not p. 10); Table 1, the conclusions and adaptive regulation are on pp. 10–11 (not pp. 11–12).
- RAND's 215 billion miles vs the example's 216 billion: Eq. 9 gives about 215.5 billion with either rounded or exact z values, so the difference is rounding, not z rounding.
- nuScenes Table 4: the paper does not say why PointPillars and MonoDIS differ in NDS; the table shows the lidar method with much smaller translation and velocity errors (mATE 0.52 vs 0.74 m, mAVE 0.32 vs 1.55 m/s).
