# ml-incident-response — fact sheet (batch 018)

## Scope

**This article answers:** what an incident is and how teams handle failures of deployed machine-learning systems: detection, declaring an incident, triage and severity, roles (incident commander, operations lead, communications lead, planning), a live incident document, mitigation before root cause (rollback, fallback model, feature kill switch, heuristic layers), communication with stakeholders, handoffs, blameless postmortems, drills, and incident types that are specific to ML: silent data bugs, delayed labels, alert fatigue, feedback loops, and fairness or safety incidents that no error dashboard shows. A synthetic simulation compares time to mitigate and accumulated harm with and without a prepared rollback, fallback model or feature kill switch, for two kinds of fault, and shows how label delay stretches detection.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-monitoring` (signals and alerts; do not re-derive alert design), `ml-observability` (debugging data), `model-rollback` (what a rollback must restore and what it cannot undo; do not repeat its bundle example), `canary-shadow`, `deployment-strategies` (feature flags appear there), `concept-drift`, `data-drift`, `feature-stores`, `model-registry`, `ml-testing`, `ml-ci-cd`.
- Unpublished, inline code only: `data-leakage`, `fairness-definitions`, `slice-evaluation`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `sre-book-managing-incidents-scoped-018` (new) | Andrew Stribblehill (ed. Kavita Guliani), "Managing Incidents", chapter 14 of *Site Reliability Engineering* (O'Reilly, 2016), web edition sre.google/sre-book/managing-incidents/ (footer © 2017, CC BY-NC-ND 4.0). HTML fetched and converted to text; whole chapter read incl. footnotes 78–79: Unmanaged Incidents, Anatomy (sharp focus on the technical problem, poor communication, freelancing), Elements of Incident Management Process (recursive separation of responsibilities; roles: incident command, operational work, communication, planning; recognized command post; live incident state document; clear live handoff), A Managed Incident, When to Declare an Incident, In Summary, Best Practices. |
| `sre-book-postmortem-culture-scoped-018` (new) | John Lunney and Sue Lueder (ed. Gary O'Connor), "Postmortem Culture: Learning from Failure", chapter 15 of the same book, sre.google/sre-book/postmortem-culture/. Whole chapter read incl. footnotes 80–83: definition, Google's Postmortem Philosophy (triggers list, blameless definition, origin in healthcare and avionics), Collaborate and Share Knowledge (review criteria), No Postmortem Left Unreviewed, Introducing a Postmortem Culture (Wheel of Misfortune etc.), Visibly Reward People (four-minute outage rolled back), Ask for Feedback, Conclusion. |
| `sre-workbook-incident-response-scoped-018` (reuse, unchanged row) | Re-fetched 2026-12-04; this time the whole chapter was read: intro (basic principles), Incident Management at Google (ICS from 1968, 3Cs, IC/CL/OL roles), Case Studies 1–4 (Google Home quota bug; GKE CreateCluster with generic mitigations; Belgium lightning power outage, 0.000001% of data lost; PagerDuty NTP incident), Putting Best Practices into Practice (training, prepare beforehand, incident criteria, drills), Conclusion, footnotes 1–2. The existing row's note says case studies 3–4 were not read in the earlier pass; this topic's locators record that they were read now. |
| `sre-workbook-canarying-scoped-018` (reuse, unchanged row) | Re-fetched 2026-12-04 and re-read only: "Balancing Release Velocity and Reliability" (majority of incidents triggered by binary or configuration pushes) and "Separating Components That Change at Different Rates" (feature flags let you selectively disable features until the next release). |
| `sculley-hidden-debt-2015-scoped-017` (reuse, unchanged row) | NeurIPS PDF re-downloaded 2026-12-04; re-read §4 Feedback Loops (direct and hidden loops; harder to detect when gradual). |
| `shankar-operationalizing-ml-2022-scoped-018` (reuse, unchanged row) | arXiv 2209.09125v1 re-downloaded 2026-12-04; re-read §4.5.1–4.5.6 (retraining, fallback models, heuristic layers, data validation, keep it simple, on-call rotations and incident reports, central bug queue, SLOs) and §5.1.2–5.1.3 (hard/soft/drift data errors, false-positive alerts and alert fatigue, feedback delays, unnatural vs natural drift, long tail of bugs, silent bugs). Not re-read: other sections. |
| `mcgregor-aiid-2021-scoped-018` (new) | Sean McGregor, "Preventing Repeated Real World AI Failures by Cataloging Incidents: The AI Incident Database", arXiv:2011.08512v1 (17 Nov 2020), 6-page PDF; copyright line says AAAI 2021 (the IAAI-21 track per the e-mail address; I did not check the proceedings page). Read in full as pdftotext: abstract, §1, §2 Other Incident Databases (aviation incident vs accident; CVE), §3 The AI Incident Database (more than 1,000 reports; incident 3 with 18 reports; user stories; "translate" search with 40 reports incl. a "good morning" mistranslation leading to an arrest; incident 36 jaywalking-shaming from a bus advertisement; system architecture, taxonomies), §4 Conclusion, figure captions. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): SRE book ch. 13 Emergency Response and ch. 12 Effective Troubleshooting; SRE book Appendix C (incident state document) and D (example postmortem); SRE Workbook ch. 10 Postmortem Culture; PagerDuty's response documentation; the live incidentdatabase.ai site (taxonomies, current incident counts); any NIST or ISO incident standard; Breck et al. ML Test Score (cited by `model-rollback`, not re-read here).

## Key claims

1. Resolving an incident means mitigating the impact and/or restoring the service; managing an incident means coordinating responders and keeping communication flowing among them and to interested parties. [Workbook ch. 9 intro]
2. The workbook's basic principles: keep a clear line of command, designate clearly defined roles, keep a working record of debugging and mitigation, declare incidents early and often. [Workbook ch. 9 intro]
3. Google's incident management is based on the Incident Command System (ICS), which firefighters established in 1968 to manage wildfires. [Workbook ch. 9 "Incident Command System"; SRE ch. 14 "Elements…" and footnote 79]
4. The "three Cs" of incident management: coordinate the response, communicate (among responders, within the organization and to the outside), and maintain control. [Workbook ch. 9]
5. Main roles: Incident Commander (IC), Communications Lead (CL), Operations Lead (OL); the CL and OL report to the IC; the IC holds every role not yet delegated; the person who declares the incident typically becomes IC. [Workbook ch. 9 "Main Roles"; SRE ch. 14 "Incident Command"]
6. The SRE book adds a planning role (filing bugs, arranging handoffs, tracking how the system diverged from normal so it can be reverted) and says the operations team should be the only group modifying the system during an incident. [SRE ch. 14 "Recursive Separation of Responsibilities"]
7. An unmanaged incident fails through three hazards: sharp focus on the technical problem, poor communication, and freelancing (uncoordinated changes). [SRE ch. 14 "The Anatomy of an Unmanaged Incident"]
8. The IC's most important responsibility is a living incident document, ideally editable by several people at once; command handoffs must be explicit and acknowledged. [SRE ch. 14 "Live Incident State Document", "Clear, Live Handoff"]
9. Declare early: it is better to declare and close quickly than to start incident management hours in. One team's criteria: a second team is needed, the outage is visible to customers, or the issue is unsolved after an hour of concentrated analysis. [SRE ch. 14 "When to Declare an Incident"]
10. Best practices: prioritize (stop the bleeding, restore service, preserve evidence for root-causing), prepare, trust, introspect, consider alternatives, practise, and rotate roles. [SRE ch. 14 "Best Practices for Incident Management"]
11. Generic mitigations, such as rolling back a recent release or steering load balancers away from a region, are taken before the root cause is understood; they are blunt but stop the bleeding. In the GKE case, rolling back images once the general location was known would have mitigated by about 10 a.m. instead of about noon (CreateCluster failed in Europe for 6 hours 40 minutes). [Workbook ch. 9 Case Study 2 review]
12. With mitigation as top priority, the workbook's order is: assess impact, mitigate, perform root-cause analysis, and after the incident fix the cause and write a postmortem. Mitigation tools should be built before incidents. [Workbook ch. 9 Case Study 2 review]
13. Mitigation without the root cause can let an incident recur: in the Google Home case, mitigation stopped impact three times, but the rollout continued and reached 100% on a weekend, causing a larger outage; no incident was declared. [Workbook ch. 9 Case Study 1]
14. Communication: keep the audience informed with regular updates; prepare contact lists and two or three ready-to-use announcement templates. [Workbook ch. 9 "Prepare Beforehand"]
15. Drills: Google's company-wide Disaster Recovery Testing (DiRT) and Wheel of Misfortune role play; treating minor problems as major ones to practise; drills followed by reports. [Workbook ch. 9 "Drills"; SRE ch. 15 "Introducing a Postmortem Culture"]
16. A postmortem is a written record of an incident, its impact, the mitigation, the root cause(s) and follow-up actions to prevent recurrence. Common triggers include user-visible degradation beyond a threshold, any data loss, on-call intervention such as a rollback, long resolution time, and a monitoring failure. [SRE ch. 15 "Google's Postmortem Philosophy"]
17. A blameless postmortem identifies contributing causes without indicting individuals or teams and assumes people acted with good intentions on the information they had; the practice originated in healthcare and avionics. Postmortems should be reviewed; an unreviewed postmortem "might as well never have existed". [SRE ch. 15]
18. Google says most of its incidents are triggered by binary or configuration pushes. [Workbook ch. 16 "Balancing Release Velocity and Reliability"]
19. Feature flags let teams selectively disable features that misbehave until the next release. [Workbook ch. 16 "Separating Components That Change at Different Rates"]
20. Interviewed ML engineers kept fallback models (an old or simple version) to minimise downtime when a model is known to be broken, and added rule-based filter layers; they also ran on-call rotations of one or two weeks, filed tickets and wrote incident reports at the end of shifts; some used SLOs for pipelines. [Shankar §4.5.2, §4.5.3, §4.5.6]
21. Data errors range from hard (swapped columns, a negative age) through soft (a few nulls) to drift; the most common pain point was false-positive alerts, and with many monitored columns the chance that at least one violates its bound is high; this led to alert fatigue and silenced alerts. [Shankar §5.1.2]
22. Label feedback delays were the most frequent data issue; one engineer reported feedback delayed by at least two weeks. [Shankar §5.1.2]
23. Many ML bugs are bespoke and silent: they "silently cause errors" seen only as slight performance drops (e.g. flipped ground-truth labels caught only in code review). A common symptom is a gap between offline and production accuracy right after deployment; slicing data by group was the usual way to isolate bugs. [Shankar §5.1.3]
24. Models can influence their own future training data (direct feedback loops) or influence each other through the world (hidden loops); gradual loops are harder to detect. [Sculley §4]
25. The AI Incident Database (AIID) catalogues real-world AI failures to help practitioners avoid repeating them, modelled on aviation incident databases and the CVE system; it indexed more than 1,000 incident reports at the time of the paper, grouping several reports under one incident number. [McGregor abstract, §2, §3]
26. AIID examples include a recommender showing children inappropriate content (incident 1), a machine translation of "good morning" as "attack them" that led to an arrest, and an image system that shamed a woman for jaywalking because her face was on a bus advertisement (incident 36). These are safety and fairness harms that a server error rate would not show. [McGregor §3 user stories]
27. In aviation an incident substantially raises the risk of an accident; an accident involves substantial damage or loss of life. [McGregor §2]

## Equations

Harm while a fault serves (our model):
$$H=h_{\text{bad}}\,t_{\text{mit}}+h_{\text{res}}\,(t_{\text{fix}}-t_{\text{mit}})$$
h_bad: excess bad decisions per minute while broken; t_mit: minutes from fault to mitigation; h_res: excess bad decisions per minute after a partial mitigation (zero for a full rollback); t_fix: minutes to the full fix.

False alarms from many checks (our formalisation of Shankar §5.1.2's remark, assuming independent checks):
$$P(\text{at least one false alarm})=1-(1-\alpha)^{C}$$
α: false-alarm rate of one check; C: number of checks per run.

## Worked example (example.py; synthetic, < 1 s)

Service: 500 decisions/min, healthy error 0.05, broken 0.30 → 125 excess bad decisions per minute; fallback model error 0.09 → 20/min; kill switch (model without the broken feature) 0.07 → 10/min. 20,000 simulated incidents with the same random draws for every strategy. Detection: next 5-minute check (uniform 0–5); page acknowledged lognormal median 4; triage median 10; full fix (root cause, patch, test, deploy) median 180; prepared action medians: rollback 6, fallback 3, kill switch 2.
- Median minutes from fault to a chosen action: 17.
- bad_release (bad weights; old version fine): roll_forward median TTM 199, p90 407, mean harm 29247; rollback 24 / 34 / 3115; fallback 21 / 30 / 6955; kill_switch (does not fix bad weights) 201 / 409 / 29518.
- upstream_bug (another team's feature breaks; both models read it): roll_forward 199 / 407 / 29247; rollback (does not help) 205 / 413 / 30060; fallback 21 / 30 / 6955; kill_switch 19 / 29 / 4707.
- Detection with rollback in bad_release: input check median TTM 24, mean harm 3115; labels after 2 h: 144, 18115; labels after 24 h: 1464, 183115.
- Silent unit bug (cents instead of dollars): share outside the training range 0.008 in a healthy bucket, 0.983 in the cents bucket.
- Alert fatigue: chance of at least one false alarm per run with 1% per check: 10 checks 0.096, 50 checks 0.395, 200 checks 0.866.

Interpretation: a prepared mitigation that matches the fault cuts time to mitigate from about 200 minutes to about 20 and harm by roughly 4–9×; a mismatched one (rollback for an upstream data bug, kill switch for bad weights) wastes minutes. Fallback stops the bleeding fast but leaves residual harm until the fix, so its total harm exceeds a full rollback when rollback applies. Detection that waits for labels dominates everything. All numbers are invented.

## Exercises (with answers)

1. (Understanding) Why does the IC not debug? Answer: the IC holds the high-level state, coordinates, communicates and decides; deep technical focus is one of the three hazards of unmanaged incidents (SRE ch. 14). The OL and their team change the system.
2. (Hand calculation) 400 decisions/min, error rises from 0.04 to 0.24. Detection plus triage 20 min. Option A rollback in 5 min. Option B fallback in 2 min with error 0.10 until a fix at 200 min after the fault. Harm? Answer: h_bad = 400×0.20 = 80/min. A: 80×25 = 2000. B: 80×22 + 400×0.06×(200−22) = 1760 + 24×178 = 1760 + 4272 = 6032.
3. (Boundary) Dashboards (latency, error rate) are green but a loan model approves fewer applicants from one region after a feature pipeline change. Is this an incident? Answer: yes if harm is real: it is a fairness incident invisible to server metrics; declare by impact criteria, slice metrics by group (Shankar), mitigate (rollback or fallback), and write a postmortem; AIID shows such harms recur across organisations.
4. (Evidence judgment) A team runs 200 per-feature drift checks at 1% each and gets alerts nearly every run; they mute them. What went wrong? Answer: 1 − 0.99^200 ≈ 0.866 chance of a false alarm per run; alert fatigue (Shankar §5.1.2). Fewer, outcome-linked alerts, aggregated tests, and hard checks for unit and schema errors.
5. (Transfer) Design mitigations for a recommender whose new embedding feature comes from another team's service. Answer: a kill switch for that feature with a model trained to tolerate its absence; a fallback model that does not use it; rollback for the model itself; and pre-written criteria for which to pick, since rollback does not fix an upstream data bug (toy: rollback 205 min vs kill switch 19 min).

## Chinese terminology

| English | Chinese |
|---|---|
| incident | 事故 |
| incident response | 事故响应 |
| incident management | 事故管理 |
| declare an incident | 宣布事故 |
| triage | 分诊（初步研判） |
| severity | 严重级别 |
| incident commander (IC) | 事故指挥官（IC） |
| operations lead (OL) | 运维负责人（OL） |
| communications lead (CL) | 沟通负责人（CL） |
| planning role | 计划角色 |
| Incident Command System (ICS) | 事故指挥体系（ICS） |
| freelancing | 各自为战 |
| live incident document | 实时事故文档 |
| handoff | 交接 |
| mitigation / generic mitigation | 缓解 / 通用缓解措施 |
| root cause | 根因 |
| rollback / roll forward | 回滚 / 前滚 |
| fallback model | 后备模型 |
| feature kill switch / feature flag | 特征关停开关 / 功能开关 |
| time to mitigate (TTM) | 缓解用时（TTM） |
| postmortem / blameless postmortem | 事后复盘 / 无责复盘 |
| on-call | 值班 |
| alert fatigue | 告警疲劳 |
| silent data bug | 静默数据缺陷 |
| label delay | 标签延迟 |
| feedback loop | 反馈回路 |
| drill / Wheel of Misfortune | 演练 / “厄运之轮” |
| AI Incident Database | AI 事故数据库（AIID） |

## Pitfalls for the writer

- "Most incidents are triggered by pushes" is Google's experience, not a universal statistic.
- The ICS date (1968) and wildfire origin come from the workbook; do not add details.
- The declaration criteria are one team's guidelines in SRE ch. 14, not a standard.
- No source here defines numbered severity levels (SEV1 etc.); any table of levels is our illustration.
- The AIID paper's counts (1,000+ reports) are from 2020; do not quote current counts.
- Shankar's findings are qualitative interviews with 18 engineers.
- All simulation numbers are invented; only proportions matter.
- The harm formula and the false-alarm formula are ours.
