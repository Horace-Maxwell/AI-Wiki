# agent-protocols — fact sheet (research subagent, batch 016)

Catalogue: `agent-protocols|智能体与工具协议|Agent and tool protocols` (agents block, after `agent-permissions`, before `agent-failure-recovery`).

## Scope

The question this article answers: **what does a protocol between an AI application and its tools (or between two agents) have to fix so that independently written programs can work together, and what does it deliberately leave to the application?**

Covered here:
- Why a *session protocol* is needed on top of a bare RPC envelope: lifecycle (initialize, initialized, operation, shutdown), version negotiation, capability negotiation, discovery with pagination, change notifications, cancellation, timeouts, transports and framing.
- The Model Context Protocol (MCP), pinned to specification version **2025-11-25**, as the main worked case (host/client/server roles, tools/resources/prompts, sampling/roots/elicitation, stdio and Streamable HTTP, protocol errors vs. tool execution errors, experimental tasks).
- The Agent2Agent protocol (A2A, specification v1.0.1) as the agent-to-agent contrast: Agent Card discovery, server-owned tasks with terminal states, `A2A-Version` header, multiple bindings.
- What protocols do *not* guarantee: consent, authorization policy, truthfulness of tool descriptions, correct cooperation between agents.

Belongs to neighbours (link, do not repeat):
- `function-calling` (written, batch 015): the JSON-RPC 2.0 envelope itself (request/response/notification, reserved error codes, batches), JSON Schema argument validation, the five-layer dispatcher, idempotency keys and the 1/(1−ρ) duplicate calculation. **Do not re-derive any of that.** Here JSON-RPC is only recalled in two sentences and then *contrasted* (stateless vs. stateful, null id allowed vs. forbidden, batches allowed vs. removed).
- `agent-communication` (written, batch 015): speech-act semantics, KQML/FIPA performatives, Contract Net. This article is about plumbing (sessions, versions, capabilities), not message meaning.
- `tool-use` (written): why models call tools at all (Toolformer).
- `agent-permissions` (batch 016): consent and human-in-the-loop policy. Here we only state that MCP says hosts must obtain consent and that the protocol cannot enforce it.
- `agent-sandboxing` (batch 016): isolating tool execution.
- `agent-failure-recovery` (batch 016): retries, backoff, idempotency, checkpoints, compensation. Here timeouts/cancellation are treated only as protocol messages and their timing race.
- `agent-orchestration` (written): who decides what runs next.

## Kind and level

- kind: `engineering`
- level: `intermediate` (same as function-calling / agent-communication / agent-orchestration)

## Key claims

Source IDs: `mcp-spec-2025-11-25-scoped-016` (pinned MCP spec pages), `mcp-changelog-2025-06-18-scoped-016`, `a2a-spec-v1-0-1-scoped-016`, `jsonrpc-2-spec-scoped-015k` (reused; re-read this session).

Line numbers refer to the `.mdx` / `.md` files at the pinned commits given in data.json.

