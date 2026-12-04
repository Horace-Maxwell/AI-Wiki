# materials-discovery — fact sheet (batch 019)

## Scope

**This article answers:** how machine learning helps find new inorganic crystalline materials: training data computed with density functional theory (DFT) in public databases; property prediction from crystal structure with graph networks (CGCNN); why a small error in formation energy does not mean correct stability, which is judged against the convex hull of competing phases; active learning and Bayesian optimization for choosing the next calculation or experiment; the GNoME large-scale discovery claim and the critiques of what counts as a new, stable material; and the gap between predicted stability and synthesis (A-Lab and its critique and correction). A synthetic example shows a formation-energy model with small error but poor stability calls, and a Gaussian-process active-learning loop compared with random and greedy choice.

**Neighbouring topics (catalogue IDs):**
- Published, link: `graph-neural-networks`, `message-passing`, `equivariant-networks`, `gaussian-processes`, `bayesian-optimization`, `active-learning`, `exploration-exploitation`, `deep-ensembles`, `uncertainty-calibration`, `out-of-distribution`, `data-leakage`, `regression-metrics`, `benchmark-design`, `scaling-laws`.
- Batch-019 siblings, inline code only: `drug-discovery`, `protein-structure`, `scientific-discovery`, `climate-ai`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `xie-cgcnn-2018-scoped-019` (new) | T. Xie, J. C. Grossman, "Crystal Graph Convolutional Neural Networks for Accurate and Interpretable Prediction of Material Properties", arXiv:1710.10324v2 (5 Mar 2018); arXiv journal reference Phys. Rev. Lett. 120, 145301 (2018). pdftotext. Read: whole main text (pp. 1–5: crystal graph, Eqs. 1–5, Fig. 2, Table I, perovskite site energies), and the supplement's first sections (crystal graph generation, one-hot features, NaCl/KCl example). Not read: remaining supplement tables and figures. |
| `merchant-gnome-2023-scoped-019` (new) | A. Merchant, S. Batzner, S. S. Schoenholz, M. Aykol, G. Cheon, E. D. Cubuk, "Scaling deep learning for materials discovery", Nature 624:80 (2023; last page not checked), open access, PMC10700131, Europe PMC full-text XML. Read: abstract, Main, Overview of generation and filtration, GNoME, Active learning, Scaling laws and generalization, Discovered stable crystals, Validation through experimental matching and r2SCAN, Composition families, learned interatomic potentials (skimmed), Conclusion, Methods through "Definition of experimental match" (snapshots, substitution patterns, SAPS, oxidation-state relaxation, AIRSS, graph networks, training, test-time augmentation, deep ensembles, model-based filtration, active learning, composition-based hashing, VASP settings, r2SCAN, decomposition energies). Not read: Supplementary Notes, Extended Data, the rest of Methods. |
| `cheetham-seshadri-2024-scoped-019` (new) | A. K. Cheetham, R. Seshadri, "Artificial Intelligence Driving Materials Discovery? Perspective on the Article: Scaling Deep Learning for Materials Discovery", Chemistry of Materials 36:3490–3495 (2024), open access, PMC11044265. Read in full: abstract, introduction, general comments on the GNoME Explorer database, space group analysis, randomly selected examples, conclusions. Tables 1–2 read only through the text (their cells did not survive text conversion). |
| `bartel-stability-2020-scoped-019` (new) | C. J. Bartel, A. Trewartha, Q. Wang, A. Dunn, A. Jain, G. Ceder, "A critical examination of compound stability predictions from machine-learned formation energies", arXiv:2001.10591v2 (11 May 2020); journal reference npj Computational Materials 6, 97 (2020). pdftotext. Read: abstract, introduction, results through "Revisiting stability predictions with a structural representation" (Figs. 1–7 captions, Table 1). Not read: "Quantifying error cancellation" onward, Methods, supplement. |
| `lookman-active-learning-2019-scoped-019` (new) | T. Lookman, P. V. Balachandran, D. Xue, R. Yuan, "Active learning in materials science with emphasis on adaptive sampling using uncertainties for targeted design", npj Computational Materials 5:21 (2019), open access PDF from nature.com. Read pp. 1–7: Accelerating materials discovery, Design of experiments, Adaptive sampling and Bayesian optimization (GP prior, Eq. 1 expected improvement, knowledge gradient, MOCU, Table 1), start of Applications (Example 1 intro). Not read: rest of Examples 1–3, other applications, challenges section. |
| `leeman-autonomous-synthesis-2024-scoped-019` (new) | J. Leeman, Y. Liu, J. Stiles, S. B. Lee, P. Bhatt, L. M. Schoop, R. G. Palgrave, "Challenges in High-Throughput Inorganic Materials Prediction and Autonomous Synthesis", PRX Energy 3, 011002 (2024), CC BY 4.0, PDF from journals.aps.org. Read: abstract, I Introduction, II What constitutes a "new" inorganic material, III How to prove that a synthesized material is new, Table I caption, and the opening of IV (error types 1–2). Not read: the per-compound analysis in IV onward, conclusions. |
| `szymanski-alab-2023-scoped-019` (new) | N. J. Szymanski et al., "An autonomous laboratory for the accelerated synthesis of inorganic materials", Nature 624:86–91 (2023), PMC10700133 (the PMC text is the corrected version). Read only: abstract, one-line summary, first three paragraphs of Main. Not read: the rest. |
| `szymanski-alab-correction-2026-scoped-019` (new) | Author Correction to the A-Lab article, Nature (first published 1 Feb 2026 per Europe PMC; DOI 10.1038/s41586-025-09992-y), PMC12872444. Read in full (one page of text). Supplementary annotated PDFs not read. |

