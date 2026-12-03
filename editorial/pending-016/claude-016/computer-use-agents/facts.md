# computer-use-agents — fact sheet (research subagent, batch 016)

Fact cutoff 2026-09-04. Sources accessed 2026-12-03: the OSWorld arXiv PDF (read via `pdftotext`) and the Anthropic web post (fetched HTML, text extracted and read in full).

## Scope

A **computer-use agent** operates a whole computer the way a person does: it observes the screen (screenshots, optionally an accessibility tree) and acts with raw mouse and keyboard events (move, click at coordinates, type, hotkeys, scroll, drag), across arbitrary desktop and web applications and the terminal. This article covers: the POMDP formulation, observation choices (screenshot, accessibility tree, both, set-of-mark annotations), the raw action space and coordinate grounding, the role of resolution, the environment infrastructure needed to evaluate such agents (virtual machines, snapshots, task setup configs, execution-based checkers), infeasible tasks, step budgets, and safety (prompt injection through the screen, irreversible actions, isolation).

Neighbours (link, do not repeat):
- `browser-agents` — web-only agents with element-level actions; this article is the general desktop case. Do not re-explain Mind2Web/SeeAct.
- `agent-evaluation` — generic pass@k/pass^k, bootstrap, checker audits.
- `vision-language-models` — models that read screenshots.
- `react-agents` — the observe/act loop.
- `prompt-injection`, `agent-sandboxing`, `agent-permissions` (catalogue; not yet written) — security controls in depth.

## Kind and level

`engineering`; level `intermediate`.

## Key claims

Sources: `[osworld]` = xie-osworld-v2-scoped-016; `[anthropic]` = anthropic-computer-use-2024-scoped-016.

