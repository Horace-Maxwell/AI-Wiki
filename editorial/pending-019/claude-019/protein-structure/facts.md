# protein-structure — fact sheet (batch 019)

## Scope

**This article answers:** what it means to predict a protein's three-dimensional structure from its
amino-acid sequence, how such predictions are scored, how AlphaFold 2 is built, and what the
predictions still cannot tell you. It covers the folding problem and the CASP blind assessment, the
coevolution signal in multiple sequence alignments, AlphaFold 2's components (MSA and pair
representations, the Evoformer with its triangle updates, the structure module with invariant point
attention, recycling, the FAPE loss), its CASP14 result, the RoseTTAFold reproduction, the AlphaFold
Protein Structure Database, and the limits: shallow alignments, disordered regions, multiple
conformations, complexes, and exactly what a per-residue confidence score does and does not mean.
A synthetic toy shows optimal superposition (Kabsch), RMSD, a GDT_TS-style score, a distance map, a
confidence score and a coevolution signal.

**Neighbouring topics (catalogue IDs):**
- Published, link: `attention`, `self-attention`, `multihead-attention` and `transformer` (the
  attention machinery AlphaFold uses), `equivariant-networks` (why the structure module is built
  around frames), `rigid-transformations`, `svd` and `orthogonal-matrices` (the superposition step),
  `covariance-correlation` (the coevolution score), `masked-language-modeling` (the masked-MSA
  objective), `self-distillation` and `knowledge-distillation` (the noisy-student stage),
  `representation-learning`, `uncertainty-calibration` and `calibration-metrics` (confidence
  scores), `benchmark-design` and `benchmark-contamination` (blind assessment and training cut-offs),
  `out-of-distribution`, `graph-neural-networks`, `message-passing`.
- Batch-019 siblings or unwritten, inline code only: `drug-discovery`, `genomics-ai`,
  `materials-discovery`, `scientific-discovery`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `alphafold2-nature-scoped-019` (new) | Jumper, Evans, Pritzel, Green, Figurnov, Ronneberger, Tunyasuvunakool, Bates, Žídek, Potapenko, Bridgland, Meyer, Kohl, Ballard, Cowie, Romera-Paredes, Nikolov, Jain, Adler, Back, Petersen, Reiman, Clancy, Zielinski, Steinegger, Pacholska, Berghammer, Bodenstein, Silver, Vinyals, Senior, Kavukcuoglu, Kohli, Hassabis, "Highly accurate protein structure prediction with AlphaFold", Nature 596:583–589 (2021), open access. Article HTML read as text: the whole Main section (two programmes, CASP14 accuracy, Fig. 1 and Fig. 2 captions, The AlphaFold network, Evoformer, End-to-end structure prediction, Training with labelled and unlabelled data, Interpreting the neural network, MSA depth and cross-chain contacts, Related work, Discussion) and the Methods sections on full algorithm details, IPA, inputs and data sources, training regimen, inference regimen and metrics. Supplementary Methods, the supplementary figures and tables, and the figures as images were not read. |
| `casp14-overview-scoped-019` (new) | Kryshtafovych, Schwede, Topf, Fidelis, Moult, "Critical Assessment of Methods of Protein Structure Prediction (CASP) — Round XIV", Proteins 89:1607–1617 (2021), author manuscript in PMC. HTML read as text: abstract, Introduction, Three-dimensional Protein Structure Modeling with the Figure 1–6 captions, the high-accuracy examples, the experimental-data-quality analysis, target-difficulty analysis, the flagellum and lattice-contact discussions, the GDT_TS to RMSD mapping paragraph, Other Modeling Categories (multimers and complexes, refinement, estimation of model accuracy, inter-residue contacts and distances) and the whole Discussion. The figures are images and were read through captions and the running text only; the supplementary PDF was not read. |
| `rosettafold-3track-scoped-019` (new) | Baek, DiMaio, Anishchenko, Dauparas, Ovchinnikov, Lee, Wang, Cong, Kinch, Schaeffer, Millán, Park, Adams, Glassman, DeGiovanni, Pereira, Rodrigues, van Dijk, Ebrecht, Opperman, Sagmeister, Buhlheller, Pavkov-Keller, Rathinaswamy, Dalwadi, Yip, Burke, Garcia, Grishin, Adams, Read, Baker, "Accurate prediction of protein structures and interactions using a 3-track neural network", Science 373:871–876 (2021), author manuscript in PMC (CC BY 4.0). HTML read as text: abstract, the opening sections on the five AlphaFold2 ideas reported at CASP14, the two-track and three-track results with the Fig. 1 caption, the timing paragraph, the disease-protein modelling paragraph, the protein-complex section with the Fig. 4 caption, and the closing paragraph. The Methods, tables S1–S4 and supplementary figures were not read. |
| `alphafold-db-scoped-019` (new) | Varadi, Anyango, Deshpande, Nair, Natassia, Yordanova, Yuan, Stroe, Wood, Laydon, Žídek, Green, Tunyasuvunakool, Petersen, Jumper, Clancy, Green, Vora, Lutfi, Figurnov, Cowie, Hobbs, Kohli, Kleywegt, Birney, Hassabis, Velankar, "AlphaFold Protein Structure Database: massively expanding the structural coverage of protein-sequence space with high-accuracy models", Nucleic Acids Research 50(D1):D439–D444 (2022), open access. PMC HTML read as text: abstract, Introduction, the data-content and length-range paragraphs, the pLDDT confidence section with its four bands, the Predicted Aligned Error section, the download and web-interface sections with the Figure 1–3 captions, and the Conclusion. Figures as images and the reference list were not read. |

