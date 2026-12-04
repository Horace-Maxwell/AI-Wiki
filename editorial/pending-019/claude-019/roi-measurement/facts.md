# roi-measurement — fact sheet (batch 019)

## Scope

**This article answers:** how to measure the value an AI system creates. It covers defining the counterfactual (what would have happened without the system), the difference between causal evidence and before/after comparisons, turning an effect into money with all costs counted and an uncertainty interval, what field and lab experiments found about AI and worker productivity (including uneven gains and the "outside the frontier" loss), and why economy-wide productivity statistics can lag behind firm-level gains.

**Neighbouring topics (catalogue IDs):**
- Published, link: `randomized-experiments`, `causal-inference`, `confounding`, `difference-in-differences` (the design behind the customer-support study), `heterogeneous-treatment-effects`, `ai-cost-models` (compute and serving costs; this article only uses a cost line), `customer-support-ai` (already reports the Brynjolfsson, Li and Raymond study in depth; here only the evidence-design points are used), `code-generation` (Peng et al. Copilot RCT; not repeated), `application-selection` (which problems suit AI).
- Batch-019 siblings, unpublished, inline code only: `product-experimentation`, `build-buy-decisions`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `brynjolfsson-genai-at-work-2023-scoped-019` (reused row, identical) | arXiv:2304.11771v2 PDF as pdftotext. Re-read for this topic: abstract, introduction (pp. 1–3), §3.1 rollout, §3.3 empirical strategy (Eq. 1 and the paragraph on two-way fixed effects and Sun–Abraham assumptions), §4.1 overall impacts, §4.1.1 RCT pilot, §4.1.2 IV, §4.1.3 robustness, §4.2.1–4.2.2 heterogeneity, §7 conclusion (limits, 12% fewer worker-hours). |
| `noy-zhang-genai-productivity-2023-scoped-019` (new) | S. Noy and W. Zhang, "Experimental Evidence on the Productivity Effects of Generative Artificial Intelligence", MIT working paper dated March 2, 2023, marked "not peer reviewed", 15-page PDF on MIT Economics' site. Read in full as pdftotext: abstract, §1, §§2.1–2.9, §3 discussion, figure notes; Table 1 not read in detail. The later Science article (2023) was not read; numbers are from this working paper only. |
| `dellacqua-jagged-frontier-2023-scoped-019` (new) | F. Dell'Acqua, E. McFowland III, E. Mollick, H. Lifshitz-Assaf, K. C. Kellogg, S. Rajendran, L. Krayer, F. Candelon, K. R. Lakhani, "Navigating the Jagged Technological Frontier: Field Experimental Evidence of the Effects of AI on Knowledge Worker Productivity and Quality", Harvard Business School Working Paper 24-013, dated September 22, 2023. The HBS server refused a plain request (HTTP 403, not retried). Read the SSRN-format PDF hosted on MIT Sloan's site (58 pp.) as pdftotext: abstract, §1, §2 methods, §§3.1–3.3, §4 discussion (pp. 1–20 of the paper). Not read: references in detail, appendices A–E, table cell values beyond those stated in the text. A later journal version (Organization Science) was not read. |
| `brynjolfsson-rock-syverson-paradox-2019-scoped-019` (new) | E. Brynjolfsson, D. Rock, C. Syverson, "Artificial Intelligence and the Modern Productivity Paradox: A Clash of Expectations and Statistics", chapter 1 (pp. 23–57) of The Economics of Artificial Intelligence: An Agenda (NBER/University of Chicago Press, 2019), a minor revision of NBER WP 24001. Chapter PDF from nber.org (c14007), read as pdftotext: §1.1–1.3 (pp. 24–31), §1.4 and the subsections on technology-driven optimism, AI as a general purpose technology, lags, previous GPTs, expected effects, measuring AI capital, the J-curve and the conclusion (pp. 31–51). Appendix tables only glanced at; table cell values not used. |
| `kohavi-controlled-experiments-2009-scoped-017` (reused row, identical) | Read for this topic: §6.3.2–6.3.3 (p. 176) and §7 (p. 177). |

