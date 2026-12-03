# browser-agents — fact sheet (research subagent, batch 016)

Fact cutoff 2026-09-04. All sources accessed 2026-12-03 by downloading the arXiv PDF and reading the `pdftotext` output of the sections listed in `data.json` → `sourceChecks`. Nothing below goes beyond those sections.

## Scope

A **browser agent** (web agent) is a program, usually driven by a language model, that receives a natural-language task and completes it on a website by repeatedly observing the page and issuing browser actions (click, type, select, search, scroll). This article covers: how the web is turned into an observation (raw HTML, cleaned/simplified HTML, screenshots), how the action space is defined (element + operation + value), how candidate filtering and multi-choice selection keep huge pages manageable, the grounding problem (turning an intended action into a concrete element), simulated vs cached vs live environments, and web-specific evaluation choices (step-level vs task-level metrics, offline vs online).

Neighbours (do not re-explain; link):
- `agent-evaluation` — pass@k / pass^k, bootstrap, WebArena's checker design and its SR numbers already published there. Here only point to it.
- `react-agents` — thought/action loop; here assume it.
- `tool-use`, `function-calling` — model emitting tool calls; browser actions are a special tool set.
- `computer-use-agents` — whole-desktop agents with raw mouse/keyboard; browser agents are the web-only, usually element-level, special case.
- `cross-encoder-reranking` — the ranking model type MindAct uses for candidate generation.
- `vision-language-models` — models that read screenshots.
- `prompt-injection`, `agent-permissions`, `agent-sandboxing` (catalogue, not yet written) — security; mention only briefly.

## Kind and level

`engineering`; level `intermediate`.

## Key claims

Sources: `[mind2web]` = deng-mind2web-v3-scoped-016; `[seeact]` = zheng-seeact-v2-scoped-016; `[webshop]` = yao-webshop-v4-scoped-016.

