# drug-discovery — fact sheet (batch 019)

## Scope

**This article answers:** how machine learning is used along the drug pipeline, and where its
benchmark numbers mislead. It covers molecular representations (SMILES strings, hashed
substructure fingerprints, molecular graphs), property and activity prediction (the QSAR task)
with message-passing graph networks, what a molecular benchmark has to specify (datasets,
metrics, splits) and why the choice of split changes the reported score, virtual screening and
docking in outline, generative molecule design in outline, and the distance between a better
benchmark score and an approved drug. A synthetic toy pipeline shows a fingerprint model and a
message-passing featurisation under a random and a scaffold-style split, and an enrichment factor
at 1% for a screening run.

**Neighbouring topics (catalogue IDs):**
- Published, link: `graph-neural-networks` and `message-passing` (the model family and the
  message/update/readout equations; this article is about the chemistry task, not the architecture),
  `graph-attention`, `equivariant-networks`, `data-leakage` and `train-test-splits` (why a grouped
  split is needed), `out-of-distribution`, `benchmark-design`, `benchmark-contamination`,
  `multi-task-learning` (multitask training on sparse assay labels), `active-learning` and
  `bayesian-optimization` (choosing the next experiment), `generative-models`,
  `variational-autoencoders`, `diffusion-models` (molecule generators), `imbalanced-learning`,
  `pr-auc` and `roc-auc` (metrics under low hit rates), `uncertainty-calibration`,
  `transfer-learning`, `contrastive-learning`, `representation-learning`.
- Batch-019 siblings or unwritten, inline code only: `protein-structure`, `genomics-ai`,
  `materials-discovery`, `scientific-discovery`, `clinical-prediction`, `medical-imaging`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `neural-message-passing-2017` (reuse, existing row, unchanged) | Gilmer, Schoenholz, Riley, Vinyals, Dahl, "Neural Message Passing for Quantum Chemistry", PMLR 70 (ICML 2017). PMLR PDF downloaded and read as extracted text: abstract, §1 introduction with Fig. 1 caption and footnote 1, §2 with eqs. (1)–(4) and the eight reformulated models, §2.1, §3 related work, §4 QM9 description and the four property groups, §5 variants (message functions, virtual graph elements, readout, multiple towers) with Table 1 atom features, §6 input representations, §7 training, §8 results with Tables 2–4, §9 conclusions. Supplementary material not read; figures read through captions only. |
| `moleculenet-benchmark-scoped-019` (new) | Wu, Ramsundar, Feinberg, Gomes, Geniesse, Pappu, Leswing, Pande, "MoleculeNet: A Benchmark for Molecular Machine Learning", arXiv:1703.00564v3 (26 Oct 2018; published in Chemical Science 2018). PDF downloaded and read as extracted text: abstract, introduction, related work, Methods (dataset list and Table 1, each dataset description for QM7–ClinTox, "Dataset splitting", "Metrics" with Table 2 and the FPR/precision definitions, "Featurization" for ECFP, Coulomb matrix, grid featurizer, symmetry function, graph convolutions, weave), results for physiology and biophysics tasks, PDBbind, physical chemistry, Conclusion with Table 3, and Tables 5–6 in the appendix. Not read: the full model descriptions in the appendix, Tables 4 and 7–10, and the figures (read through captions only). |
| `dude-hidden-bias-scoped-019` (new) | Chen, Cruz, Ramsey, Dickson, Duca, Hornak, Koes, Kurtzman, "Hidden bias in the DUD-E dataset leads to misleading performance of deep learning in structure-based virtual screening", PLOS ONE 14(8):e0220113 (20 Aug 2019). Open-access HTML read as text: abstract, introduction, Methods (DUD-E preparation, docking with smina/AutoDock Vina, the Actives as Decoys construction), results on receptor-ligand versus ligand-only models, intra- and inter-target analogue bias and decoy bias, small-training-set test, multi-target model, PDBbind-trained Gnina and Pafnucy versus Vina, pose sensitivity, Discussion and Conclusion. Tables 1–4 and all figures are images and were not read; their numbers are taken only where the running text states them. |
| `guacamol-benchmark-scoped-019` (new) | Brown, Fiscato, Segler, Vaucher, "GuacaMol: Benchmarking Models for De Novo Molecular Design", arXiv:1811.09621v2 (26 Feb 2019; published in J. Chem. Inf. Model. 2019). PDF read as extracted text: abstract, §1 introduction, the distribution-learning benchmark definitions (validity, uniqueness, novelty, Fréchet ChemNet Distance, KL divergence), the goal-directed formalism and benchmark families, the quality-filter discussion, §4 Methods (ChEMBL 24 training set, RDKit, baseline list), §5 results with Tables 1–2 and the compound-quality paragraph for Fig. 3. Appendices 8.1–8.5 and the figures were not read. |
| `clinical-trial-success-scoped-019` (new) | Wong, Siah, Lo, "Estimation of clinical trial success rates and related parameters", Biostatistics 20(2):273–286 (first published 31 Jan 2018; issue April 2019). PMC open-access HTML read as text: summary, §1 introduction, §2 data, §3 methodology (path-by-path versus phase-by-phase), §4 results with Table 1 and the therapeutic-group and biomarker paragraphs, orphan-drug paragraphs, the duration and completion-rate summary, and the robustness checks. Supplementary material and most tables beyond Table 1 were not read. |

