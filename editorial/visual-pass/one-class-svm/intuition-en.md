<h2 id="intuition">A boundary needs a reference population</h2>

A collection of accepted sensor readings can answer a useful question: does a new reading resemble that reference set? It cannot, by itself, tell us whether an unusual reading means a broken sensor, a new operating mode or a recording mistake.

One-class SVM fits a decision region without requiring examples from a second class. In novelty detection, the reference data are intended to represent normal operation; outlier detection instead allows the training set itself to contain anomalies. That distinction changes how we collect and evaluate the data. [The scikit-learn guide](https://scikit-learn.org/1.7/modules/outlier_detection.html) separates these settings.

We will solve an intentionally restrictive case: a linear model with one numerical feature. For readings `1, 2, 3, 6` and parameter ν = 3/8, its optimum puts `1` outside, `2` on the boundary, and `3, 6` inside. Two records are support vectors. Neither the outside fraction, 1/4, nor the support fraction, 1/2, equals ν.

That restriction makes every coefficient auditable, and it also makes a failure easy to see: the fitted region accepts `100`. A half-line cannot describe “close to the usual readings” on both sides.
