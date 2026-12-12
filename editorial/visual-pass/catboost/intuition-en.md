<h2 id="intuition">A feature that has already seen the answer</h2>

A quality inspector records a batch label such as `red` or `blue` and whether an item failed inspection. Replacing each batch label with its historical failure rate sounds reasonable. But if an item's own inspection result helps build its training feature, changing the answer changes the question shown to the model.

CatBoost is a gradient-boosted tree system whose ordering principle addresses two related dependencies: how categorical target statistics are constructed, and which fitted predictions are used to calculate the next round's residuals. Its 2018 paper develops both; neither name means that every fitted prediction is an unbiased estimate of the real response. [Original paper](https://proceedings.neurips.cc/paper_files/paper/2018/file/14491b756b3a51daac41c24863285549-Paper.pdf)

Our six inspection records are `red, blue, red, green, blue, red`, with labels `1, 0, 0, 1, 1, 1`. Give each new category a fixed prior of one half with strength one. Before the third record is processed, red has one previous failure, so that record's feature is three quarters. Only after recording this feature may its zero label enter the red summary. This is a question about information flow, not about sorting categories into a meaningful numerical order.

The executable example contains a prefix encoder and a separate constant-model residual experiment. Read [decision trees](/en/wiki/decision-trees/) first; [gradient boosting](/en/wiki/gradient-boosting/) explains the broader additive-model framework.