Notes consulted for orientation only: none from the user's Obsidian vault (the available sets cover
robotics and causal inference, not chemistry).

Not read (not cited): Lin et al. on ESMFold and anything on bioRxiv (the site returned HTTP 429 and
was not retried in another way); Weininger 1988 on SMILES; Rogers and Hahn 2010 on ECFP; Bemis and
Murcko 1996 on scaffolds; Mysinger et al. 2012 on DUD-E itself; Gómez-Bombarelli et al. on the
chemical VAE; any company's pipeline disclosure or press release.

## Key claims

1. Supervised learning on molecules is applied in chemistry, drug discovery and materials science,
   and successful models could help automate chemical search problems in drug discovery.
   [Gilmer abstract, §1]
2. A message-passing neural network has two phases: a message-passing phase of T steps, in which
   each node's hidden state is updated from messages summed over its neighbours, and a readout
   phase that computes one vector for the whole graph. [Gilmer §2, eqs. (1)–(3)]
3. The readout must be invariant to permutations of the node states for the network to be invariant
   to graph isomorphism. [Gilmer §2]
4. The message function, the vertex update function and the readout are all learned differentiable
   functions; eight earlier models from the literature fit this one framework. [Gilmer §2]
5. QM9 holds about 134,000 drug-like organic molecules of up to nine heavy atoms, with 13 properties
   per molecule computed by density functional theory (DFT); the paper's own split used 130,462
   molecules with 10,000 for validation and 10,000 for testing. [Gilmer §4, §7]
6. One DFT calculation for a nine-heavy-atom QM9 molecule took about an hour on a single core, and
   up to eight hours for a 17-heavy-atom molecule; the paper's networks were about 300,000 times
   faster at inference. [Gilmer §3, footnote 1]
7. Gilmer et al.'s best variant reached the chemistry community's "chemical accuracy" target on 11
   of 13 QM9 targets and the best published error on all 13, against baselines using hand-designed
   representations such as the Coulomb matrix, bag of bonds and ECFP4 fingerprints.
   [Gilmer §8, Table 2]
8. Without spatial information, a graph-only model needed a way to carry long-range information (a
   virtual edge type, a master node, or a set2set readout) and then reached chemical accuracy on 5
   of 13 targets. [Gilmer §1, §8, Table 3]
9. Atom input features in that work were the atom type, atomic number, acceptor and donor flags,
   aromaticity, hybridisation and hydrogen count; edges carried bond type and distance.
   [Gilmer Table 1, §6]
10. MoleculeNet gathers 17 dataset collections with over 800 tasks on more than 700,000 compounds,
    grouped as quantum mechanics, physical chemistry, biophysics and physiology, and curates them
    inside the open-source DeepChem package. [Wu abstract, Methods, Conclusion]
11. Most MoleculeNet datasets give molecules as SMILES strings; some also carry 3D coordinates.
    [Wu Methods "Datasets"]
