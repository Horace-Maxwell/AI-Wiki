# clinical-prediction — fact sheet (batch 019)

## Scope

**This article answers:** what clinical prediction models are (tools that combine several patient characteristics into an estimated risk that a condition is present now — diagnostic — or that an event will happen later — prognostic), including risk scores and early-warning systems that run on electronic health records; how development, internal validation and external validation differ; why discrimination (AUROC) and calibration are separate properties and why calibration often breaks at a new hospital; how to recalibrate; how decision curve analysis and net benefit judge whether using a model beats treating everyone or no one; what the TRIPOD reporting statement asks for; what an independent external validation of a widely used proprietary sepsis model found (Wong et al. 2021); how dataset shift breaks deployed models (Finlayson et al. 2021); and why the outcome label itself (how "sepsis" is defined and timed) changes measured performance. A synthetic example develops a logistic model at one hospital and validates it at another.

**Neighbouring topics (catalogue IDs):**
- Published, link: `logistic-regression`, `roc-auc`, `calibration-metrics`, `uncertainty-calibration`, `confusion-matrix`, `precision-recall`, `imbalanced-learning`, `cost-sensitive-learning`, `data-leakage`, `train-test-splits`, `cross-validation`, `survival-analysis` (time-to-event models; not repeated), `data-drift`, `concept-drift`, `ml-monitoring`, `canary-shadow` (silent deployment), `out-of-distribution`, `evaluation-reporting`, `dataset-documentation`, `tabular-prediction`.
- Batch-019 siblings, unpublished, inline code only: `medical-imaging` (written in this pair), `human-ai-teaming`, `fairness-definitions`, `dataset-bias`, `algorithmic-discrimination`, `ai-privacy`, `application-failure-analysis`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `collins-tripod-2015-scoped-019` (new) | G. S. Collins, J. B. Reitsma, D. G. Altman, K. G. M. Moons, "Transparent Reporting of a multivariable prediction model for Individual Prognosis Or Diagnosis (TRIPOD): the TRIPOD statement", BMC Medicine 13:1 (2015), PMC4284921 (one of the simultaneous publications; the editors' note lists Annals of Internal Medicine, BMJ and others). Read the PMC HTML in full: abstract, editors' note, background (incl. Figure 1–3 captions), prediction model studies, reporting, development of the statement, TRIPOD components and Table 1 (all 22 items), explanation-and-elaboration paragraph, discussion. The separate explanation-and-elaboration document was not read; the 2024 TRIPOD+AI update was not read and is not described. |
| `vickers-elkin-decision-curve-2006-scoped-019` (new) | A. J. Vickers, E. B. Elkin, "Decision curve analysis: a novel method for evaluating prediction models", Medical Decision Making 26(6):565–574 (2006), author manuscript PMC2577036. Read the PMC HTML in full: abstract, introduction, introductory theory (Eq. 1), principal example and Table 1, decision curve steps, test-harm variant, extensions and Table 2, comparison of models (Fig. 3 caption), prognosis example (Fig. 4 caption), theoretical distributions (Figs. 5–6 captions), discussion. Figures seen only through captions. |
| `van-calster-calibration-2019-scoped-019` (new) | B. Van Calster, D. J. McLernon, M. van Smeden, L. Wynants, E. W. Steyerberg, on behalf of the STRATOS topic group, "Calibration: the Achilles heel of predictive analytics", BMC Medicine 17:230 (2019), PMC6912996. Read the PMC HTML in full: abstract, background, main text (discrimination vs reliability, how miscalibration misleads incl. QRISK2 vs NICE Framingham, causes, four levels of calibration, Hosmer–Lemeshow, prevention and updating, coronary artery disease case study), conclusions and Table 1. Additional file 1 not opened. |
| `wong-epic-sepsis-2021-scoped-019` (new) | A. Wong, E. Otles, J. P. Donnelly, A. Krumm, J. McCullough, O. DeTroyer-Cooley, J. Pestrue, M. Phillips, J. Konye, C. Penoza, M. Ghous, K. Singh, "External Validation of a Widely Implemented Proprietary Sepsis Prediction Model in Hospitalized Patients", JAMA Internal Medicine 181(8) (2021; the PMC record lists 181(8):1–6 and an online date of 21 June 2021; final page numbers not checked), PMC8218233. Read the PMC HTML in full: key points, abstract, introduction, methods (cohort, model, sepsis definition, validation, threshold, benefit and alert fatigue, sensitivity analysis), results incl. Tables 1–2 and Figure 1–2 captions, discussion, limitations, conclusions. The supplement (eMethods, calibration eFigures) was not opened. |
| `finlayson-dataset-shift-2021-scoped-019` (new) | S. G. Finlayson, A. Subbaswamy, K. Singh, J. Bowers, A. Kupke, J. Zittrain, I. S. Kohane, S. Saria, "The Clinician and Dataset Shift in Artificial Intelligence", letter, New England Journal of Medicine 385(3):283–286 (2021), DOI 10.1056/NEJMc2104626. Read the HHS author manuscript PMC8665481 (full-text XML from NCBI E-utilities): the whole letter and Table 1 with its footnote. The supplementary Table S1 was not read. |

**Not read (not cited):** Obermeyer et al. 2019, Science (cost as a proxy label). The publisher copy is paywalled; the eScholarship copy listed by OpenAlex returned an empty HTTP 202 response to an ordinary fetch, so the paper is not cited. The article mentions label-proxy problems only through the sepsis-definition and coding examples in the sources read, and points to the siblings `dataset-bias` and `algorithmic-discrimination`.

## Key claims

1. Prediction models estimate the probability that a disease is present (diagnostic) or that an event will occur within a period (prognostic); they combine multiple predictors with weights and are also called prognostic models, risk scores or prediction rules. Examples named: Framingham Risk Score, Ottawa Ankle Rules, EuroScore, Nottingham Prognostic Index, SAPS. [collins Background]
2. Logistic regression is most often used for short-term outcomes and Cox regression for long-term outcomes. [collins "Prediction model studies"]
3. Performance measured on the development data (apparent performance) tends to be optimistic because of overfitting and predictor selection; new models should always include internal validation, such as bootstrapping or cross-validation; shrinkage or penalization can address overfitting. [collins "Prediction model studies"]
4. External validation applies the original model to new participants and compares predictions with observed outcomes; it may be temporal, geographic, in a different setting (e.g., secondary to primary care) or in other participant types; a poorly performing model can be updated. [collins "Prediction model studies"]
5. TRIPOD is a 22-item checklist for reporting studies that develop, validate or update a multivariable prediction model, diagnostic or prognostic; it was built from 129 candidate items reduced to 76, a web survey and a 3-day meeting in Oxford in June 2011. [collins Abstract, "Developing the TRIPOD statement", "TRIPOD components"]
6. TRIPOD items include: define the predicted outcome and how and when it was assessed (6a); describe missing-data handling (9); for validation, describe differences from the development data in setting, eligibility, outcome and predictors (12); present the full model with all coefficients and intercept (15a); describe any recalibration (10e, 17). [collins Table 1]
7. TRIPOD is a reporting guideline, not a quality-assessment tool, and does not prescribe how to develop or validate a model; it does not cover impact studies of using a model. [collins Table 1 note, "Reporting guidelines…", Discussion]
8. Reviews cited by TRIPOD found generally poor reporting and common methodological deficiencies (small data sets, poor handling of missing data, lack of validation); few published models are widely used. [collins "Reporting of multivariable prediction model studies"]
9. Discrimination means higher risk estimates for patients with the event; calibration means agreement between estimated and observed risk; estimated risks can be unreliable even with good discrimination. [vancalster Background, Main text]
10. Calibration has four increasingly strict levels: mean (calibration-in-the-large), weak (calibration intercept target 0 and slope target 1), moderate (calibration curve), strong (utopic). A slope below 1 means risks too extreme; a negative intercept means overestimation. [vancalster "How to assess calibration?"]
11. A precise calibration curve needs a large sample; a minimum of 200 patients with and 200 without the event has been suggested. Van Calster et al. recommend against the Hosmer–Lemeshow test. [vancalster "How to assess calibration?"]
12. Calibration can fail because incidence and patient mix vary between centres and over time (a model from a high-incidence setting may overestimate elsewhere) and because of overfitting and measurement error. [vancalster "Why may an algorithm…"]
13. In an external validation in 2 million UK patients, QRISK2-2011 (AUC 0.771, well calibrated) and NICE Framingham (AUC 0.776, overestimating) differed: at a 20% threshold they would select 110 vs 206 per 1000 men aged 35–74. [vancalster "How can inaccurate risk predictions be misleading?"]
14. At internal validation calibration-in-the-large is irrelevant, but at external validation it matters; updating can start by changing the intercept, and full refitting needs a large validation sample. Case study: a coronary artery disease model (developed on 5677 patients, 31% with disease) validated on 4888 patients in Innsbruck (44%) had AUC 0.69, calibration intercept −1.04 and slope 0.63. [vancalster "How to prevent…", case study]
15. Accuracy metrics such as AUC do not include the consequences of decisions, so they cannot say whether a model is worth using. [vickers Introduction]
16. The threshold probability $p_t$ at which a patient would opt for treatment encodes how they weigh a false positive against a false negative: the odds $p_t/(1-p_t)$ equal harm(FP)/harm(FN). [vickers "Introductory theory", Eq. 1]
17. Net benefit = TP/n − FP/n × $p_t/(1-p_t)$; treat-none has net benefit 0; treat-all uses all patients as positive; plotting net benefit against $p_t$ gives the decision curve. Worked numbers: at $p_t$ = 10%, 65 TP, 225 FP, n = 902 → 0.0443; treat-all → −0.0039. [vickers "Application", Table 1]
18. A model with higher AUC can give equal or worse net benefit; e.g., an expanded model with AUC 0.82 vs 0.80 made no practical difference, and a simple rule with AUC 0.72 was worse than treat-all at some low thresholds. Vickers and Elkin do not propose decision curves as a replacement for accuracy measures. [vickers "Extensions", Discussion]
19. The Epic Sepsis Model (ESM) is a penalized logistic regression in Epic's electronic health record, used at hundreds of US hospitals, developed on 405,000 encounters across 3 health systems (2013–2015). [wong Introduction]
20. Wong et al. externally validated it at Michigan Medicine: 27,697 patients, 38,455 hospitalizations (Dec 2018 – Oct 2019), sepsis in 2552 (7%); scores computed every 15 minutes. [wong Abstract, Methods]
21. Hospitalization-level AUC was 0.63 (95% CI 0.62–0.64); at the score threshold of 6 or higher: sensitivity 33%, specificity 83%, PPV 12%, NPV 95%; calibration was poor. [wong Results, Table 2]
22. The ESM flagged 18% of hospitalizations (6971/38,455), missed 1709 sepsis cases (67%), and caught 183 (7%) that clinicians had not treated with timely antibiotics; clinicians would need to evaluate 8 patients per true case (109 if re-evaluating every alert for 4-hour horizons). [wong Abstract, Results]
23. Epic's own reported AUCs were 0.76–0.83; time-horizon AUCs of 0.72–0.76 are misleading because they treat predictions as independent; including scores up to 3 hours after sepsis onset raised AUC to 0.80. Wong et al. attribute the gap mainly to how sepsis timing is handled. [wong Discussion, Results "Sensitivity Analysis"]
24. Wong et al.'s limits: one academic centre; a composite sepsis definition, and sepsis definitions are debated. [wong Limitations]
25. Dataset shift is underperformance caused by a mismatch between development and deployment data. Michigan deactivated the Epic sepsis-alerting model in April 2020 because of spurious alerts tied to demographic changes during the COVID-19 pandemic. [finlayson letter]
26. Finlayson et al. group causes into changes in technology (new devices, IT terminology such as ICD-9 to ICD-10, EHR updates), population and setting (new demographics, new settings, new treatments, incidence, seasonality, unexpected events), and behaviour (reimbursement incentives raising documented sepsis, patient behaviour, practice, nomenclature, automation bias). Mitigations include monitoring calibration, local "silent" validation before showing outputs, recalibration and retraining. [finlayson Table 1]
27. Statins are given as an example of a new treatment that miscalibrates cardiovascular models; a new standard of care changes the outcome the model learned. [finlayson Table 1]

## Equations

Logistic risk model (development):

$$\hat p(x)=\frac{1}{1+e^{-(\beta_0+\beta^\top x)}}$$

Calibration intercept $a$ and slope $b$ on validation data (logistic recalibration):

$$\operatorname{logit} \Pr(y=1\mid x)=a+b\,\operatorname{logit}\hat p(x)$$

Intercept is fitted with $b$ fixed at 1 (calibration-in-the-large); slope is fitted with both free. Targets: $a=0$, $b=1$. Recalibration replaces $\hat p$ with $\operatorname{logit}^{-1}(a+b\operatorname{logit}\hat p)$. (Van Calster defines intercept and slope targets; the fitting recipe is the standard one used in the example.)

Net benefit at threshold $p_t$ (Vickers & Elkin):

$$\mathrm{NB}(p_t)=\frac{\mathrm{TP}}{n}-\frac{\mathrm{FP}}{n}\cdot\frac{p_t}{1-p_t}$$

Treat-all: $\mathrm{NB}=\pi-(1-\pi)\,p_t/(1-p_t)$ with prevalence $\pi$; treat-none: 0.

## Worked example (example.py; synthetic, seed 7, < 1 s)

Two standardised predictors ("age", "lab"). Development hospital: age ~ N(0,1), true logit = −2.2 + 1.0·age + 0.8·lab; 4000 development patients and a 4000-patient internal holdout from the same hospital. External hospital: age ~ N(0.8,1) (older), true logit = −3.4 + 0.7·age + 0.8·lab (lower baseline risk, weaker age effect); 6000 patients. Logistic model fitted by Newton–Raphson. External data split in half: recalibrate on the first half, evaluate on the second. The seed was not tuned; the internal holdout was enlarged from 2000 to 4000 once to reduce noise, before any article text was written.

Printed output (quote exactly):
- Fitted model: logit(risk) = **−2.15 + 0.94·age + 0.75·lab**.
- Development (apparent): AUROC **0.782**, mean risk **0.148**, observed **0.148**, intercept **+0.00**, slope **1.00**.
- Internal holdout: AUROC **0.800**, mean risk **0.152**, observed **0.151**, intercept **−0.00**, slope **1.11**.
- External: AUROC **0.763**, mean risk **0.248**, observed **0.084**, intercept **−1.52**, slope **0.89**.
- Recalibration: new logit = **−1.52 + 0.88 × old logit**.
- Second half: original AUROC **0.770**, mean risk **0.248**, observed **0.079**, intercept **−1.58**, slope **0.91**; recalibrated AUROC **0.770**, mean risk **0.088**, intercept **−0.12**, slope **1.03**.
- Alert at risk ≥ 0.20: original flags **0.492** of patients, sensitivity **0.840**, PPV **0.136**, **7.4** evaluated per true case; recalibrated flags **0.094**, sensitivity **0.319**, PPV **0.270**, **3.7** per case.
- Decision curve (second half): thresholds 0.02/0.05/0.10/0.15/0.20/0.30 — treat-all 0.0605/0.0309/−0.0230/−0.0831/−0.1508/−0.3152; original 0.0610/0.0360/0.0004/−0.0237/−0.0397/−0.0591; recalibrated 0.0623/0.0435/0.0246/0.0159/0.0082/0.0030; treat-none 0.

Reading: with two predictors and 4000 patients there is almost no overfitting, so apparent and holdout differ only by noise (holdout happens to be higher). At the new hospital the ranking mostly survives (AUROC 0.763) but the model triples the risk (0.248 predicted vs 0.084 observed). Recalibration fixes the level without changing AUROC (a monotone transform). The miscalibrated model's net benefit falls below treat-none from threshold 0.15 up; the recalibrated model stays above both default strategies at every printed threshold.

## Exercises (with answers)

1. (Understanding) Why can recalibration change net benefit but not AUROC? — Recalibration with $b>0$ is a strictly increasing transform of the score, so the ranking (and AUROC) is unchanged; but which patients cross a fixed risk threshold changes, so TP and FP at that threshold, and net benefit, change. Toy: AUROC 0.770 both; NB at 0.20 from −0.0397 to 0.0082.
2. (Hand calculation, from Vickers & Elkin Table 1) At $p_t$ = 0.10, a model gives 65 TP and 225 FP among 902 patients, of whom 87 have the condition. Net benefit of model and treat-all? — Model: 65/902 − 225/902 × 0.1/0.9 = 0.0721 − 0.0277 = 0.0443. Treat-all: 87/902 − 815/902 × 0.1/0.9 = 0.0965 − 0.1004 = −0.0039. The model beats both defaults at this threshold.
3. (Boundary/counterexample) "AUROC at the new hospital is almost unchanged, so the model transfers." — Not for decisions based on risk. Toy: AUROC 0.763 but predicted mean 0.248 vs observed 0.084; at a 0.20 alert threshold it flags 49% of patients. Van Calster's QRISK2 vs Framingham example: similar AUC (0.771 vs 0.776) but 110 vs 206 per 1000 selected.
4. (Evidence judgment) A vendor reports AUC 0.80 for a sepsis alert; a hospital's independent study finds 0.63. Name two reasons the numbers can differ. — Outcome definition and timing: Wong et al. found that counting scores made after sepsis onset raised AUC to 0.80, and time-horizon AUCs treat predictions as independent; and case mix/dataset shift between sites (one academic centre; definitions debated). Also different evaluation units (hospitalization vs time windows).
5. (Transfer/method choice) Your hospital wants to adopt an externally developed deterioration score. Plan the evaluation. — Run it silently first on local data (Finlayson); check discrimination, calibration intercept/slope and curve (Van Calster; ≥200 events and non-events for a curve), and a decision curve over the plausible threshold range (Vickers); estimate alert burden (flag rate, PPV, number to evaluate, as Wong did); recalibrate if needed, report per TRIPOD (items 10e, 12, 17); monitor for dataset shift after go-live.

## Chinese terminology

| English | Chinese |
|---|---|
| clinical prediction model | 临床预测模型 |
| risk score | 风险评分 |
| early-warning system | 早期预警系统 |
| electronic health record (EHR) | 电子健康记录（EHR） |
| diagnostic / prognostic | 诊断性 / 预后性 |
| predictor / outcome | 预测因子 / 结局 |
| development / internal / external validation | 开发 / 内部验证 / 外部验证 |
| apparent performance, optimism | 表观性能、乐观偏差 |
| discrimination | 区分度 |
| calibration, calibration-in-the-large | 校准、总体校准 |
| calibration intercept / slope | 校准截距 / 校准斜率 |
| calibration curve | 校准曲线 |
| recalibration, model updating | 重新校准、模型更新 |
| case mix | 病例构成 |
| incidence / prevalence | 发病率 / 患病率 |
| threshold probability | 阈值概率 |
| net benefit | 净获益 |
| decision curve analysis | 决策曲线分析 |
| treat all / treat none | 全部治疗 / 全不治疗 |
| sepsis | 脓毒症 |
| alert fatigue | 告警疲劳 |
| positive predictive value | 阳性预测值 |
| number needed to evaluate | 需评估人数 |
| dataset shift | 数据集偏移 |
| silent deployment | 静默运行 |
| reporting guideline | 报告规范 |

## Pitfalls for the writer

- Report Wong exactly: AUC 0.63 (0.62–0.64) at hospitalization level; 33%/83%/12%/95% at threshold ≥6; 18% flagged; 67% missed; 7% caught early without timely antibiotics; 8 per true case. Do not generalise beyond Michigan Medicine 2018–2019, and do not describe the current version of Epic's product; nothing here says anything about later versions.
- Epic's 0.76–0.83 figures come from internal documentation as reported by Wong et al.; attribute.
- Finlayson's deactivation example is from April 2020 at Michigan; attribute to the letter.
- Van Calster's 200/200 sample suggestion is "has been suggested", with further research needed.
- Do not cite Obermeyer (not read). Do not give treatment advice; thresholds in the toy are illustrative.
- TRIPOD 2015 only; do not describe TRIPOD+AI.

## Additional claims used in the article (added while writing)

28. Early detection and appropriate treatment of sepsis have been associated with a significant mortality benefit in hospitalized patients. [wong Introduction]
29. Wong et al. use the term "alert fatigue" for the burden of evaluating many alerts. [wong Abstract, Results]
30. The development of TRIPOD was motivated by reviews showing poor reporting; few published models are widely used in practice. [collins "Reporting of multivariable prediction model studies"]
31. Van Calster et al. say continued local monitoring will become more vital with the growing popularity of flexible algorithms. [vancalster Conclusions]

## Checker corrections (2026-12-04, independent AI check)

- Claim 23: Wong et al. say the large AUC difference is "likely due to" their handling of sepsis timing (they excluded scores calculated after onset); they do not quantify how much of the gap it explains. The article now says "likely due to", not "mainly".
- Wong et al. citation: print pages are JAMA Intern Med 181(8):1065–1070 (Crossref record for the DOI). The article was corrected on 2 August 2021 (JAMA Intern Med 181(8):1144, PMC8329740): the hospitalization-level number needed to evaluate is 8, not 15. The PMC text and the article use the corrected value 8.
- Claim 22: the 7% (183) is a share of the 2552 sepsis hospitalizations, not of flagged patients; the Chinese text had implied the latter and was fixed.
- The draft's uncited sentence that proxy labels encode existing inequities rested on no source read for this topic (Obermeyer et al. was not read) and was replaced by Finlayson et al.'s Table 1 example that models may underperform for groups underrepresented in development data.
- The draft said risk scores such as Framingham "long predate machine learning"; TRIPOD does not say this, and the claim is doubtful. Replaced with TRIPOD's own statement that these are well-known prediction models.
