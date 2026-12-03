# agent-failure-recovery — fact sheet (research subagent, batch 016)

Catalogue: `agent-failure-recovery|智能体失败恢复|Agent failure recovery` (last entry of the agents block).

## Scope

The question: **when one step of an agent's multi-step job fails, times out or the process crashes, how does the system get back to a correct state without doing the side effect twice, hammering the failing service, or leaving half-finished effects behind?**

Covered here:
- Classifying failures for recovery purposes: transient/partial (retry may help), permanent (retry cannot help), ambiguous (a timeout or lost reply: the effect may or may not have happened), crash of the agent process itself.
- Timeouts as the detector of slow failure; how to choose them (latency percentile, false-timeout rate).
- Retries with capped exponential backoff and jitter (full, equal, decorrelated); retry budgets/limits; multiplicative retry amplification across layers; retry at one layer; token-bucket limiting vs circuit breakers (as reported by AWS).
- Idempotency keys **as a protocol contract** (IETF draft: fingerprint, key reuse 422, concurrent duplicate 409, expiry, key entropy), not the basic idea (see function-calling).
- Checkpoints / save points and resuming instead of restarting; durable task handles (MCP experimental tasks) that survive a lost connection.
- Compensation (sagas): backward recovery by semantic undo in reverse order, forward recovery from a save point; what compensation cannot do.
- What agent-specific evidence says about failure (MAST taxonomy: step repetition, unawareness of termination, premature termination, incomplete/incorrect verification), and why infrastructure recovery does not fix these.

Belongs to neighbours (link, do not repeat):
- `function-calling` (written, 015): the basic idempotency-key mechanism, receipt replay, and the geometric 1/(1−ρ) expected-duplicates calculation. **Do not re-derive it.** Here we only build on it (fingerprint, 409/422, expiry, key scope across restarts).
- `agent-orchestration` (written, 015): checker + retry success formula p/(1−(1−p)δ), correlated failures across retries, fallback workers, critical path. **Do not repeat the retry-success algebra**; refer to it.
- `agent-reflection` (written, 015): retrying with verbal lessons; whether the feedback signal is trustworthy.
- `agent-evaluation` (written, 015): pass@k vs pass^k reliability metrics. Mention only as a pointer.
- `agent-protocols` (batch 016): MCP timeouts/cancellation messages and the timeout race. Here we use MCP tasks only as an example of a durable handle.
- `agent-permissions`, `agent-sandboxing` (batch 016): confirmation before irreversible actions; isolation. Here we only say that irreversible steps need a different treatment.

## Kind and level

- kind: `engineering`
- level: `intermediate`

## Key claims

Source IDs: `aws-builders-timeouts-retries-scoped-016`, `aws-backoff-jitter-2015-scoped-016`, `idempotency-key-draft-07-scoped-016`, `garcia-molina-salem-sagas-1987-scoped-016`, `mcp-tasks-2025-11-25-scoped-016`, `cemri-mast-v3-scoped-016`.