Notes consulted for orientation only: none from the user's Obsidian vault (the available sets cover
robotics and causal inference).

Not read (not cited): Lin et al. 2023 on ESMFold, and the ESM-2 preprint — bioRxiv answered HTTP 429
and no other legitimate open copy was found, so protein language models are mentioned only as a
direction the read sources themselves name; Tunyasuvunakool et al. 2021 (the human-proteome
companion paper); the two CASP14 assessor papers; Senior et al. 2020 on CASP13 AlphaFold; the
AlphaFold-Multimer preprint; Mariani et al. on lDDT and Zemla on LGA (the metric papers); any
AlphaFold 3 or post-2023 system.

## Key claims

1. The task: predict the three-dimensional coordinates of a protein's atoms from its amino-acid
   sequence. Two earlier programmes attacked it, one simulating physical interactions and one
   reading evolutionary history, and both fell far short of experimental accuracy when no close
   homologue had been solved. [Jumper Main, opening]
2. CASP is a community blind test: every two years, sequences of proteins whose experimental
   structures are not yet public are released, participants return models within three weeks
   (servers within 72 hours), and independent assessors score them. [Kryshtafovych Introduction]
3. CASP14 (2020) had 97 groups from 19 countries testing 215 methods and submitting over 67,000
   predictions; 52 experimental structures arrived in time, 42 by X-ray crystallography, seven by
   cryo-electron microscopy and three by NMR, released as 68 modelling targets and reorganised into
   96 evaluation units. [Kryshtafovych Introduction]
4. CASP grades backbone agreement with GDT_TS, a multi-scale measure of how close a model's Cα
   atoms are to the experimental ones; above about 50 on that scale the fold is usually correct.
   [Kryshtafovych Figure 1 caption and text]
5. In CASP14 the best-model trend line started near GDT_TS 95 for easy targets and finished near 85
   for the hardest, where previous CASP trend lines reached only about 90 at the easy end; about
   two-thirds of the 96 targets exceeded that practical ceiling and were judged competitive with
   experiment. [Kryshtafovych text around Figure 1]
6. The assessors state that one group's deep-learning method, AlphaFold2, delivered structures
   rivalling experimental ones, and that in this sense the classical protein-folding problem is
   solved for single, ordered proteins. [Kryshtafovych abstract, Discussion]
7. For only four CASP14 targets did another group obtain a higher GDT_TS than AlphaFold2, though
   other groups also improved substantially and CASP14 servers matched the best CASP13 performance.
   [Kryshtafovych text]
8. A GDT_TS of 90 corresponds to roughly 1.5 Å Cα-RMSD and 80 to about 2.5 Å, over a larger set of
   CASP14 models. [Kryshtafovych "Traditionally, CASP has used…" paragraph]
9. AlphaFold's own numbers on CASP14 domains: median backbone accuracy 0.96 Å r.m.s.d.95 (Cα RMSD
   at 95% residue coverage; 95% confidence interval 0.85–1.16 Å) against 2.8 Å (2.7–4.0 Å) for the
   next best method, and all-atom accuracy 1.5 Å (1.2–1.6 Å) against 3.5 Å (3.1–4.2 Å). A carbon
   atom is about 1.4 Å wide. [Jumper Main; Fig. 1a n = 87 domains out of 146 entries]
