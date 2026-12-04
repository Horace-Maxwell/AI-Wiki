# secure-aggregation — fact sheet (batch 018)

## Scope

**This article answers:** how a server can add up many clients' model updates while learning only the total, never any single update. It covers the goal and threat models (honest-but-curious vs actively lying server), pairwise masks that cancel in the sum, why a client that drops out breaks naive masking, how secret sharing lets the survivors repair the sum, why a second "self" mask is needed, how keys are agreed through the server, the costs as the number of clients grows, and what secure aggregation leaves open: the sum itself can leak, the server must be trusted at setup, clients can send malformed inputs, and combining with differential privacy needs extra care.

**Neighbouring topics (catalogue IDs):**
- Published, link: `all-reduce` (summing vectors across trusted datacenter workers without privacy), `data-parallelism`, `distributed-training`, `edge-ai`, `mobile-inference`, `quantization` (mapping reals to integers).
- Batch-018 siblings, inline code: `federated-learning` (the training loop that calls the sum; leakage from single updates), `privacy-engineering` (system-level privacy practice).
- Unpublished, inline code: `differential-privacy`, `membership-inference`.

## Kind and level

`engineering`, level `intermediate` (some modular arithmetic; the cryptographic security proofs are out of scope).

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `bonawitz-secagg-2016-scoped-018` (new) | K. Bonawitz, V. Ivanov, B. Kreuter, A. Marcedone, H. B. McMahan, S. Patel, D. Ramage, A. Segal, K. Seth, "Practical Secure Aggregation for Federated Learning on User-Held Data", arXiv:1611.04482v1 (14 Nov 2016; NIPS 2016 workshop per McMahan's reference [6]; page footer reads NIPS 2016). 5-page PDF, pdftotext, read in full: §1, §2, §3 (threat models T1–T3; Protocols 0–4; Table 1 cost summary; Fig. 1; the expansion formula and footnotes 1–8), §4 related work. This is the short workshop version; the CCS 2017 full paper (IACR ePrint 2017/281) could not be opened (the ePrint host returned a bot-check page / HTTP 403), so nothing here comes from it. |
| `kairouz-fl-open-problems-2021-scoped-018` (new; shared with federated-learning) | arXiv:1912.04977v3. For this topic: §1.1.2 (aggregation step, p. 8); Table 1 (cross-device dropout ≥5%, p. 6); §4 opening, §4.1 Table 7 (honest-but-curious vs malicious server), §4.2.1 (secure computation; finite-field arithmetic and quantization; HE key problem; TEEs; the secure aggregation and secure shuffling paragraphs) and §4.2.2 (DP definition, local, distributed DP via secure aggregation) (pp. 36–46); §4.4.1 (server-mediated channels; Sybil attacks), §4.4.2 (limitations of existing secure aggregation), §4.4.3 parts (trade-offs for secure aggregation; privacy accounting with discrete noise; handling client dropouts) (pp. 53–58). |
| `shamir-secret-sharing-1979-scoped-018` (new) | A. Shamir, "How to Share a Secret", Communications of the ACM 22(11):612–613, November 1979. Both pages read in full (MIT course-hosted scan, text extracted): definition of a (k, n) threshold scheme, the polynomial construction over integers mod a prime, the argument that k − 1 shares reveal nothing, properties (piece size, adding/deleting pieces, refreshing, hierarchy). |
| `zhu-deep-leakage-2019-scoped-018` (new; shared with federated-learning) | arXiv:1906.08935v2 read in full; for this topic only §1 (parameter server can steal data from gradients) and §5.3 (secure aggregation and HE named as defences; their remark that secure aggregation needs integer inputs). |

Not read: the CCS 2017 paper; Bell et al. 2020 (cited in Kairouz as scaling to billions); any production secure aggregation documentation; the discrete Gaussian / distributed DP papers Kairouz cites.

## Key claims

1. Secure aggregation is a class of secure multi-party computation in which mutually distrustful parties each hold a private value and jointly compute an aggregate such as the sum, revealing nothing beyond what the aggregate reveals. [bonawitz §1]
2. Kairouz defines it for n clients and a server: each client submits a value (often a vector), and the server learns just an aggregate, typically the sum. Approaches include additive masking, threshold homomorphic encryption, generic MPC, multiple non-colluding servers, and trusted execution environments. [kairouz §4.2.1 "Secure aggregation", p. 43]
3. Motivation: a client's update can reveal its data; e.g. with a one-hot input encoding the last typed word, the nonzero gradient entries reveal which words were typed. The server needs only the sums of data sizes and updates, so with secure aggregation it learns only that some user typed a word, not which. [bonawitz §2]
4. FL requirements the protocol targets: high-dimensional vectors, communication efficiency with a new set of users each time, robustness to users dropping out, and the strongest security possible when phones can only talk through the server and cannot authenticate each other. [bonawitz §2]
5. Setting and correctness: a server and n users, each holding a length-k vector of integers in [0, R); if everyone is honest the server learns the sum over a subset of at least n/2 users; security means the server learns nothing else and users learn nothing. [bonawitz §3]
6. Threat models: T1 honest-but-curious server (follows the protocol, tries to learn from messages); T2 the server may lie about who dropped out, even inconsistently; T3 as T2 plus access to the memory of a limited number of honest users. All users are assumed honest; arbitrarily malicious and colluding servers and users are deferred to the full version. [bonawitz §3, fn. 2]
7. Protocol 0 (one-time pads): each pair of users agrees on random vectors; user u adds p_{u,v} = s_{u,v} − s_{v,u} (mod R) for every other v; since p_{u,v} = −p_{v,u} the masks cancel in the sum. Each masked vector looks uniformly random to the server, subject only to the sum. [bonawitz §3 Protocol 0]
8. Real-valued updates are mapped to [0, R)^k by clipping/scaling, a linear transform and (stochastic) quantization. Kairouz notes cryptography generally works over finite fields such as integers modulo a prime, so models are adapted with normalization and careful quantization. [bonawitz fn. 1; kairouz §4.2.1, p. 40]
9. Protocol 0 is not robust: if one user never sends its masked vector, the sum stays masked by that user's pairwise masks. [bonawitz §3 Protocol 1]
10. Protocol 1 adds key pairs (messages relayed by the server, encrypted and signed) and a secret-sharing round: each user splits its secrets into n shares with a (t, n) threshold scheme such as Shamir's, t > n/2. After the masked inputs arrive, the server asks survivors for shares of the dropped users' secrets and removes their masks. [bonawitz §3 Protocol 1]
11. Protocol 1 loses security: if the server wrongly treats a user as dropped (it arrives late, or the server lies), honest users hand over shares that unmask that user's input. [bonawitz §3 Protocol 1]
12. Protocol 2 (double masking): each user also adds a self-mask b_u and shares it; for each user the server may request either shares of its pairwise secrets (if dropped) or of b_u (if alive), never both; honest users answer only if enough users survive. The input stays covered by one of the two masks. Security in T1 needs t > n/2; in T2 and T3 the threshold must be raised to 2n/3 and 4n/5. [bonawitz §3 Protocol 2]
13. Protocol 3: seeds expanded by a cryptographically secure pseudorandom generator replace full random vectors, and Diffie–Hellman key agreement lets each pair derive a shared seed, so a user shares only its key and b_u seed, avoiding O(kn^2) communication. [bonawitz §3 Protocol 3]
14. Protocol 4: since phones lack pairwise secure channels, keys are exchanged through the server, which could mount a man-in-the-middle attack in that bootstrapping round; the authors argue this is unavoidable without authentication or a public-key infrastructure, that the small setup code could be audited or run in trusted hardware, and that the protocol gives forward secrecy. [bonawitz §3 Protocol 4]
15. Costs (Table 1): user computation O(n^2 + kn), communication O(n + k), storage O(n + k); server computation O(kn^2), communication O(n^2 + kn), storage O(n^2 + k). [bonawitz Table 1]
16. With 256-bit keys and shares, a user's upload grows by a factor of [256(7n − 4) + k⌈log2(n(R_U − 1) + 1)⌉] / (k⌈log2 R_U⌉); for 16-bit inputs this is 1.73× for 2^10 users and 2^20-dimensional vectors, 1.98× for 2^14 users and 2^24 dimensions. It tolerates up to one third of users failing. [bonawitz abstract, §1, §3 end, fn. 8]
17. Related work: DC-nets use pairwise blinding for anonymity; earlier pairwise-blinding aggregation schemes were neither efficient for vectors nor robust to a single failure, and Paillier-based schemes are computationally expensive. [bonawitz §4]
18. Shamir's (k, n) threshold scheme: pick a random polynomial of degree k − 1 whose constant term is the secret, give out its values at 1..n; any k values determine it by interpolation; with arithmetic modulo a prime larger than the secret and n, any k − 1 values leave every secret equally likely. [shamir §2, p. 613]
19. Shamir's properties: each piece is no larger than the secret; pieces can be added or removed; changing the polynomial refreshes the pieces without changing the secret. [shamir §2, p. 613]
20. Kairouz §4.4.1: in cross-device FL clients can only talk through the server, so protocols needing private channels must assume an honest (or semi-honest) server at key distribution; a malicious server could also run a Sybil attack, simulating many fake clients or picking compromised ones, breaking the assumption that enough participants are honest. [kairouz §4.4.1, pp. 53–54]
21. Kairouz §4.4.2: the secure aggregation protocols of Bonawitz et al. and Bell et al. are robust to dropouts and scale to many parties (up to billions for Bell et al.), but (a) assume a semi-honest server in the key setup, (b) let the server see per-round aggregates, which may still leak, (c) are inefficient for sparse vectors, and (d) cannot enforce well-formed client inputs. [kairouz §4.4.2, p. 55]
22. Kairouz §4.2.2: differential privacy is defined by (ε, δ); in FL the adjacent datasets typically differ by all records of one user (user-level DP). Distributed DP via secure aggregation: each device adds noise before aggregation, designed so the noise in the sum matches what a trusted server would add centrally. [kairouz §4.2.2, pp. 44–45]
23. Kairouz §4.4.3: because secure aggregation works in finite precision, the Gaussian mechanism cannot be used directly; work uses discrete noise (binomial, discrete Gaussian), which complicates privacy accounting. Dropouts can leave too little noise; a conservative fix scales per-client noise to the minimum number of clients needed, which over-noises when more report. [kairouz §4.4.3, pp. 56–57]
24. Zhu et al. note that a parameter server can steal training data from received gradients and list secure aggregation as a cryptographic defence, with the limitation (as they saw it) that it needs integer inputs. [zhu §1, §5.3]
25. McMahan et al.'s footnote records that Bonawitz et al. introduced an efficient secure aggregation protocol for FL after their paper. [mcmahan §4 fn. 8] — use only if the federated-learning source row is also cited; otherwise omit.

## Equations

Pairwise mask and masked input (Bonawitz Protocol 0/2 notation, our arrangement):

$$y_u=x_u+b_u+\sum_{v>u}s_{u,v}-\sum_{v<u}s_{v,u}\pmod p$$

$x_u$: client $u$'s encoded update (a vector of integers mod $p$); $b_u$: its self-mask; $s_{u,v}$: the mask shared by clients $u<v$.

Cancellation:

$$\sum_{u}y_u=\sum_u x_u+\sum_u b_u\pmod p$$

because every $s_{u,v}$ appears once with a plus sign and once with a minus sign. The server removes $\sum_u b_u$ after rebuilding each surviving $b_u$ from shares.

Shamir sharing (Shamir §2):

$$q(z)=a_0+a_1z+\dots+a_{t-1}z^{t-1}\pmod{Q},\quad a_0=\text{secret},\quad \text{share}_i=q(i)$$

Any $t$ shares give $a_0=q(0)$ by Lagrange interpolation; $t-1$ shares are consistent with every possible secret.

Encoding (our choice): $\text{enc}(x)=\operatorname{round}(x\cdot S)\bmod p$ with $S=2^{16}$, decoded by mapping values above $p/2$ to negatives; no wrap-around if $n\cdot S\cdot\max\lvert x\rvert<p/2$.

Upload expansion (Bonawitz §3, 256-bit keys/shares):

$$\text{expansion}=\frac{256(7n-4)+k\lceil\log_2(n(R_U-1)+1)\rceil+n}{k\lceil\log_2 R_U\rceil}$$

## Worked example (example.py; synthetic teaching implementation, NOT secure)

8 clients, vectors of length 6, threshold t = 5, masked vectors in the prime field p = 2^31 − 1, Shamir shares mod Q = 2^61 − 1, toy Diffie–Hellman with generator 7 mod 2^61 − 1, numpy's PCG64 generator as the "PRG", scale S = 2^16. No encryption, signatures, or authenticated channels; all messages are simulated in one process. Real deployments need cryptographic PRGs, standard key-agreement groups, encryption of shares and signatures.

Printed numbers to quote:
- Everyone stays: client 1's update [0.024 0.901 −0.712 0.897 −0.376 −0.153] becomes masked integers such as 1930553298 and 1604024249. Recovered sum [−0.0341 0.0795 0.4225 −1.3289 −0.7791 3.6764] equals the plaintext sum; exact match with the sum of encoded inputs: True; largest rounding error vs the real-valued sum 1.3e-05 (bound N/(2S) = 6.1e-05).
- One masked coordinate over 4000 fresh mask draws, 10 equal bins: input −1.0 counts 383–421, chi-square 3.0; input +1.0 counts 370–424, chi-square 9.0; 5% critical value (9 degrees of freedom) 16.9. Neither distinguishable from uniform.
- Client 4 drops after sharing, before sending: unrepaired sum decodes to garbage (e.g. −12340.9, 4942.3, 10945.2); key rebuilt from 5 shares: True; repaired sum [0.559 0.5549 −0.0782 −0.8898 −0.7495 2.7149] vs plaintext [0.559 0.5549 −0.0782 −0.8897 −0.7495 2.7149] (the fourth value differs only by encoding rounding); exact match with encoded inputs: True; with 4 shares the rebuilt key is wrong: True.
- Cost table (our counting for this protocol, k = 100000, 10% dropout): n = 10: 9 seeds per client, 180 shares relayed, 18 server PRG vectors, 1.80e+06 PRG values; n = 100: 99, 19800, 990, 9.90e+07; n = 1000: 999, 1998000, 90900, 9.09e+09; n = 10000: 9999, 199980000, 9009000, 9.01e+11. Shares relayed = 2n(n − 1); server PRG vectors = (n − d) self-masks + d(n − d) pairwise masks for d dropped clients.
- Upload expansion from Bonawitz's formula, 16-bit inputs: n = 1024, k = 1048576: 1.73×; n = 16384, k = 16777216: 1.98× (both match the paper); n = 100, k = 1000: 12.58×; n = 100, k = 10^6: 1.45×.

Interpretation for the writer: the sum is exact in field arithmetic; the only error is the quantization step, bounded by n/(2S). A masked coordinate looks uniform whatever the input. Dropout without repair destroys the sum; t shares repair it; t − 1 shares give a wrong value. Server work grows as n^2 times vector length when clients drop; share traffic grows as n^2; the per-user overhead is small only when vectors are long relative to n (12.58× for short vectors).

## Exercises (with answers)

1. (Understanding) Why do pairwise masks cancel, and why does each masked vector still look random? Answer: each shared mask is added by one client and subtracted by the other, so it appears with opposite signs in the sum. To the server a single y_u is x_u plus a sum of uniform random values mod p, which is itself uniform whatever x_u is (Bonawitz Protocol 0).
2. (Hand calculation) p = 11, three clients with x = 3, 5, 9. Masks s_12 = 4, s_13 = 7, s_23 = 2, no self-masks. Compute y and the sum. Answer: y_1 = 3 + 4 + 7 = 14 ≡ 3; y_2 = 5 − 4 + 2 = 3; y_3 = 9 − 7 − 2 = 0. Sum 3 + 3 + 0 = 6 ≡ 17 mod 11 = 6, and 3 + 5 + 9 = 17 ≡ 6. The true sum 17 exceeds p, so p must be chosen larger than any possible sum.
3. (Hand calculation, Shamir) t = 2, p = 13, secret 6, polynomial q(z) = 6 + 5z. Shares at z = 1, 2, 3? Recover from shares 1 and 3. Answer: q(1) = 11, q(2) = 16 ≡ 3, q(3) = 21 ≡ 8. From (1, 11), (3, 8): slope (8 − 11)/(3 − 1) = −3/2 mod 13; 2^{-1} = 7, so −3·7 = −21 ≡ 5; q(0) = 11 − 5 = 6.
4. (Boundary/counterexample) The server learns only the sum of 1000 updates. Name two ways the sum can still leak. Answer: if 999 inputs are known or controlled (Sybil clients), the remaining one is the sum minus them (Kairouz §4.4.1); and per-round aggregates or the final model can leak information about individuals (Kairouz §4.4.2b), which is what differential privacy addresses. Also, in a round with very few honest clients the sum barely hides anything.
5. (Transfer/method choice) Ten hospitals with reliable servers vs millions of phones. Answer: for hospitals, dropouts are rare and parties are few and identifiable, so simpler masking, threshold HE or a few non-colluding servers may fit, and authenticated channels exist; for phones, dropout robustness, server-mediated key exchange and costs that grow as n^2 dominate the design (Bonawitz §2; Kairouz Table 1, §4.2.1).

## Chinese terminology

| English | Chinese |
|---|---|
| secure aggregation | 安全聚合 |
| secure multi-party computation (MPC) | 安全多方计算（MPC） |
| mask, pairwise mask, self-mask | 掩码、成对掩码、自掩码 |
| double masking | 双重掩码 |
| one-time pad | 一次一密 |
| finite field, prime field, modulo | 有限域、素数域、取模 |
| secret sharing, threshold | 秘密共享、门限 |
| share | 份额 |
| Lagrange interpolation | 拉格朗日插值 |
| key agreement, Diffie–Hellman | 密钥协商、Diffie–Hellman |
| pseudorandom generator (PRG) | 伪随机数生成器（PRG） |
| honest-but-curious (semi-honest) | 诚实但好奇（半诚实） |
| malicious / active server | 恶意 / 主动攻击的服务器 |
| man-in-the-middle | 中间人攻击 |
| Sybil attack | 女巫攻击 |
| dropout | 掉线 |
| forward secrecy | 前向保密 |
| trusted execution environment (TEE) | 可信执行环境（TEE） |
| homomorphic encryption | 同态加密 |
| differential privacy, distributed DP | 差分隐私、分布式差分隐私 |
| quantization | 量化 |

## Pitfalls for the writer

- Our primary protocol source is the 2016 workshop version (arXiv 1611.04482); the CCS 2017 paper was not read. Do not quote CCS numbers, proofs or the "malicious" security claims beyond what the workshop paper and Kairouz state.
- T2/T3 thresholds (2n/3, 4n/5) are stated without proof in the workshop paper ("it can be shown").
- The cost counts in our table are our own counting for our implementation; the O() forms are from Bonawitz Table 1.
- "Tolerates up to 1/3 dropouts" is the workshop abstract's claim, consistent with the 2n/3 threshold.
- Secure aggregation hides individual updates from the server; it does not hide the sum or the model, does not stop malformed or poisoned inputs, and assumes enough honest clients.
- Combination with DP: only the qualitative description from Kairouz §4.2.2/§4.4.3; no epsilon numbers.
- The teaching code is not secure; say so in the article.