1. Brooker's Builders' Library article (published 2019-12-05) names timeouts, retries and backoff as the three essential tools Amazon uses to tolerate failures and avoid magnifying a small percentage of failures into an outage. [aws-builders §"Failures Happen", para 1]
2. It distinguishes **partial** failures (a percentage of requests succeed) from **transient** failures (requests fail for a short period); retries help clients survive both. [aws-builders §"Failures Happen", para 3]
3. A timeout or failure does not mean side effects did not happen; if repeating side effects is undesirable, APIs should be idempotent so they can be retried safely. [aws-builders §"Failures Happen", para 4]
4. Timeout choice: Amazon picks an acceptable false-timeout rate (e.g. 0.1%) and uses the corresponding downstream latency percentile (p99.9); this needs padding when p99.9 is close to p50 and extra allowance for internet-scale network latency. Too-low timeouts can turn a small latency increase into an outage as all requests retry. [aws-builders §"Timeouts", paras 2–5]
5. Retries are "selfish": they spend more server time for a higher chance of success; under overload, retries make things worse and can delay recovery. [aws-builders §"Retries and backoff", para 1]
6. Capped exponential backoff still leaves clients retrying at the capped rate; Amazon's usual answer is to limit the number of retries and handle the failure earlier. [aws-builders §"Retries and backoff", para 2]
7. Retries multiply across layers: a five-deep call stack with three tries at each layer can raise database load 243-fold (3^5); the recommended practice for low-cost operations is to retry at a single point in the stack. [aws-builders §"Retries and backoff", "Distributed systems often have multiple layers"]
8. AWS reports that circuit breakers introduce hard-to-test modal behaviour and can add recovery time; it limits retries locally with a token bucket (retry while tokens remain, then at a fixed rate), added to the AWS SDK in 2016. [aws-builders §"Retries and backoff", "Load"]
9. Client errors (HTTP 4xx) should generally not be retried with the same request, server errors may succeed later, but eventual consistency blurs this line. [aws-builders §"Retries and backoff", "Knowing which failures are worth retrying"]
10. Jitter adds randomness to backoff so that failed calls do not all retry at the same moment; for scheduled work AWS prefers a consistent per-host jitter so that problems recur in a recognisable pattern. AWS retries only when it observes the dependency is healthy. [aws-builders §"Jitter" paras 1–3; §"Conclusion"]
11. Brooker's 2015 blog post (04 Mar 2015) simulated optimistic-concurrency clients contending on one database row: with N contenders total work grows like N², and capped exponential backoff alone still produces clusters of calls. [aws-backoff-jitter-2015 §"Introducing OCC", §"Adding Backoff"]
12. The post defines capped exponential backoff `min(cap, base·2^attempt)`, "Full Jitter" (uniform between 0 and that value), "Equal Jitter" (half of it plus uniform up to the other half) and "Decorrelated Jitter" (`min(cap, uniform(base, 3·previous sleep))`). [aws-backoff-jitter-2015, code images figures 3, 6, 10, 11]
13. In that simulation, with 100 contending clients jitter cut the call count by more than half versus un-jittered backoff; Full and Equal Jitter used about the same number of calls, Decorrelated more; Equal Jitter took much longer than Full; none changes the N² nature of the work. [aws-backoff-jitter-2015 §"Adding Jitter", following paragraphs]
14. The IETF Internet-Draft *The Idempotency-Key HTTP Header Field* (draft-ietf-httpapi-idempotency-key-header-07, 2025-10-15, Jena and Dalal; a work in progress, not an RFC) aims to make non-idempotent methods such as POST and PATCH fault-tolerant; per RFC 9110, OPTIONS, HEAD, GET, PUT and DELETE are idempotent and POST and PATCH are not. [idempotency-key-draft-07 Abstract, §1]
15. In the draft, a key must be unique and must not be reused with a different request payload; a UUID or similar random identifier is recommended; the resource may expire keys and should publish its expiry policy. [§2.2, §2.3]
16. The resource may combine the key with a **fingerprint** of the payload (checksum of the whole or selected fields, field matching, or a digest/signature). [§2.4]
17. Enforcement: a first-time key is processed normally; a retry after the original completed should get the stored result (success or error); a retry while the original is still processing should get a conflict (409); a missing required key → 400; a reused key with a different payload → 422. [§2.6, §2.7]
18. Security: low-entropy keys let attackers guess other clients' keys and read their cached responses; the draft recommends a published key format, validation, and a composite lookup key that combines the client's key with client-specific attributes known to the resource. [§5]
19. Garcia-Molina and Salem (SIGMOD 1987) define a **saga** as a long-lived transaction written as a sequence T1…Tn of transactions that can interleave with others; each Ti gets a compensating transaction Ci that undoes it *semantically*, not by restoring the old state. [garcia-molina-salem-sagas-1987 p. 250 (PDF p. 2)]
20. The system guarantees that either T1…Tn executes, or T1…Tj followed by Cj…C1 for some j < n; other transactions may see partial results, and they are not notified when compensation runs. [p. 250]
21. Their airline example: if Ti reserves a seat, Ci cancels it by decrementing the reservation count, not by writing back the old count, because other transactions may have changed it in between. [p. 250]
22. Recovery choices: **backward recovery** runs compensating transactions; **forward recovery** completes the missing transactions from a **save point** and needs reliable code for the remaining steps; with save points, valid executions include partial compensation and re-execution (e.g. T1 T2 C2 T2 T3 …). After a crash, a saga with no end record is either compensated or restarted at the last save point. [pp. 252–254 (PDF pp. 4–6)]
23. MCP 2025-11-25 added *experimental* **tasks**: durable state machines that wrap a request, carry a receiver-generated task id, and allow polling (`tasks/get`) and deferred result retrieval (`tasks/result`); terminal states (completed, failed, cancelled) never change; receivers must report `createdAt`, `lastUpdatedAt` and the actual `ttl`, may delete tasks after the ttl, and may suggest a `pollInterval`. [mcp-tasks-2025-11-25 lines 7–16, 401–466, 700–722]
24. A cancelled MCP task must stay `cancelled` even if execution later completes or fails; requestors should not rely on cancelled tasks being retained and should fetch what they need first. [mcp-tasks lines 492–498]
25. Cemri et al., *Why Do Multi-Agent LLM Systems Fail?* (arXiv v3, 2025-10-26; NeurIPS 2025 Datasets and Benchmarks), annotate 1642 execution traces from 7 multi-agent frameworks and propose MAST: 14 failure modes in 3 categories (system design, inter-agent misalignment, task verification), with inter-annotator agreement κ = 0.88. [cemri-mast-v3 Abstract p. 1; Figure 1 caption p. 2]
26. Among MAST failure modes, prevalence over those traces includes step repetition 15.7%, unaware of termination conditions 12.4%, reasoning–action mismatch 13.2%, premature termination 6.2%, no or incomplete verification 8.2%, incorrect verification 9.1%; categories per Figure 1 (1642 traces): system design 44.2%, inter-agent misalignment 32.3%, task verification 23.5%. [Figure 1 p. 2; pp. 7–8] (Checker correction: the 41.8/36.9/21.3 split is Figure 4, over 210 traces only.)
27. MAST's authors state that standardized message formats such as MCP and A2A do not remove inter-agent misalignment failures, which occur even when agents in one framework talk in natural language. [p. 8, first paragraph]
28. MAST defines conversation reset (FM-2.1) as an unwarranted restart of a dialogue that may lose context and progress — a failure where "recovery by restarting" itself is the problem. [Appendix A definitions, pp. 17–18]