10. On recent PDB chains released after the training cut-off and filtered for redundancy, the median
    backbone RMSD was 1.46 Å (1.40–1.56 Å) over 3,144 chains. [Jumper Fig. 2a caption]
11. AlphaFold's network takes the sequence plus an MSA of homologues, and optional template
    structures. MSAs are built with jackhmmer and HHBlits; searches are tuned for high recall, so
    spurious matches appear and that matches training conditions. [Jumper Methods "Inputs and data sources"]
12. The trunk keeps two arrays: an $N_{\text{seq}}\times N_{\text{res}}$ MSA representation and an
    $N_{\text{res}}\times N_{\text{res}}$ pair representation of residue pairs. [Jumper "The AlphaFold network"]
13. The Evoformer treats structure prediction as graph inference in 3D space, with edges between
    nearby residues; the pair representation holds the relation between residues.
    [Jumper "Evoformer"]
14. The MSA representation updates the pair representation through an element-wise outer product
    summed over sequences, applied in every block rather than once, and pair logits are projected
    back to bias the MSA attention, closing the loop. [Jumper "Evoformer"]
15. Pair updates are organised around triangles of edges because a pairwise description must satisfy
    constraints such as the triangle inequality on distances; there is a triangle self-attention
    with an extra logit for the missing edge, and a non-attention "triangle multiplicative update"
    that uses two edges to update the third. Either alone can produce high-accuracy structures; the
    combination is more accurate. [Jumper "Evoformer"]
16. The structure module represents the backbone as $N_{\text{res}}$ independent rotations and
    translations, one per residue ("residue gas"), initialised at the identity and the origin. The
    chain constraint is broken during refinement, so loop closure never has to be solved; peptide
    geometry is enforced only by a violation loss and a final Amber relaxation.
    [Jumper "End-to-end structure prediction"]
17. Invariant point attention augments queries, keys and values with 3D points in each residue's
    local frame, so the result is invariant to global rotation and translation and biased toward
    spatial locality. [Jumper "End-to-end structure prediction", Methods "IPA"]
18. The main loss, frame-aligned point error (FAPE), compares predicted and true atom positions
    under many alignments, one per residue frame, with a clamped L1 penalty; it is also AlphaFold's
    main source of chirality. [Jumper "End-to-end structure prediction"]
19. Outputs are fed back into the same modules several times ("recycling"), which adds markedly to
    accuracy for little extra training time. [Jumper "The AlphaFold network"]
20. Training used PDB structures released up to 30 April 2018, chains sampled in inverse proportion
    to cluster size at 40% identity, random 256-residue crops, batches of 128 on 128 TPU v3 cores,
    about one week of training plus about four days of fine-tuning. [Jumper Methods "Training regimen"]
21. Besides FAPE, training uses a distogram cross-entropy loss, a BERT-style masked-MSA loss trained
    jointly rather than pre-trained, a per-residue binned lDDT-Cα prediction, and side-chain and
    violation losses. [Jumper Methods "Training regimen", "Training with labelled and unlabelled data"]
22. Accuracy was improved further by noisy-student self-distillation: predict about 350,000 diverse
    Uniclust30 sequences with a trained network, filter to high-confidence predictions, and retrain
    from scratch on a mixture of PDB and those predictions (the Methods give 355,993 sequences and a
    75%/25% sampling mix). [Jumper "Training with labelled and unlabelled data", Methods]
23. Reading one structure module per Evoformer block gives a trajectory of 192 intermediate
    structures over 48 blocks and 4 recycling iterations; for hard targets such as SARS-CoV-2 ORF8
    (T1064) the network rearranges secondary structure for many layers, while for others (T1024) it
    finds the answer in the first few. [Jumper "Interpreting the neural network", Fig. 4b caption]
24. AlphaFold's accuracy drops substantially when the median MSA depth falls below roughly 30
    sequences, and gains above about 100 sequences are small. [Jumper "MSA depth and cross-chain contacts"]
25. Removing the BFD database from the MSA search cost 0.4 GDT on CASP14 targets, removing MGnify
    0.7 GDT, and removing both 6.1 GDT, with a few targets changing by more than 20 GDT.
    [Jumper Methods "Inputs and data sources"]
26. AlphaFold is much weaker for proteins whose shape is made mostly by contacts with other chains,
    typically bridging domains in larger complexes, although it often predicts intertwined homomers
    well. [Jumper "MSA depth and cross-chain contacts"]