12. Extended-connectivity fingerprints decompose a molecule into substructures grown outward from
    each heavy atom, assign identifiers, and hash them into a fixed-length binary vector; the
    MoleculeNet implementation uses ECFP4 from RDKit. [Wu "Featurization", ECFP]
13. All MoleculeNet datasets are split 80/10/10 into training, validation and test, and the paper
    says random splitting, the usual choice in machine learning, is often not correct for chemical
    data. [Wu introduction, "Dataset splitting"]
14. Scaffold splitting divides molecules by their two-dimensional structural framework, as
    implemented in RDKit; because it separates structurally different molecules into different
    subsets, it is a harder test than a random split. [Wu "Dataset splitting"]
15. MoleculeNet also implements stratified splitting (for QM7) and time splitting (for PDBbind,
    training on older and testing on newer data to mimic real development). [Wu "Dataset splitting"]
16. Scaffold splitting is the recommended split for HIV, BACE and BBBP, and on those three datasets
    increasing differences between training, validation and test scores are observed; the paper
    says scaffold splits give a stronger test of generalisability. [Wu Table 1, results]
17. The scale of that gap in the paper's own tables: on BBBP under a scaffold split, logistic
    regression on fingerprints scored 0.986 ROC-AUC in training, 0.958 in validation and 0.699 in
    test; a random forest scored 1.000 / 0.956 / 0.714. [Wu Table 6]
18. MoleculeNet recommends PRC-AUC for datasets whose positive rate is below 2% and ROC-AUC
    otherwise, because precision and the false positive rate behave very differently under heavy
    class imbalance, and virtual screening has extremely low positive rates.
    [Wu "Metrics", with the FPR and precision definitions]
19. Graph-based models gave the best test score on 11 of 17 MoleculeNet datasets, but with caveats:
    they are not robust on complex tasks when data are scarce, and on heavily imbalanced
    classification datasets a kernel SVM beat them on recall of positives. [Wu Conclusion, Table 3]
20. For single-task datasets under about 3,000 samples, differences between models were less clear,
    and kernel SVMs and tree ensembles were more robust under data scarcity. [Wu results]
21. MoleculeNet reports that multitask models overfit less than single-task logistic regression,
    because combining tasks enlarges the training pool for each. [Wu results]
22. MoleculeNet's own summary is that results on biophysical and physiological datasets were weaker
    than on the others, so better featurisations or more data may be needed before data-driven
    physiology is broadly useful. [Wu Conclusion]
23. In many convolutional-network virtual-screening studies, models reach ROC-AUC above 0.9 on many
    DUD-E targets. [Chen introduction]
24. Chen et al. trained, for each of 102 DUD-E targets, a receptor-ligand convolutional network and
    a ligand-only version in which the receptor was replaced by a single dummy atom. The two sets of
    scores were almost identical: coefficient of determination 0.98, slope 0.99, average ROC-AUC
    0.98 for both, above 0.9 on all 102 targets, and a mean absolute difference of 0.001.
    [Chen results, Fig. 4 text]
25. For 74 of the 102 targets, actives were separated from decoys with ROC-AUC above 0.9 by a model
    trained on a different target's ligands, which means a sequence-similarity threshold does not
    remove the bias when building training and test sets. [Chen results]
26. DUD-E's decoy selection sorted candidate decoys by fingerprint Tanimoto similarity to each
    active and removed the top 75%, keeping only the 25% most dissimilar; that keeps the false-decoy
    rate low but makes decoys easy to tell apart. [Chen discussion]
27. On an "Actives as Decoys" set built from other targets' actives, the ligand-only models lost
    their advantage, and for target groups with different function the average ROC-AUC was 0.500,
    that is, chance. [Chen results]
28. Two published structure-based networks trained on PDBbind (Gnina and Pafnucy) did not beat the
    docking program AutoDock Vina on average over the 102 DUD-E targets; Vina performed comparably
    to Gnina and both better than Pafnucy. [Chen results, Discussion]
29. All three scoring methods failed to separate the binding affinities of two chemically similar
    factor Xa ligands whose measured affinities were 1 nM and 7 pM, so accurate affinity prediction
    for similar ligands remains open. [Chen "Pose sensitivity"]
30. Chen et al.'s conclusion is that high performance on a constructed test set is not evidence
    that a model learned protein-ligand interaction physics, and that DUD-E should be used with
    extreme caution for machine-learning method development. [Chen Conclusion]
