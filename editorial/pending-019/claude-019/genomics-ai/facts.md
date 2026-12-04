# genomics-ai — fact sheet (batch 019)

## Scope

**This article answers:** how machine learning reads DNA sequence to predict what it does ("sequence-to-function" models), with three landmark models (DeepSEA 2015, Basset 2016, Enformer 2021); how such models score genetic variants by comparing predictions for two alleles, and how in-silico mutagenesis shows which bases matter; why evaluation must hold out whole chromosomes or homologous regions, because related sequences leak between a random train/test split; and why the reference data are skewed toward people of European ancestry. A synthetic example plants a motif in DNA families, compares a learned motif scanner with a k-mer count baseline under a random split and a held-out-chromosome split, and runs in-silico mutagenesis.

**Not covered (sources not read):** deep-learning variant calling (DeepVariant; the bioRxiv preprint returned HTTP 429 / Cloudflare error 1015 and the Nature Biotechnology version is paywalled), splicing prediction (SpliceAI; cell.com served a bot check, HTTP 403), missense effect prediction (AlphaMissense; Science, no open copy found). The article must not describe these models' results. It may say only that variant calling and splicing are other active areas that it does not cover.

**Neighbouring topics (catalogue IDs):**
- Published, link: `convolution`, `receptive-fields`, `attention`, `transformer`, `multi-task-learning`, `transfer-learning`, `logistic-regression`, `roc-auc`, `precision-recall`, `imbalanced-learning`, `train-test-splits`, `data-leakage`, `sampling-bias`, `saliency-maps`, `out-of-distribution`, `benchmark-design`, `clinical-prediction`, `medical-imaging`.
- Batch-019 siblings, inline code only: `protein-structure`, `drug-discovery`, `scientific-discovery`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `zhou-deepsea-2015-scoped-019` (new) | J. Zhou, O. G. Troyanskaya, "Predicting effects of noncoding variants with deep learning–based sequence model", Nature Methods 12(10):931–934 (2015). Author manuscript PMC4768299, fetched as JATS XML through NCBI E-utilities efetch and converted to text. Read in full: main text, Online Methods (model design and training, training data, gkm-SVM comparison, in silico saturated mutagenesis, single-nucleotide sensitivity evaluation, functional SNP prioritization, functional significance score), figure legends 1–3. Not read: supplementary tables, figures and note. |
| `kelley-basset-2016-scoped-019` (new) | D. R. Kelley, J. Snoek, J. L. Rinn, "Basset: learning the regulatory code of the accessible genome with deep convolutional neural networks", Genome Research 26:990–999 (2016), open access, PMC4937568, Europe PMC full-text XML converted to text. Read in full: abstract, introduction, all Results subsections, Discussion, Methods (DNase data, deep CNN, train/validation/test sets, gkm-SVM, motif analysis, PhyloP comparison, PICS, seeding with pretrained parameters), figure legends 1–6. Not read: supplemental figures and tables. |
| `avsec-enformer-2021-scoped-019` (new) | Ž. Avsec, V. Agarwal, D. Visentin, J. R. Ledsam, A. Grabska-Barwinska, K. R. Taylor, Y. Assael, J. Jumper, P. Kohli, D. R. Kelley, "Effective gene expression prediction from sequence by integrating long-range interactions", Nature Methods 18:1196–1203 (2021), open access, PMC8490152, Europe PMC full-text XML converted to text. Read: abstract, Main, all Results subsections, Discussion, Methods (architecture, attention pooling, multi-head attention and relative positional encodings, model training and evaluation incl. the homology-aware split, enhancer prioritization, GTEx SLDP, fine-mapped GTEx classification, CAGI5 benchmarking), legends of Figs. 1–4 and Extended Data Figs. 1–2. Not read: Supplementary Information, Extended Data Figs. 3–10 beyond titles. |
| `popejoy-diversity-2016-scoped-019` (new) | A. B. Popejoy, S. M. Fullerton, "Genomics is failing on diversity", Nature 538:161–164 (2016), author manuscript PMC5089703 via NCBI E-utilities efetch. Read in full (comment article, all sections: data gathering, why the bias, what's missed, new directions, what now, figure captions). Not read: Supplementary Information. |

Fetched but not read or not cited: Sirugo et al. 2019 (Cell) author manuscript was downloaded but not read; not cited.
Notes from the user's Obsidian vault: none consulted.

## Key claims

1. DeepSEA learns a regulatory sequence code directly from chromatin-profiling data and predicts chromatin effects of sequence changes with single-nucleotide sensitivity. [deepsea Abstract]
2. DeepSEA was trained on 919 chromatin features from ENCODE and Roadmap Epigenomics: 690 transcription-factor (TF) binding profiles for 160 TFs, 125 DNase I hypersensitivity (DHS) profiles and 104 histone-mark profiles; the output is a sigmoid per feature (multitask). [deepsea main text; Online Methods "Model design"]
3. Input: a 1,000-bp sequence from the GRCh37 reference genome centred on each 200-bp bin, encoded as a 1,000 × 4 binary matrix; a feature is labelled 1 if more than half of the bin lies in a peak. Training used bins with at least one TF binding event (521.6 Mbp, 17% of the genome). [deepsea Online Methods "Data for training"]
4. In the first convolution layer each kernel can be read as a position weight matrix (PWM) scanned along the sequence; DeepSEA has three convolution layers (320, 480, 960 kernels) with max pooling, one fully connected layer and a sigmoid output layer. [deepsea Online Methods "Model design"]
5. Widening the context to 1 kbp substantially improved performance (per the main text). [deepsea main text]
6. Training and test sets were split by chromosome and strictly non-overlapping: chromosomes 8 and 9 were excluded from training for testing; a validation set came from chromosome 7. [deepsea Online Methods "Data for training"]
7. On held-out sequences, median AUC was 0.958 for TF binding (versus 0.896 for gapped k-mer SVM on the same data), 0.923 for DHSs and 0.856 for histone marks. [deepsea main text]
8. "In silico saturated mutagenesis" mutates every base (3,000 substitutions for a 1,000-bp sequence) and measures the effect of each on predictions, revealing informative sequence features. [deepsea main text; Online Methods]
9. Trained only on the reference genome, DeepSEA predicted which allele was more DNase-sensitive at allelically imbalanced SNPs; for 6,726 confidently predicted variants (probability difference > 0.1), accuracy exceeded 95%. [deepsea main text]
10. For variant prioritization, DeepSEA used features |P(ref) − P(alt)| and log-odds differences, plus conservation scores; to avoid overestimating performance, cross-validation folds were contiguous chromosome regions, and GWAVA training variants and those within 2 kbp were excluded when evaluating GWAVA. [deepsea Online Methods "Functional SNP prioritization"]
11. Basset trained a deep CNN on about 2 million DNase I hypersensitive sites mapped in 164 cell types, using 600 bp of hg19 sequence per site, predicting accessibility in each cell type at once. [basset Results; Methods]
12. Basset one-hot encodes the sequence; first-layer filters act like PWMs; ReLU and max pooling follow; three convolution layers and two fully connected layers. [basset Fig. 1 legend; Methods "Deep CNN"]
13. Basset reached a mean AUC of 0.895 across cells versus 0.780 for gkm-SVM, and mean AUPRC 0.561 versus 0.322; the authors write that no tool was yet accurate enough to annotate large genomes de novo. [basset Results "Deep CNNs predict genome accessibility"]
14. Basset's test and validation sets were random draws of sites (71,886 test, 70,000 validation, 1,930,000 training), not held-out chromosomes. [basset Methods "Training, validation, and test sets"]
15. 45% of Basset's 300 first-layer filters matched known motifs in the CIS-BP database (q < 0.1); CTCF was the most predictive. [basset Results "Basset recovers known protein binding motifs"]
16. Basset defines, from in-silico saturation mutagenesis, a loss score (largest decrease from mutating a position) and a gain score (largest increase); loss scores correlated with PhyloP conservation (Pearson 0.188), loss plus gain 0.221. [basset Results; Methods "Comparison of Basset predictions to PhyloP"]
17. Basset's discussion contrasts CNNs, which keep positional relationships, with most sequence kernel methods that represent DNA as k-mer counts and discard position information. [basset Discussion]
18. Basset defines SNP accessibility difference (SAD) as the predicted accessibility difference between two alleles; SAD means were higher for likely causal GWAS SNPs (PICS probability ≥ 0.5) than for unlikely ones. [basset Results "Basset predicts greater accessibility changes…"]
19. Basset showed transfer: pretraining on 149 cell types and one pass over a new data set gave accuracy close to the full model. [basset Results "Leveraging large-scale models…"]
20. Enformer predicts 5,313 human and 1,643 mouse genomic tracks at 128-bp resolution from 196,608 bp of one-hot DNA, using 7 convolutional blocks and 11 transformer blocks. [enformer Methods "Model architecture"]
21. Convolution-based predecessors (Basenji2, ExPecto) could use elements only up to about 20 kb from the transcription start site; Enformer's attention reaches about 100 kb, covering an estimated 84% of high-confidence enhancer–gene pairs versus 47% within 20 kb. [enformer Main; Results]
22. Mean correlation for CAGE gene-expression prediction rose from 0.81 (Basenji2) to 0.85, a third of the way to the 0.94 estimated from experimental replicates. [enformer Results; Discussion]
23. Enformer's train/validation/test split partitioned homologous human and mouse regions together: 1 Mb regions were linked when they shared >100 kb of aligning sequence, and connected components were assigned at random to train, validation or test. [enformer Methods "Model training and evaluation"]
24. Enformer scores a variant by the difference between predictions for reference and alternative alleles; on fine-mapped GTEx eQTLs, random forests on Enformer features beat Basenji2 features in 47 of 48 tissues (mean auROC 0.729 → 0.747). [enformer Results "eQTL"; Methods]
25. A stated limitation: Enformer predicts only for cell types and assays in its training data and cannot generalize to new ones. [enformer Discussion]
26. Popejoy and Fullerton report that a 2009 analysis found 96% of GWAS participants were of European descent; in their 2016 update the non-European share rose to nearly 20%, mostly from Asian-ancestry studies, while people of African and Latin American ancestry, Hispanic people and indigenous peoples together were under 4% of samples. [popejoy "Data gathering"]
27. They give examples of consequences: for 25% of variants associated in European Americans with BMI, type 2 diabetes and lipid levels, association strength differs in at least one of five non-European populations; patients of African and Asian ancestry more often receive ambiguous results or variants of unknown significance. [popejoy "What's missed"; "New directions"]

## Equations

Motif scan (our simplified one-filter model: the first-layer convolution of DeepSEA's Online Methods, without the ReLU, followed by max pooling over all positions and a logistic output):
$$s(x)=\max_{i}\sum_{m=0}^{M-1}\sum_{n=1}^{4}W_{mn}\,X_{i+m,\,n},\qquad \hat p=\sigma\big(s(x)+b\big)$$
X: one-hot sequence (rows positions, columns A,C,G,T), W: M × 4 filter, i: start position, σ: logistic function, b: bias.

AUROC as a ranking probability:
$$\mathrm{AUROC}=P\big(s(x^{+})>s(x^{-})\big)$$
x⁺ a random positive, x⁻ a random negative; ties count one half.

Loss score from in-silico mutagenesis (Basset's definition, applied to the model logit):
$$\ell_i=f(x)-\min_{b\neq x_i} f\big(x^{(i\to b)}\big)$$
f: model output, x^(i→b): sequence x with base i changed to b.

## Worked example (example.py; synthetic, seed 19 — the only seed run; 1.4 s)

World: 8 "chromosomes" × 30 families × 8 members = 1920 sequences of 60 bp. Each family has a random parent; members carry 5% substitutions. Half the families are "active": every member gets the motif TGACTCA (5% substitutions inside it) at a random position. Labels are set per family: active → 1, but 20% of families have their label flipped (a family-level effect the motif cannot explain, standing in for influences outside the window).
Printed numbers:
- 1920 sequences, positive fraction 0.550, label agrees with motif in 0.787 of sequences.
- Random split (480 test): k-mer (4-mer counts + logistic regression) test AUROC 0.884 (train 0.948); motif scanner test 0.760 (train 0.771).
- Held-out chromosomes 6–7 (480 test): k-mer test 0.596 (train 0.975); scanner test 0.713 (train 0.806).
- Families with members on both sides of the random split: 221 of 240.
- AUROC of the true motif indicator itself: 0.785. So the random-split k-mer score of 0.884 is above what the motif can explain: it comes from memorising families.
- Learned filter consensus TGCCTCA versus planted TGACTCA (six of seven positions match).
- ISM on one held-out positive: motif copy at positions 40–46; the 7 positions with the largest loss scores are exactly 40–46; largest drop inside the motif 2.61 (logit units), elsewhere 0.00 (with one filter and max pooling only the best window matters).

## Exercises (with answers)

1. (Understanding) Why does a first-layer convolution filter on one-hot DNA behave like a position weight matrix? — Each window's score is a sum of one weight per position, picked by the base present; that is exactly a PWM score slid along the sequence (DeepSEA, Basset).
2. (Hand calculation) Positive scores 0.9, 0.6, 0.4; negative scores 0.5, 0.3. AUROC? — Pairs 3×2 = 6; positive higher in 5 (0.9 beats both, 0.6 beats both, 0.4 beats 0.3) → 5/6 ≈ 0.833.
3. (Boundary/counterexample) A model reaches AUROC 0.88 on a random split but 0.60 on held-out chromosomes. Is it a good regulatory model? — Not necessarily: near-copies of training sequences were in the random test set, so the high score may be memorisation (toy: 221 of 240 families straddled the split; k-mer 0.884 vs 0.596). Report the chromosome/homology-held-out score.
4. (Transfer/method choice) You train on a reference genome and data mostly from European-ancestry donors and want to score variants in another population. What do you check? — Evaluate per population; check that held-out data are not homologous to training regions; expect missing or rare variants in the reference data; treat predictions as hypotheses, not clinical results (Popejoy & Fullerton).
5. (Evidence judgment) A filter's ISM map shows big loss scores at seven adjacent positions matching a known motif. What does this show and not show? — Shows the model relies on those bases; does not prove the motif is causal in cells; needs experimental support (Basset compares with ChIP-seq and conservation).

## Chinese terminology

sequence-to-function model 序列到功能模型; regulatory activity 调控活性; chromatin accessibility 染色质可及性; transcription factor 转录因子; histone mark 组蛋白修饰; motif 基序; position weight matrix 位置权重矩阵; one-hot encoding 独热编码; convolution filter 卷积滤波器; max pooling 最大池化; k-mer k-mer（k 联核苷酸计数, keep "k-mer"）; in-silico (saturation) mutagenesis 计算机模拟（饱和）突变扫描; loss score 损失分; variant effect prediction 变异效应预测; allele 等位基因; reference genome 参考基因组; held-out chromosome 留出染色体; homologous sequence 同源序列; data leakage 数据泄漏; AUROC AUROC; genome-wide association study (GWAS) 全基因组关联研究; expression quantitative trait locus (eQTL) 表达数量性状位点; enhancer 增强子; transcription start site 转录起始位点; receptive field 感受野; ancestry 祖源; variant of unknown significance 意义未明的变异.

## Pitfalls for the writer

- Do not describe DeepVariant, SpliceAI or AlphaMissense results: not read.
- DeepSEA's 0.958 is a median across TFs on held-out chromosomes 8 and 9; Basset's 0.895 is a mean on a random split of sites. Do not rank the two models by these numbers: different data, tasks and splits.
- Enformer's 0.81 → 0.85 is CAGE expression correlation, not accuracy.
- No medical or genetic-testing advice. Variant scores are research predictions.
- The toy flips labels per family on purpose; say it is a deliberate design to create a family effect.
- The 20% label flip and all settings are invented.

## Checker corrections (independent AI check, 2026-12-04)

- DeepSEA's main text says noncoding variants are the majority of trait-associated SNPs. Noncoding is not the same as "outside genes" (introns are noncoding but inside genes); the article now says "noncoding DNA, the part that does not code for proteins".
- Claim 23: Enformer's Methods say training, validation and test used the same genomic intervals as Basenji2; the homology-aware split links 1 Mb human regions to 1 Mb mouse regions (a bipartite graph) with more than 100 kb of aligning sequence. The article now says Enformer reused Basenji2's split.
- Basset: the claim that Basset "popularised" motif recovery from filters is not in the source and was removed; the source supports that 45% of first-layer filters matched CIS-BP motifs.