27. Confidence outputs: pLDDT is a per-residue prediction of lDDT-Cα, and pTM is an estimate of the
    chain's TM-score, obtained from a linear projection of the pair representation. The published
    fits are lDDT-Cα = 0.997 × pLDDT − 1.17 with Pearson r = 0.76, and TM-score = 0.98 × pTM + 0.07
    with r = 0.85, both over 10,795 chains. [Jumper Fig. 2c, 2d captions]
28. lDDT measures local distance agreement, so a model whose individual domains are right but whose
    relative placement is wrong keeps a high lDDT; that is the stated motivation for using it.
    [Varadi pLDDT section; Jumper Methods "Metrics"]
29. AlphaFold DB stores pLDDT in the B-factor field and uses four bands: 90 and above is very high
    confidence, 70 to 90 confident, 50 to 70 low, below 50 very low. Very low scores correlate with
    a high propensity for intrinsic disorder. [Varadi pLDDT section]
30. The predicted aligned error (PAE) gives the expected positional error at residue x when
    prediction and truth are aligned on residue y. It is asymmetric, measured in ångströms and
    capped at 31.75 Å, and is the output to consult before trusting the relative position of two
    domains. [Varadi PAE section]
31. The structure gap that motivated the database: UniProt archived almost 220 million unique
    protein sequences while the PDB held just over 180,000 experimental structures for more than
    55,000 distinct proteins. [Varadi Introduction]
32. The first release of AlphaFold DB held over 360,000 predicted structures across 21 model-organism
    proteomes, for sequences of 16 to 2,700 residues, excluding isoforms and non-standard amino
    acids, with a plan to pass one million and then cover more than 100 million UniRef90
    representatives. [Varadi abstract, data content, Conclusion]
33. Speed: AlphaFold produces coordinates directly, taking GPU minutes to hours. With ensembling off
    a single model needs about 0.6 min at 256 residues, 1.1 min at 384 and 2.1 h at 2,500 residues;
    memory grows roughly as the square of the length. [Jumper Discussion, Methods "Inference regimen"]
34. RoseTTAFold reproduced the result outside DeepMind. Its authors list the five AlphaFold2 ideas
    presented at CASP14 — starting from MSAs rather than processed covariance features, attention in
    place of 2D convolution, a two-track architecture passing information between a 1D sequence
    track and a 2D distance-map track, an SE(3)-equivariant transformer refining coordinates
    directly, and end-to-end learning through all layers. [Baek opening]
35. Their best network adds a third track at the 3D coordinate level; it beat the top CASP14 server
    groups and the second-ranked human group on CASP14 targets by average TM-score, but still did
    not match AlphaFold2. [Baek results, Fig. 1B caption]
36. RoseTTAFold's correlation between alignment depth and accuracy is lower than for trRosetta and
    other CASP14 methods, as it is for AlphaFold2. [Baek results]
37. RoseTTAFold's cost: after about 1.5 hours of sequence and template search, the end-to-end
    version needs about 10 minutes on an RTX2080 GPU for backbone coordinates of proteins under 400
    residues; the pyRosetta version needs 5 minutes of network time plus about an hour of all-atom
    structure generation on 15 CPU cores. [Baek results]
38. Because the network handles chain breaks, feeding it two or more sequences predicts complexes
    directly, skipping the usual build-then-dock procedure; complex models took about 30 minutes on
    one GPU and many reached TM-score above 0.8. More paired sequences gave more accurate rigid-body
    placement, which the authors attribute to residue-residue coevolution between the chains.
    [Baek complexes section]
39. Coevolution has a long history in CASP: contact prediction accuracy on the most confident
    long-range contacts sat near 20% from 2000 to 2014, nearly doubled to just under 50% in 2016
    with better classical statistical methods, and reached around 70% in 2018 with deep
    convolutional networks, which produced CASP13's jump in 3D accuracy. In CASP14 binary contact
    accuracy did not improve further; effort moved to predicted distance distributions.
    [Kryshtafovych "Inter-residue Contacts and Distances"]
40. CASP14 showed almost no fall-off in accuracy as alignment depth decreased for the hardest (free
    modelling) targets, unlike CASP12 and CASP13; the assessors note AlphaFold's own finding of a
    remaining dependence below 30 sequences, with a wide spread. [Kryshtafovych Discussion, Figure 6]
