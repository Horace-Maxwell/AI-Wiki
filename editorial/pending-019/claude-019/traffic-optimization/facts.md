# traffic-optimization — research record (batch 019)

## Scope

Machine learning and optimization for road traffic at the network and intersection level: signal control (fixed-time, actuated, adaptive systems such as SCATS, max-pressure, reinforcement learning), traffic forecasting on sensor graphs (DCRNN), route choice and Braess's paradox in outline, the simulator-to-field gap for signal controllers, and evaluation (delay, travel time, throughput, queue length, stops).

Belongs elsewhere (link, do not re-teach): `reinforcement-learning`, `markov-decision-processes`, `q-learning`, `temporal-difference`, `multi-agent-rl` (the RL machinery); `graph-neural-networks`, `gru`, `time-series-forecasting` (forecasting machinery); `game-theory`, `nash-equilibrium` (equilibrium concepts); `sim-to-real`, `benchmark-design`, `reward-hacking` (evaluation and reward design); `autonomous-driving` (vehicle-level driving; batch-019 sibling, inline code). Unpublished siblings named neutrally: `public-sector-ai`, `ai-risk-management`, `application-failure-analysis`.

## Kind and level

`engineering`; level `intermediate`.

## Sources actually read (full text via pdftotext)

- `wei-signal-control-survey-2020-scoped-019` — Hua Wei, Guanjie Zheng, Vikash Gayah, Zhenhui Li, "A Survey on Traffic Signal Control Methods", arXiv:1904.08117v3 (16 Jan 2020; v1 17 Apr 2019), 32 pages. Read: abstract, §1 (1.1–1.4), §2 (terms, objective, special considerations), §3 (3.1 Webster, 3.2 GreenWave, 3.3 Maxband, 3.4 actuated, 3.5 SOTL, 3.6 max-pressure, 3.7 SCATS), §4.1 (RL framework, Examples 4.2–4.3), §4.2 (state, reward, action definitions with Tables 4–5), §4.3.3 (tabular vs approximation, Table 9), §4.4 Table 10 only, §4.5 (simulation environment, road network, traffic flow with Tables 11–13), §4.6 (challenges), §5. Not read: §4.3.1–4.3.2 in full, the §4.4 text, Appendix Table 14 beyond its first rows, references. NOTE: the brief named "Recent advances in reinforcement learning for traffic signal control" (SIGKDD Explorations 2021) with this arXiv ID; the arXiv record actually carries the title above. The SIGKDD Explorations paper was not read; the article cites the arXiv survey under its real title.
- `li-dcrnn-2018-scoped-019` — Yaguang Li, Rose Yu, Cyrus Shahabi, Yan Liu, "Diffusion Convolutional Recurrent Neural Network: Data-Driven Traffic Forecasting", ICLR 2018, arXiv:1707.01926v3 (22 Feb 2018). Read pp. 1–8: abstract, §1, §2 (2.1–2.3), §3, §4 with Table 1 and the variant studies (Figures 3–7 discussion). Not read: appendices, conclusion page beyond what was reached, references.
- `roughgarden-cs364a-l11-selfish-routing-scoped-019` — Tim Roughgarden, CS364A Lecture #11 "Selfish Routing and the Price of Anarchy", lecture notes dated 28 Oct 2013. PDF fetched with the WebFetch tool (plain curl got HTTP 406 from the host's mod_security; no workaround tried). Read pp. 1–7: §1, §2.1 Braess's paradox, §2.2 Pigou, §2.3 nonlinear Pigou, §3 (Theorem 3.1, Table 1, Definition 3.2, Pigou bound, Theorem 3.3), §4 opening (flows, equilibrium definition). Not read: rest of §4, §5 proof, exercises, references. Notes are for personal use; linked, not copied.

## Key claims