Not read: the Science version of Noy and Zhang; the Organization Science version of Dell'Acqua et al.; the QJE published version of Brynjolfsson et al.; NBER WP 24001 itself (downloaded, not read; the chapter is used); any firm's ROI report or vendor survey. Obsidian notes: none consulted.

## Key claims

1. Brynjolfsson, Li and Raymond study the staggered introduction of a generative-AI chat assistant for 5,172 customer-support agents; access raised issues resolved per hour by 15% on average. [bryn abstract; introduction]
2. Their main estimate is a difference-in-differences regression with year-month, agent and tenure fixed effects; year-month effects absorb common shocks such as tax season. [bryn §3.3, Eq. 1]
3. Specification matters: with only time and location fixed effects the estimate is +0.47 resolutions per hour (23.9% over a 1.97 baseline); adding agent and tenure fixed effects gives +0.30 (15.2%). [bryn §4.1]
4. The rollout followed a small randomized pilot (about 50 workers, about half randomized to treatment; 22 identifiable treated workers) whose estimates were similar in size; timing otherwise depended on onboarding bottlenecks and budget, and managers chose who to onboard, which the authors address with an instrument based on team adoption dates (0.55 vs 0.30). [bryn §3.1; §4.1.1–4.1.2]
5. Their dynamic estimator is consistent under parallel trends, no anticipation and a common dynamic profile across cohorts; results hold with several robust difference-in-differences estimators. [bryn §3.3; §4.1.3]
6. Gains were uneven: the lowest skill quintile gained 36% in resolutions per hour; the most skilled saw no productivity increase and small declines in resolution rate and customer satisfaction; agents with under a month of tenure gained 0.7 resolutions per hour, those with over a year none. [bryn §4.2.1–4.2.2]
7. The authors call their results partial-equilibrium, short-to-medium run, for one tool, one firm and one occupation; they cannot observe wages or labour demand; a back-of-the-envelope calculation suggests the same volume with 12% fewer worker-hours. [bryn introduction; §7]
8. Noy and Zhang ran a preregistered online experiment with 444 college-educated professionals doing occupation-specific writing tasks (20–30 minutes, incentivized, graded blind by professionals in the same occupations); half were randomly told to use ChatGPT on the second task; controls signed up for Overleaf. [noy abstract; §1]
9. Treated participants took 10 minutes (37%) less than controls' 27 minutes; grades rose 0.45 standard deviations; the abstract summarizes time −0.8 SD and quality +0.4 SD. [noy abstract; §2.2; Fig. 1]
10. Inequality fell: the correlation between first- and second-task grades was 0.49 in control and 0.25 in treatment; lower scorers benefited more. [noy §2.3]
11. 68% of treated participants submitted ChatGPT's first output unedited; the authors read the evidence as substitution for effort rather than complementarity. [noy §2.4]
12. 10–20% of controls used ChatGPT anyway, so estimates are lower bounds on the effect of use; attrition was 5% (control) and 10% (treatment). [noy §1; §2.1]
13. Noy and Zhang list limits: short, self-contained tasks lacking context-specific knowledge may inflate usefulness; no difference in real job satisfaction after two weeks; experiments miss general-equilibrium effects. [noy §2.9; §3]
14. Dell'Acqua et al. ran two preregistered experiments with 758 BCG consultants (about 7% of individual-contributor consultants); after a baseline task, participants were randomized to no AI, GPT-4, or GPT-4 plus a prompt-engineering overview. [dellacqua abstract; §2]
15. They describe a "jagged technological frontier": tasks of similar apparent difficulty may fall inside or outside what AI can do well. [dellacqua abstract; §1]
16. Inside the frontier (18 product-development tasks), AI users completed 12.2% more tasks, finished 25.1% faster and produced results rated more than 40% higher quality; in the human-graded specification, quality rose 1.75 (GPT + Overview, 42.5%) and 1.56 (GPT only, 38%) over a control mean of 4.1. [dellacqua abstract; §3.1]
17. Bottom-half-skill participants improved 43% and top-half 17% compared with their own baseline. [dellacqua abstract; §3.1]
18. AI users' ideas were less varied (higher semantic similarity). [dellacqua §3.1]
19. Outside the frontier (a business case designed so GPT-4 would err), controls were correct about 84.5% of the time and the AI groups 60% and 70%, an average drop of 19 percentage points; yet AI users' recommendations were rated higher quality whether right or wrong, and they finished faster. [dellacqua abstract; §3.2]
20. The authors attribute losses to blind adoption of AI output and suggest evaluating human–AI configurations task by task. [dellacqua §3.3; §4]
21. Brynjolfsson, Rock and Syverson note that US labor productivity growth averaged 1.3% per year in 2005–2016 versus 2.8% in 1995–2004, despite rapid AI progress. [brs §1.2, p. 26]
22. They list four explanations (false hopes, mismeasurement, concentrated distribution and rent dissipation, implementation and restructuring lags) and find the lags story most compelling. [brs §1.3, pp. 28–31]
23. Lags arise because a general purpose technology needs a large installed stock and costly complementary investments (processes, skills, organization); e.g. half of US manufacturing establishments were still unelectrified in 1919, about thirty years after polyphase AC; firm-level IT benefits grew with longer time differences and peaked after about seven years (Brynjolfsson and Hitt 2003, as cited). [brs pp. 41–42]
24. Intangible investments that are counted as costs but not as output make measured productivity fall at first and later overstate it, a "J-curve". [brs pp. 46–49]
25. They note that the intangible assets of the last wave of computerization were about ten times the direct hardware investment, and think AI intangibles could be comparable or larger. [brs conclusion, p. 51]
26. Kohavi et al.: a significant improvement may still not justify launch if maintenance costs outweigh it; a non-significant result can be an underpowered negative. [kohavi §6.3.2–6.3.3, p. 176]
27. Kohavi et al.: patterns found by data mining are correlational; controlled experiments neutralize confounding through random assignment. [kohavi §7, p. 177]