41. Limits the assessors name: progress on complexes was small, most targets are obligate
    assemblies, and conformational change on binding plus intertwining of chains remain major
    challenges; two CASP14 targets changed conformation substantially on complex formation.
    [Kryshtafovych "Multimers and protein complexes"]
42. A CASP14 target that scored poorly (T1047s1) is a subunit of a 52-mer flagellum whose monomer
    conformation is shaped by its neighbours, including a domain swap; participants modelled it in
    isolation, so the mismatch is not a computational failure. [Kryshtafovych text]
43. Low scores can also come from the experiment: agreement fell with X-ray resolution and was
    lowest for cryo-EM targets, two of three NMR targets scored very low, and of 105 residues where
    models differed from experiment in a refinement subset, 64 lay near crystal lattice contacts.
    [Kryshtafovych Figure 4 text, lattice-contact paragraph]
44. On disorder and dynamics the assessors say CASP data are limited, that AlphaFold2 sometimes
    produces a variety of structures for locally disordered regions, and that the field lacks
    experimental data to assess performance; short-timescale dynamics stay with molecular dynamics.
    [Kryshtafovych Discussion]
45. AlphaFold2's self-reported per-residue errors scored 0.91 on CASP14 (average normalised accuracy
    in estimated Cα error, maximum 1.0), while general model-accuracy-estimation methods failed to
    pick AlphaFold models as best in a real SARS-CoV-2 modelling exercise. [Kryshtafovych EMA section]
46. CASP14 models were already useful to experimentalists: three difficult structures were solved by
    molecular replacement with CASP14 models, one from a low-resolution cryo-EM map, and a
    post-CASP test found only two tested targets lacked models good enough for molecular
    replacement. [Kryshtafovych Discussion]
47. AlphaFold is trained to produce the structure most likely to appear in a PDB entry, and handles
    underspecified conditions, for example modelling a haem-binding region accurately without the
    haem. [Jumper Discussion; Kryshtafovych Discussion on zinc and haem targets]
48. The assessors' caution about interpretation: at this accuracy there are far more atomic
    configurations than exist in the PDB, so the network generalises rather than pattern-matches,
    but it does not learn a force field in the usual sense. [Kryshtafovych Discussion]

## Equations

Optimal superposition, root-mean-square deviation after it:

$$\mathrm{RMSD}=\min_{R\in SO(3),\,t\in\mathbb R^3}\sqrt{\frac1N\sum_{i=1}^{N}\lVert Rx_i+t-y_i\rVert^2}$$

$x_i$: predicted coordinate of residue $i$; $y_i$: the experimental one; $N$: residues scored; $R$:
a rotation; $t$: a translation. The minimum is what makes RMSD a measure of shape rather than of
placement.

The Kabsch solution, used in the code:

$$H=\sum_i (x_i-\bar x)(y_i-\bar y)^{\mathsf T}=U\Sigma V^{\mathsf T},\qquad R=V\,\mathrm{diag}(1,1,\det(VU^{\mathsf T}))\,U^{\mathsf T}$$

$H$: the 3×3 cross-covariance of the two centred point sets; $U\Sigma V^{\mathsf T}$: its singular
value decomposition; the determinant term flips the last axis when needed so that $R$ is a rotation
and not a reflection.

A GDT_TS-style score, as computed in the example (simplified; CASP refits the superposition for
each cutoff):

$$\mathrm{GDT}=\frac{100}{|\mathcal C|}\sum_{c\in\mathcal C}\frac{1}{N}\big|\{i:\lVert Rx_i+t-y_i\rVert\le c\}\big|,\qquad \mathcal C=\{1,2,4,8\}\ \text{Å}$$

$\mathcal C$: the distance cutoffs in ångströms; the score is the mean over cutoffs of the share of
residues inside each one, in percent.

Published calibration of the confidence scores:

$$\text{lDDT-C}\alpha \approx 0.997\,\text{pLDDT}-1.17,\qquad \text{TM-score}\approx 0.98\,\text{pTM}+0.07$$

Least-squares fits over 10,795 chains, with Pearson correlations 0.76 and 0.85.

Coevolution score from a sequence alignment, as computed in the example:

$$S_{ij}=\big\lVert \big(C^{-1}\big)_{ij}\big\rVert_F,\qquad S'_{ij}=S_{ij}-\frac{\bar S_i\,\bar S_j}{\bar S}$$

