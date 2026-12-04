# algorithmic-discrimination — fact sheet (batch 019)

## Scope

**This article answers:** how automated decisions can discriminate even when nobody intends it; the two US legal theories that the read sources use to frame this (disparate treatment and disparate impact), described only as Barocas & Selbst (2016) and the EEOC Uniform Guidelines text describe them; proxy discrimination through redundant encodings, and why deleting the protected attribute is not enough; the four-fifths rule exactly as 29 CFR 1607.4(D) words it, with its stated limits; one documented case read from a primary source (Datta, Tschantz & Datta's ad experiments); and two auditing approaches (selection-rate comparisons and predicting the protected attribute from a model's inputs, Feldman et al.; randomized black-box experiments, Datta et al.).

**Not legal advice.** All doctrine is described as a dated source describes it. No claim about current law in any jurisdiction beyond what those dated texts say.

**Neighbouring topics (catalogue IDs):**
- Published, link: `credit-modeling` (statistical fairness criteria in credit, Kozodoi et al.), `public-sector-ai` (Dutch benefits office and nationality; AFST), `responsible-ai`, `ai-risk-management`, `clinical-prediction`, `logistic-regression`, `hypothesis-testing`, `permutation-tests`, `slice-evaluation`, `face-recognition` (NIST demographic differentials).
- Batch-019 siblings, inline code only, neutral "See also `x`.": `fairness-definitions` (formal criteria: independence/separation/sufficiency; this article does not redefine them), `fairness-tradeoffs` (impossibility results, COMPAS), `dataset-bias` (sampling and label bias in depth), `representation-harms` (allocational vs representational harms), `ai-privacy` (attribute inference from innocuous data).

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `barocas-selbst-disparate-impact-2016-scoped-019` (new) | Solon Barocas & Andrew D. Selbst, "Big Data's Disparate Impact", 104 California Law Review 671 (2016), DOI 10.15779/Z38BG31. Published version (CC BY-SA 4.0 per its first page), copy hosted on a Yale CS course page (cs.yale.edu/homes/jf/BarocasSelbst.pdf), pdftotext. Read in full: abstract and introduction (pp. 671–676); Part I "How Data Mining Discriminates" in full (pp. 677–694: A target variable and class labels; B training data — 1 labeling examples, 2 data collection; C feature selection; D proxies; E masking); Part II opening and II.A opening (pp. 694–696: two theories, formal disparate treatment, redundant encoding argument, McDonnell-Douglas outline); II.B opening (pp. 701–702: elements of a disparate impact claim, four-fifths rule as presumption, business necessity introduction); III.A.4 "Proxies" (pp. 720–722) and the end of III.A (p. 722). NOT read: rest of II.A (masking liability), most of II.B (business-necessity case law history pp. 702–712), II.C, III.A.1–3, III.B, conclusion. Footnotes read only where on the pages above. |
| `ecfr-29-cfr-1607-uniform-guidelines-scoped-019` (new) | 29 CFR Part 1607, Uniform Guidelines on Employee Selection Procedures (1978), eCFR point-in-time XML for 2026-09-01 (ecfr.gov versioner API, full Part 1607). Read: authority/source notes (43 FR 38295, Aug. 25, 1978); §1607.1 (purpose); §1607.2 opening; §1607.3 (A: adverse impact is discriminatory unless validated or §6 met; B: alternatives with lesser adverse impact); §1607.4 in full (A records, B groups, C bottom line, D four-fifths rule, E posture; amended 46 FR 63268, Dec. 31, 1981); §1607.11 (disparate treatment); §1607.16 definitions B (adverse impact), R (selection rate), V (unfairness). NOT read: §§1607.5–10, 12–15, 17–18 beyond headings. |
| `feldman-disparate-impact-2015-scoped-019` (new) | Michael Feldman, Sorelle A. Friedler, John Moeller, Carlos Scheidegger, Suresh Venkatasubramanian, "Certifying and removing disparate impact", arXiv:1412.3756v3 (16 Jul 2015). pdftotext. Read: abstract; §1 incl. Definition 1.1 and footnote 1; §1.1; §2; §3 (Table 1, Defs 3.1–3.3, LR+, DI); §4 intro, trust model, §4.1 Defs 4.1–4.3 and Theorem 4.1 statement (proof skimmed); §5 opening (rank-preserving repair to the "median" distribution, Lemma 5.1, Theorem 5.1 statement), §5.1 opening; §6 opening (datasets: Ricci 118 test takers, German credit 1000, Adult 48,842; preprocessing incl. removing protected attributes), §6.1 certification; §7 first paragraph. NOT read: §4.2 SVM details, §5.1.1–5.2 details, §6.2–6.3 numbers, figures, appendix. Venue not checked (not claimed). |
| `datta-adfisher-2015-scoped-019` (new; also used by `ai-privacy`) | Amit Datta, Michael Carl Tschantz, Anupam Datta, "Automated Experiments on Ad Privacy Settings: A Tale of Opacity, Choice, and Discrimination", arXiv:1408.6491v2 (17 Mar 2015); extended version of a PETS (Proceedings on Privacy Enhancing Technologies) article per its first-page footnote. pdftotext. Read: abstract; §1 in full; §4.3 end, §4.4, §4.5; §5 explanations paragraph; §6 opening, Table 2, §6.1 incl. Tables 3–5 and the gender-and-jobs text; §6.2 opening, Table 6 and the substance-abuse paragraphs with the first rows of Table 7; §7 Discussion and Conclusion in full. NOT read: §2, §3 formal properties, §5 design details, the disability paragraphs of §6.2, §6.3–6.4 text, appendices. |