1. Traffic signal control aims to minimize vehicles' travel time by coordinating movements at intersections; widely used adaptive systems such as SCATS and SCOOT rely heavily on manually designed signal plans selected by loop-detector volumes. [wei abstract, §1.1]
2. Loop sensors are missing or poorly maintained at many intersections and only see vehicles passing over them; the authors show a Hangzhou intersection whose cycle length rarely changed over April 2018. [wei §1.1, Fig. 1]
3. Terms: approach, lane, movement; a phase is a set of non-conflicting movement signals; a cycle-based plan repeats a phase sequence with cycle length and phase split. [wei §2.1]
4. Efficiency measures: travel time (most common objective: average travel time), queue length, number of stops, throughput (vehicles completing trips in a period); safety is handled by separating conflicting movements in time. [wei §2.2]
5. Practical constraints: yellow plus all-red of 3–6 s between conflicting greens; minimum green for pedestrians; left-turn phases above a volume threshold. [wei §2.3]
6. Webster's method (fixed-time, single intersection) assumes uniform flow over a period and gives a cycle length C_des = N·t_L / (1 − V_c/(3600/h · PHF · v/c)) and green splits proportional to critical lane volumes. [wei §3.1 Eq. 1–2]
7. If a cycle shorter than C_des is used, queues keep growing (oversaturation); longer cycles raise mean delay roughly linearly with cycle length. [wei §3.1 after Eq. 3]
8. GreenWave and Maxband coordinate offsets between neighbouring signals so platoons meet successive greens (GreenWave one direction; Maxband two directions via a mixed-integer linear program). [wei §3.2–3.3]
9. Actuated control keeps or changes the phase from "requests": the current phase requests extension while under minimum green or a vehicle approaches; competing phases request green when waiting vehicles exceed a threshold (fully- vs semi-actuated rules in Table 2). [wei §3.4]
10. Max-pressure picks the phase with the largest pressure (incoming minus outgoing queue) and, per Varaiya 2013 as the survey reports, maximizes network throughput. [wei §3.6]
11. SCATS selects among pre-defined plans using the degree of saturation measured from detector gaps. [wei §3.7]
12. RL casts signal control as an MDP: state (e.g. queue length, waiting time, phase, vehicle positions), action (set phase duration, set split, keep/change, choose next phase), reward (weighted sums of queue, waiting time, delay change, throughput, signal-change frequency, pressure). [wei §4.1–4.2, Tables 4–5]
13. Travel time is hard to use directly as reward; minimizing queue length is described as equivalent to minimizing total travel time. [wei §4.2.2]
14. Reward weights are ad hoc; small changes in weights can give dramatically different results, and maximizing such rewards is not guaranteed to optimize travel time. [wei §4.2.2, §4.6.1]
15. Early methods used tabular Q-learning on discretized congestion levels; tabular methods do not scale and treat similar states as unrelated; recent work uses function approximation such as deep networks. [wei §4.3.3]
16. Deploying and testing controllers is costly, so simulation is used before implementation; mobility models (car following, lane changing, routing) significantly affect results, so the simulator must be as close to reality as possible; tools include SUMO and CityFlow. [wei §4.5, §4.5.1]
17. Most studies test synthetic grids; the number of intersections tested is mostly under twenty; real-network studies exist up to 2150 intersections (Chen et al. 2020). [wei §4.5.2, Table 12]
18. Challenges: ad hoc formulations; learning efficiency (trial and error causes real jams); credit assignment; safety, since signal malfunctions might cause accidents; RL lacks connection to transportation theory, making purely data-driven deployment risky. [wei §4.6]
19. Traffic forecasting predicts future speeds of a sensor network from history and the road graph; spatial dependence is non-Euclidean and directional (downstream traffic matters more). [li §1]
20. DCRNN models traffic as diffusion on a weighted directed graph, uses K-step bidirectional random-walk diffusion convolution inside GRU cells, a sequence-to-sequence encoder-decoder and scheduled sampling. [li §2.2–2.3]
21. Datasets: METR-LA (207 loop detectors, Los Angeles County highways, Mar–Jun 2012) and PEMS-BAY (325 sensors, Bay Area, Jan–May 2017); speeds aggregated to 5-minute windows; 70/10/20 train/validation/test. [li §4]
22. DCRNN reports 12–15% improvement over baselines; e.g. METR-LA 1-hour MAE 3.60 vs 4.37 for FC-LSTM and 4.16 for historical average. [li abstract, Table 1]
23. Removing diffusion convolution (DCRNN-NoConv) gives much higher validation error; a directed graph beats an undirected ChebNet variant (GCRNN). [li §4]
24. Braess's paradox (Roughgarden's version): one unit of traffic from s to t; edges s→v and w→t cost x, s→w and v→t cost 1; equilibrium splits evenly with travel time 3/2. Adding a zero-cost v→w link makes the zig-zag path dominant and every driver's time 2, while the best possible average remains 3/2; price of anarchy 4/3. [roughgarden §2.1, Fig. 1]
25. Price of anarchy = equilibrium travel time / minimum possible average travel time. [roughgarden §2.1]
26. A flow is an equilibrium iff traffic uses only shortest paths given current congestion. [roughgarden §4]
27. With affine cost functions, the POA of selfish routing is at most 4/3; it can be large only with highly nonlinear cost functions (quartic about 2.2). [roughgarden §3, Table 1]