$C$: the covariance matrix of one-hot encoded alignment columns, with a ridge term added; $(\cdot)_{ij}$:
the $q\times q$ block for residues $i$ and $j$; $\lVert\cdot\rVert_F$: the Frobenius norm;
$\bar S_i$, $\bar S$: row and overall means, whose product is subtracted as the average product
correction.

## Worked example (example.py; synthetic, seed 2102, under 0.1 s)

Toy structure: 64 residues, one point each standing in for a Cα atom. Residues 0–25 form one helix,
26–29 a turn, 30–55 a second helix packed 9.5 Å away and antiparallel, and 56–63 a wandering tail
that stands in for a disordered region. The "prediction" adds 0.45 Å of noise per coordinate, turns
everything from residue 30 on by 7° about the turn (a packing error), displaces the tail by 6 Å per
coordinate, then applies an arbitrary rotation and translation to the whole chain.

Printed numbers the prose may quote:

- 64 residues, 56 in the folded part, 8 in the tail.
- RMSD before superposition 41.99 Å.
- Superposed on all residues: RMSD 4.87 Å; GDT_TS-style score 66.4.
- Superposed on the folded part: RMSD 1.37 Å there, 13.57 Å on the tail; GDT_TS-style score on the
  folded part 83.5.
- Superposed on the first helix: RMSD 0.66 Å on that helix, 2.48 Å on the second.
- Mean absolute distance-map error: 0.40 Å within helix 1, 0.45 Å within helix 2, 1.30 Å between the
  helices, 5.70 Å on the tail rows.
- Synthetic confidence score: mean 90.3 in the folded part, 17.6 in the tail; correlation with the
  local distance-map error −0.99. Keeping the 56 residues scored at least 70 gives RMSD 1.37 Å
  instead of 4.97 Å (that 4.97 Å is measured over all 64 residues after superposing on the folded
  part, so it is not the same quantity as the 4.87 Å above).
- Alignment: 1500 sequences, 64 columns, 4 letters; 42 contacts at least 6 residues apart; 33
  directly coupled column pairs (a spanning tree of the contact graph); 9 pairs two coupling steps
  apart that are not contacts; 1711 candidate pairs, of which 0.025 are contacts, the score a random
  ranking gets.
- Covariance score: precision 1.000 at the top 12 pairs (L/5), 0.722 at the top 36, including 1 of
  the 9 indirect pairs.
- Inverse-covariance score: precision 1.000 at the top 12, 0.750 at the top 36, including 0 of the 9
  indirect pairs.

What the toy shows, in order: RMSD is meaningless before superposition; one badly placed tail of 8
residues raises the whole-chain RMSD from 1.37 Å to 4.87 Å, which is why CASP reports domain scores
and why lDDT was designed to be local; a distance map needs no superposition and separates "each
helix is right" (0.40 and 0.45 Å) from "the two are placed wrongly relative to each other" (1.30 Å),
which is what the predicted aligned error is for; a per-residue confidence score that tracks local
error can be used to trim a model before measuring it; and correlated alignment columns recover
contacting residue pairs, with a precision-matrix score keeping transitively correlated non-contacts
out of its top list.

## Exercises (with answers)

1. **Understanding.** Why does CASP release sequences before the experimental structures are public,
   and why does that matter more for a learned predictor than for a physics simulation?
   *Answer.* Because the test has to be blind. A learned predictor is fitted on known structures, so
   if the answer is already in the PDB the score measures retrieval, not prediction. CASP picks
   proteins whose structures are about to be released, gives participants three weeks (72 hours for
   servers) and has independent assessors score the results. AlphaFold's own paper reinforces the
   point by reporting a second evaluation on PDB chains released after its training cut-off.

2. **Hand calculation.** A 100-residue prediction has 90 residues within 0.8 Å of the truth after
   superposition and 10 at 9 Å. Compute the whole-chain RMSD and the GDT_TS-style score with cutoffs
   1, 2, 4 and 8 Å. Then recompute both over the 90 good residues only.
   *Answer.* Mean squared deviation
   $=(90\times0.8^2+10\times9^2)/100=(57.6+810)/100=8.676$ Å², so RMSD $=\sqrt{8.676}\approx2.95$ Å.
   The 10 bad residues are outside every cutoff, the 90 good ones inside every cutoff, so each term
   is 0.90 and the score is 90.0. Over the 90 good residues alone, RMSD $=0.8$ Å and the score is
   100.0. Ten percent of the chain nearly quadrupled the RMSD while costing the GDT-style score ten
   points: that is the difference between a quadratic average and a counting measure.