**Not read / not cited:** Obermeyer et al. 2019 (Science) — the clinical-prediction researcher in this batch recorded that no ordinary open copy was readable; not retried, not cited. Sweeney 2013 (ad delivery) and the St George's Hospital case are mentioned only as Barocas & Selbst report them. Griggs v. Duke Power and other cases are mentioned only as Barocas & Selbst or Feldman et al. describe them. Nothing after 2026-09-04.

## Key claims

1. Barocas & Selbst argue that data mining can reproduce existing discrimination, inherit prior decision makers' prejudice, or reflect widespread social bias, and that this discrimination is usually unintentional — an emergent property of the algorithm's use rather than a programmer's choice. [bs abstract; pp. 673–674]
2. Because it is unintentional, they argue, honest attempts to certify that the people involved held no prejudice may wrongly lend the decisions an air of impartiality. [bs p. 674]
3. They list five mechanisms along the data-mining process: defining the target variable and class labels; training data (labeling examples; data collection); feature selection; proxies; and masking. [bs Part I, p. 677 and headings]
4. Target variable: "good employee" or "creditworthy" is not given but defined by the analyst; they give the example that hiring on predicted tenure is more likely to have a disparate impact than hiring on productivity if turnover is systematically higher in some protected class. [bs I.A, pp. 678–680]
5. Labeling: when prior prejudiced decisions serve as ground-truth examples, data mining infers rules with the same prejudice, and standard validation will not reveal it because evaluation data come from the same labels. They report the 1980s St George's Hospital admissions program, which reproduced earlier bias against racial minorities and women (as reported in the BMJ, 1988). [bs I.B.1, pp. 681–682, fn. 37–40]
6. Data collection: records may be less accurate or less complete for some groups, and groups may be under- or over-represented; they give Street Bump (pothole reports via smartphones) and over-scrutiny of some employees as examples. [bs I.B.2, pp. 684–687]
7. Feature selection: coarse features (e.g. college reputation, neighborhood as in redlining) can give systematically less accurate decisions for groups whose relevant variation the features miss. [bs I.C, pp. 688–690]
8. Proxies: even with proscribed criteria removed, unbiased data and granular features, criteria genuinely relevant to the decision may correlate with class membership; researchers call these "redundant encodings". [bs I.D, pp. 691–692]
9. Masking: every unintentional mechanism can also be used deliberately, and data mining can help find proxies that conceal intentional discrimination; but they judge unintentional discrimination the more pressing concern. [bs I.E, pp. 692–693]
10. As Barocas & Selbst describe Title VII (2016): disparate treatment covers formal classification by protected class and intentional discrimination; disparate impact covers facially neutral practices with disproportionately adverse impact, and asks in turn whether there is a disparate impact, a business justification, and a less discriminatory alternative. [bs Part II intro, p. 694]
11. They argue that with a rich enough feature set, the protected attribute is relevant to the outcome only to the extent it is already redundantly encoded, so including or excluding it as an input changes little. [bs II.A, p. 695]
12. They describe the four-fifths rule as an EEOC-created presumption of adverse impact and note the Guidelines say smaller differences can be adverse impact and larger ones may not be: "truly just a guideline". [bs II.B, pp. 701–702]
13. Uniform Guidelines §1607.4(D): a selection rate for any race, sex or ethnic group below four-fifths (80 percent) of the rate for the group with the highest rate will generally be regarded by the Federal enforcement agencies as evidence of adverse impact; a rate above four-fifths generally will not. [ecfr §1607.4(D)]
14. The same paragraph adds that smaller differences may still constitute adverse impact if statistically and practically significant, and greater differences may not where they rest on small numbers and are not statistically significant. [ecfr §1607.4(D)]
15. §1607.16(R) defines selection rate as the proportion of applicants or candidates hired, promoted or otherwise selected; §1607.16(B) defines adverse impact as a substantially different selection rate that works to a group's disadvantage. [ecfr §1607.16]
16. §1607.3(A): a procedure with adverse impact is considered discriminatory under the Guidelines unless validated per the Guidelines (or §6 applies); §1607.3(B): among substantially equally valid procedures, users should use the one with lesser adverse impact. [ecfr §1607.3]
17. §1607.4(A) asks users to keep records showing the impact of selection procedures by race, sex and ethnic group; §1607.4(C) sets a "bottom line" approach to evaluating the total process first. [ecfr §1607.4(A),(C)]
18. Feldman et al. formalize the 80% rule for a dataset as Pr(C=YES|X=0)/Pr(C=YES|X=1) ≤ 0.8, noting the definition uses the given data and ignores statistical significance. [feldman Def. 1.1, fn. 1]
19. Feldman et al. propose testing for possible disparate impact by how well the protected attribute can be predicted from the other attributes, measured by the balanced error rate (BER); Theorem 4.1 links predictability (BER ≤ 1/2 − β/8) to the possibility of disparate impact. [feldman abstract; §4.1, Def. 4.1, Thm 4.1]
20. Their trust model notes that, functionally, it does not matter whether a decision maker uses X explicitly or proxy attributes with the same effect, which they call the core message of Griggs. [feldman §4 trust model]
21. Feldman et al. repair data by moving each attribute's within-group distribution toward a common "median" distribution while preserving within-group rank; partial repair trades fairness for utility. [feldman §5, §5.1]
22. Barocas & Selbst report computer scientists' finding that removing all correlated attributes removes discrimination but costs accuracy, and argue the relevant attributes are themselves shaped by group membership; removing them may conflict with accuracy. [bs III.A.4, pp. 721–722]
23. Datta et al. built AdFisher, a tool that runs randomized controlled experiments with simulated browser agents, trains a classifier to tell the groups apart from the ads they received, and tests its held-out accuracy with a permutation test. [datta §1; §4.3]
24. In May 2014, agents whose Ad Settings gender was set to male (after visiting employment sites) were shown ads for a career-coaching service for "$200k+" executive jobs 1852 times versus 318 times for agents set to female; the classifier reached 93% test accuracy (100 blocks of 10 agents; adjusted p < 0.00005). [datta §6.1, Table 3, Table 4]
25. The effect was fragile: in July 2014 the same setup gave no significant difference, and these ads fell from 2170 to 48 appearances (all 48 to males); the Guardian and other variants were not significant. [datta §6.1, Table 3, Table 5]
26. Datta et al. state they cannot determine whether Google, the advertiser or their interaction caused the difference, do not claim any law or policy was broken, and note Google's policies allow gender-based ads. [datta abstract; §7]
27. Datta et al. note limits: their method does not claim power (it may miss effects) and results are not claimed to generalize to all users. [datta §4.5; §1]