1. The JSON-RPC 2.0 specification calls JSON-RPC a stateless, light-weight, transport-agnostic RPC protocol; it defines data structures and processing rules only. [jsonrpc-2-spec-scoped-015k §1]
2. In JSON-RPC 2.0 a request id may be a string, number or null (null discouraged); a request without an id is a notification and must not be answered, so its errors are invisible to the client. [jsonrpc-2-spec-scoped-015k §4, §4.1]
3. MCP describes itself as an open protocol connecting LLM applications to external data sources and tools; its authoritative requirements are based on a TypeScript schema, and it uses JSON-RPC 2.0 messages between hosts, clients and servers. [mcp-spec-2025-11-25-scoped-016 specification/index.mdx lines 7–15, 35–40]
4. MCP names three roles: the **host** (the LLM application, which creates clients, enforces security policy and consent, and aggregates context), **clients** (connectors inside the host, each holding one stateful session with exactly one server, 1:1), and **servers** (local processes or remote services exposing context and capabilities). [mcp-spec architecture/index.mdx lines 7–80]
5. MCP says it takes inspiration from the Language Server Protocol, standardizing integration of context and tools across AI applications as LSP did for programming-language support in editors. [mcp-spec specification/index.mdx lines 42–46]
6. Servers may offer three features — **resources** (context/data), **prompts** (templated messages for users) and **tools** (functions for the model to execute); clients may offer **sampling** (server-initiated LLM calls), **roots** (filesystem/URI boundaries) and **elicitation** (server requests for more information from users). [mcp-spec specification/index.mdx lines 56–68]
7. A stated design principle is that servers should not be able to read the whole conversation nor see into other servers; the full history stays with the host, which controls cross-server interaction. [mcp-spec architecture/index.mdx lines 99–105]
8. MCP narrows JSON-RPC: request ids must be a string or integer, must **not** be null, and must not have been used before by the same requestor in the same session; notifications must not include an id and must not be answered. [mcp-spec basic/index.mdx lines 46–49, 95–108]
9. Version 2025-06-18 of MCP removed support for JSON-RPC batching. [mcp-changelog-2025-06-18-scoped-016 changelog.mdx lines 12–13]
10. The lifecycle has three phases: initialization, operation, shutdown. Initialization must be the first interaction: the client sends `initialize` with its protocol version, capabilities and implementation info; the server answers with its own; the client then sends the `notifications/initialized` notification. [mcp-spec basic/lifecycle.mdx lines 7–12, 40–155]
11. Before the server has answered `initialize`, the client should not send requests other than pings; before receiving `initialized`, the server should not send requests other than pings and logging. [lifecycle.mdx lines 157–163]
12. Version negotiation is a single round: the client must send a version it supports (should be its latest); if the server supports it, it must echo it, otherwise it must answer with another version it supports (should be its latest); if the client does not support the answer it should disconnect. [lifecycle.mdx lines 165–175]
13. Over HTTP the client must send the negotiated version in an `MCP-Protocol-Version` header on all later requests; a server receiving an invalid or unsupported value must answer 400; with no header and no other way to know, the server should assume 2025-03-26. [lifecycle.mdx lines 177–182; transports.mdx lines 263–280]
14. Capability negotiation decides which optional features exist in the session (e.g. server `tools`, `resources`, `prompts`, `logging`, `completions`, `tasks`; client `roots`, `sampling`, `elicitation`, `tasks`); sub-capabilities include `listChanged` and `subscribe`; during operation both parties must use only negotiated capabilities and respect the negotiated version. [lifecycle.mdx lines 184–220; architecture/index.mdx lines 114–174]
15. There is no shutdown message: shutdown uses the transport (for stdio, close the server's stdin, then SIGTERM, then SIGKILL if needed; for HTTP, close the connection). [lifecycle.mdx lines 222–244]
16. Implementations should set timeouts on all sent requests; on timeout the sender should issue a cancellation notification and stop waiting; progress notifications may reset the clock, but a maximum timeout should always be enforced. [lifecycle.mdx lines 246–261]
17. Cancellation is a `notifications/cancelled` notification with the request id and optional reason; it may arrive after processing finished or after the response was sent; receivers may ignore it in that case; the sender should ignore any response that arrives afterwards; `initialize` must not be cancelled by clients. [basic/utilities/cancellation.mdx lines 7–53]
18. Servers that support tools must declare the `tools` capability; tools are discovered with `tools/list` (which supports pagination through a `cursor` parameter) and invoked with `tools/call`; a server declaring `listChanged` should send `notifications/tools/list_changed` when its tool list changes. [server/tools.mdx lines 36–71, 112–160] (The separate pagination page was not read; for task listing the spec says cursors are opaque tokens, tasks.mdx lines 485–490 — do not generalise beyond that.)
19. A tool definition has a `name`, optional `title`, `description`, `inputSchema` (a JSON Schema object, default dialect 2020-12, never null), optional `outputSchema` and `annotations`; for a no-parameter tool the spec recommends `{"type":"object","additionalProperties":false}`. [server/tools.mdx lines 190–211; basic/index.mdx lines 136–186]
20. Tool annotations must be treated as untrusted unless they come from a trusted server; the spec says there should always be a human in the loop able to deny tool invocations. [server/tools.mdx lines 22–34, 212–215; specification/index.mdx lines 96–102]
21. MCP has two error channels for tools: **protocol errors** (JSON-RPC errors for unknown tools, malformed requests, server errors; example code −32602) and **tool execution errors** reported inside a normal result with `isError: true` (API failures, input validation errors, business-logic errors), which clients should pass to the model so it can self-correct. [server/tools.mdx lines 460–490]
22. Version 2025-11-25 clarified that input validation errors should be returned as tool execution errors rather than protocol errors. [mcp-spec changelog.mdx line 28]
23. MCP defines two standard transports: **stdio** (server is a subprocess; newline-delimited messages that must not contain embedded newlines; stdout carries only MCP messages; stderr may carry logs) and **Streamable HTTP** (one MCP endpoint for POST and GET; optional Server-Sent Events streams; optional `MCP-Session-Id`; resumption via `Last-Event-ID`); clients should support stdio whenever possible; custom transports must preserve the message format and lifecycle. [basic/transports.mdx lines 7–35, 52–220, 311–320]
24. On Streamable HTTP a disconnection should not be interpreted as cancellation; to cancel, the client should send an explicit cancellation notification. Servers must validate the `Origin` header (403 if invalid) to prevent DNS-rebinding attacks and should bind to localhost when local. [transports.mdx lines 74–84, 126–131]
25. Streamable HTTP replaced the HTTP+SSE transport of version 2024-11-05. The pinned repository holds dated specification versions 2024-11-05, 2025-03-26, 2025-06-18 and 2025-11-25 plus a draft. [transports.mdx lines 54–61; GitHub contents listing of docs/specification at the pinned commit]
26. MCP 2025-11-25 added **experimental tasks**: durable state machines wrapping a request, with a receiver-generated task id, polling via `tasks/get`, deferred results via `tasks/result`, statuses `working`, `input_required`, `completed`, `failed`, `cancelled`; tasks must start in `working`, may move working↔input_required, and terminal states (completed/failed/cancelled) must not transition further. [basic/utilities/tasks.mdx lines 7–16, 386–430, 714–722; changelog.mdx line 20]
27. MCP's security section says the protocol itself cannot enforce its principles (user consent, data privacy, tool safety, sampling controls); implementors should build consent and authorization flows. [specification/index.mdx lines 78–121]
28. A2A describes itself as an open standard for communication between independent, potentially opaque agent systems that collaborate without access to each other's internal state, memory or tools; it reuses HTTP, JSON-RPC 2.0 and Server-Sent Events. [a2a-spec-v1-0-1-scoped-016 §1, §1.2]
29. In A2A the unit of work is a server-generated **Task**; clients cannot create a task id; messages to a task in a terminal state (completed, failed, canceled, rejected) are rejected; `input-required` and `auth-required` are interrupted, non-terminal states. [a2a-spec §3.4.2; §3.1.1 Errors (line 175); §3.2.2 (line 446)]
30. A2A servers must publish an **Agent Card** (identity, capabilities, skills, endpoint, authentication requirements); one discovery mechanism is the well-known URI `https://{server_domain}/.well-known/agent-card.json`. [a2a-spec §2.2, §8.1–8.2]
31. A2A versions are identified by Major.Minor; clients must send an `A2A-Version` header (empty is interpreted as 0.3); a server that does not support the requested version must return `VersionNotSupportedError` (JSON-RPC code −32009); the same operations map to JSON-RPC, gRPC and HTTP+JSON/REST bindings. [a2a-spec §3.6–3.6.2, §5.3–5.4]
32. A2A's appendix positions MCP as agent-to-tool/resource and A2A as agent-to-agent, complementary: an A2A server agent may itself use MCP to reach tools. [a2a-spec Appendix B]

## Equations

Use these display equations (identical in both languages).

Version negotiation (claim 12). $c$ = version the client requests, $C$ = set the client supports, $S$ = set the server supports, $\operatorname{latest}(S)$ = newest element:

$$
v^{*}=\begin{cases}c, & c\in S,\\ \operatorname{latest}(S), & c\notin S,\end{cases}\qquad \text{session continues}\iff v^{*}\in C .
$$

Pagination (claim 18): $N$ tools, page size $s$ chosen by the server:

$$
\text{pages}=\left\lceil \frac{N}{s}\right\rceil .
$$

Timeout/cancellation race (claims 16–17), synthetic model: one-way latency $\ell$, client timeout $T$ measured from sending, server processing time $d$. The response arrives at $d+2\ell$; the cancellation sent at $T$ reaches the server at $T+\ell$, while the work ends at $\ell+d$:

$$
\text{outcome}(d)=\begin{cases}
\text{answered in time}, & d\le T-2\ell,\\
\text{finished, but client already gave up}, & T-2\ell< d\le T,\\
\text{cancelled while running}, & d>T.
\end{cases}
$$

(Symbols: $\ell$ latency, $T$ timeout, $d$ processing duration; all in seconds of the toy clock. This is our own model, not from the spec; the spec only says the race exists.)

## Worked example (`example.py`)

Synthetic, in-process, deterministic; no model, network or real MCP SDK. A scripted client and server exchange newline-delimited JSON strings like the stdio transport. It checks a *subset* of MCP 2025-11-25 rules. Runtime ≈0.03 s on CPython 3.12.4.

Exact printed results the prose should quote (see `example.stdout.txt`):

1. Version negotiation, server supports [2025-11-25, 2025-06-18, 2025-03-26]:
   - client asks 2025-11-25 → server answers 2025-11-25 → operating;
   - client asks 2026-01-01 (a fictitious newer version), also supports 2025-11-25 → server answers 2025-11-25 → operating;
   - client asks 2026-01-01, also supports only 2025-06-18 → server answers 2025-11-25 → **client disconnects** (even though both sides share 2025-06-18: negotiation is one round and the server proposes its latest);
   - client asks 2025-03-26 → echoed → operating.
   - A `tools/list` sent before `initialize` gets `-32600 "initialize first"` (the error code and wording are the toy's choice; the spec only says the client SHOULD NOT send it).
2. Full session: 5 tools, page size 2 → 3 `tools/list` pages (ceil(5/2)=3). `tools/call tool_3 {n:7}` → isError=False, text '49'; `{n:-1}` → **isError=True** (tool execution error, a normal result); unknown `tool_9` → **protocol error −32602** "Unknown tool: tool_9"; `resources/list` without the resources capability → −32601 Method not found. Message count: 9 client requests, 9 server responses, 1 client notification, total 19.
3. Malformed lines rejected: null id (allowed but discouraged in JSON-RPC, forbidden in MCP); a batch array (removed in 2025-06-18); a response with both result and error; a message with an embedded newline (breaks stdio framing); `"jsonrpc": "1.0"`; reused request id 2 (toy replies −32600).
4. Timeout race with ℓ=0.2, T=3.0: boundaries T−2ℓ=2.6 and T=3.0. Durations [0.5, 1.0, 2.0, 2.5, 2.7, 2.9, 3.2, 4.0, 6.0, 9.0] → 4 answered in time, 2 finished but client gave up (2.7, 2.9), 4 cancelled while running.
5. MCP task transitions: working→input_required→working→completed valid; working→cancelled valid; completed→working invalid; starting in input_required invalid; failed→cancelled invalid.

Simplifications to state: no real transport, no concurrency, no HTTP headers, no auth, no schema validation beyond the `n` check, no resources/prompts implemented, server never sends requests to the client.

## Exercises (with full answers)

1. **Understanding.** A host runs three MCP servers (files, database, web search). How many MCP clients does it hold, and why can the web-search server not read the database server's results directly?
   *Answer:* Three clients, one per server (1:1). Each client keeps an isolated session; the full conversation and cross-server routing stay in the host, so the search server sees only what the host chooses to send it (claims 4, 7). The protocol states this as a design principle; a host that pastes database output into a search query would still leak it — isolation is the host's job.

2. **Hand calculation.** A server exposes 23 tools and pages them 10 at a time. (a) How many `tools/list` round trips does a fresh client need? (b) Counting the initialize request/response and the initialized notification, how many messages are exchanged before the first `tools/call`? (c) The server then sends `notifications/tools/list_changed` and the list grows to 31 tools; how many more messages does a full re-listing take?
   *Answer:* (a) ⌈23/10⌉ = 3 pages. (b) 2 (initialize + response) + 1 (initialized) + 3×2 (list request + response) = 9 messages. (c) 1 notification + ⌈31/10⌉ = 4 pages × 2 = 8, so 9 more messages.

3. **Boundary/counterexample.** Client: requests 2026-01-01, supports {2026-01-01, 2025-06-18}. Server: supports {2025-11-25, 2025-06-18}. Both support 2025-06-18. Does the session start? What would fix it within the rules?
   *Answer:* No. The server does not support 2026-01-01, so it answers with its latest, 2025-11-25; the client does not support that and should disconnect (exactly case 3 in the example). The rules have no counter-offer. Fixes: the client retries a new `initialize` asking for 2025-06-18 (a new connection/session), or the server implements 2026-01-01, or the server chooses to answer 2025-06-18 — the "latest" choice is a SHOULD, not a MUST, so a server may answer any version it supports.

4. **Evidence judgment / method choice.** A tool `create_invoice` receives `{"amount": -5}`. Should the server return a JSON-RPC error or a result with `isError: true`? And what if the client calls `create_invoce` (typo)?
   *Answer:* Negative amount is an input-validation (business) problem: return a normal result with `isError: true` and an explanatory text, because 2025-11-25 says validation errors are tool execution errors that the model can use to self-correct (claims 21–22). The misspelled tool name is an unknown tool: protocol error (example −32602). Note the asymmetry: a model may fix "amount must be positive", but the spec says protocol errors are less likely to lead to recovery.

5. **Transfer.** You must connect (a) a coding assistant to a local git repository and (b) a travel-booking agent run by another company that needs hours and may ask the user to log in. Which protocol and which features fit each?
   *Answer:* (a) MCP over stdio: a local server subprocess exposing tools/resources, credentials from the environment (stdio should not use the HTTP authorization framework). (b) A2A: the remote agent is opaque, work is a long-running server-owned Task, it can pause in `input-required` or `auth-required`, the client finds it via its Agent Card and gets updates by polling, streaming or push notifications. MCP tasks (experimental in 2025-11-25) also give polling for long tool calls, but MCP is designed for the host to use a server's capabilities, not for peer delegation.

6. **Timing (optional extra).** With ℓ=0.1 s and T=2.0 s, classify d = 1.7, 1.85, 2.5 s.
   *Answer:* T−2ℓ = 1.8. d=1.7 ≤ 1.8: answered. 1.8 < 1.85 ≤ 2.0: finished but the client already gave up (wasted work; any side effect happened). 2.5 > 2.0: cancelled while running (if the server honours cancellation; the spec lets receivers ignore it if the request cannot be cancelled).

## Chinese terminology

| English | 中文 | Note |
|---|---|---|
| protocol | 协议 | |
| Model Context Protocol (MCP) | 模型上下文协议（MCP） | keep "MCP" in Latin |
| Agent2Agent protocol (A2A) | Agent2Agent 协议（A2A） | proper name, do not translate |
| JSON-RPC 2.0 | JSON-RPC 2.0 | as in function-calling |
| remote procedure call | 远程过程调用 | as in function-calling |
| request / response / notification | 请求 / 响应 / 通知 | as in function-calling |
| batch | 批量 | as in function-calling |
| host / client / server | 宿主 / 客户端 / 服务器 | 客户端, 服务器 as in function-calling; 宿主 new (avoid 主机, which means a machine) |
| session | 会话 | |
| stateful / stateless | 有状态 / 无状态 | |
| lifecycle | 生命周期 | |
| initialization / operation / shutdown | 初始化 / 运行 / 关闭 | |
| version negotiation | 版本协商 | new |
| capability negotiation | 能力协商 | new |
| capability | 能力 | |
| tool / resource / prompt | 工具 / 资源 / 提示模板 | "prompts" feature = 提示模板 |
| sampling / roots / elicitation | 采样 / 根目录 / 信息征询 | elicitation: 信息征询 (new) |
| discovery | 发现 | |
| pagination / cursor | 分页 / 游标 | |
| list-changed notification | 列表变更通知 | |
| protocol error | 协议错误 | |
| tool execution error | 工具执行错误 | |
| input schema / output schema | 输入模式 / 输出模式 | "模式" as in function-calling for schema |
| structured content | 结构化内容 | |
| annotations | 注解 | |
| transport | 传输 / 传输方式 | |
| standard input / output / error | 标准输入 / 标准输出 / 标准错误 | |
| Streamable HTTP | Streamable HTTP（可流式 HTTP） | keep English name |
| Server-Sent Events (SSE) | 服务器发送事件（SSE） | |
| session ID | 会话 ID | |
| resumability | 可恢复性 | |
| timeout | 超时 | |
| cancellation | 取消 | |
| progress notification | 进度通知 | |
| task (MCP / A2A) | 任务 | |
| terminal state | 终止状态 | |
| polling | 轮询 | |
| Agent Card | 智能体卡片（Agent Card） | |
| well-known URI | well-known URI | keep |
| binding (protocol binding) | 绑定 | |
| DNS rebinding | DNS 重绑定 | |
| human in the loop | 人在回路 | check agent-permissions wording when available |

## Pitfalls for the writer

- Do not say MCP "is" function calling or replaces it: function calling is a model-API pattern (see `function-calling`); MCP standardizes how a host's client finds and calls tools on a server. The model is not a protocol party in the lifecycle at all.
- Do not claim MCP or A2A is an IETF/W3C standard or has a formal standards-body status; describe them as published specifications. Do not give adoption numbers, company names of adopters, or launch dates beyond the version identifiers listed (no "announced in November 2024" — not read).
- Version identifiers like 2025-11-25 are version names; do not turn them into announcement or release-event dates.
- Tasks are **experimental** in 2025-11-25; say so every time.
- "Servers should not see the whole conversation" is a design principle, not an enforced guarantee (claim 27: the protocol cannot enforce security principles).
- Annotations such as read-only hints are untrusted unless from a trusted server; never write that a client can rely on them for safety.
- Only the 2025-11-25 rules are described; do not describe the draft folder or post-cutoff changes. The pinned commit (2026-07-20) predates the fact cutoff.
- The timeout three-zone model and toy error codes for "initialize first" and "duplicate id" are ours, not the spec's.
- The A2A source is v1.0.1 (main branch at tag v1.0.1, 2026-05-28). Older A2A versions (0.3.0 etc.) differ (e.g. lower-case state names); do not mix.
- A2A's statement that messages may be idempotent via `messageId` is a MAY; do not say A2A guarantees de-duplication.
- Do not reuse the function-calling dispatcher, its error codes 1001–1005 or the 1/(1−ρ) derivation.
