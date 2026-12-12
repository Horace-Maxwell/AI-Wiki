<h2 id="intuition">Spend the next split where it helps most</h2>

A sensor has eight settings, numbered 0 through 7, with correction targets 0, 1, 0, 1, 5, 5, 9, 9. A tree first separates the four low settings from the four high ones. With one split left in the budget, should it tidy up the small oscillation on the left or separate 5 from 9 on the right?

Leaf-wise growth answers that question by comparing the available improvements across all current leaves. LightGBM pairs this growth strategy with histogram-based split search. Its 2017 paper also introduces two ways to reduce work: Gradient-based One-Side Sampling (GOSS) and Exclusive Feature Bundling (EFB). [Original paper](https://proceedings.neurips.cc/paper/6907-lightgbm-a-highly-efficient-gradient-boosting-decision-tree.pdf); [LightGBM 4.6.0 features](https://lightgbm.readthedocs.io/en/v4.6.0/Features.html).

Our program builds one exact, small regression tree from caller-supplied bins, compares two growth schedules, and audits separate GOSS and EFB examples. It does not train the LightGBM library or a complete boosted ensemble. The corrections and second-order objectives that surround a tree are covered in [gradient boosting](/en/wiki/gradient-boosting/) and [XGBoost](/en/wiki/xgboost/).