## Equations

$$\mathrm{SR}_g=\frac{\text{number selected in group } g}{\text{number of applicants in group } g},\qquad \mathrm{IR}_g=\frac{\mathrm{SR}_g}{\max_h \mathrm{SR}_h}$$

SR = selection rate (§1607.16(R)); IR = impact ratio (our name). The Guidelines' four-fifths rule compares IR with 0.8.

$$\mathrm{BER}(f)=\tfrac12\Big(\Pr[f(Y)=0\mid X=1]+\Pr[f(Y)=1\mid X=0]\Big)$$

Feldman et al.'s balanced error rate for a predictor f of the protected attribute X from the other attributes Y. 0.5 = no better than chance; low BER = the inputs encode the group.

## Worked example (example.py; numbers from example.stdout.txt)

Synthetic hiring screen, 20,000 applicants (10,000 train, 10,000 test), 40% in group 1. True skill has the same distribution in both groups. A "zone" feature (neighborhood stand-in) is 1 for 75% of group 1 and 20% of group 0; 12 "club" features are each 1 with probability 0.40 in group 1 and 0.25 in group 0. Historical labels (past hires) depend on skill minus 0.9 for group 1 plus noise — biased labels in Barocas & Selbst's sense. Logistic regression trained on past hires; top 30% selected. Seed 7, fixed before the first run.

| model | SR g0 | SR g1 | ratio | 4/5? | AUC vs past hires | AUC vs top-30% skill |
|---|---|---|---|---|---|---|
| A: group, skill, zone, clubs | 0.411 | 0.133 | 0.324 | below | 0.890 | 0.948 |
| B: drop group | 0.350 | 0.224 | 0.641 | below | 0.872 | 0.976 |
| C: drop group and zone | 0.330 | 0.254 | 0.769 | below | 0.866 | 0.983 |
| D: skill only | 0.297 | 0.305 | 0.973 | ok | 0.859 | 1.000 |

Audit (predict group from inputs; threshold at the training share of group 1): zone + clubs BER 0.195 (AUC 0.882); clubs only BER 0.296 (AUC 0.780); skill only BER 0.498 (AUC 0.504).