Not read: Jain et al. 2013 "Commentary: The Materials Project" (APL Materials). pubs.aip.org served a Cloudflare challenge (HTTP 403); the OSTI and eScholarship copies returned an empty HTTP 202 (a bot-check response). Left unread. The article describes the Materials Project only as the cited papers describe it.
Notes from the user's Obsidian vault: none consulted.

## Key claims

1. Machine-learning models can predict material properties close to first-principles (ab initio) accuracy but orders of magnitude faster; the difficulty is representing crystals of arbitrary size as model input. [cgcnn p. 1]
2. CGCNN turns a crystal into an undirected multigraph: nodes are atoms in the unit cell, edges are bonds, with multiple edges allowed between the same pair because of periodicity; node and edge features are one-hot encodings of atom and bond properties. [cgcnn p. 1–2; SM]
3. Convolutions repeatedly update each atom's vector from its neighbours (Eqs. 1, 4, 5); a gated version (Eq. 5) learns different weights for different neighbours; pooling gives a crystal vector invariant to atom order and unit-cell choice. [cgcnn pp. 2–3]
4. Trained on 46,744 Materials Project materials (87 elements, 7 lattice systems, 216 space groups) with a 60/20/20 train/validation/test scheme, CGCNN's formation-energy MAE was 0.039 eV/atom with Eq. 5 (0.136 with Eq. 4) on 9,350 test crystals; Kirklin et al. put DFT-versus-experiment MAE at 0.081–0.136 eV/atom. [cgcnn p. 3, Table I]
5. CGCNN's metal/semiconductor classifier reached AUC 0.95. [cgcnn p. 4]
6. CGCNN found 33 potentially synthesizable perovskites out of 378 in a combinatorial search using a cutoff of 0.2 eV/atom above the hull, chosen because many synthesizable crystals have positive calculated energy above hull at 0 K. [cgcnn p. 4–5]
7. Thermodynamic stability is judged by the decomposition enthalpy ΔHd from a convex hull of formation enthalpies of all competing compounds in the chemical space; stable compounds lie on the hull. [bartel "The relationship between formation energy and stability"]
8. Across 85,014 Materials Project compounds, ΔHd and ΔHf are effectively uncorrelated; ΔHf spans −1.42 ± 0.95 eV/atom while ΔHd spans 0.06 ± 0.12 eV/atom. [bartel same section, Fig. 1]
9. Compositional models predict ΔHf with MAE comparable to DFT-versus-experiment error, but their ΔHd errors are about as large as their ΔHf errors (little error cancellation, unlike DFT); a difference of about 0.1 eV/atom can separate a readily synthesizable compound from one unlikely to be made. [bartel "Implicit stability predictions"]
10. 60% of compounds in their MP set are not on the hull; five of six compositional models reached only 58–65% stability accuracy (Roost 76%); false positive rates were 25–38%, and the real rate in discovery is likely worse because MP is biased toward known, stable materials. [bartel same section, Fig. 4]
11. In the sparse Li–Mn–TM–O space (9 stable, 258 unstable), no compositional model found more than three of the nine stable compounds; CGCNN, given DFT-relaxed structures, found five of nine with six false positives and 80% overall accuracy — but needs the structure, which is unknown for a new composition. [bartel "Predicting stability in sparse chemical spaces"; "Revisiting… structural representation"]
12. Active learning (adaptive design) uses a surrogate model's predictions and uncertainties in a utility (acquisition) function to pick the next experiment or calculation; results are added and the loop repeats. [lookman pp. 1–2, Fig. 2]
13. A Gaussian process is a distribution over functions given by a mean and a covariance function; a common covariance is the squared exponential. [lookman p. 4]
14. Expected improvement over the best value so far is EI = (μ − f⁺)Φ(z) + σφ(z) with z = (μ − f⁺)/σ; small σ favours exploitation, large σ exploration. [lookman p. 5, Eq. 1]
15. Lookman et al. wrote that in spite of much work, few examples exist where final properties exceed the best in the training data, and that they were not aware of studies where new materials had been found via the inner feedback loop. [lookman p. 2]
16. GNoME: graph networks trained at scale in six rounds of active learning, with DFT verifying filtered candidates and the results added as training data; hit rate rose from under 6% (structure) and 3% (composition) to above 80% and 33%; energy error 11 meV/atom. [gnome Main; Active learning; Methods]
17. GNoME reports 2.2 million structures stable with respect to previous work and 381,000 new entries on the updated convex hull (421,000 stable crystals in total); 736 matched independently obtained experimental structures in the ICSD. [gnome Abstract; Discovered stable crystals; Validation]
18. GNoME uses deep ensembles (10 models; median and interquartile range) and test-time augmentation for uncertainty; candidates within 50 meV/atom were sent to DFT to improve recall. [gnome Methods]
19. GNoME splits train/test by a hash of the reduced formula, because several structures with the same composition in both sets "markedly" reduce test error without measuring generalisation to new compositions. [gnome Methods "Composition-based hashing"]
20. GNoME's own caveats: materials could be bumped off the hull by future discoveries; open problems remain for phase transitions, dynamic stability, configurational entropy and synthesizability. 84% of discovered binaries and ternaries keep negative phase-separation energies under the more accurate r2SCAN functional. [gnome Discovered stable crystals; Conclusion; Validation]
21. Cheetham and Seshadri examined a subset of GNoME entries and 10 random entries from the 384,870-entry Stable Structure database; all 10 random structures could be identified in the ICSD, usually with higher symmetry. [cheetham "Randomly selected examples"]
22. They argue many entries order chemically similar cations (e.g. rare earths) on distinct sites because 0 K DFT ignores configurational entropy, whereas such atoms are usually disordered at synthesis temperatures; the top four space groups in the database are non-centrosymmetric (about 34%) unlike the ICSD. [cheetham "General comments"; "Space group analysis"]
23. They count 18,138 compounds of Pm, Ac and Pa and 23,529 with Tc, Np or Pu, questioning their use; they propose that a new material should be credible, novel and useful, and that the work reports proposed compounds, not materials. [cheetham "General comments"; Conclusions]
24. Leeman et al. reviewed the A-Lab's 43 claimed new materials and concluded none were new at publication; two thirds were likely known compositionally disordered versions of predicted ordered compounds; automated Rietveld analysis of powder XRD was not yet reliable. [leeman Abstract; I]
25. Leeman et al. argue that a claim of a new material must test known alternatives (falsification), not only seek confirmation; > 50 wt% purity as "success" is anomalous in solid-state chemistry. [leeman III]
26. The A-Lab abstract (corrected version) reports 36 compounds realized from 57 targets in 17 days, using ab initio data from the Materials Project and Google DeepMind, literature-trained recipe models and active learning. [alab Abstract]
27. The 2026 Author Correction says the original novelty claims meant new to the prediction platform, not necessarily new to science; a manual re-analysis confirmed 36 of 40 reported successes, with 4 inconclusive, and one compound was removed because it was in the training data. [alab-correction]