1. OSWorld (arXiv v2, 30 May 2024, marked "Preprint. Under review.") is a real-computer environment for multimodal agents supporting task setup, execution-based evaluation and interactive learning on Ubuntu, Windows and macOS, plus a benchmark of 369 Ubuntu tasks. [osworld abstract, §1]
2. OSWorld formalises a computer task as a POMDP (S, O, A, T, R); observations are the instruction plus a screenshot, an accessibility (a11y) tree, or both; actions are executable code such as `click(300, 540, button='right')` or `hotkey('ctrl','alt','t')`; the episode ends on DONE or FAIL or at a step cap (15 in their experiments). [osworld §2.1]
3. OSWorld's reward is execution-based, in [0,1]: 1 or a partial value if the final state meets the goal, also 1 for correctly predicting failure on an infeasible task, otherwise 0. [osworld §2.1]
4. Tasks run in virtual machines, which isolate the host from irreversible damage; VM snapshots allow fast reset, and several VMs can run in parallel on one host. [osworld §2.2, §2.2.1]
5. Each task has a configuration file for initial-state setup (download files, open apps, adjust windows), post-processing, getters that fetch files/data from the VM or cloud, and an evaluator function with parameters. [osworld §2.2, Fig. 2, §2.2.1]
6. Tasks start from intermediate states (software already open, work in progress) to resemble real help-seeking situations; setting up each example took about 1 person-hour. [osworld §2.2.2, §3.2]
7. Evaluation scripts are example-specific — e.g. reading browser cookies to check Amazon cookies were deleted, comparing a spreadsheet with a gold file by rules, querying the a11y tree of an email client — giving 134 unique evaluation functions; time-varying answers use getters that fetch live values at evaluation time. Developing and checking an evaluation took about 2 person-hours per example. [osworld §2.2.3, Table 1, §3.2]
8. The observation space includes the full-desktop screenshot (with mouse position) and an XML a11y tree (via AT-SPI on Ubuntu, pywinauto on Windows); high-resolution images and long trees make long-horizon decisions hard. [osworld §2.3]
9. The action space is all mouse and keyboard actions expressed as `pyautogui` Python code, plus three special actions WAIT, FAIL and DONE; the authors contrast this with web-specific action sets that cannot express e.g. right-click or ctrl-click. [osworld §2.4, Table 2]
10. Benchmark composition: 369 tasks, 268 (72.6%) single-app and 101 (27.4%) multi-app workflows, 30 (8.1%) infeasible, 84 (22.8%) integrated from earlier datasets, 302 distinct initial states, 134 evaluation scripts; plus 43 Windows tasks. Apps include Chrome, VLC, Thunderbird, VS Code, LibreOffice Calc/Writer/Impress, GIMP and OS utilities. [osworld §3.1, §3.3, Table 3]
11. Quality control used authors not involved in annotating a task to attempt it, plus more than 400 person-hours across four rounds of checks; the authors say false positives/negatives could be reduced further. [osworld §3.2 "Quality control"]
12. Human performance: computer-science students unfamiliar with the samples/software solved 72.36% of tasks, median 111.94 s per task versus 35.38 s on 100 sampled WebArena tasks, where they reached 88% under the same setup. [osworld §3.4, Fig. 4, Table 5]
13. Baselines used the most recent 3 observations and actions in chat form, temperature 1.0, top-p 0.9, and 15 steps; an earlier few-shot (observation, action) pair format gave 2.79% in the screenshot setting. [osworld §4.1]
14. Four input settings were compared: a11y tree only (filtered to tag, name, text, position, size in a tab-separated table — the model must output coordinates), screenshot only (1920×1080), screenshot + a11y tree, and Set-of-Marks (numbered boxes from the a11y tree drawn on the screenshot; the model names an index which is mapped back to an action). [osworld §4.1]
15. Results (Table 5, overall success): best was GPT-4 with a11y tree, 12.24%; screenshot-only GPT-4V 5.26%; screenshot + a11y tree GPT-4V 12.17%; Set-of-Mark GPT-4V 11.77%; human 72.36%. [osworld Table 5, abstract]
16. Agents' success varies far more across task categories than humans' (humans around 70% in every category); workflow tasks spanning several apps were generally below 5% for agents; CLI-oriented OS tasks went better than GUI-heavy Office tasks. [osworld §4.2]
17. Extra a11y information and Set-of-Mark help some models but not others; for GPT-4V, SoM was below screenshot + a11y tree, which the authors attribute to dense high-resolution screens (e.g. spreadsheet cells) and coordinate-level operations that boxes cannot express. [osworld §4.2]
18. The authors argue screenshot-only is the long-run configuration even though it scored lowest, since a11y trees are not available or reliable for all software and can contain tens of thousands of tokens. [osworld §4.2]
19. Analysis (GPT-4V with SoM): success falls with human completion time — 16.78% easy (<60 s), 13.12% medium, 4.59% hard (>180 s) vs human 84.91%, 81.08%, 49.57%; infeasible 16.67% vs feasible 13.34%; single-app 13.74% vs multi-app 6.57%. Some settings output FAIL too readily, inflating infeasible-task success. [osworld §5.1, Table 6]
20. Further findings: higher screenshot resolution typically improves performance; more text (a11y) history helps but image history does not; agents are not robust to UI layout changes and noise; common errors include inaccurate mouse clicks and limited domain knowledge. [osworld §5 opening list]
21. Anthropic's post (22 Oct 2024) describes its model viewing screenshots and counting pixels vertically and horizontally to move the cursor to the right place; the company says training accurate pixel counting was critical. [anthropic]
22. The post says training used a few simple programs such as a calculator and a text editor, without internet access during training, and reports the model self-correcting and retrying after obstacles. [anthropic]
23. Anthropic reported 14.9% on OSWorld for its model, against human-level "generally 70–75%" and 7.7% for the next-best model in the same (screenshot-only) category; the post does not state the protocol details (step limit, runs). [anthropic]
24. Stated limitations: slow and often error-prone; could not yet attempt actions like dragging and zooming; the "flipbook" of screenshots can miss short-lived actions or notifications; demo mishaps included stopping a screen recording. [anthropic]
25. The post flags prompt injection — malicious instructions in screen content overriding the user's task — as a risk because the model reads screenshots of internet-connected computers, and describes misuse classifiers and, with the 2024 U.S. elections in view, monitoring of election-related use and nudging the model away from posting on social media, registering web domains or interacting with government websites during the beta. [anthropic]

