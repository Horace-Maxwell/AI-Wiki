# agriculture-ai — fact sheet (batch 019)

## Scope

**This article answers:** where machine learning is used in farming and how to judge whether it works. Three uses are covered: (1) crop yield prediction for a county or district from weather, soil and satellite data, with You et al. (AAAI 2017) as the worked research case; (2) plant disease recognition from leaf photos, with Mohanty, Hughes and Salathé (2016) as the case and its lab-to-field accuracy drop as the central lesson; (3) precision application (weed detection for spot spraying), in outline, from the DeepWeeds paper (Olsen et al.). The limits section covers spatial and temporal generalization, spatially correlated errors, lab-versus-field shift, scarce labels for smallholder farms, and the fact that an image model supplements rather than replaces diagnosis. A synthetic example compares three evaluation splits for a yield model, simulates a lab-to-field shift for a disease classifier, and does the arithmetic for spot spraying.

**Neighbouring topics (catalogue IDs):**
- Published, link: `remote-sensing` is a batch-019 sibling (unpublished, inline code); `climate-ai`, `weather-forecasting` (published 2026-12, batch 019), `time-series-forecasting`, `image-classification`, `transfer-learning`, `cross-validation`, `data-leakage`, `out-of-distribution`, `domain-adaptation`, `gaussian-processes`, `knn`, `linear-regression`, `logistic-regression`, `data-labeling`, `edge-ai`, `object-detection`, `semantic-segmentation`, `industrial-inspection`, `slice-evaluation`, `generalization`, `regression-metrics`, `precision-recall`.
- `remote-sensing` owns sensors, bands, land-cover classification, spatial cross-validation in depth, cloud masking and self-supervised pretraining on imagery; this article only uses NDVI as an input and points there.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `you-deep-gp-crop-yield-2017-scoped-019` (new) | J. You, X. Li, M. Low, D. Lobell, S. Ermon, "Deep Gaussian Process for Crop Yield Prediction Based on Remote Sensing Data", Proceedings of AAAI-17 (Special Track on Computational Sustainability), pp. 4559–4565. Author-hosted 7-page PDF at cs.stanford.edu/~ermon/papers/cropyield_AAAI17.pdf (PDF metadata names the AAAI-17 proceedings). Read in full via pdftotext (plain and layout): abstract, introduction, related work, preliminaries (deep models, GP), proposed approach (problem setting, histograms, CNN/LSTM, deep GP), experiments (data, baselines, Table 1, Fig. 2–3 captions and text, real-time prediction, Table 2, feature importance), conclusion. Cited by section heading and table. |
| `mohanty-plant-disease-2016-scoped-019` (new) | S. P. Mohanty, D. P. Hughes, M. Salathé, "Using Deep Learning for Image-Based Plant Disease Detection", Frontiers in Plant Science 7:1419 (2016), CC BY. Full text read from the Europe PMC full-text XML of PMC5032846 (converted to text): abstract, introduction, methods (dataset, measurement of performance, approach), results incl. Table 1 and the paragraphs on images from online sources and on crop-given classification, discussion. Supplementary material not read. Cited by section heading. |
| `olsen-deepweeds-2019-scoped-019` (new) | A. Olsen et al., "DeepWeeds: A Multiclass Weed Species Image Dataset for Deep Learning", arXiv:1810.05726v3 (14 Feb 2019). pdftotext read: abstract, introduction, methods (platform, collection, deep learning incl. splits), results (dataset, classification text, confusion, real-time inference text), conclusion. Tables 1–4 cell values not checked (layout lost); figures only by caption. Journal version not consulted. |
| `nasa-measuring-vegetation-2000-scoped-019` (new; also used by `remote-sensing`) | J. Weier and D. Herring, "Measuring Vegetation (NDVI & EVI)", NASA Earth Observatory feature dated 30 Aug 2000, now served at science.nasa.gov/earth/earth-observatory/measuring-vegetation-ndvi-evi/. HTML fetched with curl and read in full: introduction, NDVI, NDVI as an indicator of drought, EVI, frequency of coverage. |
| `ploton-spatial-validation-2020-scoped-019` (new; also used by `remote-sensing`) | P. Ploton et al., "Spatial validation reveals poor predictive performance of large-scale ecological mapping models", Nature Communications 11:4540 (2020), CC BY 4.0. Europe PMC full-text XML of PMC7486894 read: abstract, introduction, results (random vs spatial K-fold, B-LOO CV, RF on coordinates), discussion, methods (data, covariates, filtering, the three CV strategies, coordinate prediction). Supplementary figures not read. Used here only for the general validation point. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): the AAAI digital-library page for You et al. (author copy used instead); Hughes & Salathé 2015 PlantVillage repository paper (arXiv:1511.08060, named in Mohanty's references only); any commercial spot-spraying product documentation; FAO or World Bank smallholder statistics (the smallholder figures below are as quoted inside Mohanty et al.'s introduction); later PlantVillage follow-ups; the DeepWeeds journal version.

