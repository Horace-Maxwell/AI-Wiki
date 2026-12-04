# remote-sensing — fact sheet (batch 019)

## Scope

**This article answers:** what is special about machine learning on satellite and aerial images. It covers sensors, spectral bands and spatial resolution (Sentinel-2 as described in the EuroSAT paper; NDVI from NASA's Earth Observatory); patch-based land-cover classification and benchmark datasets (EuroSAT; UC Merced, AID, SAT-6, BCS as named in EuroSAT; fMoW, BigEarthNet, NAIP, SpaceNet as used by SatMAE); spatial autocorrelation and why random pixel splits overstate accuracy (Ploton et al. 2020); cloud cover and compositing; label scarcity and self-supervised pretraining on imagery (SatMAE); and change detection in outline (post-classification comparison as demonstrated in EuroSAT). A synthetic example builds a 72 × 72 five-band image with blob-shaped land cover, computes NDVI, compares random-pixel and spatial-block cross-validation, adds clouds and a two-date composite, and compares two simple change detectors.

**Neighbouring topics (catalogue IDs):**
- Published, link: `image-classification`, `semantic-segmentation`, `object-detection`, `transfer-learning`, `masked-autoencoders`, `vision-transformers`, `contrastive-learning`, `semi-supervised-learning`, `cross-validation`, `data-leakage`, `out-of-distribution`, `domain-adaptation`, `knn`, `random-forests`, `gaussian-processes`, `data-labeling`, `climate-ai`, `weather-forecasting`, `concept-drift` (drift detection over time, a different sense of "change detection"), `resnet`.
- Sibling, inline code: `agriculture-ai` (crop yield and plant disease; uses NDVI as an input).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `helber-eurosat-2019-scoped-019` (new) | P. Helber, B. Bischke, A. Dengel, D. Borth, "EuroSAT: A Novel Dataset and Deep Learning Benchmark for Land Use and Land Cover Classification", arXiv:1709.00029v2 (1 Feb 2019). pdftotext (plain and layout), read in full: abstract, I introduction, II related work (datasets, methods), III dataset acquisition incl. Table I (13 Sentinel-2 bands), IV benchmarking (Tables II–IV, Fig. 8 confusion matrix, band evaluation, Fig. 9 by caption), V applications (change detection, mapping assistance), VI conclusion. References skimmed only. |
| `ploton-spatial-validation-2020-scoped-019` (new; shared with `agriculture-ai`) | P. Ploton et al., "Spatial validation reveals poor predictive performance of large-scale ecological mapping models", Nature Communications 11:4540 (2020), CC BY 4.0, Europe PMC full-text XML (PMC7486894) converted to text. Read: abstract, introduction, results, discussion, methods (reference data, covariates incl. Table 1, filtering, three CV strategies, coordinate prediction). Supplementary figures not read. |
| `cong-satmae-2022-scoped-019` (new) | Y. Cong, S. Khanna, C. Meng, P. Liu, E. Rozi, Y. He, M. Burke, D. B. Lobell, S. Ermon, "SatMAE: Pre-training Transformers for Temporal and Multi-Spectral Satellite Imagery", NeurIPS 2022, arXiv:2207.08051v3 (15 Jan 2023). pdftotext read: abstract, §1–4 (introduction, related work, MAE background, temporal and multi-spectral SatMAE), §5 experiments incl. Tables 1–9 (Tables 6–9 checked in layout mode), §6 conclusion, broader impact. Appendices not read. |
| `nasa-measuring-vegetation-2000-scoped-019` (new; shared with `agriculture-ai`) | J. Weier and D. Herring, "Measuring Vegetation (NDVI & EVI)", NASA Earth Observatory, 30 Aug 2000, now at science.nasa.gov/earth/earth-observatory/measuring-vegetation-ndvi-evi/. HTML read in full. |
| `you-deep-gp-crop-yield-2017-scoped-019` (new; shared with `agriculture-ai`) | You et al., AAAI-17, author-hosted PDF read in full (see agriculture-ai facts). Used here only for: remote-sensing images are multispectral bird's-eye views unlike ImageNet; per-band histograms; spatially correlated errors handled by a GP. |

Not read / refused: the USGS Landsat 9 mission page returned HTTP 403 to curl and was left unread (no workaround attempted); no Landsat facts are used. ESA Sentinel-2 user handbook not consulted; Sentinel-2 facts come from EuroSAT's Section III and Table I (a paper, dated 2019). MAE (He et al.) is cited in SatMAE; the wiki's `masked-autoencoders` article covers it; not re-read. Change-detection surveys not read; change detection is kept to what EuroSAT demonstrates plus the toy.

Notes consulted for orientation only: none from the user's Obsidian vault.

## Key claims

1. Land use and land cover classification aims to label the physical land type or how land is used (e.g., residential, industrial). [eurosat §I]
2. ESA's Copernicus and NASA's Landsat make satellite data freely available; Sentinel-2 data are open for commercial and non-commercial use. [eurosat §I, §III]
3. Sentinel-2A (launched June 2015) and Sentinel-2B (March 2017) form a two-satellite constellation; their Multispectral Imager covers 13 bands; together they revisit almost all land about every five days; spatial resolution up to 10 m per pixel. [eurosat §III]
4. Table I: bands B02 blue (490 nm), B03 green (560 nm), B04 red (665 nm) and B08 NIR (842 nm) are 10 m; red-edge B05–B07, B8A and SWIR B11 (1610 nm), B12 (2190 nm) are 20 m; B01 aerosols, B09 water vapour, B10 cirrus are 60 m and intended for atmospheric correction. [eurosat Table I, §III]
5. Sentinel-2 provides about 1.6 TB of compressed images per day, yet supervised learning is restricted by the lack of labelled ground truth. [eurosat §III.B]
6. Earlier datasets: UC Merced (21 classes, 100 images each, about 30 cm aerial RGB); AID (30 classes, 200–400 images per class); SAT-6 (6 classes, 1 m, 28 × 28 patches, RGB+NIR); BCS (coffee vs non-coffee, 10 m). [eurosat §II.A]
7. EuroSAT: 27,000 labelled, geo-referenced 64 × 64 patches, 10 classes with 2,000–3,000 images each, all 13 bands, from cities in 34 European countries; low-cloud scenes selected using ESA's per-scene cloud level; images checked manually and mislabelled or snow/ice patches removed; no atmospheric correction, so some colour casts remain. [eurosat §III, Fig. 4, Fig. 6–7]
8. Benchmark protocol: class-wise random 80/20 train–test split. Best accuracy 98.57% (ResNet-50, RGB, ImageNet-pretrained); GoogLeNet 98.18%. [eurosat §IV.A, Table III]
9. Table II (RGB, 80/20): BoVW with SIFT k=500 70.05%, two-layer CNN 87.96%, ResNet-50 96.43%, GoogLeNet 96.02% (from scratch); fine-tuning from ImageNet added about 2%. [eurosat Table II, §IV.A]
10. Band combinations (ResNet-50): RGB 98.57%, colour-infrared 98.30%, SWIR 97.05%; RGB bands beat other single bands; red edge 1 (B05) and SWIR 2 (B12) beat NIR (B08). The authors note ImageNet-pretrained networks had only seen RGB. [eurosat Table IV, §IV.B]
11. Confusions: agricultural classes with each other, and highway with river. [eurosat §IV.A, Fig. 8]
12. Change detection demonstrated by classifying the same 64 × 64 region at two dates and flagging a change when the classes differ (examples: demolition near Shanghai, construction near Dallas, deforestation near Villamontes, Bolivia). [eurosat §V.A]
13. Remote-sensing images are multispectral and taken from a bird's-eye view, so ImageNet pretraining is not obviously appropriate (You et al.); SatMAE also notes satellite images carry geographic and temporal metadata, extra bands, and varying resolution. [you §From Raw Images to Histograms; satmae §1]
14. Labelling satellite datasets requires specialised skills and is more expensive than standard vision datasets; for poverty or crop yield, large labelled data from surveys can be impossible or prohibitively expensive — motivating self-supervised learning. [satmae §1]
15. SatMAE builds on masked autoencoders: mask a fraction of patch tokens, encode the visible ones with a ViT, reconstruct masked patches with MSE. For time series it adds a temporal encoding (year, month, hour) and masks patches independently across time; for multispectral data it groups bands (RGB+NIR; red edge; SWIR — dropping 60 m bands B1, B9, B10) with separate patch embeddings and a group encoding. [satmae §3, §4]
16. Satellite time series are irregularly sampled, unlike video frames. [satmae §2, §4.1]
17. fMoW-Sentinel: 712,874 training, 84,939 validation and 84,966 test images from Sentinel-2 at fMoW locations. [satmae §5.1]
18. EuroSAT transfer (Table 8): supervised from scratch ResNet-18 63.21%, ImageNet-initialised ResNet-18 86.44%, GASSL 89.51%, SeCo 93.14%, SatMAE RGB-only 95.74%, SatMAE 98.94%, SatMAE+Group+IM 98.98%. SatMAE follows SeCo's train/val splits, not EuroSAT's original 80/20. [satmae Table 8, §5.5]
19. BigEarthNet (10% of training set, mAP): from-scratch ResNet-50 69.49, ViT-Large 80.07, SatMAE 82.13, SeCo 82.62 (SeCo and GASSL used larger pretraining sets). [satmae Table 9, §5.5]
20. Ploton et al.: random K-fold CV assumes test observations are independent of training observations, which fails under spatial autocorrelation (nearby observations resemble each other). [ploton §Introduction]
21. Their case: random forest predicting 1-km forest biomass in central Africa from 9 MODIS and 27 environmental variables; random 10-fold CV gave R² 0.53 and RMSPE 56.5 Mg/ha (19%); spatial 44-fold CV (clusters at most 150 km across) gave R² 0.14 and RMSPE 77.5 Mg/ha (26%); a null model predicting the mean gave RMSPE 82 Mg/ha (27.7%). [ploton §Results]
22. Biomass was autocorrelated up to about 120 km; predictors up to about 250–500 km. [ploton §Introduction, Fig. 2]
23. Buffered leave-one-out: R² about 0.50 with no buffer, about 0.15 at roughly 50 km, virtually null beyond 100 km. A random forest on coordinates alone performed about as well as the model with MODIS and environmental predictors; the predictors could predict a pixel's location with an RMSE of about 25 km. [ploton §Results]
24. Residual-based diagnostics missed the problem: after random CV the residuals showed no spatial structure. [ploton §Results]
25. A published global nematode map reported R² 0.86 under random 10-fold CV; a coordinates-only random forest on the same public data gave R² 0.8 (Ploton's reanalysis). [ploton §Discussion]
26. Ploton et al. say models validated this way are not shown to transfer to new locations or future conditions; spatially explicit assessment should become the norm for large-scale mapping. [ploton §Discussion]
27. Ploton et al. list cloud contamination of optical imagery among proposed reasons for disagreements between biomass maps; their study area's mean annual cloud-cover frequency is listed as 7806.5 (% × 100), i.e., about 78%. [ploton §Introduction, Table 1]
28. NDVI = (NIR − VIS)/(NIR + VIS), range −1 to +1; about 0.1 and below for rock, sand or snow; 0.2–0.3 shrub and grassland; 0.6–0.8 temperate and tropical forest. [nasa intro, §NDVI]
29. Clouds and aerosols can block the view; daily index maps are patchy; longer composites (8-, 16- or 30-day) remove cloud errors but lose detail; a 10-day Borneo average under heavy cloud looked unvegetated where the 30-day average showed forest. [nasa intro, §Frequency of Coverage]
30. EVI corrects some atmospheric and ground distortions and saturates less than NDVI over dense vegetation. [nasa §EVI]

## Equations

$$\mathrm{NDVI}=\frac{\mathrm{NIR}-\mathrm{Red}}{\mathrm{NIR}+\mathrm{Red}}$$

$$\gamma(h)=\frac{1}{2}\,\mathbb{E}\big[(z(s)-z(s+h))^2\big]$$
(Semivariogram: half the mean squared difference between values $z$ at locations a distance $h$ apart. Small $\gamma$ at short distances means neighbours are similar. Ploton et al. use semivariograms (Fig. 2); the formula is the standard definition, written by us.)

$$P(\text{false change})=1-a_1a_2$$
(Our simplification for post-classification comparison: if two maps are correct with probabilities $a_1$ and $a_2$, errors are independent, and the pixel did not change, the pixel is flagged whenever at least one map is wrong — strictly an upper bound, because both maps could be wrong with the same label.)

## Worked example (example.py; synthetic, seed 2019, about 1 s)

72 × 72 image, 4 classes from argmax of smoothed noise. Shares: water 0.10, cropland 0.38, forest 0.34, built-up 0.18. Five bands (blue, green, red, NIR, SWIR) with invented class means + a smooth "site" field per band (sd 0.04, e.g., soil moisture or haze) + pixel noise sd 0.015, clipped at 0.005.

- Mean NDVI: water −0.38, cropland 0.66, forest 0.81, built-up 0.23. NDVI > 0.4 as vegetation: accuracy 0.914.
- kNN (k=5) 5-fold CV accuracy: spectral bands random 0.954 vs 18×18 blocks 0.853; bands + x, y random 0.993 vs blocks 0.892; x, y only random 0.941 vs blocks 0.606.
- Clouds: cloud-affected (alpha > 0.05) date 1 0.27, date 2 0.29. Date 1 unmasked accuracy 0.781; under cloud 0.313. Blue > 0.12 mask flags 0.29; accuracy on unflagged 0.932; cloud-affected pixels missed by the mask 0.13 (thin edges). Two-date composite: still flagged 0.10; accuracy on usable pixels 0.927.
- Change: true change 0.067 of pixels (a forest block cleared to bare soil). Map comparison flags 0.131, precision 0.52, recall 1.00. NDVI drop > 0.3 (where NDVI before > 0.4) flags 0.051, precision 0.92, recall 0.70.

Seed fixed in advance; writer checked seeds 1–3 privately (same qualitative pattern; NDVI recall varied) but those runs are not printed, so the article must say "in this run" and not quote them.

## Exercises (with answers)

1. Understanding: why does a coordinates-only kNN reach 0.941 under random pixel CV? Neighbouring pixels share land cover; each test pixel has training neighbours a pixel away. With 18×18 blocks it falls to 0.606.
2. Hand calculation: NIR 0.30, red 0.05 → NDVI 0.25/0.35 = 0.714. Under thick cloud both 0.45 → 0. Interpretation: a cloud reads as no vegetation.
3. Hand calculation: two maps each 90% accurate, independent errors, no real change: false-change probability up to 1 − 0.81 = 0.19. If 5% of pixels truly changed and are all detected, precision ≈ 0.05/(0.05 + 0.95·0.19) ≈ 0.22.
4. Boundary: random split is fine when the deployment is to fill gaps among densely labelled pixels in the same scene at the same time (interpolation); misleading for mapping unlabelled regions far from training data. Block size should exceed the autocorrelation range (Ploton chose 150 km vs ~120 km range).
5. Transfer: a team has 50 labelled Sentinel-2 patches per class for a new country and a million unlabelled scenes. Options: ImageNet-initialised fine-tuning (EuroSAT shows ~2% gain), or self-supervised pretraining on unlabelled imagery (SatMAE), then fine-tune; validate with spatially blocked or region-held-out splits; check clouds/seasons.

## Chinese terminology

| English | 中文 |
|---|---|
| remote sensing | 遥感 |
| earth observation | 对地观测 |
| multispectral | 多光谱 |
| spectral band | 光谱波段 |
| spatial resolution | 空间分辨率 |
| revisit time | 重访周期 |
| red edge | 红边 |
| near-infrared (NIR) | 近红外 |
| short-wave infrared (SWIR) | 短波红外 |
| atmospheric correction | 大气校正 |
| land use / land cover | 土地利用 / 土地覆盖 |
| patch | 图块 |
| spatial autocorrelation | 空间自相关 |
| semivariogram | 半变异函数 |
| spatial block cross-validation | 空间分块交叉验证 |
| buffered leave-one-out | 带缓冲区的留一法 |
| pseudoreplicate | 伪重复 |
| cloud mask | 云掩膜 |
| composite | 合成影像 |
| change detection | 变化检测 |
| post-classification comparison | 分类后比较 |
| self-supervised pretraining | 自监督预训练 |
| masked autoencoder | 掩码自编码器 |
| biomass | 生物量 |

## Pitfalls for the writer

- EuroSAT's 98.57% comes from a random class-wise split; the paper does not test on held-out regions. Saying it is inflated is our inference, not the paper's claim; phrase as "does not measure".
- SatMAE's EuroSAT numbers use different splits (following SeCo) from EuroSAT's own 80/20; do not compare 98.94% with 98.57% as a like-for-like improvement.
- Ploton's numbers concern forest biomass regression (R²), not land-cover classification accuracy. The toy uses classification.
- Sentinel-2 facts are as of the 2019 EuroSAT paper; no claims about later satellites (Sentinel-2C etc.) or Landsat details.
- The 78% cloud figure is a regional mean annual cloud-cover frequency in Ploton's Table 1 (central African study area), not a global figure.
- The false-change formula is ours and assumes independent errors.

## Checker corrections (2026-12-04, independent AI check)

- Claim 18: SatMAE §5.5 says the EuroSAT train/val splits follow refs. 35 and 64, that is SeCo (Mañas et al.) and Neumann et al. (2019), not SeCo alone. SatMAE's 98.94% and 98.98% use multispectral input (Table 8; 95.74% is RGB only), which is a second reason not to compare them directly with EuroSAT's RGB 98.57%.
- Claim 27: the 78% figure is the mean, over Ploton et al.'s reference pixels, of the annual mean cloud-cover frequency in Table 1 (range about 62-98%), not a single study-area value.
- Claim 28: NASA's page gives 0.6-0.8 for temperate and tropical rainforests (not forests in general).
- Claim 29: in NASA's Borneo example the 10-day average made some areas look as if they had little or no vegetation; the 30-day average showed the whole island heavily forested.
- Claim 30: NASA says EVI saturates less easily than NDVI; it does not say saturation was the motivation for EVI, so the article no longer says so.
