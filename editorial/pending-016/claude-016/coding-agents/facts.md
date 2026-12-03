# coding-agents — fact sheet (research subagent, batch 016)

Fact cutoff 2026-09-04. Sources accessed 2026-12-03 by downloading the arXiv PDFs and reading `pdftotext` output of the sections listed in `data.json` → `sourceChecks`.

## Scope

A **coding agent** is a language-model system that changes a code repository to satisfy a request (typically an issue: fix a bug, add a feature) by reading files, editing them and running code/tests, with execution feedback deciding what happens next. This article covers: the repository-level task setting (issue + codebase → patch, judged by tests), the two main designs — an interactive agent loop with a purpose-built **agent-computer interface (ACI)** (SWE-agent) versus a fixed **localize → repair → validate** pipeline that does not let the model choose its next action (Agentless) — edit formats (line-range edit with linting; search/replace blocks), patch selection with regression tests, generated reproduction tests and majority voting over normalized patches, cost and failure analysis, and benchmark-quality caveats.

Neighbours (link, do not repeat):
- `agent-evaluation` — SWE-bench construction (12 repos, 2,294 tasks, fail-to-pass tests), pass@k/pass^k and contamination are already covered there; only link.
- `react-agents` — SWE-agent uses thought + action turns (ReAct); assume the loop.
- `program-synthesis`, `code-generation` (catalogue; code-generation not yet written) — generating code from specifications; coding agents add repository navigation, editing and execution.
- `agent-workflows` — fixed workflows vs open agents; Agentless is a concrete instance of a fixed workflow.
- `agent-reflection` — learning from failed attempts across episodes.
- `self-consistency` — majority voting over samples; Agentless votes over normalized patches.
- `agent-sandboxing`, `agent-permissions` (catalogue, not yet written) — running untrusted code safely; mention only.

## Kind and level

`engineering`; level `intermediate`.

## Key claims

Sources: `[sweagent]` = yang-swe-agent-v3-scoped-016; `[agentless]` = xia-agentless-v2-scoped-016.