1. WebShop (arXiv v4, 8 Feb 2023; NeurIPS 2022 header) is a simulated e-commerce website with 1.18 million real products scraped from amazon.com and 12,087 crowd-sourced instructions; the agent must find, customize and buy a product matching an instruction. [webshop abstract; §3.2 says 1,181,436 products]
2. WebShop formalises the task as a POMDP with a deterministic transition function and a reward in [0,1]; states are one of four page types: search, results, item, item-detail. [webshop §3.1]
3. WebShop actions are high-level: `search[query]` (only on the search page) or `choose[button]` (clicking a text button such as a product title, an option, Back to search, Prev/Next, Description/Overview, Buy); the authors contrast this with low-level mouse clicks in World of Bits/MiniWoB. [webshop §3.1, Table 1; §2]
4. WebShop offers two parallel observation modes: HTML mode (human-usable in a browser) and a simple mode that strips meta-data; human scores were collected in HTML mode while models were trained and evaluated in simple mode. [webshop §3.1 "Observation"]
5. WebShop's reward multiplies a type-match term by the fraction of requested attributes, options and the price condition that the bought product satisfies (Eq. 1); the attributes used for the reward are hidden from the agent. Success rate is the fraction of episodes with r=1, and r=1 can be reached with a product other than the one the instruction was written from. [webshop §3.1 "Instruction and reward", "Evaluation metrics"]
6. In WebShop the best learned agent (IL+RL) scored 62.4 with 28.7% success, a rule baseline 45.6 and 9.6%, and human experts 82.1 and 59.6%; the paper notes some crowd workers lacked patience. [webshop §1 and footnote; abstract gives rounded 29%/9.6%/59%]
7. WebShop reports sim-to-real transfer: agents trained in WebShop, run on amazon.com and ebay.com, performed similarly and beat the rule baseline of taking the first search result. [webshop §1, abstract] (Section with the actual transfer numbers was NOT read.)
8. Mind2Web (arXiv v3, 9 Dec 2023; NeurIPS 2023 Datasets and Benchmarks) collects over 2,000 open-ended tasks — 2,350 retained after verification — from 137 real websites in 31 domains, with crowdsourced action sequences. [mind2web abstract; §2.2 Task Verification: 61 of 2,411 discarded]
9. Each Mind2Web action is a (target element, operation) pair; operations are Click (including Hover and Press Enter), Type and Select Option, the last two with a value. Tasks give only a high-level goal, not step-by-step instructions. [mind2web §2.1, §2.3]
10. Mind2Web stores webpage snapshots (MHTML, DOM snapshot with layout, HAR network traffic, interaction trace) so tasks can be replayed offline; at each step the agent gets the task, the current page and previous actions. [mind2web §2.1]
11. Real pages are large: Mind2Web pages average 1,135 elements (Table 1); simple cleaning heuristics reduce this to 580 while keeping 94.7% recall of the target element on training data. [mind2web §2.3, Table 1, §4.2]
12. MindAct is two-stage: a fine-tuned small LM (DeBERTa-base, 86M parameters, cross-encoder) scores every element against the task plus previous actions; the top-k candidates are then given to an LLM that picks one in multiple-choice form (up to 5 options plus "None of the above"), with iterative re-grouping until one element remains or all are rejected. [mind2web §3.1–3.2, §4.3]
13. The candidate ranker achieved Recall@50 of 88.9% / 85.3% / 85.7% on Cross-Task / Cross-Website / Cross-Domain; its top 50 forms the candidate pool, so the second stage can never select a target the ranker missed. [mind2web §4.3]
14. Mind2Web's metrics: element accuracy, operation F1 (token-level), step success rate (element and operation both right) and task success rate (all steps right); each step is evaluated with the ground-truth action history, and step metrics are macro-averaged over tasks. [mind2web §4.2]
15. Splits test three generalisation levels: Cross-Task (252 tasks, seen websites), Cross-Website (177 tasks, 10 unseen websites per remaining top-level domain), Cross-Domain (912 tasks, Information and Service held out); training uses 1,009 tasks from 73 websites. [mind2web §4.1]
16. MindAct with Flan-T5-XL reached step SR 52.0 (Cross-Task), 38.9 (Cross-Website), 39.6 (Cross-Domain), but whole-task SR only 5.2, 5.1 and 2.9; direct generation of the element was much worse than multi-choice. GPT-4 results used 50 tasks per split with top-10 candidates due to budget. [mind2web Table 2, §4.3]
17. Cross-Website and Cross-Domain performance were similar, which the authors read as the difficulty coming from website design diversity rather than domain. [mind2web §4.3 "Three Levels"]
18. Mind2Web's limitations: offline cached evaluation can produce false negatives because a task may be completed through paths not cached; MindAct uses text only; mostly English, U.S. websites. [mind2web §6]
19. SeeAct (arXiv v2, 12 Mar 2024) formulates the policy as a_t = π(s_t, T, a_1..a_{t-1}) where s_t contains the HTML document and a screenshot, and an action is a triplet (element e, operation o, value v). [seeact §2.1]
20. SeeAct separates action generation (the multimodal model writes a textual description of the next action from the screenshot) from action grounding (mapping that description to a concrete element and operation); element grounding is the hard part. [seeact §2.1–2.3]
21. SeeAct compares three grounding methods: element attributes (model names text/type; heuristic DOM search), textual choices (MindAct-style multiple choice over ranked candidates), and image annotation (bounding boxes and labels drawn on the screenshot, similar to set-of-mark prompting). Textual choices was best; image annotation suffered from the model inventing boxes/labels or linking boxes to wrong labels. [seeact §2.3, §4.1, Table 3]
22. In SeeAct's example, a screenshot with 423 HTML elements needed 186,490 text tokens (GPT-2 tokenizer) but 1,445 visual tokens for GPT-4V. [seeact §1]
23. On 30-task-per-split subsets, GPT-4V step SR with oracle (human) grounding was 61.9 / 65.0 / 62.1 versus 39.1 / 32.7 / 42.0 with textual-choice grounding (Cross-Task / Website / Domain). [seeact Table 3]
24. SeeAct built an online evaluation tool (Playwright) for live websites, restricted to non-login tasks and monitored by humans to stop harmful actions such as placing orders. On 90 tasks, whole-task success was: FLAN-T5-XL 4.4 offline / 8.9 online; GPT-4 1.1 / 13.3; SeeAct-Choice 3.3 / 37.8; SeeAct-Oracle 13.3 / 51.1 (offline = zero wrong steps allowed). [seeact §3.4, §4.2, Table 4]
25. SeeAct concludes that offline and online evaluation differ because tasks often have multiple viable plans, and that online evaluation better reflects true performance. [seeact §1 findings list]

