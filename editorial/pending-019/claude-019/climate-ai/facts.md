# climate-ai — research record (batch 019, Claude writer subagent, 2026-12-04)

## Scope

Machine learning inside climate science: emulators of expensive climate models (ClimateBench), ML parameterizations of sub-grid processes (Rasp, Pritchard & Gentine 2018), downscaling and extreme-event detection in outline, detection and attribution in outline, and the central critique that stability (offline skill versus online behaviour) and extrapolation to new climates are hard. Plus the wider map of climate-relevant ML uses in Rolnick et al. ("Tackling climate change with machine learning"), kept to what was read (introduction, the domain list, §1 opening and §1.1 forecasting, §7 climate prediction).

Neighbours: `weather-forecasting` (this batch, unpublished; medium-range weather, reanalysis, GraphCast etc.), `time-series-forecasting` (published), `gaussian-processes` (published; ClimateBench GP baseline), `random-forests` (published), `lstm` (published), `super-resolution` (published; downscaling), `out-of-distribution` (published; extrapolation), `generalization`, `overfitting` (published), `interpretable-models` (published), `benchmark-design` (published), `energy-efficiency` (published; ML's own footprint is not covered here), `uncertainty-calibration` (published). Unpublished siblings: `remote-sensing`, `agriculture-ai`, `scientific-discovery`, `materials-discovery`, and catalogue topics `physics-informed-networks`, `neural-operators`. No policy advocacy: the article describes evidence and methods.

## Kind and level

concept; intermediate.

## Sources actually read

- `rasp-pritchard-gentine-2018-scoped-019` — Rasp, Pritchard & Gentine, "Deep learning to represent sub-grid processes in climate models", arXiv:1806.04731v3 (7 Sep 2018), PDF via pdftotext; journal version PNAS 115(39), 9684–9689 (2018) per Crossref metadata (journal PDF not read). Read the whole main text (abstract, introduction, setup, mean climate, variability, energy conservation, generalization, discussion) and the Supplemental Methods (SPCAM setup and speed, SST setup, neural network details, normalization, stability of deep vs shallow networks) plus figure captions S1–S6. References only spot-checked.
- `watson-parris-climatebench-2022-scoped-019` — Watson-Parris et al., "ClimateBench v1.0: A Benchmark for Data-Driven Climate Projections", JAMES 14(10), e2021MS002954 (October 2022; volume/issue per Crossref), CC BY published version PDF from the Oxford Research Archive (ORA). The Wiley site returned a bot check, so the ORA copy was used. Read: abstract, plain-language summary, §1 introduction, §2 data (2.1 inputs, 2.2 target ESM, 2.3 outputs), §3 benchmark task (3.1 metrics: NRMSE and CRPS text; 3.2 baseline evaluation incl. pattern scaling), §4 baseline emulators (4.1 GP, 4.2 random forest, 4.3 CNN-LSTM), §5 discussion (5.1 climate-specific challenges, 5.2 trustworthiness incl. physical constraints and interpretability, 5.3 research opportunities incl. hybrid modelling and out-of-distribution queries, 5.4 detection and attribution), §6 conclusions, appendix figure captions. Not usable: Table 2 values and the metric equations were garbled in text extraction, so no table numbers are quoted.
- `rolnick-tackling-climate-2022-scoped-019` — Rolnick et al., "Tackling Climate Change with Machine Learning", arXiv:1906.05433v2 (5 Nov 2019); journal version ACM Computing Surveys 55(2), 2022, per Crossref (journal version not read). Read: abstract, introduction (audiences, flags, collaboration, "not a silver bullet"), table of contents (13 domains), §1 opening and §1.1 forecasting supply and demand (first page), §7 climate prediction in full (7.1 uniting data, ML and climate science: 7.1.1 data, 7.1.2 accelerating climate models, 7.1.3 working with climate models; 7.2 forecasting extreme events: 7.2.1 storm tracking, 7.2.2 local forecasts; 7.3 discussion). Not read: §§2–6 and §§8–13 beyond the table of contents.
- `lorenz-predictability-1995-scoped-019` (shared with weather-forecasting, identical row) — pp. 11–12: two-scale model Eqs. (2)–(3), K = 36, J = 10, c = b = 10, h = 1, F = 10, step 0.005 units; fast scale fluctuates about 10 times faster with about 1/10 the amplitude; Y as a convective-scale quantity.

## Key claims

1. Climate-model grids are about 50–100 km horizontally, while clouds can be a few hundred metres; the effects of such sub-grid processes are represented by parameterizations that are heuristically developed and tuned. [rasp-pritchard-gentine-2018-scoped-019 §Introduction]
2. Inaccuracies in cloud parameterizations cause persistent model biases and large uncertainty about how much the Earth will warm under rising greenhouse gases. [rasp-pritchard-gentine-2018-scoped-019 §Introduction]
3. Cloud-resolving models (grid of 4 km or finer) treat deep convection explicitly and fix many of these issues but are far too expensive for global climate-change simulations; short runs of months to a few years are becoming feasible. [rasp-pritchard-gentine-2018-scoped-019 §Introduction]
4. Rasp et al. trained a network on superparameterized CAM (SPCAM, an aquaplanet with fixed sea-surface temperatures, about 2° grid, 30 levels, 30-minute step, a 2D cloud-resolving model of eight 4-km columns in each grid column). [rasp-pritchard-gentine-2018-scoped-019 §Setup, Suppl. Methods]
5. The network maps a 94-element input (temperature, humidity and wind profiles, surface pressure, incoming solar radiation, sensible and latent heat fluxes) to a 65-element output (heating and moistening rates, radiative fluxes, precipitation); it is a 9-layer fully connected network of 256 nodes per layer, 567,361 parameters, trained with MSE on one simulated year (about 140 million samples). [rasp-pritchard-gentine-2018-scoped-019 §Setup, Suppl. Methods]
6. Coupled into the climate model (NNCAM), it ran stable multi-year simulations that closely reproduced SPCAM's mean climate, precipitation extremes and tropical wave spectrum, whereas the conventional scheme (CTRLCAM) had a double ITCZ, too much drizzle and missing extremes. [rasp-pritchard-gentine-2018-scoped-019 Abstract, §Mean climate, §Variability]
7. The network's physical parameterization ran about 20 times faster than SPCAM's (8 times faster than CTRLCAM's), giving a total model speed-up of about 10 relative to SPCAM. [rasp-pritchard-gentine-2018-scoped-019 Suppl. Methods]
8. The network's heating and moistening rates were smoother and less variable than SPCAM's; the authors hypothesise that, faced with chaotic targets, a deterministic network predicts close to the mean to lower its loss. [rasp-pritchard-gentine-2018-scoped-019 §Variability]
9. The network approximately conserved column energy without being told to. [rasp-pritchard-gentine-2018-scoped-019 §Energy conservation]
10. Networks with one or two hidden layers produced unstable modes and unrealistic artefacts when coupled; four layers was the minimum that worked, and beyond that training skill showed little correlation with prognostic (coupled) performance. [rasp-pritchard-gentine-2018-scoped-019 Suppl. Methods]
11. Trained on the reference climate only, the network handled a new zonally asymmetric SST pattern (up to 3 K beyond the training climate) but failed under a global +4 K warming; trained on +4 K only, it failed at the cold poles of the reference climate; trained on both reference and +4 K, it worked at both and in between. The authors conclude it can interpolate but not extrapolate much beyond its training climate. [rasp-pritchard-gentine-2018-scoped-019 §Generalization]
12. The authors relate this to overfitting, note their idealized climate is more homogeneous than the real one, that no tuning is possible after training, and that learning from observations rather than simulations is a grand challenge. [rasp-pritchard-gentine-2018-scoped-019 §Discussion]
13. Complex Earth System Models (ESMs) are too expensive to run every possible emission scenario, so scenario exploration relies on one-dimensional impulse-response models or pattern scaling, which breaks down for precipitation. [watson-parris-climatebench-2022-scoped-019 §1]
14. ClimateBench trains emulators on NorESM2 (CMIP6) simulations to predict annual-mean maps (about 2°, 96 × 144) of surface temperature, diurnal temperature range, precipitation and its 90th percentile from CO₂ (cumulative emissions), CH₄, and SO₂ and black-carbon emission maps; scenario ssp245 is held out as the test. [watson-parris-climatebench-2022-scoped-019 §1–2]
15. The test scenario was chosen so emulators interpolate rather than extrapolate, and idealized runs add training data at the "corners" of input space. [watson-parris-climatebench-2022-scoped-019 §2]
16. The score is a normalized RMSE combining spatial and global-mean errors over 2080–2100, averaged over three ensemble members to reduce internal variability; CRPS is suggested for probabilistic emulators. [watson-parris-climatebench-2022-scoped-019 §3.1]
17. Baselines (a Gaussian process, a random forest, a CNN-LSTM neural network) all used 754 training points that are not fully independent; the neural network performed best overall; all did worse on an aerosol-only scenario. [watson-parris-climatebench-2022-scoped-019 §4, §6]
18. Random forests cannot extrapolate by construction; a GP's predictive variance signals when inputs leave the training data, and detecting out-of-distribution queries is hard in high dimensions. [watson-parris-climatebench-2022-scoped-019 §4.2, §5.3]
19. Only about 500 training years represent realistic climate states, a small-data regime under covariate shift that is hard for deep learning. [watson-parris-climatebench-2022-scoped-019 §5.1]
20. Emulators gain trust by proxy, reproducing a physical model; as a check, the baseline emulators reproduced NorESM2's hydrological sensitivity, where global precipitation is limited by energy balance to about 2–3% per K while local changes can follow Clausius–Clapeyron's 6–7% per K. [watson-parris-climatebench-2022-scoped-019 §5.2, Fig. 6]
21. Detection and attribution asks which observed changes can be attributed to human emissions; a common approach, going back to Hasselmann (1993), uses model simulations to derive fingerprints, often with multiple linear regression; fast emulators could enable higher-dimensional attribution. [watson-parris-climatebench-2022-scoped-019 §5.4]
22. NorESM2 has a relatively low equilibrium climate sensitivity of 2.5 K. [watson-parris-climatebench-2022-scoped-019 §2.2]
23. Rolnick et al. survey ML for both mitigation (reducing emissions) and adaptation, over 13 domains from electricity systems to finance, flagging High Leverage, Long-term and Uncertain Impact applications, and stress that ML is not a silver bullet and requires collaboration with domain experts. [rolnick-tackling-climate-2022-scoped-019 §Introduction, Table 1]
24. Better forecasts of variable generation and demand can reduce reliance on carbon-emitting standby plants. [rolnick-tackling-climate-2022-scoped-019 §1.1]
25. ML is likely to help where data are plentiful but hard to model with traditional statistics, or where good models exist but are too expensive. [rolnick-tackling-climate-2022-scoped-019 §7.1]
26. Many climate problems are irreducibly data-limited: the Earth produces at most one year of new climate data per year. [rolnick-tackling-climate-2022-scoped-019 §7.1.2]
27. Climate models can be tested only against long-term observations, whereas weather forecasts are tested daily; weather modellers have had far more test data. [rolnick-tackling-climate-2022-scoped-019 §7.2]
28. ML is widely used to make local forecasts from coarse 10–100 km climate or weather model output (downscaling), with methods including support vector machines, autoencoders, Bayesian deep learning and super-resolution CNNs. [rolnick-tackling-climate-2022-scoped-019 §7.2.2]
29. Finding extremes in climate model output is a skewed classification problem; deep learning has been used to classify, detect and segment cyclones, atmospheric rivers and tornadoes. [rolnick-tackling-climate-2022-scoped-019 §7.2.1]
30. The best climate predictions come from ensembles of 20 or more models; combining them is an ML problem. [rolnick-tackling-climate-2022-scoped-019 §7.1.3]
31. Lorenz's two-scale model couples K slow variables X_k to J fast variables Y_{j,k} per sector through terms with coefficient hc/b; with c = b = 10 the fast scale fluctuates about 10 times faster at about one tenth the amplitude, and Y can be read as a convective-scale quantity. [lorenz-predictability-1995-scoped-019 pp. 11–12]

## Equations

Two-scale model (slow equation; the printed Eq. 2 omits +F though the text sets F = 10; we include F):
$$\frac{dX_k}{dt}=-X_{k-1}(X_{k-2}-X_{k+1})-X_k+F+U_k,\qquad U_k=-\frac{hc}{b}\sum_{j=1}^{J}Y_{j,k}$$
Parameterized model and offline fit:
$$\frac{dX_k}{dt}=-X_{k-1}(X_{k-2}-X_{k+1})-X_k+F+P_\theta(X_k),\qquad \hat\theta=\arg\min_\theta\sum_{n}\big(P_\theta(X^{(n)})-U^{(n)}\big)^2$$
Emulator (schematic):
$$\hat{\mathbf y}_{\text{year}}=g_\theta\big(\mathrm{CO_2},\ \mathrm{CH_4},\ \mathrm{SO_2},\ \mathrm{BC}\big)$$

## Worked example (example.py; synthetic only)

Two-scale Lorenz model with K = 36, J = 10, h = 1, b = c = 10 (Lorenz's values), RK4 step 0.005, 8 parallel runs of 10 time units after 2 units of spin-up, sampled every 10 steps; regimes F = 10 (training), 14 and 18 (stand-ins for more energetic, "warmer" climates). Parameterizations: polynomials P(X_k) fitted by least squares to the coupling term U_k: cubic trained at F = 10, degree 7 trained at F = 10, cubic trained at F = 10 and 18. Online: slow model alone with P (RK4, step 0.01, 10 units, from 8 true states).

Numbers to quote:
- Truth mean/std/min/max of X: F=10 2.54/3.53/−7.8/14.5; F=14 3.14/4.93/−12.0/19.9; F=18 3.38/6.07/−19.0/24.8.
- Offline RMSE (std of true term): F=10 [1.27] cubic 0.525, deg-7 0.513, cubic(10+18) 0.559; F=14 [1.53] 0.798, 0.976, 0.707; F=18 [1.71] 1.256, 4.990, 0.834. Share of X outside the F=10 training range: 0.000, 0.014, 0.062.
- Online mean/std: F=10 truth 2.54/3.53; no sub-grid term 2.53/4.31; cubic 2.50/3.51; deg-7 2.49/3.51; cubic(10+18) 2.54/3.56. F=14 truth 3.14/4.93; none 2.98/5.70; cubic 3.05/4.96; deg-7 blew up at t = 0.29; cubic(10+18) 3.01/4.85. F=18 truth 3.38/6.07; none 3.26/6.88; cubic 3.43/6.39; deg-7 blew up at t = 0.15; cubic(10+18) 3.36/6.03.

Readings: leaving out the sub-grid term makes the slow model too variable (std 4.31 vs 3.53 at F=10). The degree-7 fit has the lowest in-regime offline error and works online at F=10, but blows up quickly in warmer regimes, where only 1.4% / 6.2% of states are outside the training range; its F=14 offline error (0.976) looks only moderately worse, so offline error did not predict the online failure. The cubic fit stays stable but its error grows out of regime and at F=18 its variability is 5% too high (6.39 vs 6.07). Training at both edges (10 and 18) gives the best offline error at F=14 and F=18 and the closest F=18 climate (3.36/6.03); at F=14 both cubics are close to truth (4.96 and 4.85 vs 4.93). Seed 2018 was the first seed used; runtime about 2.4 s with BLAS threads pinned to 1.

## Exercises (with answers)

1. (Understanding) Why can a parameterization with lower offline error be worse online? — Online, its outputs feed back into the state; errors accumulate and can push the state outside the training range, where a flexible fit may behave wildly. Toy: degree 7 has offline 0.513 vs 0.525 at F=10 but blows up at F=14 and 18. Rasp et al.: training skill showed little correlation with coupled performance; shallow networks were unstable.
2. (Hand calculation) Global precipitation 1000 mm/yr; 3 K global warming. Energy-limited range 2–3%/K gives 6–9%, i.e. +60 to +90 mm/yr. An emulator predicting +200 mm/yr (20%, 6.7%/K) matches local Clausius–Clapeyron scaling but not the global energy constraint, so it fails ClimateBench's physical check.
3. (Boundary) A random-forest emulator trained on scenarios up to a cumulative CO₂ level is asked about a higher one. — A forest averages training targets in its leaves, so its predictions cannot exceed the range seen in training; it will plateau. ClimateBench notes forests cannot extrapolate by construction; a GP would revert to its prior mean but flag the case with high variance.
4. (Method choice) Designing training data for an ML parameterization meant for warming scenarios. — Include runs at the edges of the expected climate (cold and warm), as Rasp et al.'s reference+4K and ClimateBench's idealized "corner" runs did; test online in held-out climates, not only offline; monitor whether inputs leave the training range.
5. (Evidence judgment) "Our network cuts offline parameterization error by 30%, so future projections will improve." — Not supported until the scheme is coupled and run for years, in the present climate and in warmer held-out climates, with checks of stability, conservation and variability.

## Chinese terminology

climate model 气候模式; Earth system model 地球系统模式; general circulation model 大气环流模式; parameterization 参数化; sub-grid process 次网格过程; cloud-resolving model 云分辨模式; superparameterization 超级参数化; convection 对流; emulator 仿真器; emission scenario 排放情景; Shared Socioeconomic Pathway 共享社会经济路径 (SSP); pattern scaling 格局缩放; impulse-response model 脉冲响应模型; diurnal temperature range 气温日较差; aerosol 气溶胶; black carbon 黑碳; equilibrium climate sensitivity 平衡气候敏感度; hydrological sensitivity 水文敏感度; internal variability 内部变率; downscaling 降尺度; detection and attribution 检测与归因; fingerprint 指纹; offline / online evaluation 离线 / 在线评估; coupled run 耦合运行; extrapolation 外推; interpolation 内插; covariate shift 协变量偏移; mitigation 减缓; adaptation 适应; forcing 强迫; sea-surface temperature 海表温度; double ITCZ 双热带辐合带.

## Pitfalls for the writer

- Rasp et al. is an idealized aquaplanet with fixed SSTs, no seasons, no condensed water; do not present it as a working parameterization in a real climate model.
- "Warmer" in the toy is a larger forcing F, not temperature; say it is a stand-in.
- ClimateBench Table 2 numbers were not readable; quote no scores from it.
- Rolnick: only the introduction, §1 opening/§1.1 and §7 were read; do not summarise other sections beyond the domain list.
- ClimateBench ECS: say "relatively low 2.5 K", per the paper.
- Detection and attribution and downscaling are covered only in outline, from ClimateBench §5.4 and Rolnick §7.2.2; no claims about specific attribution results.
- Avoid policy advocacy; describe evidence.
- Lorenz's printed Eq. (2) omits +F; we include it (the text sets F = 10).

## Checker corrections (independent AI check, 2026-12-04)

- Claim 20: ClimateBench §5.2 says the random-forest emulator underestimates NorESM2's hydrological sensitivity; the emulators learn the relationship from the model, and the authors read this as retaining physical laws over the range of the training data. "Reproduced" is too strong for all three baselines.
- Claim 23: Rolnick et al. define the Uncertain Impact flag as applications whose effect on greenhouse-gas emissions is uncertain (for example through the Jevons paradox) or that may have undesirable side effects; the introduction does not say the effect could be negative.