1. SWE-agent (arXiv v3, 11 Nov 2024; NeurIPS 2024 header) argues that LM agents are a new kind of end user and benefit from interfaces built for them; it calls the layer between the LM and the computer an agent-computer interface (ACI), which specifies the commands available and how feedback and history are formatted into the model's input. [sweagent abstract, §1, §2]
2. SWE-agent holds the LM fixed and changes only the interface (actions, their documentation, feedback), designing it by manually inspecting behaviour on a development set and a grid search over configurations. [sweagent §2, §4 "Configuration search"]
3. SWE-agent's four ACI principles: actions should be simple to understand; actions should be compact and efficient; feedback should be informative but concise; guardrails should reduce error propagation and speed recovery. [sweagent §2 list]
4. Search commands (`find_file`, `search_file`, `search_dir`) return at most 50 results; if a query exceeds that, the results are withheld and the agent is told to make the query more specific. [sweagent §3 "Search and navigation"]
5. The file viewer shows at most 100 lines with line numbers, the file path, total lines and how many lines are omitted above and below; `scroll_up`, `scroll_down` and `goto` move the window. [sweagent §3 "File viewer"]
6. The `edit` command replaces a line range (start, end, replacement text) in the open file and then shows the updated window; a linter checks the edit, and edits introducing errors are discarded with the error shown and a request to retry. [sweagent §3 "File editor"]
7. Context management: observations older than the last 5 are collapsed to a single line; malformed outputs trigger an error and retry, with all but the first error message later omitted; an empty output is replaced by an explicit "ran successfully and produced no output" message. [sweagent §3 "Context management"]
8. Main results (Table 1): with GPT-4 Turbo SWE-agent resolved 12.47% (286/2,294) of full SWE-bench and 18.00% (54/300) of SWE-bench Lite; with Claude 3 Opus 10.46% and 13.00%. Non-interactive RAG baselines: 1.31% / 3.79% (GPT-4 Turbo / Claude 3 Opus) on full SWE-bench; the Shell-only agent with GPT-4 Turbo resolved 11.00% of Lite. Per-instance budget was $4. [sweagent §4–§5, Table 1]
9. Ablations on SWE-bench Lite (Table 3, baseline 18.0%): no edit command 10.3; edit without linting 15.0; iterative (one-result-at-a-time) search 12.0, worse than no search tools 15.7; file window of 30 lines 14.3, full file 12.7; full history instead of last 5 observations 15.0; no demonstration 16.3. [sweagent Table 3, §5.1]
10. Iterative search hurt because agents stepped through every result with `next` until budget or context ran out. [sweagent §5.1]
11. Trajectories usually start with reproduction (`create`, then `edit`, then `python`) or localization (`find_file`/`search_dir`), and later turns are dominated by edit-then-execute loops. [sweagent §5.2, Fig. 7]
12. Failed edits are common: 1,185 of 2,294 (51.7%) GPT-4 Turbo trajectories had at least one failed edit; any edit attempt eventually succeeds with probability 90.5%, falling to 57.2% after one failed edit. [sweagent §5.2]
13. "Succeed quickly, fail slowly": resolved runs finished at a median of $1.21 and 12 steps versus $2.52 and 21 steps (the text says "mean") for unresolved ones; 93.0% of resolved instances were submitted before exhausting budget vs 69.0% overall, so the authors doubt larger budgets would help much. [sweagent §5.2]
14. Of 248 unresolved Lite trajectories, auto-labelled by GPT-4o (87% agreement with authors on a hand-labelled set), 52.0% were incorrect or overly specific implementations and 23.4% cascading failed edits. [sweagent §5.2, Fig. 8]
15. HumanEvalFix pass@1 for SWE-agent with GPT-4 Turbo: Python 87.7, JS 89.7, Java 87.9 (Table 2). [sweagent Table 2]
16. Agentless (arXiv v2, 29 Oct 2024) asks whether complex autonomous agents are needed and proposes a three-phase process — localization, repair, patch validation — in which the LLM never decides the next action or operates complex tools. [agentless abstract, §1]
17. Agentless motivates this with three agent weaknesses the authors identify: complex tool design/usage, lack of control over decision planning (runs of 30–40 turns that are hard to debug), and limited ability to self-reflect so early errors propagate. [agentless §1]
18. Localization is hierarchical: a tree-like repository structure → LLM ranks top-N suspicious files, combined with embedding retrieval over code chunks (after the LLM excludes irrelevant folders); then a "skeleton" of class/function signatures → related elements; then full code of those elements → concrete edit locations. [agentless §3.1]
19. Repair: for each set of edit locations Agentless takes a context window around them and samples multiple patches in a Search/Replace diff format (original snippet + replacement) rather than rewriting whole files, which the authors say is cheaper and less prone to hallucination. [agentless §3.2]
20. Validation: the LLM writes reproduction tests that print "Issue reproduced", "Issue resolved" or "Other issues"; tests that don't reproduce the issue on the original repo are dropped, and the most frequent normalized test is kept. [agentless §3.3.1]
21. Patch selection: run existing passing tests (minus ones the LLM marks as expected to change) as regression tests; keep patches with fewest regression failures; among those keep patches whose reproduction test prints "Issue resolved" (fall back to regression only if none do); then majority-vote over patches normalized by parsing to an AST, unparsing with docstrings removed and diffing. [agentless §3.3.2]
22. Configuration: GPT-4o (2024-05-13), top 3 files, 4 samples of edit locations × 10 patches (1 greedy + 9 sampled at temperature 0.8) = 40 patches per issue, ±10 lines context, 40 reproduction-test samples. [agentless §4 "Implementation"]
23. Agentless reports 32.00% (96/300) on SWE-bench Lite at $0.70 average cost, the highest among open-source approaches it compared against. [agentless abstract, §1] (Table 1 rows of baselines not read — do not quote them.)
24. Agentless's manual classification found SWE-bench Lite problems with the exact ground-truth patch in the description (4.3%), missing critical information (10.0%) and misleading solutions (5.0%); they built a filtered SWE-bench Lite-S. [agentless §1]
25. Agentless notes that its regression tests come from running the repository's tests, not from SWE-bench's PASS_TO_PASS list, at the maintainers' request; the footnote says using that list would raise Lite results to 98 (presumably resolved issues; footnote is terse). [agentless §4 and footnote 1]

## Equations

Resolve rate (as used by both papers):

$$
\text{\% Resolved}=\frac{100}{N}\sum_{j=1}^{N}\mathbf{1}\left[\text{patch}_j\text{ applies and all evaluation tests pass}\right]
$$

Agentless-style selection, with candidate set C, regression failures F(c), reproduction verdict R(c)∈{0,1} and normalization n(·):

$$
C_1=\arg\min_{c\in C}F(c),\qquad C_2=\{c\in C_1:R(c)=1\}\ \text{(or } C_1 \text{ if empty)},\qquad \hat c=\arg\max_{c\in C_2}\left|\{c'\in C_2:n(c')=n(c)\}\right|
$$

(The second is a faithful formal restatement of §3.3.2 written by us, not an equation printed in the paper — the writer should say so.)

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic pipeline; no model is called. Three in-memory files (`shop/pricing.py`, `shop/cart.py`, `shop/report.py`); `apply_discount(total, percent)` returns negative totals for percent > 100. Nine hand-written candidate patches stand in for samples.

- Localization by identifier overlap with the issue text: pricing.py score 2 (`apply_discount`, `discount`), cart.py 1 (`total`), report.py 0.
- Original repo: reproduction test fails; 3/3 regression tests pass; hidden tests 1/4 pass.
- Candidates: c5 rejected by syntax check (missing parenthesis, the SWE-agent-style lint guardrail); c9 "search block not found" (stale snippet — a Search/Replace failure mode); c7 has 2 regression failures (returns 0 for any positive percent); c1, c2, c3, c4, c6, c8 have 0 regression failures and pass the reproduction test (plausible).
- Hidden tests (4): c2, c3, c4, c8 pass 4/4; c1 passes 3/4 (clamps the result at 0 but not negative percents, so 50 with −10% gives 55); c6 passes 2/4 (special-cases exactly 150).
- Normalization groups: {c2, c3, c8} (whitespace, comment and docstring differences vanish) size 3; {c1}, {c4}, {c6} size 1. Majority picks c2 → resolved. Taking the first plausible patch picks c1 → not resolved.
- Note c4 is correct but in its own group: normalization only removes surface differences, not semantic equivalence.