## Equations

$$\tau=\mathbb E[Y(1)]-\mathbb E[Y(0)]$$
Y(1) outcome with the AI system, Y(0) outcome without it (the counterfactual).

$$\hat\tau_{\text{before/after}}=\bar Y_{\text{after}}-\bar Y_{\text{before}}=\tau+\text{trend}+\text{noise}$$
Our own decomposition to show what a before/after number contains.

$$\text{Net value}=\hat\tau\cdot V\cdot Q-(C_{\text{fixed}}+C_{\text{run}}+C_{\text{hidden}}),\qquad \text{ROI}=\frac{\text{Net value}}{\text{total cost}}$$
V value per unit of outcome, Q units (agents × weeks), costs split into fixed, running and hidden (review, training). Our notation.

## Worked example (example.py, seed 1903, numpy only)

Part A (400 synthetic agents, 24 weeks, workload trend 1.2%/week, true tool effect +5%): before/after 54.30 → 65.84, +21.2%; randomized rollout post-only 66.08 vs 62.47, +5.8%, difference +3.60 (SE 0.98); own-baseline estimate +4.8%, CI [+3.8%, +5.9%]; 200 repeated rollouts: mean +5.0%, CI coverage 95%; trend alone +15.4%.
Part B (invented prices: $6 per ticket, 400 seats, 48 weeks, $240 per seat-year, $60,000 setup, 0.25 h/week review at $40): extra 3.03 tickets per agent-week (4.8% of 62.47), yearly gain 348,627; visible costs 156,000 → net 192,627, CI [116,658, 269,369], ROI +123%; with review time cost 348,000 → net 627, CI [−75,342, 77,369], ROI +0%; break-even 3.02 tickets, a 4.8% lift.
Part C (labelled illustration, invented sizes): skill quintile lifts +30.3%, +20.9%, +9.6%, +5.0%, +1.4% (true 30, 20, 10, 4, 0); pooled +12.6%; task mix: 0% outside +0.250, 20% outside +0.160, 50% outside +0.025 (inside gain +0.25, outside loss −0.20, invented).
Part D (toy J-curve): measured output per hour 0.909, 0.944, 1.019, 1.100, 1.120, 1.120.

