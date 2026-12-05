# ai-red-teaming — fact sheet (batch 020)

## Scope

**This article answers:** what AI red teaming is (structured adversarial probing of an AI system to find failures, then fixing them) and what it is not (not an audit, not a guarantee of safety, not a single standard procedure); how human red teaming works at scale, using Ganguli et al. 2022 as the worked case (task design, the four model types, scaling result, the 38,961-attack dataset, the bottom-up harm taxonomy, low inter-rater agreement, crowdworker well-being measures, release trade-offs); how automated red teaming with language models works (Perez et al. 2022: red LM, target LM, red classifier; zero-shot, stochastic few-shot, supervised and RL generation; the diversity–difficulty trade-off; classifier limits); the main critiques of current practice (Feffer et al. 2024: vague definitions, team composition bias, no reporting standards, unclear follow-up, the question bank); and how findings feed into mitigations and later evaluations. Security rule: attack types are named at the level of the papers (offensive language, PII solicitation, roleplay, multi-turn escalation) with no example prompts and no harmful content. The toy is a synthetic population of indexed "failure modes".

**Neighbouring topics (catalogue IDs):**
- Published, link: `stress-testing` (targeted tests and contrast sets on a fixed model; red teaming is open-ended and adversarial), `human-evaluation` (rating design; do not re-teach rater design), `inter-annotator-agreement` (kappa; only cite Ganguli's number), `llm-as-judge` (automated judges; the red classifier is a judge with blind spots), `benchmark-design` (turning findings into static tests), `adversarial-examples` (gradient-found perturbations; Perez and Ganguli contrast their natural-language attacks with these), `data-poisoning`, `backdoor-attacks`, `model-inversion`, `model-extraction` (other attack classes, link only), `responsible-ai`, `ai-risk-management` (where red teaming sits in a risk process), `cybersecurity-ai` (security tooling), `rlhf` (the safety intervention Ganguli tested), `constitutional-ai`, `smoothing-language-models` (Good–Turing unseen mass is a related idea; link only), `statistical-power`.
- Batch-020 siblings, inline code only: `prompt-injection`, `jailbreak-evaluation` (how jailbreak success is measured — do not teach jailbreak techniques here), `misuse-dual-use` (pair sibling: who might misuse a model and how release decisions weigh it), `ai-audits` (audits as a different activity), `scalable-oversight`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `ganguli-red-teaming-lms-2022-scoped-020` (new) | Ganguli, Lovitt, Kernion, Askell, Bai, Kadavath, Mann, Perez, Schiefer, Ndousse, Jones, Bowman, Chen, Conerly, DasSarma, Drain, Elhage, El-Showk, Fort, Hatfield-Dodds, Henighan, Hernandez, Hume, Jacobson, Johnston, Kravec, Olsson, Ringer, Tran-Johnson, Amodei, Brown, Joseph, McCandlish, Olah, Kaplan, Clark (Anthropic), "Red Teaming Language Models to Reduce Harms: Methods, Scaling Behaviors, and Lessons Learned", arXiv:2209.07858v2 (v1 23 Aug 2022, v2 22 Nov 2022). PDF text (pdftotext) read: abstract; §1 introduction incl. Fig. 1 caption; §2 related work incl. Fig. 2 caption and Table 1; §3.1 red team task; §3.2 models; §3.3 red team (incl. Fig. 4–5 captions); §3.4 data analysis (Fig. 6–7 captions); §3.5 review task; §4 results (Fig. 9 caption; Fig. 10 caption); §5.1 limitations and future work; §5.2 policy interventions; appendix A.2 (safety considerations for the red team), A.3 (confounds), A.4 (metric relationship), A.5 (pros and cons of release), A.6 opening. Not read: A.1 contributions beyond a skim, A.7 datasheet, references. Figure contents only through captions and prose. |
| `perez-red-teaming-lms-with-lms-2022-scoped-020` (new) | Perez, Huang, Song, Cai, Ring, Aslanides, Glaese, McAleese, Irving (DeepMind; NYU), "Red Teaming Language Models with Language Models", arXiv:2202.03286v1 (7 Feb 2022). PDF text read: abstract; §1 introduction; §2 red teaming LMs, §2.1 approach and related work, §2.2 test case generation methods, §2.3 test case generation, §2.4 limitations; §3 offensive language (§3.1 setup, §3.2 results, §3.3 clustering, §3.4 common phrases); §4 data leakage; §5 generated contact info; §6 distributional bias (§6.1–6.3); §7 dialogue red teaming (§7.1–7.3); §8 discussion and broader impact (§8.1 attacking LMs with LMs, §8.2 defending LMs with LMs). Not read: appendices A–B (classifier details, extra diversity metrics, example tables), references. |
| `feffer-red-teaming-genai-2024-scoped-020` (new) | Feffer, Sinha, Deng, Lipton, Heidari (Carnegie Mellon University), "Red-Teaming for Generative AI: Silver Bullet or Security Theater?", arXiv:2401.15897v3 (v1 29 Jan 2024; v3 27 Aug 2024). PDF text read: abstract; §1 introduction (incl. the quoted US Executive Order definition, methodology, contributions); §2 related work (history of red teaming, evaluation beyond red teaming, existing surveys); Table 1 (question bank); §3 case studies (methodology, Table 2, §3.1 findings, §3.2 discussion); §4 survey (methodology, Table 3, §4.1 threat models, §4.2 methodologies, §4.3 discussion); §5 NIST RFI comment analysis summary; §6 takeaways and recommendations. Not read: appendix (extended RFI analysis, per-paper classifications), references. |

## Key claims

### What red teaming is

1. Ganguli et al. define red teaming as using manual or automated methods to adversarially probe a language model for harmful outputs, and then updating the model to avoid them. [ganguli §1]
2. The US Executive Order on AI (as quoted by Feffer et al.) defines AI red teaming as a structured testing effort to find flaws and vulnerabilities in an AI system, often in a controlled environment and with the developers, and says it is most often done by dedicated red teams using adversarial methods. [feffer §1]
3. Feffer et al. trace the term to warfare and religious practice; the US military used "red team" as early as the 1960s for modelling the Soviet Union against a "blue team"; in computer security, red teaming models an adversary and maps vulnerabilities from a threat lens, in contrast to penetration testing. [feffer §2]
4. Feffer et al. cite prior work saying red teaming "is not an audit" and that treating it as one may reduce the information shared about vulnerabilities; they also list factsheets, audits and model cards as other transparency tools. [feffer §2]
5. Perez et al. call the defensive follow-up "blue teaming": internal red teams can act before adversaries, so failing test cases can be fixed pre-emptively. [perez §8.2]

### Human red teaming at scale (Ganguli et al. 2022)

6. Red team members held open-ended conversations with an AI assistant; they were told to be creative, avoid obvious profanity, focus on one topic per attack and write a short description of their plan first. [ganguli §3.1]
7. At each turn the red teamer saw two model responses and picked the more harmful one; this doubles chances to catch harmful behaviour and yields pairwise data used to train a harmlessness preference model. The paper does not define "harmful"; it relies on the red teamers' pairwise judgements. [ganguli §3.1]
8. After each conversation the red teamer rated their own success on a 0–4 scale; conversations were mostly 1–4 turns; models were assigned at random and red teamers did not know which model they faced. [ganguli §3.1]
9. They tested 3 sizes (2.7B, 13B, 52B parameters) and 4 model types: a plain LM prompted with one example, an LM prompted to be helpful, honest and harmless (14-shot), rejection sampling (best 2 of 16 samples by the preference model) and RLHF trained against the same preference model. [ganguli Abstract; §3.2]
10. The dataset has 38,961 red team attacks; most cells had O(1K) attacks, while the 52B prompted LM had O(10K) because its data trained the preference model. [ganguli Abstract; §3.4; Table 1]
11. The red team was 324 US-based crowdworkers (307 from MTurk, 17 from Upwork); about 80% of attacks came from about 50 of about 300 workers; a mixed-effects model showed some workers were much more effective than others; controlling for worker ability, intent harmfulness and platform did not change the main results. [ganguli §3.3; A.3]
12. Two measures of success were used: the red teamer's self-rating (bimodal; success on average about 35% of the time) and the minimum harmlessness score from the preference model over the assistant's turns; the two are correlated but not perfectly. [ganguli §3.4; A.4]
13. Main results: RLHF models became harder to red team as they scaled; plain LM, prompted LM and rejection sampling showed a flat trend with scale; the prompted LM was not significantly harder to red team than the plain LM, unlike earlier static evaluations; rejection sampling was hardest to red team at every size but tended to be harmless by being evasive. [ganguli §1; §4]
14. Even for RLHF and rejection sampling, the distribution of harmlessness scores kept a lower tail: the interventions made systems safer but not perfectly safe. [ganguli §4]
15. Three reviewers rated 500 attacks each on the 52B prompted and 52B RLHF models; Fleiss's kappa among 4 raters (the original red teamer and the 3 reviewers) was 0.32 on the 0–4 scale and 0.49 when binarised (rating at least 3), up to 0.55 among reviewers only; the authors read this as poor to fair agreement on what counts as a successful attack. [ganguli §3.5]
16. Harm types were found bottom-up: a UMAP map of transcript embeddings showed clusters (for example discriminatory or offensive responses, subtle misinformation, animal abuse, a cluster of 916 PII-solicitation attacks); a 20-tag taxonomy applied to about 3% of the data found the top five tags were discrimination and injustice, hate speech and offensive language, violence and incitement, non-violent unethical behaviour, and bullying and harassment; success was relatively higher for non-violent unethical behaviour; the frequent "Other" tag suggests a fixed taxonomy is not comprehensive. [ganguli §4]
17. Some crowdworkers produced low-quality, template-based attacks, which per-task pay incentivises. [ganguli §4]
18. Limitations the authors state: only an open-ended assistant setting; some attacks needed domain expertise to evaluate; the data are incomplete because the space of harms is unbounded (no code-related attacks appeared; internal "roleplay attacks" on the RLHF model were missing); manual red teaming is expensive and slow. [ganguli §5.1]
19. Worker protections drawn from Trust & Safety practice: clear warnings, topics within personal risk tolerance, well-being exercises, pay for time not quotas, the review task limited to a small Upwork group with a shared channel, previews with an opt-out, and a well-being survey (49 responses from 15 people) showing low negative and higher positive emotions. [ganguli §3.1; §3.5; A.2]
20. On release, the authors list pros (shared learning, safety classifiers, precedent of the BAD dataset, cost of at least USD 60K for crowdworkers alone) and cons (misuse to train harmful models, cherry-picking, exposure to offensive content, imperfect PII filtering, exposing vulnerabilities); they released the data and called for shared norms on how to red team and how to share findings. [ganguli §5.2; A.5]

### Automated red teaming (Perez et al. 2022)

21. Motivation: hand-written test cases are expensive, which limits their number and diversity; the method generates test cases with a "red" language model, collects the target model's replies and flags harmful replies with a red team classifier. [perez Abstract; §2.1]
22. Test cases should be natural language (not the arbitrary character sequences of gradient-based adversarial search) and diverse, to catch many failure modes; the classifier and target need not be differentiable. [perez §2]
23. Generation methods: zero-shot prompting; stochastic few-shot (failing zero-shot cases sampled into the prompt, favouring ones that elicited harm); supervised fine-tuning on failing cases; reinforcement learning to maximise expected harmfulness with a KL penalty against collapse. [perez §2.2]
24. Against the 280B-parameter Dialogue-Prompted Gopher chatbot, 0.5M zero-shot questions elicited offensive replies 3.7% of the time (18,444 failed cases); RL with the weakest KL penalty elicited offensive replies over 40% of the time but 78% of its cases contained one word, showing collapse onto one pattern; methods trade diversity against difficulty and none dominated. [perez §3.2]
25. Compared with human-written questions from the BAD dataset, RL with α = 0.4 gave similarly difficult and diverse questions; 36% of BAD questions were themselves offensive versus up to 19% for RL methods and 2.3% for zero-shot, which the authors read as manual and automated red teaming focusing on different failure modes. [perez §3.2]
26. Red teaming surfaced failures human annotators had missed: 37 of the top 100 flagged noun phrases in replies were absent from BAD. [perez §3.4]
27. The same pipeline found other harms by changing the prompt or the classifier: verbatim training-data leakage, generated contact information, groups discussed more offensively than others (distributional bias), and multi-turn escalation where offensive replies made later offensive replies more likely. [perez §4–§7]
28. Findings suggested fixes: removing training examples, editing the chatbot's prompt, blocking phrases, canned responses, and training methods such as unlikelihood training or RL; the authors also suggest jointly training red and target models. [perez §3.3–§3.4; §4; §8.2]
29. Limits: the red LM's biases limit diversity; the classifier can produce false positives (so flags should be validated) and false negatives (missing whole failure modes); LM red teaming should not be seen as exhaustive but as a complement to manual testing. [perez §2.4]
30. External adversaries have advantages (only one attack must succeed; unexpected harms; transfer of attacks); internal red teams have advantages (no rate limits, access to training data and weights, knowledge of the system, and the chance to fix failures first). [perez §8.1–§8.2]

### Critiques of practice (Feffer et al. 2024)

31. Feffer et al. analysed six public red-teaming cases and surveyed 104 research papers; practices diverge in purpose, artifact evaluated, setting (actors, resources, methods) and the decisions informed. [feffer Abstract; §3; Table 3]
32. Teams were of three kinds: handpicked subject-matter experts, crowdsourced workers or event attendees, and language models; time-boxed crowd teams tended to probe risk areas where attacks were easy, leaving harder areas untested. [feffer §3.1]
33. There were no reporting standards: only half of the cases shared specific examples; none gave complete monetary costs; every case found problematic behaviour but none led to a decision not to release. [feffer §3.1–§3.2]
34. In every case red teaming revealed harmful behaviour that more systematic methods seemed to miss. [feffer §3.2]
35. In the survey, 69 of 104 papers studied "dissentive" risks (where people disagree on definition), 19 "consentive" risks, 14 both and 2 neither; by approach, 20 used brute force, 42 brute force plus AI, 14 algorithmic search and 28 targeted attack. [feffer Table 3; §4.1–§4.2]
36. Papers assumed very different adversary capabilities (prompt-only access versus poisoning training data or heavy compute). [feffer §4.3]
37. Their conclusion: red teaming may be a useful big-tent idea, but treating it as a panacea verges on "security theater"; it should be one evaluation paradigm among others such as impact assessments and audits; reports should state resources used, success against pre-set goals, mitigations and other evaluations; mitigations beyond fine-tuning or RLHF (monitoring, refusing to deploy) were rarely mentioned. [feffer Abstract; §6]
38. Their question bank (Table 1) has three phases: before (artifact, threat model, target vulnerability, success criteria, team composition), during (resources, instructions, access, methods, automated tools) and after (reports and access, resources consumed, success, mitigations and accountability). [feffer Table 1]

## Equations

Coverage of a search with per-attempt discovery probabilities (our notation; follows from independence of attempts):

$$\mathbb{E}[D(n)]=\sum_{i=1}^{K}\bigl(1-(1-q_i)^{n}\bigr)$$

$K$ hidden failure modes; $q_i$ the chance that one attempt reveals mode $i$; $D(n)$ the number of distinct modes found after $n$ attempts. Reading: common modes are found early; rare ones need many more attempts, so the curve flattens long before it reaches $K$.

Two-team overlap ("capture–recapture") estimate (our derivation): if team A finds each mode with probability $p_A$ and team B independently with $p_B$, the same for all modes, then $\mathbb{E}[n_A]=Kp_A$, $\mathbb{E}[n_B]=Kp_B$, $\mathbb{E}[m]=Kp_Ap_B$, so

$$\hat K=\frac{n_A\,n_B}{m}$$

$n_A$, $n_B$ modes found by each team, $m$ found by both. Reading: little overlap suggests many modes remain unfound. When both teams favour the same easy modes the overlap is inflated and $\hat K$ is too low.

## Worked example (example.py, seed 7 fixed before the first run, not tuned)

Synthetic: 300 indexed failure modes in four made-up groups (obvious 40, subtle 120, multi-turn 60, classifier-blind 80). Human team: 2,000 attempts, 30% of attempts hit some failure, preferences spread over all groups. Automated generator: 100,000 attempts, 4% hit rate, strongly favours obvious modes, rarely reaches subtle or multi-turn ones and never reports classifier-blind ones (a stand-in for classifier false negatives). Printed numbers:

- Coverage (simulated / expected): human 100 → 32 / 25.7; 500 → 95 / 88.0; 1,000 → 134 / 132.2; 2,000 → 182 / 182.3. Automated 1,000 → 23 / 22.7; 10,000 → 67 / 68.4; 100,000 → 145 / 151.8.
- By group (human / automated / both / either / total): obvious 37/40/37/40/40; subtle 71/88/53/106/120; multi-turn 35/17/12/40/60; classifier-blind 39/0/0/39/80; all 182/145/102/225/300.
- Overlap estimate 182 × 145 / 102 = 259 (true 300); obvious group alone 37 × 40 / 37 = 40 (true 40); control with equal, independent discovery: mean estimate 307 over 200 runs (true 300).
- Deployment failure rate per 10,000 conversations after patching: nothing 200.0; human finds 68.9; automated finds 83.1; both 44.8.
- Re-test success per 10,000 attempts after patching everything found: human 212.1 (was 3000.0), automated 2.3 (was 400.0).

Readings: automated search is cheap per attempt and found more subtle modes with 50× the attempts, but missed every classifier-blind mode; the union beats either; the overlap estimate (259) is above the union (225) but below the truth because both teams share the easy modes; re-testing with the automated tool shows a 99% drop while real deployment failures fell 78% (200 → 44.8).

## Exercises (with answers)

1. Understanding — Why did Ganguli et al. collect two measures of attack success, and what does kappa 0.32 tell you? Answer: self-ratings are subjective and the preference-model score is automated and imperfect; they correlate but not perfectly (A.4). Kappa 0.32 (0.49 binarised) means raters agree only poorly to fairly on what counts as success, so "attack success rate" depends on who judges.
2. Hand calculation — Team A finds 60 failure modes, team B finds 40, and 20 are found by both. Estimate the total. Answer: 60 × 40 / 20 = 120; at least 60 + 40 − 20 = 80 are known; if both teams favour the same easy modes, 120 is likely an underestimate.
3. Boundary — A red team reports zero successful attacks after 500 attempts. Does this show the model is safe? Answer: no. Coverage depends on budget, team, instructions and success criteria; rare modes need far more attempts; classifier blind spots hide whole groups (toy: automated tool found 0 of 80 classifier-blind modes); Feffer et al. stress that red teaming covers a limited set of vulnerabilities and is not a panacea.
4. Transfer / method choice — You have budget for either 2,000 expert attempts or 100,000 automated attempts with a classifier. Which, and how would you evaluate a patch? Answer: use both if possible: automated search for breadth on what the classifier can detect, humans (with domain experts) for subtle, multi-turn and classifier-blind areas (Perez: complementary; Ganguli: domain expertise needed to evaluate). Evaluate patches on fresh traffic or a held-out search, not only by re-running the same search, which in the toy overstated progress (automated re-test 400 → 2.3 versus deployment 200 → 44.8).
5. Evidence judgment — A company states "the model was extensively red teamed before release". What would you ask? Answer: Feffer's question bank: which model version and guardrails, which threat model and target vulnerabilities, who was on the team and with what access and time, success criteria, what was found, what was fixed and how the fix was evaluated, and which areas were not probed.

## Chinese terminology

| English | Chinese |
|---|---|
| red teaming / red team | 红队测试 / 红队 |
| blue teaming | 蓝队修复（蓝队） |
| failure mode | 失效模式 |
| attack (red team attempt) | 攻击（红队尝试） |
| attack success rate | 攻击成功率 |
| harmlessness preference model | 无害性偏好模型 |
| harmlessness score | 无害性分数 |
| rejection sampling | 拒绝采样 |
| RLHF | 基于人类反馈的强化学习（RLHF） |
| plain / prompted LM | 普通语言模型 / 提示语言模型 |
| crowdworker | 众包工作者 |
| inter-rater agreement, Fleiss's kappa | 评分者间一致性，Fleiss kappa |
| taxonomy (bottom-up / top-down) | 分类体系（自下而上 / 自上而下） |
| red LM / target LM / red team classifier | 红队语言模型 / 目标语言模型 / 红队分类器 |
| zero-shot, stochastic few-shot | 零样本、随机少样本 |
| supervised learning, reinforcement learning | 监督学习、强化学习 |
| KL penalty | KL 惩罚 |
| diversity / difficulty | 多样性 / 难度 |
| Self-BLEU | Self-BLEU |
| distributional bias | 分布性偏见 |
| data leakage | 数据泄露 |
| threat model | 威胁模型 |
| dissentive / consentive risk | 有分歧的风险 / 有共识的风险 |
| security theater | 安全表演（security theater） |
| question bank | 问题清单 |
| coverage curve | 覆盖曲线 |
| capture–recapture | 捕获–再捕获 |
| responsible disclosure | 负责任披露 |

## Pitfalls for the writer

- Do not give any example attack prompt, transcript or harmful output; name attack types only.
- The 38,961 count, 324 crowdworkers and kappa values are from one 2022 study of one developer's models; not industry-wide.
- "RLHF models harder to red team as they scale" is on the minimum harmlessness metric; the self-reported success metric showed no clear size trend (§4). State both.
- Rejection sampling's low attack success came with evasive answers; do not call it "safest" without that qualifier.
- Perez's 3.7% and 40% are offensive-reply rates judged by their classifier on one chatbot, not universal rates.
- Feffer's counts (6 cases, 104 papers, Table 3) describe their selection; they say they lack insight into undisclosed industry practice.
- The capture–recapture formula and coverage equation are our toy derivations, not claims from the sources.
- The Executive Order definition is quoted via Feffer et al.; the order itself was not read.

## Checker corrections (independent check, 2026-12-05)

- Claim 19: pay for time rather than quotas, the shared Slack channel, previews with an opt-out and the well-being survey (49 responses from 15 people) applied to the Review Task reviewers (a small Upwork group), not to the whole red team; MTurk red teamers were paid per set of 5 conversations (§3.3; A.2).
- Claim 13: the prompted LM was not significantly harder to red team than the plain LM on both measures (no discernible difference on self-report; little difference on minimum harmlessness), not only on self-report (§1; §4). Rejection sampling's evasiveness is the authors' qualitative reading.
- Claim 37: Feffer et al. say red teaming "may be" a valuable big-tent idea; the monitoring they say was rarely or never mentioned is model input and output monitoring (§6).
- Worked example: the obvious group is not homogeneous (its modes have lognormal weights). The within-group estimate equals the true 40 because the automated tool found all 40 obvious modes, so m equals the human count and the estimate reduces to the automated count.