## Equations

Backoff schedules (claim 12). $b$ base delay, $c$ cap, $k=0,1,2,\dots$ retry index, $U(a,z)$ uniform draw, $s_k$ the sleep before retry $k+1$, $s_{-1}=b$ for the decorrelated rule:

$$
c_k=\min\!\left(c,\;b\,2^{k}\right),\qquad
s_k^{\text{full}}\sim U(0,c_k),\qquad
s_k^{\text{equal}}=\tfrac{c_k}{2}+U\!\left(0,\tfrac{c_k}{2}\right),\qquad
s_k^{\text{decor}}=\min\!\left(c,\;U(b,\,3s_{k-1})\right).
$$

Total waiting budget for $m$ waits (deterministic and expected):

$$
W_m=\sum_{k=0}^{m-1}c_k,\qquad \mathbb E\!\left[\sum s_k^{\text{full}}\right]=\tfrac12 W_m,\qquad \mathbb E\!\left[\sum s_k^{\text{equal}}\right]=\tfrac34 W_m .
$$

Retry amplification (claim 7): $r$ tries per layer, $L$ layers that each retry independently:

$$
\text{calls at the bottom}\le r^{L}.
$$

Saga guarantee (claim 20):

$$
T_1T_2\cdots T_n\quad\text{or}\quad T_1\cdots T_j\,C_j\cdots C_1\quad(0\le j<n).
$$