3. **Boundary and counterexample.** A model of a two-domain protein reports pLDDT above 90 for every
   residue, yet the two domains sit at the wrong angle to each other. Is the confidence score wrong?
   *Answer.* No. pLDDT predicts lDDT-Cα, which measures local distance agreement; AlphaFold DB says
   explicitly that it should be used to judge confidence within a single domain, because lDDT can
   stay high when individual domains are accurate and their relative position is not. The output to
   consult for the relative placement is the predicted aligned error, which gives the expected error
   at residue x when the structures are aligned on residue y and is asymmetric. In the toy run the
   same split appears: 0.40 and 0.45 Å of distance error inside each helix against 1.30 Å between
   them.

4. **Evidence judgment.** A summary states that CASP14 "solved protein folding". What exactly did
   the assessors claim, and which of their own caveats would you attach?
   *Answer.* They wrote that deep-learning methods from one group delivered structures rivalling
   experimental ones, and that this solves the classical folding problem for single, ordered
   proteins. Their own caveats: progress on complexes was small, conformational change on binding
   and intertwined chains remain hard, CASP data on disorder and dynamics are limited, some low
   scores reflect experimental uncertainty rather than model error, and one poor target was a
   flagellum subunit whose shape is set by its 52 neighbours. AlphaFold adds that accuracy falls
   below about 30 aligned sequences and that chains shaped mainly by other chains are much weaker.

5. **Transfer and method choice.** You have a 300-residue sequence from a sparsely sequenced organism
   with only about 15 homologues findable. What accuracy would you expect, what would you check
   first, and what would you do to improve the input?
   *Answer.* Expect degraded accuracy: AlphaFold reports a substantial drop below roughly 30
   sequences of median MSA depth, with small gains above about 100. Check the per-residue confidence
   before anything else, and the pairwise error plot if the chain looks multi-domain. To improve the
   input, search metagenomic databases: removing BFD cost 0.4 GDT on CASP14 targets, removing MGnify
   0.7, and removing both 6.1, with some targets moving more than 20 GDT, so having at least one
   metagenomic source matters most for sequence families that are thin in UniRef.

6. **Understanding.** In the toy alignment, a covariance score and an inverse-covariance score both
   get the top 12 pairs right, but they differ at the top 36. What causes the difference, and why
   does it matter for contact prediction from real alignments?
   *Answer.* The toy couples columns along a spanning tree of the contact graph, so a pair two steps
   apart (i to j to k) is correlated even when i and k are far apart in space. Plain covariance
   cannot tell a direct coupling from this transitive one: it put 1 of the 9 such pairs in its top
   36 and scored 0.722, against 0.750 and none for the inverse covariance, which conditions on all
   other columns. Real alignments have the same problem at much larger scale, which is why
   coevolution methods invert a covariance estimate and apply an average product correction. The
   toy difference is one or two pairs, so read it as a mechanism, not a measured effect size.

## Chinese terminology

| English | Chinese |
|---|---|
| protein | 蛋白质 |
| protein structure prediction | 蛋白质结构预测 |
| amino acid | 氨基酸 |
| residue | 残基 |
| sequence | 序列 |
| backbone | 主链 |
| side chain | 侧链 |
| Cα atom | Cα 原子 |
| fold | 折叠 |
| the folding problem | 折叠问题 |
| domain | 结构域 |
| helix | 螺旋 |
| turn | 转角 |
| disordered region | 无序区域 |
| intrinsic disorder | 内在无序 |
| conformation | 构象 |
| complex (of chains) | 复合物 |
| homomer | 同源多聚体 |
| multiple sequence alignment (MSA) | 多序列比对 |
| homologue | 同源物 |
| template | 模板 |
| coevolution | 共进化 |
| contact | 接触 |
| contact prediction | 接触预测 |
| distance map / distogram | 距离图 / 距离分布图 |
| pair representation | 成对表示 |
| triangle update | 三角更新 |
| structure module | 结构模块 |
| invariant point attention | 不变点注意力 |
| equivariance | 等变性 |
| recycling | 循环回收 |
| frame-aligned point error | 坐标系对齐点误差 |
| self-distillation | 自蒸馏 |
| superposition | 叠合 |
| root-mean-square deviation (RMSD) | 均方根偏差 |
| TM-score | TM 分数 |
| GDT_TS | GDT_TS |
| lDDT | lDDT |
| pLDDT | pLDDT |
| predicted aligned error (PAE) | 预测对齐误差 |
| blind assessment | 盲测评估 |
| Protein Data Bank (PDB) | 蛋白质数据库（PDB） |
| proteome | 蛋白质组 |
| X-ray crystallography | X 射线晶体学 |
| cryo-electron microscopy | 冷冻电子显微镜 |
| NMR | 核磁共振 |
| molecular replacement | 分子置换 |
| molecular dynamics | 分子动力学 |
| ångström (Å) | 埃 |