## Equations

Probability that a click lands on a w×h target when the predicted point has independent Gaussian errors with standard deviation σ (pixels) in x and y, centred on the target (our modelling assumption, not from the sources):

$$
P_{\mathrm{hit}}=\operatorname{erf}\!\left(\frac{w}{2\sqrt{2}\,\sigma}\right)\operatorname{erf}\!\left(\frac{h}{2\sqrt{2}\,\sigma}\right)
$$

If the screenshot is downscaled by factor s<1 and the model's error is σ_m pixels in the small image, mapping back to full resolution gives σ = σ_m / s (plus rounding error up to 0.5/s pixels per axis):

$$
\sigma=\frac{\sigma_m}{s}
$$

Step budget: with independent per-step success p, a task needing L successful steps, and recoverable failures that each cost one step, success within B steps is a binomial tail:

$$
P(\text{done within }B)=\sum_{n=L}^{B}\binom{n-1}{L-1}p^{L}(1-p)^{n-L}=P\left(\mathrm{Bin}(B,p)\ge L\right),\qquad P(\text{no retries})=p^{L}
$$

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic simulation: clicks are Gaussian draws (random.Random(seed=11), 4,000 trials), the "app" is a tiny Python spreadsheet-tab state machine. No model, screen or OS.

- **Grounding vs resolution** (σ_m = 6 px in the model's image; target centre (1000, 500) on a 1920×1080 screen):
  - spreadsheet cell 64×20: analytic 0.9044 / simulated 0.89 at s=1; 0.5908 / 0.5315 at s=0.5; 0.2641 / 0.2497 at s=0.25.
  - toolbar icon 24×24: 0.9111 / 0.8952; 0.4661 / 0.4047; 0.1466 / 0.105.
  - dialog button 96×32: 0.9923 / 0.9902; 0.8175 / 0.7885; 0.4725 / 0.4078.
  - Simulated is below analytic mostly at small s because the model outputs integer pixels in the small image, adding quantization error the formula ignores. The thin dimension dominates: a 64×20 cell is roughly as hard as a 24×24 icon at full resolution.
- **Execution-based vs action-matching checks** for "rename Sheet1 to Budget": reference path (double-click tab, type, Enter) passes both; menu path (right-click → Rename… → type → Enter) reaches the same final state ['Budget','Sheet2'] — state check true, action match false; forgot_enter leaves ['Sheet1','Sheet2'] — both false; wrong_tab gives ['Sheet1','Budget'] — both false.
- **Step budget** B=15: p=0.8, L=5: no retries 0.3277, with retries 0.99999 (printed as 1.0); p=0.8, L=10: 0.1074 vs 0.9389; p=0.6, L=5: 0.0778 vs 0.9907; p=0.6, L=10: 0.006 vs 0.4032. Assumes every error is noticed and recoverable at the cost of one step — real errors (deleting a file, sending an email) may not be.

## Exercises (with answers)

1. **Understanding.** Why does OSWorld check the final state (files, cookies, a11y tree) instead of comparing actions with a recorded demonstration? *Answer:* many action sequences reach the same goal (menu vs double-click, shortcuts vs mouse); a reference-action comparison wrongly penalises valid alternatives (the menu path in the example), while a state check accepts any path that produces the required result. The cost is writing a task-specific checker (134 functions, ~2 person-hours per example).
2. **Hand calculation.** A model sees a screenshot at half resolution (s = 0.5) with σ_m = 6 px. What is P_hit for a 96×32 button, ignoring rounding? *Answer:* σ = 12; erf(96/(2√2·12)) = erf(2.83) ≈ 0.9999; erf(32/(2√2·12)) = erf(0.943) ≈ 0.818; product ≈ 0.8175 (the program prints 0.8175; simulated with rounding 0.7885).
3. **Evidence judgment.** A vendor post says its model scores 14.9% on OSWorld, while the OSWorld paper's best baseline is 12.24%. Can you conclude the vendor model is better? *Answer:* not from these numbers alone. The 12.24% is GPT-4 with an a11y-tree input in the paper's protocol (15 steps, specific prompting); the post compares within a screenshot-only category (next best 7.7%) and does not state step limit, runs or task subset. Different input settings, protocols and dates; you need the same configuration and repeated runs.
4. **Boundary / counterexample.** "Set-of-Mark annotations always improve grounding because the model only names an index." *Answer:* OSWorld found SoM below screenshot + a11y tree for GPT-4V (11.77% vs 12.17%), and SoM boxes come from the a11y tree, so elements missing from the tree (canvas content, cells in dense grids) cannot be marked, and coordinate-level operations (drag a slider to a value, select part of an image) cannot be expressed as a box index.
5. **Transfer / method choice.** You want an agent to file expense reports in a legacy desktop app with no API, on employees' real laptops. What would you put around it? *Answer:* prefer an API or scripted integration if one exists (cheaper, deterministic). If GUI control is necessary: run in an isolated VM or dedicated account rather than the personal desktop, use the a11y tree where available plus screenshots at sufficient resolution, a step cap and WAIT/FAIL/DONE semantics, a state-based checker for completion, human confirmation before irreversible submissions, and treat on-screen text (emails, web pages) as untrusted input because of prompt injection.

## Chinese terminology

| English | 中文 |
|---|---|
| computer-use agent | 计算机使用智能体 |
| screenshot | 截图 |
| accessibility (a11y) tree | 无障碍树（accessibility tree，a11y） |
| Set-of-Mark (SoM) | 标记集（Set-of-Mark，SoM） |
| coordinate grounding | 坐标落地（把意图映射到屏幕坐标） |
| action space / raw mouse and keyboard actions | 动作空间 / 原始鼠标键盘动作 |
| hotkey | 快捷键 |
| virtual machine / snapshot | 虚拟机 / 快照 |
| initial state setup | 初始状态配置 |
| execution-based evaluation | 基于执行的评测 |
| getter / evaluator function | 获取函数 / 评估函数 |
| infeasible task | 不可完成任务 |
| multi-app workflow | 跨应用工作流 |
| step limit / budget | 步数上限 / 预算 |
| downsampling / resolution | 降采样 / 分辨率 |
| quantization (rounding) error | 量化（取整）误差 |
| POMDP | 部分可观测马尔可夫决策过程（POMDP） |
| prompt injection | 提示注入 |
| isolation / sandbox | 隔离 / 沙箱 |
| irreversible action | 不可逆操作 |

## Pitfalls for the writer

- OSWorld v2 is a preprint "under review" in the version read; don't name a venue.
- Abstract: "humans can accomplish over 72.36%" — Table 5 gives exactly 72.36% overall; use 72.36%.
- OSWorld §4.2 text says screenshot-only success was 5.26%–5.80% "with the strongest VLMs GPT-4V and Gemini-Pro-vision"; v2's Table 5 also lists Gemini-Pro-1.5 (5.40%) and GPT-4o (5.03%). Quote table rows by model, not the text range.
- The 88% human figure on WebArena is OSWorld's own re-measurement on 100 sampled tasks; it is not WebArena's own reported human number (that lives in agent-evaluation). Say "in OSWorld's comparison".
- Anthropic's 14.9% / 7.7% are company-reported, without protocol details; present as "the company reported". Do not describe later Anthropic models, tool versions or API details — not read and possibly after the cutoff; the article should not describe current products.
- The Gaussian click model, the σ_m/s scaling and the retry formula are our teaching models, not results from the sources.
- Table 6 / §5 analyses are for GPT-4V with SoM only.
- Do not restate SeeAct/Mind2Web here; link browser-agents.