## Equations (identical in both languages)

1. Webster cycle (Wei Eq. 1):
   $$C_{\text{des}}=\frac{N\,t_L}{1-\dfrac{V_c}{\frac{3600}{h}\cdot \text{PHF}\cdot (v/c)}}$$
2. Q-learning update with an event-based discount (our notation, standard Q-learning with a decision gap of k seconds):
   $$Q(s,a)\leftarrow Q(s,a)+\eta\Big[r+\gamma^{k}\max_{a'}Q(s',a')-Q(s,a)\Big]$$
3. Diffusion convolution (Li et al. Eq. 2):
   $$X_{:,p}\star_{\mathcal G}f_\theta=\sum_{k=0}^{K-1}\Big(\theta_{k,1}\big(D_O^{-1}W\big)^{k}+\theta_{k,2}\big(D_I^{-1}W^{\top}\big)^{k}\Big)X_{:,p}$$
4. Price of anarchy:
   $$\text{PoA}=\frac{T_{\text{eq}}}{T_{\text{opt}}}=\frac{2}{3/2}=\frac{4}{3}$$
   T_eq equilibrium average travel time, T_opt minimum possible average travel time.

## Worked example (example.py, numpy + stdlib)

Single intersection, two approaches, 1 s steps, Bernoulli arrivals, half-hour episodes (1800 s); demand shifts from N–S heavy (0.24 vs 0.08 cars/s) to E–W heavy halfway; simulator discharge 1 car per 2 s on green, field 1 car per 3 s; 4 s lost per switch; min green 5 s, max 40 s. Delay per car = total car-seconds waiting / cars served. Fixed plan from Webster with average demand (0.16 each, PHF 1, v/c 0.9): cycle 27.7 s, 9.8 s green per phase (the controller rounds to 10 s, so each direction can discharge at most 10/28 × 0.5 ≈ 0.18 cars/s, below the 0.24 peak). Actuated: switch when the green queue is empty and the red queue is not (after min green). Q-learning: state (phase, green-queue bin, red-queue bin, green-time bin), actions keep/switch, reward −car-seconds waited since last decision, γ = 0.95 per second, η = 0.1, ε = 0.2, 120 training half-hours; three agents with seeds 7, 8, 9; Q-tables 145, 146, 144 entries.

Also printed: with 10 s greens each direction can discharge at most 0.18 cars/s (peak demand 0.24).

Printed (20 test half-hours each):
- simulator: fixed 179.5 s / 506 / 50.5 / 81; actuated 10.1 s / 577 / 3.2 / 11; Q #1 15.3 / 574 / 4.9 / 15; Q #2 21.8 / 572 / 6.9 / 17; Q #3 27.2 / 571 / 8.6 / 21.
- field: fixed 661.9 / 339 / 124.6 / 242; actuated 146.1 / 501 / 40.7 / 81; Q #1 223.1 / 463 / 57.3 / 119; Q #2 176.2 / 493 / 48.3 / 89; Q #3 178.0 / 489 / 48.4 / 94. Ranking among Q agents reverses: #1 best in simulator, worst in field.
- steady demand, simulator: fixed 38.9 s / 564 / 12.3 / 27; actuated 11.3 / 578 / 3.6 / 11.
- Braess: 2 paths equilibrium 0.5/0.5, 1.500 h, optimum 1.500, ratio 1.000; 3 paths all on s-v-w-t, 2.000 h, optimum 1.500, ratio 1.333.

## Exercises (with answers)

1. Understanding: why does a fixed-time plan computed from average demand fail when demand shifts? Answer: Webster assumes uniform flow; the plan gives each direction ≈0.18 cars/s capacity, below the 0.24 peak, so queues grow during each peak (Wei §3.1: cycles too short oversaturate); in the toy delay is 179.5 s vs 38.9 s under steady demand.
2. Hand calculation (Webster): N = 2 phases, t_L = 4 s, h = 2 s, PHF = 1, v/c = 0.9, V_c = 900 veh/h. Answer: 3600/2 = 1800; 1800 × 0.9 = 1620; 900/1620 = 0.556; 1 − 0.556 = 0.444; C = 8/0.444 = 18 s.
3. Boundary/counterexample: Braess — adding a road made everyone slower (1.5 → 2 h). Explain, and say when adding capacity cannot hurt the system optimum. Answer: drivers each choose their own fastest path; the zig-zag is never worse for an individual, so all take it and congest both x-edges; the optimum with the new link is still 1.5 (the planner can just not use it) — adding links never hurts the optimum, only the selfish equilibrium.
4. Transfer/evaluation: a paper reports an RL controller beating fixed-time by 40% in SUMO on a 4×4 grid. What else do you want? Answer: comparison with actuated and max-pressure baselines (Wei §3 recommends them), multiple training seeds (toy: 15.3–27.2 s across seeds), sensitivity to simulator parameters (toy: ranking reversal with 3 s headway), real or realistic demand, several metrics (delay, throughput, queue, stops), and safety constraints (min green, yellow).
5. Method choice: traffic speeds from 200 highway sensors — why a directed graph model? Answer: correlation follows road network distance and direction, not Euclidean distance; DCRNN's directed diffusion beat an undirected variant and removing graph convolution raised error (Li §1, §4).

## Chinese terminology

traffic signal control 交通信号控制; intersection 交叉口; approach 进口道; phase 相位; cycle length 周期长度; green split 绿信比; offset 相位差; fixed-time control 定时控制; actuated control 感应控制; adaptive control 自适应控制; max-pressure 最大压力控制; saturation headway 饱和车头时距; saturation flow 饱和流率; lost time 损失时间; yellow and all-red 黄灯与全红; minimum green 最小绿灯时间; degree of saturation 饱和度; delay 延误; travel time 行程时间; throughput 通行量; queue length 排队长度; number of stops 停车次数; oversaturation 过饱和; traffic forecasting 交通预测; loop detector 线圈检测器; diffusion convolution 扩散卷积; scheduled sampling 计划采样; sequence-to-sequence 序列到序列; selfish routing 自私路由; user equilibrium (Wardrop) 用户均衡; system optimum 系统最优; price of anarchy 无政府代价; Braess's paradox 布雷斯悖论; simulator 仿真器; microscopic simulation 微观仿真; sim-to-real gap 仿真到现实差距; credit assignment 信用分配; tabular Q-learning 表格型 Q-learning.

## Pitfalls for the writer

- Cite Wei et al. under the arXiv title "A Survey on Traffic Signal Control Methods" (v3, Jan 2020), not as a 2021 SIGKDD Explorations paper.
- Max-pressure's throughput optimality is Varaiya's result as the survey reports it; we did not read Varaiya.
- Do not claim real-world deployment results for RL controllers; the survey says most tests are in simulation.
- Braess's paradox here is the stylized network; do not claim it occurs at any particular real road.
- Toy delay per car divides by cars served; under oversaturation it overstates and mixes in cars still queued.
- DCRNN's numbers are on its 2017-era datasets and baselines; newer methods not read.
- Webster's formula as given in Wei's survey (HCM-style), not Webster's original 1958 formula; say "Webster's method as presented by Wei et al."

## Checker corrections (independent check, 2026-12-04)

- Li et al. do not give a distance in metres for the opposite-direction sensors; they say only that the two roads are close in Euclidean space but far in road-network distance (§1, Figure 1).
- DCRNN error units: a search of the full extracted text of arXiv:1707.01926v3 finds no speed unit (no mph or km/h), so the MAE figures stay unitless in the article.
- Roughgarden's 4/3 bound is stated for affine cost functions (§3), not only linear ones.
- In example.py a switch takes the decision second plus the 4 lost seconds, so no car leaves for 5 seconds per switch; the printed 0.18 cars/s capacity is an upper bound.
- The Q-learning state bins were refined after a coarser earlier version failed to learn; the article text now discloses this in both languages without numbers from the earlier run.