## Pitfalls for the writer

- "Solved" is the assessors' word about single, ordered proteins, in CASP14. Keep the qualifier and
  keep their caveats about complexes, disorder and experimental uncertainty next to it.
- Do not mix the metrics. 0.96 Å is a median r.m.s.d.95 on 87 CASP14 domains; 1.46 Å is a median on
  3,144 recent PDB chains; GDT_TS 90 maps to about 1.5 Å only approximately, per CASP14.
- pLDDT predicts lDDT-Cα, a local measure. It is not a probability, not a global accuracy and not a
  statement about relative domain placement. The PAE is the output for that.
- The example's GDT_TS-style score uses one global superposition; CASP's GDT_TS refits per cutoff.
  Say "GDT_TS-style" and explain the simplification.
- The example's confidence score is invented and built from the local distance error on purpose; it
  is not a trained predictor and the −0.99 correlation is a property of that construction.
- RoseTTAFold's title in the PMC author manuscript says "3-track neural network"; the Science volume
  is 373, first page 871, 2021. It did not match AlphaFold2 on CASP14 and says so.
- AlphaFold DB's first-release numbers (over 360,000 structures, 21 proteomes) are from the 2022 NAR
  paper. Its stated plans for one million and 100 million are plans in that paper; do not report
  later database sizes, which were not read.
- Protein language models such as ESMFold were not read for this article. Mention them only as a
  direction, with no numbers.
- No medical claims. Structures help interpret disease mutations, which Baek et al. illustrate with
  693 modelled domains, over a third at predicted lDDT above 0.8; that is not a clinical result.
- The coevolution toy's 4-letter alphabet, tree couplings and 1500 sequences are all invented. Do
  not present the precision numbers as contact-prediction performance.

## Checker corrections (independent AI check, 2026-12-04)

These correct statements above; the research record itself is left unchanged.

1. **Code comment contradicted the code.** The header comment in `example.py` described "a 12-degree
   hinge error at the linker" while the code applies `np.deg2rad(7.0)`. The comment now says
   7 degrees, which is what the prose always said. Printed output is unchanged.
2. **Dead variable removed.** `error = np.linalg.norm(fit_core - truth, axis=1)` was computed and
   never used; it is gone. Printed output is unchanged.
3. **"Single, ordered proteins" is the Discussion's wording.** The CASP14 abstract says the result
   is "a solution to the classical protein folding problem, at least for single proteins"; the
   qualifier "ordered" appears in the Discussion. The locator in both articles is now the
   Discussion.
4. **GDT_TS to RMSD mapping locator.** The statement that GDT_TS 90 is roughly 1.5 Å Cα-RMSD and
   GDT_TS 80 about 2.5 Å comes from the paragraph comparing GDT_TS with RMSD (Supplementary
   Figure 1 is cited there), not from the Discussion.
5. **"At least two" conformational changes.** Kryshtafovych et al. write that "at least two of the
   other CASP14 targets undergo substantial conformational changes on complex formation"; the
   articles now say "at least two".
6. **PAE asymmetry.** Varadi et al. define PAE as the expected positional error at residue x when
   the structures are aligned on residue y, but do not use the word asymmetric. The articles now say
   only that the value depends on which residue the alignment uses, which follows from the
   definition.
7. **Direct complex prediction is RoseTTAFold's.** The claim that feeding two or more sequences
   predicts a complex directly belongs to Baek et al.'s three-track network; no paper read here
   reports it for AlphaFold, so the articles attribute it to that network only.
8. Everything else checked held, including the CASP14 participation and target counts, the trend-line
   figures and the two-thirds share, the "four targets" statement, AlphaFold's r.m.s.d.95 figures,
   the 10,795-chain pLDDT and pTM fits, the MSA-depth thresholds and database ablations, the ASE
   0.91 figure, and the AlphaFold database bands, PAE cap and coverage numbers.