Design change after seeing results (disclose in article): the first run used seed 1902; its own-baseline interval happened to miss the true +5%. The seed was changed to 1903 and the 200-repetition coverage check was added so the reader can see such misses are expected about 1 time in 20. The prices in Part B were fixed before that change; that the hidden-cost case lands almost exactly at break-even in the final run is a coincidence of the new seed.

## Exercises (with answers)

1. Understanding: a team reports "tickets per agent rose 21% after launch". What is missing? The counterfactual: in the example the workload trend alone gives +15.4%, and the true tool effect is 5%.
2. Hand calculation: lift 6% of 50 tickets = 3 extra per agent-week; 100 agents × 48 weeks × $5 = $72,000 gain; costs $30,000 licences + $20,000 setup + $25,000 review = $75,000; net −$3,000, ROI −4%.
3. Evidence judgment: Noy and Zhang's 37% time saving comes from 20–30 minute self-contained tasks; the authors themselves say this may inflate usefulness; Brynjolfsson et al.'s 15% comes from one firm. Neither transfers directly to another firm's workflow.
4. Boundary: Dell'Acqua et al.: inside the frontier quality rose more than 40%, outside correctness fell 19 points. A pooled average over a task mix can hide a harmful slice; measure by task type. Example Part C: 50% outside gives +0.025.
5. Transfer: an AI system's first-year measured productivity falls. Before cancelling, check whether redesign and training hours are counted as input without their output (Part D, BRS J-curve), and whether a randomized comparison exists.

## Chinese terminology

counterfactual 反事实; return on investment (ROI) 投资回报率（ROI）; before/after comparison 前后对比; randomized rollout 随机分批上线; staggered rollout 分批上线; difference-in-differences 双重差分; parallel trends 平行趋势; fixed effects 固定效应; instrumental variable 工具变量; confidence interval 置信区间; hidden cost 隐性成本; break-even 盈亏平衡; heterogeneous effect 异质效应; jagged technological frontier 参差不齐的技术前沿; inside / outside the frontier 前沿之内 / 之外; general purpose technology 通用目的技术; total factor productivity 全要素生产率; labor productivity 劳动生产率; intangible capital 无形资本; complementary investment 互补投资; productivity paradox 生产率悖论; J-curve J 曲线; partial equilibrium 局部均衡; general equilibrium 一般均衡; preregistered 预注册.

## Pitfalls for the writer

- Brynjolfsson v2 says 15% (an earlier version said 14%); use 15% and the 15.2%/23.9% pair.
- Noy and Zhang: quote the working paper (March 2023, not peer reviewed); do not mix in Science numbers. Abstract (−0.8 SD time, +0.4 SD quality) and §2.2 (10 minutes, 37%, +0.45 SD) both appear; say which.
- Dell'Acqua: abstract says 12.2% more tasks, the §3.1 summary paragraph says 12.5%; use 12.2% (Table 2 text) and note nothing else. "More than 40%" is the abstract; human-graded 38–42.5%. Outside the frontier: 19 percentage points less likely to be correct, not 19%.
- Dell'Acqua's "skill" groups are relative; the authors note all participants are highly skilled.
- BRS is a 2017 conference chapter published 2019; its productivity numbers end in 2016. Do not present it as describing generative AI.
- No business advice to specific companies; the example's prices are invented.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 23: Brynjolfsson, Rock and Syverson (p. 41) write that at least half of US manufacturing establishments were still unelectrified in 1919, not "half"; the article now says "at least half".
- Claim 14: Dell'Acqua et al. ran two separate experiments with no overlap: 385 consultants on the inside-the-frontier product-development tasks and 373 on the outside-the-frontier business case (§2). The article now says so.
- Claim 24: the J-curve is about measured productivity growth being understated while intangible capital is built and overstated later (pp. 46–49); the article now uses that wording instead of "falls at first".
- Claim 8: treated participants in Noy and Zhang were instructed to sign up for ChatGPT and permitted to use it on the second task (§1); the article no longer says "encouraged".
- Design-change note: the seed-1902 outcome rests on an unprinted run and the claim that Part B prices were fixed before the seed change is the writer's own record; the article now presents both as disclosure only and names the printed 200-repetition coverage check as the evidence.