## Equations

WebShop reward (same in both languages):

$$
r = r_{\mathrm{type}}\cdot\frac{|U_{\mathrm{att}}\cap Y_{\mathrm{att}}| + |U_{\mathrm{opt}}\cap Y_{\mathrm{opt}}| + \mathbf{1}[y_{\mathrm{price}}\le u_{\mathrm{price}}]}{|U_{\mathrm{att}}| + |U_{\mathrm{opt}}| + 1}
$$

U_att, U_opt, u_price: attributes, options and price ceiling in the instruction; Y_att, Y_opt, y_price: hidden attributes, chosen options and price of the bought product; r_type: text-matching type gate (WebShop uses a heuristic TextMatch; our toy uses 1 if the product kind matches, else 0 — say so).

Web-agent policy and action (SeeAct notation):

$$
a_t=\pi\left(s_t,\,T,\,a_1,\ldots,a_{t-1}\right),\qquad a_t=(e,\,o,\,v),\qquad s_t=(h_t,\,i_t)
$$

h_t HTML document, i_t screenshot, e element, o operation, v value (e.g. text to type).

Strictness of whole-task success if step errors were independent with per-step accuracy p over L steps (a simplifying assumption, not a claim from the sources):

$$
P(\text{task}) = p^{L}
$$

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic simulation: a 10-product shop is a Python state machine; search is a lexical title match returning the top 3; the two agents are hand-written rules (no model, browser or network).