## Key claims

1. Yield estimation means predicting crop yields well before harvest; You et al. frame it as central to food-security monitoring, especially in developing countries. [you §Introduction, Abstract]
2. Existing approaches rely on survey data, weather and soil; these work well in the US where data are plentiful (Daymet weather, Cropland Data Layer), but such data are typically unavailable in developing countries, where predictions are most needed. Remote sensing data are globally available and relatively inexpensive. [you §Introduction]
3. Traditional remote-sensing yield models use hand-crafted vegetation indices such as NDVI, EVI2 and NDWI, which depend on a small number (usually two) of bands. [you §Related Work]
4. Because labelled data are scarce (|D| can be under 10,000) and ImageNet pretraining does not fit multispectral bird's-eye images, You et al. reduce each multispectral image to per-band pixel-count histograms, assuming permutation invariance (pixel position does not matter much) and a mean-field approximation (bands treated independently). [you §From Raw Images to Histograms]
5. CNN and LSTM models are trained on the sequence of histograms; a Gaussian process layer on top models spatio-temporal correlation of residuals with a kernel over location and year. [you §From Histograms to Crop Yield; §Integrating the Spatio-temporal Information]
6. Motivation for the GP: a variogram of CNN absolute errors shows spatially closer counties have errors that vary less; unobserved factors such as soil type are location-specific. [you §Integrating..., Fig. 2]
7. Data: MODIS surface reflectance, land surface temperature and land cover, 30 images per year from day 49 to day 281 at 8-day intervals, 32 histogram bins, 9 bands; target is county-level soybean yield (bushels per acre) from USDA; 11 US states with over 75% of national soybean production, 2003–2015, |D| = 8,945. [you §Data Description]
8. Evaluation: each test year 2011–2015 is predicted by a model trained on all preceding years; RMSE averaged over 2 runs. [you §Results, Table 1]
9. Average RMSE 2011–2015 (Table 1): ridge 7.96, tree 7.73, DNN 8.32, LSTM 6.27, LSTM+GP 5.83, CNN 5.77, CNN+GP 5.55 bushels per acre; the paper describes this as a 30% RMSE reduction from the best competing method. [you Table 1, §Results]
10. Baselines received only remote sensing data (a sequence of 30 regional mean NDVI values), not weather or precise crop masks, for comparability. [you §Competing Approaches]
11. After adding the GP, the spatial correlation of errors on the 2014 map is reduced. [you §Results, Fig. 3]
12. Early-season predictions are poor for all models and improve as the season progresses; the authors report outperforming USDA national estimates by 15% on average (MAPE) in August and September. [you §Real-Time Prediction] (Table 2's header is garbled in the PDF text; do not quote its cells.)
13. Permutation tests suggest the model uses band 7 (a short-wave infrared band traditionally ignored) as well as band 2 (near infrared) and land-surface-temperature bands, with temperature more important early and growth bands later. [you §Understanding Feature Importance]
14. Mohanty et al. used 54,306 PlantVillage images of 14 crop species and 26 diseases (38 crop–disease classes), collected under controlled conditions, resized to 256 × 256. [mohanty Abstract, §Dataset description]
15. They trained AlexNet and GoogLeNet, from scratch and by transfer learning from ImageNet, on colour, grayscale and leaf-segmented versions, across five train–test splits (80–20 to 20–80): 60 configurations, 30 epochs each. Images of the same leaf were kept on one side of the split (mappings known for 41,112 of 54,306 images). [mohanty §Measurement of performance, §Approach]
16. Best result: mean F1 0.9934 and overall accuracy 99.35% on a held-out test set (GoogLeNet, transfer learning, colour, 80–20); the results text gives the range as 85.53% (AlexNet, scratch, grayscale, 80–20) to 99.34%. Random guessing over 38 classes gives 2.63%. [mohanty Abstract, §Results, Table 1] (Note the paper itself reports both 99.35% in the abstract/table and 99.34% in one sentence.)
17. GoogLeNet beat AlexNet and transfer learning beat training from scratch consistently; colour beat segmented, which beat grayscale. The authors segmented leaves and tested grayscale because they worried the network might learn biases from lighting and the collection setup. [mohanty §Dataset description, §Results]
18. On images from trusted online sources (two small verified sets of 121 and 119 images), the best models reached 31.40% and 31.69% accuracy; the correct class was in the top 5 for 52.89% and 65.61%. [mohanty §Results]
19. If the crop species is given, accuracy on dataset 1 rose to 0.478 (vs 0.225 random) with ≥2 classes per crop, and 0.411 (vs 0.179) with ≥3; on dataset 2, 0.545 (vs 0.314) and 0.485 (vs 0.288). [mohanty §Results]
20. The authors list limitations: accuracy falls to just above 31% under different imaging conditions; the model only handles single leaves, facing up, on a homogeneous background; more and more variable data are needed. The approach is meant to supplement, not replace, existing diagnosis; laboratory tests are more reliable than visual symptoms. [mohanty §Discussion]
21. Context quoted by Mohanty et al.: in the developing world more than 80% of agricultural production comes from smallholder farmers, and yield losses over 50% from pests and diseases are commonly reported. [mohanty §Introduction, citing UNEP 2013 and Harvey et al. 2014]
22. DeepWeeds: 17,509 in-situ images of eight weed species plus a negative class from eight locations in northern Australia; Inception-v3 and ResNet-50 reached 95.1% and 95.7% average accuracy. [olsen Abstract]
23. Robotic weed control can cut labour and potentially herbicide use through selective application; detection and classification remain a key obstacle. Most existing weed datasets are photographed under lab conditions, unlike what a robot sees. [olsen §Introduction, Fig. 1]
24. The AutoWeed prototype uses cameras and solenoid sprayers for selective spot spraying; at 10 km/h with a 450 × 280 mm field of view the system has about 100 ms per image. ResNet-50 on an NVIDIA Jetson TX2 with TensorRT took 53.4 ms per image (18.7 fps). [olsen §Data Collection Platform, §Results]
25. Splits were stratified random 60/20/20 with 5-fold cross-validation (not split by location); the negative class had a false positive rate of about 3.6–3.8%, and the authors suggest location-specific models. Spraying native plants is the more harmful error. [olsen §Deep Learning, §Results]
26. NDVI = (NIR − VIS)/(NIR + VIS); healthy vegetation absorbs most visible light and reflects much near-infrared light; values range from −1 to +1, near 0 for no green leaves and 0.8–0.9 for the densest green leaves. [nasa §NDVI]
27. NDVI anomalies relative to a multi-year average indicate agricultural drought; clouds and cold can also lower NDVI. [nasa §NDVI as an Indicator of Drought]
28. Random K-fold cross-validation does not provide sufficient information to demonstrate a mapping model's predictive ability when data are spatially autocorrelated; in Ploton et al.'s biomass case R² fell from 0.53 (random 10-fold) to 0.14 (spatial 44-fold). [ploton §Results, §Discussion]

## Equations

$$\mathrm{RMSE}=\sqrt{\frac{1}{n}\sum_{i=1}^{n}\big(\hat y_i-y_i\big)^2}$$
(n test county-years, $\hat y_i$ predicted and $y_i$ observed yield.)

$$\mathrm{NDVI}=\frac{\mathrm{NIR}-\mathrm{Red}}{\mathrm{NIR}+\mathrm{Red}}$$
(NIR and Red: reflectance in the near-infrared and red bands. NASA's page writes VIS for the visible band; red is the visible band used in practice and in the example.)

$$s=\pi r+(1-\pi)f$$
(Our notation: share of camera frames sprayed $s$, weed share $\pi$, detector recall $r$, false positive rate $f$.)

## Worked example (example.py; synthetic, seed 2017, about 0.5 s)

Part 1: 4 regions × 20 counties × 12 years = 960 county-years. Yield = 50 + soil (region effect sd 8 + county effect sd 3) + 6·rain − 5·heat + national year shock (sd 4) + noise (sd 2); rain and heat are shared within a region-year; NDVI = 0.55 + 0.004·(yield − 50) + noise (sd 0.02). Mean yield 48.8, sd 15.8. RMSE:

| model | random 5-fold | leave-one-year-out | leave-one-region-out |
|---|---|---|---|
| weather only (linear) | 11.98 | 12.72 | 15.43 |
| weather + NDVI (linear) | 4.68 | 4.76 | 5.18 |
| kNN on weather, NDVI, x, y | 4.11 | 5.75 | 9.42 |
| predict training mean | | | 19.07 |

Message: under a random split the flexible kNN with coordinates looks best (4.11); held out by year it worsens (5.75); held out by region it is far worse (9.42) than the linear NDVI model (5.18). The ranking flips.

Part 2: 4-class leaf classifier (chance 0.25), softmax regression on features lesion colour, lesion texture, background tint, brightness. In "lab" images background tint differs by class (collection sessions). Results: all features lab 0.988, field 0.388; lesion only lab 0.834, field 0.612; lesion only + 200 field images lab 0.831, field 0.615; lesion + brightness + 200 field images lab 0.830, field 0.682.

Part 3: weeds in 10% of frames, recall 0.95, FPR 0.02 → frames sprayed 0.113 (vs 1.000 blanket), weed frames missed 0.005 (share of all frames).

The seed (2017) was fixed before running; three other seeds checked by the writer gave the same qualitative pattern but are not printed, so the article must not quote them.

## Exercises (with answers)

1. Understanding: Why can a yield model look excellent under a random county-year split yet fail in a new region? Answer: random splits put the same county (other years) and neighbouring counties (same year) in training; a flexible model memorises local soil and year effects. In the toy, kNN RMSE 4.11 random vs 9.42 region-out.
2. Hand calculation: weeds in 20% of frames, recall 0.9, FPR 0.05. s = 0.2·0.9 + 0.8·0.05 = 0.18 + 0.04 = 0.22; missed = 0.2·0.1 = 0.02 of frames (10% of weed frames).
3. Evidence judgment: PlantVillage 99.35% vs 31.40%/31.69% on online images. What do you conclude? Answer: the test set shares conditions with training; accuracy on other conditions is far lower though well above 2.63% chance; field use needs field test data. Note sample sizes are small (121 and 119).
4. Boundary: when is a random split acceptable? When deployment draws new samples from the same places and years as training (e.g., filling gaps inside a surveyed region in the same season) — interpolation. Not for a new region or future year.
5. Transfer: a ministry wants district yield forecasts in a country with 6 years of district data and no field-level data. Which validation? Leave-one-year-out (forecasting the future) and, if new districts matter, leave-district/region-out; report both; consider NDVI-type inputs over coordinates; GP-style spatial residual modelling only helps where nearby training data exist.

## Chinese terminology

| English | 中文 |
|---|---|
| crop yield prediction | 作物产量预测 |
| county-level | 县级 |
| remote sensing | 遥感 |
| multispectral image | 多光谱图像 |
| band | 波段 |
| near-infrared | 近红外 |
| short-wave infrared | 短波红外 |
| NDVI | 归一化植被指数（NDVI） |
| vegetation index | 植被指数 |
| histogram | 直方图 |
| permutation invariance | 置换不变性 |
| Gaussian process | 高斯过程 |
| variogram | 变异函数 |
| spatial autocorrelation | 空间自相关 |
| random split | 随机划分 |
| leave-one-year-out | 留一年验证 |
| leave-one-region-out | 留一区域验证 |
| k-nearest neighbours | k 近邻 |
| plant disease detection | 植物病害识别 |
| transfer learning | 迁移学习 |
| leaf segmentation | 叶片分割 |
| top-5 accuracy | top-5 准确率 |
| smallholder farmer | 小农户 |
| precision application / spot spraying | 精准施药 / 定点喷施 |
| weed detection | 杂草识别 |
| false positive rate | 假阳性率 |
| herbicide | 除草剂 |
| distribution shift | 分布偏移 |

## Pitfalls for the writer

- Quote Mohanty's numbers exactly: 99.35% (abstract/Table 1), 31.40% and 31.69% on 121 and 119 images. Do not say "the model fails in the field": the online images are from extension services and image search, not a field trial.
- You et al.'s 30% and 15% figures are the authors' own summaries; 15% refers to US-level MAPE vs USDA in August–September, averaged 2009–2015. Do not quote Table 2 cells.
- Table 1 of You et al. is a temporal holdout (train on preceding years), not a random split; it does not test new regions.
- DeepWeeds accuracy comes from random stratified splits, not held-out locations; the 53.4 ms figure is inference plus preprocessing on a Jetson TX2 with TensorRT. Do not claim herbicide savings from any source; the toy spraying arithmetic is ours.
- Smallholder statistics are secondary (quoted in Mohanty's introduction); attribute them that way.
- The toy's numbers are synthetic; do not present them as real yields or real disease accuracies.

## Checker corrections (2026-12-04, independent AI check)

- Claim 15: Mohanty et al. kept images of the same leaf on one side of each split only where the leaf mapping was known (41,112 of 54,306 images); the article now says so instead of implying it held for every photo.
- Claim 16: the article now notes in the text that the abstract and Table 1 give 99.35% while one Results sentence gives 99.34% for the same configuration.
- Claim 21: the article now names the original sources Mohanty et al. cite for the smallholder figures (UNEP 2013; Harvey et al. 2014).