Toy booking model (example part 4, ours): per try, transient failure before any effect with probability $p_t$, effect committed but reply lost with probability $p_\ell$, at most $m$ tries per step, $n$ steps, permanent failure of the job with probability $p_s$. A step exhausts its tries with probability

$$
q_{\text{plain}}=(p_t+p_\ell)^m,\qquad q_{\text{key}}=p_t^{\,m}+p_t^{\,m-1}p_\ell,
$$

because with an idempotency key a lost reply is followed by a replay of the stored result, so only a lost reply on the last try still fails. Ignoring crashes,

$$
P(\text{job succeeds})\approx(1-p_s)\,(1-q)^{n}.
$$

## Worked example (`example.py`)

Original deterministic simulation; no model, network, payment or booking. Runs in ≈1.7 s wall (1.5 s user) on CPython 3.12.4. Output is stable across `PYTHONHASHSEED` values (draws are seeded from `repr` strings, not `hash`).

Numbers to quote (from `example.stdout.txt`):

1. Schedule with b = 0.1 s, c = 2.0 s, 6 waits: capped waits [0.1, 0.2, 0.4, 0.8, 1.6, 2.0], sum W = 5.1 s; expected full-jitter total 2.55 s; expected equal-jitter total 3.825 s. One seeded full-jitter draw sums to 1.97 s; one decorrelated draw sums to 0.932 s (illustrations only).
2. Amplification with 3 tries per layer: 3, 9, 27, 81, 243 calls for 1–5 layers.
3. Contention toy (ours, not AWS's simulator): 50 clients, one slotted resource where a slot succeeds only if exactly one client tries in it; base 1 slot, cap 64, at most 15 tries; network noise U(0,3) slots; mean of 20 seeds:

   | strategy | calls | succeeded | gave up | slots until all settled |
   |---|---|---|---|---|
   | immediate | 749.9 | 1.1 | 49.0 | 34.4 |
   | exponential (no jitter) | 680.9 | 14.0 | 36.0 | 606.9 |
   | full jitter | 441.0 | 50.0 | 0.0 | 200.3 |
   | equal jitter | 420.1 | 50.0 | 0.0 | 257.4 |
   | decorrelated | 509.4 | 46.6 | 3.4 | 249.1 |

   Reading: without jitter the clients stay synchronised and most exhaust their 15 tries (750 = 50 × 15 is the maximum). Both full and equal jitter finish everyone; in this toy equal jitter makes slightly fewer calls but takes longer, and decorrelated jitter lets 3.4 clients give up. This partly differs from the 2015 post (where Full and Equal had about equal calls); say so — it is a different, much cruder model.
4. Five-step booking job (search, hold_seat, hold_room, charge, confirm), 5000 synthetic jobs, faults p_t = 0.15, p_ℓ = 0.05, crash after a step 0.05, room sold out 0.05 (permanent), 4 tries per step; common random numbers per (job, step, call index):

   | policy | success | duplicate effects | leaked effects | calls/job | restarts | undone |
   |---|---|---|---|---|---|---|
   | A retry, restart from step 1 | 0.940 | 2697 | 362 | 6.660 | 1040 | 0 |
   | B + idempotency keys | 0.943 | 0 | 290 | 6.491 | 1042 | 0 |
   | C + checkpoint resume | 0.943 | 0 | 290 | 5.989 | 928 | 0 |
   | D + saga compensation | 0.943 | 0 | 0 | 6.047 | 928 | 290 |

   - Keys remove all duplicate side effects (2697 → 0). Duplicates in A come from lost replies and from re-running completed steps after crash restarts.
   - Checkpoints cut calls per job from 6.491 to 5.989 (completed steps are not re-run) — they do not change success.
   - Compensation does not change success either; it turns 290 leaked holds/charges in failed jobs into 290 undone effects, costing 0.058 extra calls per job (290/5000).
   - Success is bounded by the 5% sold-out jobs, which no retry can fix.
   - Analytic check: q_plain = 0.2^4 = 0.0016, q_key = 0.15^4 + 0.15^3·0.05 = 0.000675; predicted success 0.9424 (no keys) and 0.9468 (keys) vs simulated 0.940 and 0.943; binomial SE at n = 5000 ≈ 0.0032, so both are within about 1.2 SE. For policy A the prediction is only approximate because crash restarts re-run steps and give extra chances to fail.
   - Restarts differ (1042 vs 928) because restarting from step 1 passes more step boundaries, each with its own crash draw.

Simplifications to state: compensations always succeed; crash happens only between steps; the "confirm" step has no compensation (it is last, so no later failure needs to undo it); no time/deadline accounting in part 4; keys are derived from (job, step) so they survive restarts; the stored-result table never expires.

## Exercises (with full answers)

1. **Understanding.** An agent calls `charge_card` and gets a timeout. List the three possibilities for the server's state and say what a plain retry does in each.
   *Answer:* (a) the request never arrived or failed before any effect — the retry is what you want; (b) the charge committed and only the reply was lost — a plain retry charges twice; (c) the charge is still in progress — a plain retry may run concurrently and also double-charge. With an idempotency key, (b) returns the stored result and (c) should get 409 Conflict under the draft, telling the client to wait rather than resend a different request (claims 3, 17).

2. **Hand calculation.** Base 0.2 s, cap 5 s, up to 7 waits. (a) List the capped waits and their sum. (b) Expected total sleep under full jitter and under equal jitter. (c) A user-facing deadline of 10 s, ignoring call time: how many waits fit under the uncapped-by-randomness worst case?
   *Answer:* (a) 0.2, 0.4, 0.8, 1.6, 3.2, 5, 5 → 16.2 s. (b) Full: 8.1 s; equal: 12.15 s. (c) Cumulative worst case 0.2, 0.6, 1.4, 3.0, 6.2, 11.2 → only 5 waits fit (6.2 s ≤ 10 < 11.2). The retry count should be derived from the deadline, not chosen independently.

3. **Hand calculation (layers).** A tool call passes through agent runtime → MCP client → MCP server → HTTP API → database, and each of the first four layers tries up to 3 times. Worst-case calls at the database? What if only the agent runtime retries (3 tries) and the others try once?
   *Answer:* 3^4 = 81 calls; with one retrying layer, at most 3. This is the reason to retry at a single point (claim 7).

4. **Boundary/counterexample.** (a) A client reuses idempotency key K for a second, different booking. What should the server answer under the draft, and why is silently replaying the first receipt dangerous? (b) The saga compensation for `hold_seat` is written as "set seats_available back to the value read before the hold". Construct an interleaving where this corrupts the data.
   *Answer:* (a) 422 Unprocessable Content: the fingerprint differs, so this is not a retry (claim 17). Replaying would tell the user the second booking succeeded when it never ran. (b) Seats = 10. Saga A holds one (10 → 9, remembers 10). Saga B holds one (9 → 8). A fails and "compensates" by writing 10: B's hold is lost and the count is wrong (should be 9). Compensation must be a semantic inverse — release one seat, 8 → 9 — exactly the airline example (claim 21).

5. **Transfer/method choice.** For each step, choose among retry-with-key, checkpoint/resume, compensation, or asking a human before acting: (a) re-running a deterministic test suite in a sandbox; (b) creating a cloud VM that costs money per hour; (c) sending an email to a customer; (d) a 40-minute data export through a tool server that supports MCP tasks.
   *Answer:* (a) Plain retry is safe (no external side effect); a checkpoint of finished test shards saves time. (b) Retry only with an idempotency/client token and give it a compensation (delete the VM) for backward recovery. (c) Cannot be compensated (an apology is a new message, not an undo): put it last, behind confirmation, and send at most once with a key. (d) Use a task-augmented request and poll with the task id, so a dropped connection does not lose the work; remember tasks are experimental in 2025-11-25 and may be deleted after their ttl.

6. **Evidence judgment.** A blog post says: "MAST shows 15.7% of multi-agent failures are step repetition, so adding checkpoints would remove 15.7% of failures." Is that supported?
   *Answer:* No. 15.7% is the prevalence of a failure mode across MAST's 1642 annotated traces (claim 26), not an effect size of any intervention. Step repetition in MAST is an agent behaviour (re-doing finished steps unnecessarily), not a crash-recovery problem; checkpoints help when a process restarts, and could even be unrelated to why an agent repeats itself. The paper's own interventions (e.g. role specification, verification steps) are separate experiments.

## Chinese terminology

| English | 中文 | Note |
|---|---|---|
| failure recovery | 失败恢复 | catalogue title |
| transient failure / partial failure | 瞬时故障 / 部分故障 | |
| permanent error | 永久性错误 | |
| ambiguous outcome | 结果不明 | timeout or lost reply |
| timeout / deadline | 超时 / 截止时间 | both already used in zh articles |
| retry / retry budget / retry limit | 重试 / 重试预算 / 重试上限 | |
| backoff / exponential backoff / capped exponential backoff | 退避 / 指数退避 / 封顶指数退避 | new |
| jitter / full / equal / decorrelated jitter | 抖动 / 完全抖动 / 等量抖动 / 去相关抖动 | 抖动 already used elsewhere in a different sense; define on first use |
| retry amplification | 重试放大 | |
| token bucket | 令牌桶 | |
| circuit breaker | 熔断器 | |
| optimistic concurrency control | 乐观并发控制 | |
| contention | 争用 | |
| idempotent / idempotency key | 幂等 / 幂等键 | as in function-calling |
| fingerprint | 指纹 | as in function-calling (参数指纹) |
| conflict (409) / unprocessable content (422) | 冲突 / 无法处理的内容 | keep status codes |
| checkpoint / save point | 检查点 / 保存点 | 检查点 already used |
| resume / restart | 恢复续跑 / 从头重启 | |
| durable task | 持久任务 | MCP "durable state machines" = 持久状态机 |
| polling | 轮询 | |
| compensation / compensating transaction | 补偿 / 补偿事务 | |
| saga | Saga（长事务补偿模式） | keep "Saga" |
| long-lived transaction | 长事务 | |
| backward recovery / forward recovery | 后向恢复 / 前向恢复 | |
| side effect | 副作用 | |
| common random numbers | 共同随机数 | |
| failure mode / failure taxonomy | 失败模式 / 失败分类法 | |
| step repetition / premature termination | 步骤重复 / 过早终止 | MAST modes |

## Pitfalls for the writer

- AWS numbers (243×, 0.1% / p99.9, "more than half", 2016 token bucket) are AWS's own reports and simulations; write "AWS reports", not universal facts. The 2015 figures came from a toy OCC simulator; do not give exact call counts (they are in graphs we did not digitise).
- Our contention table is a different toy; it does **not** reproduce or verify AWS's figures. Equal jitter using fewer calls than full jitter here is a property of this toy.
- The idempotency-key document is an Internet-Draft (-07, 2025-10-15), "work in progress"; do not call it a standard or RFC, and do not cite later revisions (-08 is 2026-10-22, after the cutoff).
- Do not say idempotency keys make an operation exactly-once in general: they deduplicate at one resource while the key is stored; expiry, a different payload, or a different resource breaks it.
- Compensation ≠ rollback: other parties may already have seen the intermediate state (claim 20), and some steps (sent email, released information) cannot be compensated.
- Checkpoints in the toy reduce work, not failures; don't claim they raise success.
- MCP tasks are experimental in 2025-11-25; ttl expiry means results can vanish.
- MAST percentages are prevalence among annotated traces of specific frameworks and models, not rates in production, and not intervention effects. Do not convert them to "x% of agents fail because…".
- The Sagas PDF is an OCR'd scan (Cornell course copy); quote nothing verbatim from it. Page numbers 249–259 are the proceedings pages (PDF p. 1 = p. 249).
- Do not re-derive 1/(1−ρ) (function-calling) or p/(1−(1−p)δ) (agent-orchestration); link them.
- The Builders' Library page is now served on "AWS Builder Center" with the header "Published Dec 5, 2019"; use 2019 as the date.
