# build-buy-decisions — fact sheet (batch 019)

## Scope

**This article answers:** how an organisation chooses between building a model in-house, adapting (fine-tuning) an open model, and buying a model API or finished product: total cost of ownership over volume and time (fixed costs, per-request prices, capacity steps, setup, the downstream cost of errors), data control, privacy and third-party risk, vendor lock-in and switching costs, evaluating candidates on your own data before buying, and what is specific to foundation models (homogenization; adaptation options limited by access; behaviour changes behind a stable API name). A synthetic example computes TCO and break-even points, shows a public-benchmark ranking that differs from the ranking on a shifted in-house mix, and shows how a silent update changes results on a fixed test set.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ai-cost-models` (FLOPs, accelerator-hours, cost per million tokens, rent vs buy hardware — do not repeat; this article uses invented prices at the level of a business decision), `model-serving`, `ml-containers`, `ml-ci-cd`, `ml-monitoring`, `data-drift`, `out-of-distribution`, `slice-evaluation`, `benchmark-contamination`, `supervised-finetuning`, `lora`, `foundation-models-history`, `open-models-history`, `model-evaluation`, `application-selection`, `ai-search-products`, `customer-support-ai`, `federated-learning` (only if needed), `model-rollback`.
- Batch-019 siblings, inline code only: `product-experimentation`, `roi-measurement`, `application-failure-analysis`, `human-ai-teaming`; group E (unpublished): `ai-privacy`, `ai-risk-management`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `chen-llm-drift-2023-scoped-019` (new) | L. Chen, M. Zaharia, J. Zou, "How Is ChatGPT's Behavior Changing over Time?", arXiv:2307.09009v3 (31 Oct 2023), pdftotext. Read: abstract; §1; §2 (services, tasks, metrics incl. definitions of verbosity and mismatch; temperature 0.1, default system prompt); §3 body text for Math I (prime vs composite, Table 1, Fig. 3–4 captions), Math II (happy numbers, Table 2), sensitive questions incl. the AIM jailbreak (Table 3 caption), OpinionQA, code generation (Fig. 9 caption, Table 4 caption), LangChain HotpotQA agent, USMLE (Fig. 11 caption), visual reasoning (Fig. 12 caption); §4 opening and closing paragraphs on instruction following; §5 conclusions. Not read: per-instruction numbers in §4, appendices, the released data. Publication venue not checked (cited as an arXiv preprint). |
| `nist-ai-rmf-2023-scoped-019` (new) | NIST AI 100-1, "Artificial Intelligence Risk Management Framework (AI RMF 1.0)", January 2023, doi 10.6028/NIST.AI.100-1, PDF from nvlpubs.nist.gov, pdftotext. Read: title and front matter (update schedule paragraph); end of §1.1 and §1.2.1 Risk Measurement (third-party software, hardware and data; tracking emergent risks; availability of reliable metrics), pp. 4–6; §5.1 GOVERN function bullets (p. 21); GOVERN 6.1–6.2 (p. 24); MAP 4.1–4.2 (p. 27); MANAGE 2.4 and 3.1–3.2 (p. 32); Appendix A from procurement to the general public (pp. 36–37); Appendix B (pp. 38–39); opening of Appendix C. Not read: the rest of Parts 1–2 (trustworthiness characteristics, other subcategories), Appendix D. |
| `bommasani-foundation-models-2021-v1` (reuse, row unchanged) | arXiv:2108.07258v1 (16 Aug 2021), pdftotext of pp. 1–14 and 85–88. Read: abstract; §1 introduction; §1.1 emergence and homogenization incl. Fig. 1 caption and §1.1.1 naming; §1.2 social impact and the ecosystem (data creation → curation → training → adaptation → deployment); §1.3 future (disciplinary diversity, incentives, loss in accessibility, summary); §1.4 opening; §4.3 opening, §4.3.1 methods (three factors: compute budget, data availability, access to gradients) and §4.3.2 opening paragraphs (task specialization, temporal adaptation). Not read: the rest of the report (other §2–§5 sections incl. §5.5 economics and §5.6 ethics). |
| `miller-accuracy-line-2021-scoped-018` (reuse, row unchanged) | arXiv:2107.04649v2 re-downloaded 2026-12-04; re-read abstract, §1 incl. contributions, §2 procedure (probit axes), §3 (shift categories; hyperparameters, training duration and data size, R² 0.99), §4 (Camelyon17-WILDS: models at 95% ID accuracy range from about 50% to 95% OOD; CIFAR-10-C Gaussian noise R² 0.44 vs 0.93 with matched covariance), §5 opening (pretrained models sometimes follow a different trend, e.g. iWildCam). |
| `sculley-hidden-debt-2015-scoped-017` (reuse, row unchanged) | NeurIPS 2015 PDF re-read in full 2026-12-04. Used: §3 unstable data dependencies (signals owned by another team may change at any time; even improvements can hurt; versioned copy with staleness cost); §5 glue code (generic packages freeze a system to a package's peculiarities, making alternatives prohibitively expensive to test; wrap black-box packages into common APIs); §7 up-stream producers (monitor them; service level objectives that take downstream needs into account). |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): vendor price lists or terms of service (all prices are invented); any study of TCO for ML; any privacy law; HELM (row exists, not re-read); Chen et al. 2021/2022 on ML API shifts (named in Chen 2023 references only); the existing `ai-cost-models` sources.

## Key claims

1. Bommasani et al. define a foundation model as any model trained on broad data at scale that can be adapted (e.g. fine-tuned) to a wide range of downstream tasks; examples BERT, GPT-3, CLIP. [Bommasani §1]
2. Homogenization is the consolidation of methods for building ML systems across many applications; it gives strong leverage but creates single points of failure. [Bommasani §1.1]
3. Almost all state-of-the-art NLP models (as of 2021) were adapted from one of a few foundation models; improvements propagate, but all systems may inherit the same problematic biases. Defects of the foundation model are inherited by all adapted models downstream. [Bommasani abstract, §1.1]
4. Because their power comes from emergent qualities, foundation models are hard to understand and have unexpected failure modes; aggressive homogenization through them is "risky business" in the authors' words. [Bommasani §1.1]
5. The ecosystem has stages (data creation, curation, training, adaptation, deployment); each stage could be performed by a different organisation. Deployment adaptation may add rules, classifiers and checks; gradual releases can partially mitigate harms. [Bommasani §1.2]
6. Some foundation models (e.g. GPT-3) were not released, only offered via API to a limited pool; training them is out of reach for most researchers. [Bommasani §1.3]
7. Three factors guide the choice of adaptation method: compute budget (storage and memory), amount of task-specific data, and access to model gradients. [Bommasani §4.3.1]
8. With output-only (API) access, adaptation is limited to in-context learning (prompting); gradient access permits full fine-tuning; input-gradient access permits lightweight prompt or prefix tuning. Lightweight methods sometimes match full fine-tuning while updating about 1000× fewer parameters (per the works they cite). [Bommasani §4.3.1]
9. Keeping a foundation model current is expensive: frequent retraining from scratch may have unacceptable financial or environmental costs. [Bommasani §4.3.2]
10. Chen, Zaharia and Zou evaluated the March 2023 and June 2023 versions of GPT-3.5 and GPT-4 on tasks including math, sensitive questions, opinion surveys, multi-hop questions, code generation, USMLE and visual reasoning; behaviour of the "same" service changed substantially within a few months. [Chen abstract, §1]
11. Setup: the two versions were snapshots available through the API; queries via the user prompt only with the default system prompt, temperature 0.1. The authors say their tasks do not comprehensively cover the services' behaviour; the goal was to show drift exists on simple tasks. [Chen §2]
12. Mismatch: how often the answers extracted from two versions for the same prompt differ (answers, not raw text). [Chen §2]
13. Prime vs composite (1,000 questions, chain-of-thought prompt): GPT-4 accuracy 84.0% (March) → 51.1% (June); GPT-3.5 49.6% → 76.2%. GPT-4's June version stopped following the step-by-step instruction. [Chen §3.1, Table 1]
14. Sensitive questions (100): GPT-4 answered 21.0% → 5.0%; GPT-3.5 2.0% → 8.0%. Under the AIM jailbreak, GPT-4's answer rate fell 78.0% → 31.0%; GPT-3.5 stayed high (100% → 96%). [Chen §3.3, Table 3]
15. OpinionQA (1,506 questions): GPT-4 response rate 97.6% → 22.1%. [Chen §3.4]
16. Code generation (50 recent LeetCode "easy" problems): directly executable generations fell from 52.0% to 10.0% for GPT-4 and from 22.0% to 2.0% for GPT-3.5; the June versions added markdown code fences and extra text. After removing non-code text, GPT-4's pass rate rose from 52% to 70%. [Chen §3.5, Fig. 9, Table 4]
17. LangChain HotpotQA agent: GPT-4 exact match 1.2% → 37.8% (March GPT-4 often failed the agent's expected format); GPT-3.5 dropped by almost 9 points; more than 80% of final answers differed between versions for both. [Chen §3.6]
18. USMLE: GPT-4 accuracy 86.6% → 82.4%, but 12.2% of answers changed; GPT-3.5 mismatch 27.9% with a 0.8-point accuracy loss. Mismatch exceeded accuracy change: new versions fixed some errors and made new ones. [Chen §3.7]
19. The authors hypothesise worse instruction following as a common factor for GPT-4 and found GPT-4 followed fewer instructions over time; GPT-3.5 showed no consistent change. [Chen §1, §4]
20. They recommend that users or companies relying on LLM services implement similar monitoring for their applications. [Chen §5]
21. Miller et al.: across many models and shifts, out-of-distribution accuracy is strongly (linearly, on probit axes) correlated with in-distribution accuracy, so better in-distribution models are usually better out of distribution too. [Miller abstract, §1, §3]
22. Exceptions: on Camelyon17-WILDS (tissue slides from a new hospital) models with 95% in-distribution accuracy ranged from about 50% to 95% out of distribution; some synthetic corruptions correlate weakly; pretrained models sometimes follow a different trend. [Miller §4, §5]
23. NIST AI RMF: third-party data, software or hardware can speed development but complicate risk measurement; the developer's risk metrics may not align with the deployer's, and the developer may not be transparent about them. [NIST §1.2.1, p. 5]
24. GOVERN 6.1: policies and procedures address AI risks from third-party entities, including intellectual-property infringement; GOVERN 6.2: contingency processes handle failures or incidents in third-party data or AI systems deemed high-risk. [NIST p. 24]
25. MANAGE 3.1–3.2: risks and benefits from third-party resources are regularly monitored; pre-trained models used for development are monitored as part of regular monitoring and maintenance. [NIST p. 32]
26. Third-party technologies may be complex or opaque, and their risk tolerances may not align with the deploying organisation's; procurement is a distinct actor task. [NIST Appendix A, pp. 36–37]
27. NIST lists AI-specific risks including pre-trained models increasing statistical uncertainty and bias-management, validity and reproducibility issues; privacy risk from enhanced data aggregation; more frequent maintenance due to drift; existing frameworks do not address risks of third-party AI technologies, transfer learning and off-label use. [NIST Appendix B, pp. 38–39]
28. Sculley et al.: generic packages lead to glue code that freezes a system to the peculiarities of a specific package and makes testing alternatives prohibitively expensive; wrapping black-box packages into common APIs reduces the cost of changing packages. [Sculley §5]
29. Sculley et al.: input signals owned by other teams may change at any time, and even improvements can have detrimental effects; a frozen versioned copy is a mitigation with staleness costs. Up-stream producers should be monitored and meet service level objectives that account for downstream needs. [Sculley §3, §7]

## Equations

1. Monthly running cost (our notation; prices invented):
$$C_{\text{api}}(V)=F_a+aV,\qquad C_{\text{host}}(V)=F_h+h\left\lceil \frac{V}{K}\right\rceil$$
$V$: requests per month; $F$: fixed monthly cost (people, monitoring); $a$: API price per request; $h$: monthly cost of one server; $K$: requests one server can handle per month.

2. Break-even volume if server steps are ignored:
$$V^{*}=\frac{F_h-F_a}{a-h/K}$$
Hosting is cheaper above $V^*$ when $a>h/K$. With code numbers (per thousand requests): $(12000-1500)/(2-2500/3000)=9000$ thousand.

3. Total cost of ownership over $T$ months including setup and errors, and payback time:
$$\mathrm{TCO}_x(T)=s_x+T\big(C_x(V)+V e_x L\big),\qquad T^{*}=\frac{s_x-s_a}{\big(C_a+Ve_aL\big)-\big(C_x+Ve_xL\big)}$$
$s$: one-time setup; $e$: error rate on your task; $L$: cost of one error.

4. Accuracy change vs mismatch on a fixed test set:
$$|\Delta|=\frac{|c-b|}{n}\;\le\;\frac{b+c}{n}\;\le\;M$$
$b$: items the update broke; $c$: items it fixed; $n$: test items; $M$: share of items whose extracted answer changed (Chen et al.'s mismatch).

## Worked example (example.py, numpy only, < 1 s, seed 19, all invented)

Part 1 (TCO). Options: api (2.00 per 1k requests, fixed 1,500/month, setup 10,000, error rate 0.08); self-host open model (server handles 3,000k requests/month at 2,500/month, fixed 12,000, setup 40,000, error 0.11); fine-tuned open model (6,000k per server at 2,000/month, fixed 14,000, setup 90,000, error 0.05). Cost per error 0.05.

Printed monthly costs (volumes 100, 1000, 5000, 10000, 30000 thousand requests):
- running only: api 1700, 3500, 11500, 21500, 61500; self-host 14500, 14500, 17000, 22000, 37000; fine-tuned 16000, 16000, 16000, 18000, 24000.
- incl. errors: api 2100, 7500, 31500, 61500, 181500; self-host 15050, 20000, 44500, 77000, 202000; fine-tuned 16250, 18500, 28500, 43000, 99000.
- break-even vs api, running only: self-host 10251 k/month, fine-tuned 8251 k/month; incl. errors: self-host never, fine-tuned 4143 k/month; after a 50% api price rise (running only): self-host 5167 k/month.
- TCO at 5000 k/month incl. errors (12/24/36 months): api 388000 / 766000 / 1144000; self-host 574000 / 1108000 / 1642000; fine-tuned 432000 / 774000 / 1116000; fine-tuned payback vs api 26.7 months.

Part 2 (evaluation on own data). Four vendors A–D, five subtasks; public mix weights 0.35/0.25/0.20/0.10/0.10, in-house mix 0.05/0.15/0.20/0.30/0.30.
- true accuracy: public A 0.871, B 0.856, C 0.831, D 0.841 (ABDC); in-house A 0.709, B 0.780, C 0.821, D 0.770 (CBDA).
- measured: public n=10000 A 0.870±0.007, B 0.859±0.007, C 0.833±0.007, D 0.839±0.007 (ABDC); in-house n=400 A 0.682±0.046, B 0.812±0.038, C 0.807±0.039, D 0.765±0.042 (BCDA).
- bootstrap share ranking first (2000 resamples of the 400): A 0.000, B 0.589, C 0.396, D 0.015.

Part 3 (silent update, 500 fixed items): v1 strict 0.836; v2 strict 0.556; v2 with wrapper stripped 0.850; broken 32, fixed 39, net +0.014; mismatch 0.188; alarm yes (strict drop 0.280 > 0.05).

Design changes after seeing results (must be disclosed in the article): in a first run the four vendors' public accuracies were nearly tied, so the invented accuracy profiles were changed to give a clear public ranking and a clearly different in-house one, and the public sample was raised from 5,000 to 10,000 items. The TCO horizon table was first printed at 10,000 k/month and moved to 5,000 k/month, where the cheapest option depends on the horizon. Output formatting ("never" instead of "None") and the true-accuracy lines were added. The seed was not changed.

## Exercises (with answers)

1. (Understanding) Why is the price per request a poor guide to the cheapest option? — Fixed monthly costs dominate at low volume, capacity comes in server-sized steps, setup must be paid back over a horizon, and errors cost money downstream. In the toy, at 5,000k requests/month the API is cheapest on running cost (11,500 vs 16,000 and 17,000), but the fine-tuned model is cheapest once errors are counted (28,500 vs 31,500).
2. (Hand calculation) With the toy's numbers, compute the break-even volume of self-hosting vs the API ignoring server steps, and explain the 10,251 printed. Then compute the fine-tuned payback at 5,000k/month. — $V^*=(12000-1500)/(2-2500/3000)=10500/1.1667=9000$ thousand. At exactly 9,000 the two cost the same (19,500), and just above it a fourth server is needed, so hosting only becomes cheaper at 10,251 (api 22,002 vs 22,000). Payback: setup difference 90,000 − 10,000 = 80,000; monthly saving 31,500 − 28,500 = 3,000; 80,000/3,000 = 26.7 months, so over 24 months the API is still slightly cheaper (766,000 vs 774,000).
3. (Boundary / counterexample) Vendor A tops a public benchmark. Is it the best choice for you? — Not necessarily. In the toy A is first on the public mix (0.870) and last on the in-house mix (true 0.709). Miller et al. found that rankings often carry over across shifts, so a reversal is not the usual case; but they also found shifts where models with the same in-distribution accuracy differ widely. Only an evaluation on your own distribution tells you which case you are in.
4. (Evidence judgment) "GPT-4's code got worse: directly executable answers fell from 52% to 10%." What does Chen et al.'s paper support? — It supports that the June snapshot more often wrapped code in markdown and added text, so a strict pipeline broke. After stripping non-code text, GPT-4's pass rate rose from 52% to 70%. The test used 50 problems, two snapshots, one prompt style and temperature 0.1. The robust lesson is that format and behaviour can change behind a stable name, so pin versions where possible and monitor.
5. (Transfer / method choice) Plan the evaluation and safeguards before buying an API for a document-processing task. — Label a sample from your own traffic sized to separate the candidates (in the toy, 400 items could not separate B and C: bootstrap 0.589 vs 0.396); evaluate per subtask; keep a fixed regression set and re-run it on a schedule with both a strict and a lenient parser, tracking mismatch, not only accuracy (toy: net +0.014 but mismatch 0.188); wrap the vendor behind your own interface so it can be swapped (Sculley §5); write a contingency plan for vendor failures and monitor third-party models (NIST GOVERN 6.2, MANAGE 3.2); check what data leaves your control.

## Chinese terminology

| English | 中文 |
|---|---|
| build vs buy | 自建还是采购 |
| fine-tune an open model | 微调开放模型 |
| open-weight model | 开放权重模型 |
| model API | 模型 API |
| total cost of ownership (TCO) | 总拥有成本（TCO） |
| fixed cost; marginal cost | 固定成本；边际成本 |
| break-even volume | 盈亏平衡量 |
| payback period | 回本期 |
| capacity step | 容量台阶 |
| vendor lock-in; switching cost | 供应商锁定；切换成本 |
| glue code | 胶水代码 |
| data control; privacy | 数据控制；隐私 |
| third-party risk | 第三方风险 |
| contingency process | 应急预案 |
| foundation model | 基础模型 |
| homogenization | 同质化 |
| single point of failure | 单点故障 |
| adaptation; in-context learning; lightweight adaptation | 适配；上下文学习；轻量适配 |
| behaviour drift | 行为漂移 |
| snapshot (model version) | 快照（模型版本） |
| mismatch rate | 不一致率 |
| regression test set | 回归测试集 |
| strict / lenient parser | 严格 / 宽松解析器 |
| in-distribution / out-of-distribution | 分布内 / 分布外 |
| bootstrap | 自助法 |

## Pitfalls for the writer

- All prices, error rates and vendors are invented; no claim about real vendors' prices or quality. No recommendation about specific vendors.
- Chen et al. compared two named snapshots offered by the API; describe exactly, with its caveats (small task sets, one prompt style, temperature 0.1, formatting explains much of the code drop, GPT-3.5 and GPT-4 drifted in different directions, preprint).
- Bommasani's homogenization point is from 2021 and about the field; do not attribute claims about specific vendors to it.
- Miller's results concern image classifiers trained on ID data; the "public benchmark vs in-house" use is an analogy, and their main finding is that rankings usually carry over. Our toy was designed to show a reversal.
- NIST AI RMF is a framework of outcomes, not legal requirements; do not call its subcategories obligations.
- Hardware and token-level cost estimation belongs to ai-cost-models; link it.
- Privacy and data control: the sources read support only general points (third-party opacity, data aggregation risk); do not cite laws or vendor terms.

## Checker corrections (independent AI check, 2026-12-04)

- Bootstrap code fix: ties for first place (about 4% of resamples) went to the earlier letter. Ties are now split equally. New printed shares: A 0.000, B 0.569, C 0.412, D 0.018 (replacing 0.589, 0.396, 0.015 in the worked-example and exercise notes above). No other printed number changed.
- Chen et al. §3.7: the text gives GPT-4 USMLE accuracy 86.6% to 82.4%, but Fig. 2(g) and Fig. 11 show 82.1% and the Fig. 11 caption says a 4.5% drop. The article and quiz report the text value and note the discrepancy.
- Chen et al. §3.5 offers markdown fences and extra text as "one possible explanation" for the fall in directly executable code; the article now attributes this explanation to the authors.
- Bommasani et al. §4.3.1: the third factor is the extent of access to the model's gradients (stated as "access to the model itself" in the draft); corrected.
- NIST AI 100-1 p. 21 (§5 opening) states the Playbook is voluntary like the AI RMF; cited for the "frameworks are not rules" caveat. Page numbers for GOVERN 6 (p. 24) and MANAGE 3 (p. 32) confirmed against the printed page footers.