31. De novo molecular design generates new compounds with a wanted property profile, and
    complements virtual screening, which ranks a library that already exists.
    [Brown §1]
32. Libraries of order 10^13 molecules can be screened under current computational constraints,
    while drug-like chemical space is estimated between 10^24 and 10^60 structures. [Brown §1]
33. GuacaMol splits evaluation into distribution-learning benchmarks (validity, uniqueness,
    novelty, Fréchet ChemNet Distance, KL divergence over physicochemical properties) and
    goal-directed benchmarks (rediscovery, similarity, isomer, median-molecule, multi-property
    optimisation, and SMARTS-constrained tasks). [Brown §3]
34. GuacaMol's baselines include two deliberate dummies: random sampling from the training set, and
    picking the best molecule already in the dataset, which stands for pure virtual screening and
    sets the score a generator must beat. [Brown §4, §5.2]
35. In GuacaMol's own run, a graph-based genetic algorithm scored best overall on the goal-directed
    suite (total 17.983) ahead of a SMILES language model (17.340), with "best of dataset" at
    12.144; so a classical algorithm matched or beat the neural generators. [Brown Table 2]
36. Among the top 100 molecules from the goal-directed tasks, 77% of the best-of-ChEMBL baseline
    and 77% of the SMILES language model's molecules passed GuacaMol's quality filters, against 40%
    for the graph genetic algorithm, 36% for the SMILES genetic algorithm and 22% for graph Monte
    Carlo tree search. Optimising a score hard can lower compound quality. [Brown §5.2, Fig. 3 text]
37. GuacaMol's distribution-learning table shows the trade-offs plainly: the random sampler scores
    1.000 validity and 0.000 novelty, the SMILES language model 0.959 validity and 0.912 novelty,
    and the adversarial model ORGAN 0.379 validity, which the authors read as possible mode
    collapse. [Brown Table 1, §5.1]
38. Wong et al. estimate drug development success from 406,038 trial entries covering 185,994
    unique trials and 21,143 compounds between 1 January 2000 and 31 October 2015. [Wong summary, §2]
39. Their path-by-path estimate of the overall probability of success, from entering Phase 1 to
    approval, is 13.8% for industry-sponsored programs across all indications, with phase
    probabilities 66.4% (Phase 1 to 2), 58.3% (Phase 2 to 3) and 59.0% (Phase 3 to approval).
    [Wong Table 1]
40. That 13.8% is higher than the 10.4% of Hay et al. (2014) and the 9.6% of Thomas et al. (2016),
    and all three are above the 1% to 3% figure often quoted colloquially, because they condition on
    a program having entered Phase 1. [Wong §4.1]
41. Success varies greatly by disease area: 3.4% overall for oncology against 33.4% for vaccines in
    infectious disease. [Wong §4.1, Table 2]
42. Median trial durations were 1.6, 2.9 and 3.8 years for Phases 1, 2 and 3; median total time in
    the clinic ranged from 5.9 to 7.2 years for non-oncology programs and 13.1 years for oncology.
    [Wong §4.5]
43. Programs that used biomarkers to select patients had almost twice the overall success
    probability of those that did not, 10.3% against 5.5%, on data from 2005 onward; the authors
    caution against over-interpreting the small samples outside oncology. [Wong §4.2, Table 3]
44. When the definition of a biomarker trial was widened to include trials evaluating a novel
    biomarker, the difference disappeared, which the authors note as a sensitivity result.
    [Wong §4.2]
45. Reading 39–44 together: prediction accuracy on a molecular property is early-pipeline evidence.
    The published success probabilities are conditional on reaching the clinic and are dominated by
    efficacy and safety in patients, which no molecular benchmark measures. (Our reading of Wong et
    al. and MoleculeNet together, stated as a reading, not as a finding of either paper.)

## Equations

Message passing, as in Gilmer et al. eqs. (1)–(3):

$$m_v^{t+1}=\sum_{w\in N(v)}M_t\big(h_v^t,h_w^t,e_{vw}\big),\qquad h_v^{t+1}=U_t\big(h_v^t,m_v^{t+1}\big),\qquad \hat y=R\big(\{h_v^T\mid v\in G\}\big)$$