## Equations

CGCNN gated convolution (Eq. 5; z = v_i ⊕ v_j ⊕ u_(i,j)k):
$$v_i^{(t+1)}=v_i^{(t)}+\sum_{j,k}\sigma\big(z_{(i,j)_k}^{(t)}W_f^{(t)}+b_f^{(t)}\big)\odot g\big(z_{(i,j)_k}^{(t)}W_s^{(t)}+b_s^{(t)}\big)$$

Energy above the hull for a binary compound at composition x between hull neighbours x1 < x < x2:
$$E_{\text{hull}}(x)=\Delta H_f(x)-\frac{(x_2-x)\,\Delta H_f(x_1)+(x-x_1)\,\Delta H_f(x_2)}{x_2-x_1}$$

Expected improvement (Lookman Eq. 1):
$$\mathrm{EI}(x)=\big(\mu(x)-f^{+}\big)\,\Phi(z)+\sigma(x)\,\phi(z),\qquad z=\frac{\mu(x)-f^{+}}{\sigma(x)}$$

## Worked example (example.py; synthetic, seed 2019 for part 1, seeds 0–29 for part 2; about 1.2 s)

Part 1 — 60 binary A–B systems, 9 candidate compositions each. True formation energy = a convex trend scaled by a system descriptor + compound-specific term (SD 0.06 eV/atom). The model is linear regression on trend features plus a noisy descriptor of the compound-specific term (noise SD 0.06), trained on 45 systems, tested on 15 (135 compounds).
- Mean |ΔHf| 0.530 eV/atom; model MAE 0.063 eV/atom (looks good).
- Mean true energy above hull 0.019 eV/atom; model MAE on it 0.016 (error almost as big as the quantity).
- Truly stable 84, predicted stable 93, both 70, false positives 23, missed 14.
- Stability accuracy 0.726; always-"unstable" baseline 0.378. (Our candidates are far more often stable, 84/135, than in real searches, which flatters the model.)