## Exercises (with answers)

1. **Understanding.** Why does SWE-agent's search command refuse to print more than 50 results instead of printing them all? *Answer:* every printed line costs context; long result lists distract and exhaust the budget. Telling the agent to refine the query is compact, informative feedback (principles 2–3). The iterative-search ablation (12.0% vs 18.0%) shows the cost of the opposite design.
2. **Evidence judgment.** In Table 3, removing linting from `edit` changes Lite performance from 18.0% to 15.0%. On 300 instances, how many instances is that, and what else would you want before calling it a robust effect? *Answer:* 54 vs 45 resolved, a difference of 9 instances. You would want repeated runs (the paper notes per-instance resolution varies across runs, Fig. 4), paired comparison on the same instances, and an interval — a 3-point change on 300 tasks from one run is suggestive, not decisive.
3. **Hand calculation (example).** Six plausible patches normalize into groups of sizes 3, 1, 1, 1. If two of the size-1 patches were instead written identically to each other, would the vote change? *Answer:* no: groups 3, 2, 1 — the size-3 group still wins. It would change only if some wrong group reached 3 or more (ties then depend on tie-breaking order).
4. **Boundary / counterexample.** "A patch that passes the reproduction test and all regression tests resolves the issue." *Answer:* not necessarily. In the example c6 special-cases the reproduced input (150%) and c1 handles only part of the requirement; both pass, both fail hidden tests. The generated reproduction test covers only what the model thought of; SWE-agent's failure analysis likewise finds about half of unresolved cases are incorrect or overly specific implementations.
5. **Transfer / method choice.** You need to fix many small, well-described bugs in a large repository cheaply and auditable; separately, you need an assistant that investigates an unfamiliar build failure needing exploratory commands. Which design fits each? *Answer:* the fixed pipeline (Agentless-style) fits the first: predictable steps, cheap ($0.70 average in its report), easy to debug, and selection by tests. The interactive ACI agent fits the second, where the next step depends on what is discovered; give it compact commands, guardrails, a sandbox and budget limits. Both still need tests that actually capture the requirement.

## Chinese terminology

| English | 中文 |
|---|---|
| coding agent | 编程智能体 |
| repository-level task | 仓库级任务 |
| issue | 问题单（issue） |
| patch | 补丁 |
| agent-computer interface (ACI) | 智能体—计算机接口（ACI）(existing usage in agent-workflows) |
| file viewer / editor | 文件查看器 / 编辑器 |
| linter / syntax check | 代码检查器（linter）/ 语法检查 |
| guardrail | 防护栏 |
| context management / history processor | 上下文管理 / 历史处理器 |
| localization (fault localization) | 定位（故障定位） |
| repository structure / skeleton | 仓库结构 / 骨架 |
| embedding-based retrieval | 基于嵌入的检索 |
| Search/Replace edit format | 搜索/替换编辑格式 |
| reproduction test | 复现测试 |
| regression test | 回归测试 |
| patch validation / selection | 补丁验证 / 选择 |
| normalization | 规范化 |
| majority voting | 多数投票 |
| resolve rate (% Resolved) | 解决率 |
| ablation | 消融实验 |
| trajectory | 轨迹 |
| overly specific (overfitting) patch | 过度特化的补丁 |
| sandbox | 沙箱 |

## Pitfalls for the writer

- HumanEvalFix: SWE-agent's abstract says 87.7%, §5 text says 88.3%, Table 2 shows Python 87.7 / JS 89.7 / Java 87.9. Quote Table 2 per language and do not use 88.3.
- §5.2 says median $1.21 / 12 steps for resolved vs "a mean of" $2.52 / 21 steps for unresolved — the paper mixes median and mean; keep the wording or say "the paper reports".
- SWE-agent's "first work to explore language agents for end-to-end software engineering" is the authors' own claim ("to the best of our knowledge"); attribute it, don't assert it.
- Agentless 32.00% is on SWE-bench Lite with GPT-4o (2024-05-13), compared against tools as reported on leaderboards; the cross-paper comparison (SWE-agent 18.00% with GPT-4 Turbo, different model and date) is not like-for-like. Do not rank them.
- Agentless's statement that OpenAI adopted it and that SWE-bench Verified followed is the authors' claim; attribute it or omit.
- Don't describe SWE-bench construction in detail (agent-evaluation has it); one sentence + link.
- The selection formula is our restatement, not an equation from the paper.
- Example: the "sampled" patches are fixed strings; localization is identifier overlap, not an LLM or embeddings; `exec` runs only these in-file strings.
- Nothing about commercial coding agents or later SWE-bench versions/leaderboards — not read.