$h_v^t$: hidden state of atom $v$ after $t$ rounds; $N(v)$: its bonded neighbours; $e_{vw}$: bond
features; $M_t$: message function; $U_t$: update function; $R$: readout, which must not depend on
the order of the atoms.

Enrichment factor at a fraction $\alpha$ of a screening library (standard definition; the article
states it as the ratio of two rates):

$$\mathrm{EF}_\alpha=\frac{\text{hits}(\alpha)/(\alpha N)}{H/N}$$

$N$: molecules in the library; $H$: actives in it; $\text{hits}(\alpha)$: actives among the top
$\alpha N$ by model score. A random ranking gives 1; the largest possible value is $1/\alpha$ when
$\alpha N\le H$, and $N/H$ when actives are scarcer than the cut.

Precision and the false positive rate, as MoleculeNet writes them when explaining why the two
curves differ under imbalance:

$$\text{FPR}=\frac{\mathrm{FP}}{\mathrm{FP}+\mathrm{TN}},\qquad \text{precision}=\frac{\mathrm{TP}}{\mathrm{FP}+\mathrm{TP}}$$

TP, FP, TN: true positives, false positives and true negatives at a chosen cut.

## Worked example (example.py; synthetic, seed 1904, about 1.4 s)

Toy molecules: four atom types (C, N, O, S); 24 "scaffolds", each a ring of 5 to 8 atoms with a
fixed type pattern and sometimes one cross bond; every molecule is a scaffold plus 1 to 4
substituent atoms. Activity is a logistic function of three terms: 2.2 per bonded nitrogen-oxygen
pair (the toy pharmacophore), −0.9 per sulfur atom, and a per-scaffold offset drawn from a normal
distribution with standard deviation 1.8. The offset is the key: real activity depends partly on the
core, so a model that can recognise the core can score well without learning the motif.

Printed numbers the prose may quote:

- Set: 2000 molecules, 24 scaffolds, active fraction 0.376; mean 9.0 atoms; 0.622 carry the N-O
  motif; active fraction 0.543 with the motif and 0.102 without.
- Representations: fingerprint 512 bits; graph features 28 numbers.
- Split sizes: random 1500 train / 500 test; scaffold 1546 / 454 with 6 held-out scaffolds.
- Random split: fingerprint train ROC-AUC 0.960, test 0.920; graph features train 0.886, test 0.897.
- Scaffold split: fingerprint train 0.961, test 0.874; graph features train 0.858, test 0.917.
- Test ROC-AUC, random minus scaffold: fingerprint +0.046; graph features −0.019.
- Fitted weight on counts of bonded N-O pairs in the graph model: +7.312 in both orientations;
  largest weight on any other bonded pair +2.189.
- Screening library: 20,000 molecules, hit rate 0.0319 (639 actives). Top 1% by model score: 200
  molecules, 171 actives, precision 0.855, enrichment factor 26.8. A one-rule baseline that ranks
  by motif count finds 158 actives, enrichment factor 24.7. Finding 171 actives at random would
  take about 5352 assays.
- Arithmetic from the printed numbers, for the writer's use: the ceiling on the enrichment factor
  at 1% is $1/0.0319\approx31.4$ here, because the whole library is only 3.19% active, so 26.8 is
  close to the ceiling. Quote the printed numbers and this ratio only as arithmetic on them.

What the toy shows, in order: a fingerprint model and a message-passing featurisation both score
well under a random split; the fingerprint loses 0.046 ROC-AUC when whole scaffolds are held out,
while the coarse graph features do not, because they cannot identify a core in the first place; the
graph model's largest weight sits exactly on the true motif; and ranking a mostly inactive library
concentrates actives into the top 1%, where a single hand-written rule does nearly as well as the
fitted model.

## Exercises (with answers)

1. **Understanding.** Why is a random train/test split optimistic for an activity dataset, and what
   does a scaffold split measure instead?
   *Answer.* Molecules in these datasets come in families built on a shared core. A random split
   puts members of the same family on both sides, so a model can score a test molecule by
   recognising its family rather than by using the chemistry that drives activity. A scaffold split
   assigns whole cores to one side, as MoleculeNet does for HIV, BACE and BBBP, so the test measures
   generalisation to unseen frameworks. MoleculeNet reports growing train-validation-test gaps on
   exactly those three datasets and calls the scaffold split a stronger test.