Small numbers: 3 of 10 selected in group 1 and 6 of 15 in group 0 gives ratio 0.750 (below 0.8) but one-sided Fisher exact p = 0.470.

Reading: dropping the group raises the ratio from 0.324 to 0.641; dropping the zone too gives 0.769, still below 0.8, because the twelve weak club features jointly encode the group (BER 0.296). Only the skill-only model passes, and it agrees least with the biased past labels (0.859) while ranking true skill best. The toy has a known "true skill"; real audits do not.

## Exercises (with answers)

1. (Understanding) Why can removing the protected attribute leave the disparity? — Other inputs correlate with it (redundant encodings, Barocas & Selbst I.D); the model learns the group's effect on biased labels through them. Toy: ratio 0.324 → 0.641 after dropping the group.
2. (Hand calculation) 120 of 400 men and 45 of 250 women selected. SRs 0.30 and 0.18; IR = 0.18/0.30 = 0.60 < 0.8, so under §1607.4(D) this would generally be regarded as evidence of adverse impact; the rule is a guideline and statistical significance and context matter.
3. (Boundary) 3/10 vs 6/15: ratio 0.75 but Fisher p = 0.470 — the Guidelines say greater differences may not be adverse impact where based on small numbers and not significant; conversely, a ratio above 0.8 on huge samples can still be adverse impact if significant in statistical and practical terms.
4. (Evidence judgment) Datta et al. found 1852 vs 318 impressions. What can and cannot be concluded? — A statistically significant difference caused by the gender setting in that May 2014 experiment; not who caused it, not a legal violation, not generalization (July run not significant).
5. (Transfer / method choice) You audit a vendor's screening model without access to the code. Options: compute selection rates per group on outcomes (needs group data, §1607.4(A) records); test whether group is predictable from the inputs (Feldman BER); run paired or randomized inputs differing only in group-correlated features (Datta-style). Combine; none proves intent or legality.

## Chinese terminology

| English | Chinese |
|---|---|
| algorithmic discrimination | 算法歧视 |
| disparate treatment | 差别对待 |
| disparate impact | 差别影响 |
| adverse impact | 不利影响 |
| protected attribute / class | 受保护属性 / 受保护群体 |
| proxy (variable) | 代理变量 |
| proxy discrimination | 代理歧视 |
| redundant encoding | 冗余编码 |
| masking | 掩饰 |
| target variable | 目标变量 |
| class label | 类别标签 |
| feature selection | 特征选择 |
| selection rate | 选择率 |
| impact ratio | 影响比 |
| four-fifths rule | 五分之四规则（80%规则） |
| business necessity | 业务必要性 |
| less discriminatory alternative | 歧视更少的替代做法 |
| balanced error rate | 平衡错误率 |
| permutation test | 置换检验 |
| audit | 审计 |
| redlining | 红线划区 |

## Pitfalls for the writer

- Do not state current US (or any) law. Say "the 1978 Uniform Guidelines, as published in the eCFR on 2026-09-01, say…" and "Barocas and Selbst (2016) describe…".
- The four-fifths rule is a rule of thumb used by Federal enforcement agencies in the Guidelines, not a legal definition of discrimination; quote its own caveats.
- Datta et al.: do not say Google discriminated or broke law; the authors say they cannot assign responsibility. Keep numbers exact (1852/318; 93%; adjusted p < 0.00005; May 2014; July 2014 2170 → 48).
- Do not cite Obermeyer. Do not describe COMPAS (sibling `fairness-tradeoffs`).
- Feldman et al.'s certification guarantee is about their BER threshold on the given dataset, not a legal certification.
- The toy's "true skill" is a device; real audits lack ground truth, as Barocas & Selbst stress.

## Checker corrections (2026-12-04)

- Claim 1: Barocas & Selbst's abstract says the discrimination is "almost always" unintentional, not merely "usually"; the article now says almost always.
- Claim 3 and the mechanisms list: Part I names five mechanisms, (A) target variable and class labels, (B) training data with two sub-parts (1 labeling examples, 2 data collection), (C) feature selection, (D) proxies and (E) masking. Masking is the fifth mechanism, not a sixth concern; the article and guide objective now follow this grouping.
- Claim 16: §1607.3(A) has two exceptions, validation in accordance with the Guidelines or satisfying section 6 (procedures that have not been validated); the article now gives both.
- Claim 22: Barocas & Selbst call the resulting choices "difficult and legally contestable trade-offs" (p. 722); the article no longer calls them a value judgment rather than a technical one.
- The Datta et al. text gives 1852 vs 318 for the two $200k+ coaching ads together (Table 4: 1816 + 36 and 311 + 7); the article uses the text totals.
- The eCFR link now points to the point-in-time URL for 2026-09-01 instead of the current text.