- Five instructions. **first_result** agent: search with the instruction text, open the first result, buy with default options (3 actions). **reading** agent: open every one of the 3 results, read visible text/options/price, pick the best, set the requested options, buy (10–11 actions).
- Per-task rewards: first_result 0.75, 0.6, 0.5, 0.75, 0.5 → score 62.0, success 0.0, 3.0 actions. reading 1.0, 1.0, 1.0, 1.0, 0.75 → score 95.0, success 0.8, mean 10.2 actions.
- Hand-checkable rewards: task 0 first_result bought P2 in black: type ok, attributes 2/2, option color white not met, price 59 ≤ 80 → (2+0+1)/(2+1+1) = 0.75. Task 1 first_result bought P7 size 9 brown: (2+1+0)/(2+2+1)=0.6 (price 95 > 70, color wrong).
- The reading agent's failure (task 4): the instruction says "caffeine free"; the matching product P10 describes itself as "decaf", so the text check misses it; the agent buys P9 (no "pack of 2" option) → (2+0+1)/4 = 0.75. This is a vocabulary-mismatch failure, not a navigation failure.
- Offline vs online: for task 0, the reference trajectory buys P4; the agent buys P2, which also fully satisfies the instruction. Online reward is 1.0 for both; the Mind2Web-style offline step evaluation (reference history given) scores the agent 0.75 step success and task failure (the step `click[P4]` vs `click[P2]` mismatches).
- Compounding if errors were independent: p=0.9 gives 0.6561 (L=4), 0.4783 (L=7), 0.2288 (L=14); p=0.52 gives 0.0731, 0.0103, 0.0001. (14 is the example action count the Mind2Web intro gives for one task; 0.52 is just a number near MindAct's best Cross-Task step SR — the writer must say real step errors are not independent, and Mind2Web task SR is measured with reference history, so this is an illustration, not a reproduction.)

## Exercises (with answers)

1. **Understanding.** Why does MindAct use a small ranker before the LLM instead of giving the LLM the whole page? *Answer:* pages average about 1,135 elements (580 after cleaning), too long/costly for the LLM context; the cross-encoder scores each element cheaply and passes the top 50; the LLM then only chooses among a few options at a time. The cost: the second stage can never pick a target the ranker dropped (Recall@50 ≈ 85–89%), so ranker recall caps step accuracy.
2. **Hand calculation.** Instruction: attributes {waterproof, soft sole}, options {size 9, color blue}, price ≤ 70. The agent buys P5 (waterproof, soft sole, $64) choosing size 9 and color red. Compute the WebShop-style reward with r_type=1. *Answer:* (2 + 1 + 1)/(2 + 2 + 1) = 4/5 = 0.8; not a success because success requires r=1.
3. **Evidence judgment / boundary.** An offline Mind2Web evaluation gives an agent 0% task success on a task, while a human watching the live site says the task was done. Which can both be true? *Answer:* yes. Offline evaluation compares each step to the annotated action given the reference history; a different but valid path (another product, a different button) counts as wrong, and Mind2Web itself notes false negatives from multiple paths. SeeAct reports SeeAct-Choice at 3.3% offline (zero wrong steps) vs 37.8% online on the same 90 tasks. The live judgement still needs a clear success criterion and care about side effects.
4. **Counterexample.** "Screenshots carry more information than HTML, so drawing numbered boxes on the screenshot (set-of-mark style) must ground better than HTML choices." *Answer:* SeeAct found the opposite on web pages: image annotation 20.3/13.9/23.7 step SR vs textual choices 39.1/32.7/42.0 for GPT-4V on 30-task subsets; the model invented boxes or matched descriptions to wrong labels. Screenshots are compact (1,445 vs 186,490 tokens in one example) but grounding to a specific element is the bottleneck.
5. **Transfer / method choice.** A team must automate one internal procurement website with stable layout and a few hundred logged demonstrations; another must handle arbitrary public sites. Which approach fits each? *Answer:* SeeAct finds supervised fine-tuning competitive on websites seen in training and in-context learning with large models generalising better to unseen sites; Mind2Web shows a big drop from Cross-Task to Cross-Website. For the internal site, a fine-tuned ranker/selector with element-level actions and a site-specific checker is reasonable; for arbitrary sites, a general model with candidate filtering plus robust grounding, evaluated on held-out websites, with human confirmation for irreversible actions (purchases).

## Chinese terminology

| English | 中文 |
|---|---|
| browser agent / web agent | 浏览器智能体 / 网页智能体 |
| task instruction | 任务指令 |
| observation | 观测 |
| action space | 动作空间 |
| target element | 目标元素 |
| operation (Click/Type/Select) | 操作（点击/输入/选择） |
| DOM (Document Object Model) | DOM（文档对象模型） |
| accessibility tree | 无障碍树（accessibility tree） |
| screenshot | 截图 |
| candidate generation / ranking | 候选生成 / 排序 |
| cross-encoder | 交叉编码器 |
| multiple-choice selection | 多项选择 |
| grounding (action grounding, element grounding) | 落地（动作落地、元素落地）— first use: “落地（grounding，即把意图映射到具体元素）” |
| set-of-mark prompting | 标记集提示（set-of-mark） |
| element accuracy / operation F1 | 元素准确率 / 操作 F1 |
| step success rate / task success rate | 步骤成功率 / 任务成功率 |
| offline (cached) evaluation / online (live) evaluation | 离线（缓存）评测 / 在线（实时网站）评测 |
| Cross-Task / Cross-Website / Cross-Domain | 跨任务 / 跨网站 / 跨领域 |
| POMDP | 部分可观测马尔可夫决策过程（POMDP） |
| simple mode / HTML mode | 简化模式 / HTML 模式 |
| sim-to-real transfer | 仿真到真实的迁移 |
| prompt injection | 提示注入 |
| false negative | 假阴性 |

## Pitfalls for the writer

- WebShop numbers: use 62.4 / 28.7% (IL+RL), 45.6 / 9.6% (rule), 82.1 / 59.6% (human experts) from §1; the abstract rounds to 29% and 59%. Do not call humans "expert" without the WebShop qualifier; the paper itself says some crowd workers lacked patience.
- Mind2Web "over 2,000 tasks" vs "2,350": both from the paper; 2,350 is after verification. 137 websites, 31 domains (5 top-level).
- Mind2Web Table 2 task SR is with ground-truth history per step — not end-to-end on live sites. Don't present MindAct numbers as live success.
- Mind2Web GPT-4 used 50 tasks per split, top-10 candidates; SeeAct Tables 2–4 use 30 tasks per split (90 total). Do not compare these subsets with full-split numbers.
- SeeAct's "51.1% on live websites" is with oracle grounding by human annotators — not an autonomous agent.
- SeeAct: venue not read; cite as arXiv v2 (2024). WebShop transfer numbers (§5 onward) not read: describe only qualitatively.
- WebArena belongs to agent-evaluation; if mentioned, only link — the article must not restate its numbers from memory.
- The example's r_type is a simplification of WebShop's TextMatch; the search engine is a toy lexical ranker, not Pyserini.
- No claim about current commercial browser agents (none read).