2. **Hand calculation.** A library of 50,000 molecules contains 250 actives. A model's top 1% holds
   75 actives. Compute the hit rate, the precision in the top 1%, the enrichment factor at 1% and
   the largest value that factor could take.
   *Answer.* Hit rate $250/50000=0.005$. The top 1% is 500 molecules, so precision
   $75/500=0.15$. Enrichment factor $0.15/0.005=30$. The ceiling is reached when every active lands
   in the cut: $250/500=0.5$ precision, so $0.5/0.005=100=1/\alpha$. At 30 the model captures 30% of
   the possible enrichment.

3. **Boundary and counterexample.** A convolutional network scores ROC-AUC 0.98 separating actives
   from decoys on a docking benchmark. What single experiment would tell you whether it learned
   protein-ligand interaction, and what did that experiment show when it was run?
   *Answer.* Train the same network with the receptor replaced by a dummy atom, so only the ligand
   remains. Chen et al. did this for all 102 DUD-E targets: the ligand-only and receptor-ligand
   scores tracked each other with coefficient of determination 0.98 and the same average ROC-AUC of
   0.98, with a mean absolute difference of 0.001. The high score therefore came from properties of
   the ligands, including how the decoys were chosen, and not from the interaction.

4. **Evidence judgment.** A press release says a model raised accuracy on a toxicity benchmark by 5
   points and concludes that approvals will follow. Using the sources here, say what that
   improvement does and does not support.
   *Answer.* It supports a better ranking on that dataset under that split and metric, nothing more.
   MoleculeNet's own caveats apply: gains depend on the split, graph models are not robust under
   data scarcity, and a kernel SVM can win on recall of positives under heavy imbalance. On the
   other end, Wong et al. estimate a 13.8% chance that a program entering Phase 1 is approved, 3.4%
   in oncology, with median clinic times of 5.9 to 7.2 years, and those failures are mostly about
   efficacy and safety in patients, which the benchmark does not measure.

5. **Transfer and method choice.** You can run 300 assays. Your library has 100,000 molecules and a
   historical hit rate near 0.3%. Would you train a generative model, run a virtual screen, or
   something else, and what would you report?
   *Answer.* With 300 assays the bottleneck is which molecules to test, so rank the existing library
   and spend the budget on the top of the ranking; the expected yield is the hit rate times the
   enrichment factor times 300. A generator is for proposing molecules outside the library and, as
   GuacaMol shows, must beat a "best of dataset" baseline to be worth anything, while its optimised
   output can fail quality filters (40% pass for the graph genetic algorithm against 77% for the
   dataset baseline). Report PRC-AUC or early enrichment rather than ROC-AUC, since MoleculeNet
   recommends PRC-AUC below a 2% positive rate, and evaluate under a scaffold or time split.

6. **Boundary.** In the toy run, holding out scaffolds costs the fingerprint model 0.046 ROC-AUC but
   the 28-number graph featurisation nothing. Why, and what would change that?
   *Answer.* The scaffold offset in the toy is activity that depends on the core. The hashed
   fingerprint records whole atom environments, so it can recognise a core and absorb its offset,
   which helps on a random split and vanishes on a scaffold split. The 28 graph numbers are only
   atom-type and bonded-pair counts, which barely distinguish one ring from another, so there is no
   core-specific signal to lose. Giving the graph model enough capacity to identify cores, for
   example a learned message-passing network with wide hidden states, would reintroduce the gap.

## Chinese terminology