Part 2 — pool of 496 compositions on a 3-component grid (step 1/30); hidden property = three Gaussian bumps (the highest one narrow); measurement noise 0.02; GP with fixed squared-exponential length 0.15 (chosen after a small trial of 0.1 and 0.15 — disclose); 5 random starts; 30 repeats; policies random, greedy (GP mean), EI.
- Budget 25 (30 experiments in all): random best 0.658 of max, top-5 reached in 0.37 of runs; greedy 0.814, 0.53; EI 0.723, 0.33.
- Budget 40 (45 in all): random 0.716, 0.47; greedy 0.830, 0.63, mean top-5 found 1.87; EI 0.913, 1.00, mean 2.30.
- Median experiments to first top-5 (counting the 5 starts): random 17 then 20, greedy 9, EI 30 (budget 25) and 32 (budget 40). The 25-budget runs are the first 30 experiments of the 40-budget runs (same seeds), so EI typically finds the narrow peak just after experiment 30.

## Exercises (with answers)

1. (Understanding) Why can a formation-energy model have small MAE yet call stability badly? — Stability depends on small energy differences between neighbouring compounds (ΔHd ~0.06 ± 0.12 eV/atom vs ΔHf ~ −1.42 ± 0.95, Bartel); errors that do not cancel between neighbours flip hull membership. Toy: MAE 0.063 vs mean |ΔHf| 0.530, but energy-above-hull MAE 0.016 vs mean 0.019, 23 false positives.
2. (Hand calculation) Hull neighbours: x1 = 0.5 at −0.40 eV/atom, x2 = 0.75 at −0.25. Candidate x = 0.6 at −0.30. Energy above hull? — Line: (0.15·(−0.40) + 0.10·(−0.25))/0.25 = (−0.06 − 0.025)/0.25 = −0.34. E_hull = −0.30 − (−0.34) = 0.04 eV/atom → above the hull, unstable at 0 K (could still be metastable).
3. (Hand calculation 2) EI with f⁺ = 0.8: candidate A μ = 0.8, σ = 0.1 → z = 0, EI = 0.1·φ(0) ≈ 0.1 × 0.399 = 0.040. Candidate B μ = 0.85, σ = 0.01 → z = 5, Φ ≈ 1, φ ≈ 1.5e-6, EI ≈ 0.05. B slightly higher; with σ_A = 0.2, EI_A ≈ 0.080 > B.
4. (Boundary/counterexample) A database lists 380,000 new stable crystals. Does that mean 380,000 new materials? — No: "stable" means on a 0 K DFT hull relative to known phases; entries may be ordered versions of known disordered compounds, may be bumped off by later discoveries, may never be synthesized, and "material" implies utility (Cheetham & Seshadri; GNoME's own caveats).
5. (Transfer/method choice) 30 experiments, one narrow optimum suspected: greedy or EI? — Toy: with 30 total, greedy did better (0.814 vs 0.723) because EI was still exploring; with 45, EI found the top region in all runs (0.913). Choose by budget; a bigger budget pays for exploration.

## Chinese terminology

materials discovery 材料发现; inorganic crystal 无机晶体; density functional theory (DFT) 密度泛函理论; formation energy/enthalpy 形成能/形成焓; decomposition energy 分解能; convex hull 凸包; energy above hull 凸包以上能量（距凸包能量）; stable/metastable 稳定/亚稳; crystal graph 晶体图; graph neural network 图神经网络; message passing 消息传递; unit cell 晶胞; space group 空间群; mean absolute error 平均绝对误差; active learning 主动学习; Bayesian optimization 贝叶斯优化; Gaussian process 高斯过程; acquisition/utility function 采集函数/效用函数; expected improvement 期望改进; exploration/exploitation 探索/利用; surrogate model 代理模型; deep ensemble 深度集成; hit rate 命中率; polymorph 多晶型; solid solution 固溶体; compositional disorder 成分无序; powder X-ray diffraction 粉末 X 射线衍射; Rietveld refinement 里特沃尔德精修; synthesizability 可合成性; autonomous laboratory 自主实验室.

## Pitfalls for the writer

- Do not cite Jain et al. 2013 (unread). Describe the Materials Project only as other papers do (DFT-calculated database; CGCNN and Bartel trained on it; GNoME snapshot March 2021).
- GNoME's "2.2 million" are stable relative to previous work; "381,000" are on the final hull. Do not conflate.
- Cheetham & Seshadri looked at a subset and 10 random entries; do not say they reviewed the whole database.
- Leeman et al. reviewed A-Lab's claims; the A-Lab correction (2026) changed the novelty wording and counts. Present both; do not say A-Lab was retracted.
- The toy's stable fraction is unrealistically high; the GP length-scale was chosen after a small trial. Say so.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 27 and the source table: the A-Lab Author Correction was published online on 19 Jan 2026 according to the PMC record (epub date); Europe PMC's 1 Feb 2026 is the Nature issue date (vol. 650, issue 8100). Both are before the fact cutoff. The correction removes one compound (Zn2Cr3FeO8) "from the discussion" because it "was mistakenly included in the training data".
- Claim 16 and the article: GNoME's generation produced "more than 10^9" candidates (Overview), so "more than a billion", not "billions".
- Claim 9: Bartel et al.'s later section "Quantifying error cancellation" (read by the checker) finds that the ML models do show some error cancellation, model-dependent (e.g. Roost 80% higher decomposition-energy MAE with randomised errors), but too little for reliable stability calls in sparse spaces. "Very little error cancellation" is the wording of the "Implicit stability predictions" section only.
- Claim 14: the printed Eq. 1 in Lookman et al. (p. 5) has a typesetting slip that swaps the normal density and distribution function; the equation in this sheet is the standard form, and the article says so.
- Claim 24: Leeman et al. state the A-Lab paper reported 41 new materials from 58 targets, 43 with human intervention (Introduction); their Section IV says the 43 discussed include seven partial successes.
- Claim 17: the 736 ICSD matches are experimental structures obtained concurrently with, and independently of, GNoME; "later" is not stated.
