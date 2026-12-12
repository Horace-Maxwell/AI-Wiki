<h2 id="intuition">Ask each model a question it has not already answered</h2>

A one-nearest-neighbor regressor can return every training label exactly when feature values are distinct. That does not tell us how it will predict a new point. If a second model learns which predictors to trust from these memorized answers, it can learn the wrong lesson.

Stacking trains that second model on predictions made while the corresponding records were held out of the base models' training. The resulting table has one row per training record and one column per base predictor, with the original label as the target for the second learning problem. Afterward, the base models are fitted again on all the available training data to answer new queries.

Wolpert's original account calls these the level 0 and level 1 learning problems. Its multiple-generalizer construction builds the held-out prediction table, then uses base models trained on the full original set for a new question. The framework is broader than a weighted average: a level 1 model may use other features or learn an error correction. Here we study a deliberately small two-predictor weighted combination. [Wolpert, author preprint, §I(ii–iv), pp.8–13](https://machine-learning.martinsewell.com/ensembles/stacking/Wolpert1992.pdf)

Our two predictors are a [ridge regression](/en/wiki/ridge-regression/) line and [one nearest neighbor](/en/wiki/knn/). They see identical training rows, and their different behavior makes the danger of using in-sample answers easy to inspect, without a large dataset or a model API.