| English | Chinese |
|---|---|
| drug discovery | 药物发现 |
| drug candidate | 候选药物 |
| molecule | 分子 |
| atom | 原子 |
| bond | 化学键 |
| molecular graph | 分子图 |
| SMILES string | SMILES 字符串 |
| fingerprint | 指纹 |
| extended-connectivity fingerprint | 扩展连通性指纹 |
| substructure | 子结构 |
| scaffold (molecular framework) | 骨架 |
| scaffold split | 骨架划分 |
| random split | 随机划分 |
| time split | 时间划分 |
| stratified split | 分层划分 |
| message passing | 消息传递 |
| readout | 读出 |
| graph isomorphism | 图同构 |
| permutation invariance | 置换不变性 |
| property prediction | 性质预测 |
| activity prediction | 活性预测 |
| quantitative structure-activity relationship (QSAR) | 定量结构活性关系 |
| density functional theory (DFT) | 密度泛函理论 |
| chemical accuracy | 化学精度 |
| benchmark | 基准 |
| virtual screening | 虚拟筛选 |
| docking | 对接 |
| ligand | 配体 |
| receptor | 受体 |
| decoy | 诱饵分子 |
| active (compound) | 活性分子 |
| hit rate | 命中率 |
| enrichment factor | 富集因子 |
| assay | 实验测定 |
| binding affinity | 结合亲和力 |
| blood-brain barrier | 血脑屏障 |
| toxicity | 毒性 |
| de novo molecular design | 从头分子设计 |
| generative model | 生成模型 |
| validity / uniqueness / novelty | 有效性 / 唯一性 / 新颖性 |
| genetic algorithm | 遗传算法 |
| multitask learning | 多任务学习 |
| class imbalance | 类别不平衡 |
| clinical trial | 临床试验 |
| phase (of a trial) | 期 |
| probability of success | 成功概率 |
| biomarker | 生物标志物 |
| oncology | 肿瘤学 |

## Pitfalls for the writer

- Do not claim that any AI-designed drug is in trials or approved. No source read here says
  anything about that; Wong et al. describe clinical success in general, with no AI involvement.
- The 13.8% success figure is conditional on entering Phase 1 and on industry sponsorship, is
  path-by-path, and comes from 2000–2015 data. Do not call it "the success rate of drug discovery".
- Gilmer et al.'s result is on QM9 quantum-chemical properties, not on activity against a protein
  target. Do not transfer "chemical accuracy on 11 of 13 targets" to drug activity.
- "Chemical accuracy" in Gilmer et al. is measured against the DFT labels, not against nature; the
  paper says so.
- MoleculeNet's conclusion that graph models win on 11 of 17 datasets comes with explicit caveats
  (data scarcity, heavy imbalance, featurisation choice). State the caveats with the number.
- Chen et al.'s AUC figures come from the running text, not from their tables, which are images.
  Do not quote table numbers from that paper.
- The toy enrichment factor, the toy AUCs and the toy weight on the motif are synthetic. They show
  the shape of the arithmetic, not industry performance.
- The toy graph featurisation is a sum-aggregation message-passing readout with a trained linear
  layer, not a trained message-passing network in the sense of Gilmer et al. Say so.
- GuacaMol's quality-filter ratios are a low-recall surrogate, as the paper states; a filtered-out
  molecule is probably bad, but the filter list is incomplete.
- Chemical space sizes (10^24 to 10^60) are estimates quoted by Brown et al. from other work.
- Keep all health language descriptive. No advice to patients or clinicians, and nothing about
  whether any compound works.

## Checker corrections (independent AI check, 2026-12-04)

These correct statements above; the research record itself is left unchanged.

1. **Enrichment-factor ceiling, two cases swapped.** The "Equations" section says the largest
   possible value of $\mathrm{EF}_\alpha$ is $1/\alpha$ when $\alpha N\le H$ and $N/H$ when actives
   are scarcer than the cut. It is the other way round. The attainable maximum is
   $\min(\alpha N,H)/(\alpha H)$, which equals $1/\alpha$ when $H\le\alpha N$ (fewer actives than
   the cut holds molecules) and $N/H$ when $H>\alpha N$. The articles now state it this way.
2. **Ceiling arithmetic for the toy library.** The note "the ceiling ... is $1/0.0319\approx31.4$"
   is wrong in the last digit: $1/0.0319=31.35$ and $20000/639=31.30$, so the articles quote
   $\approx31.3$.
3. Everything else checked in facts.md against the five sources held, including the MoleculeNet
   Table 6 BBBP row, the Chen et al. running-text figures, the GuacaMol totals and quality-filter
   shares, and the Wong et al. counts, phase probabilities, disease-area extremes, durations and
   biomarker sensitivity check.
