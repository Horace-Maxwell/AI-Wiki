<h2 id="intuition">A better score can come from searching harder</h2>

<strong>Overfitting</strong> means adapting to sample-specific detail that does not support the intended prediction task. High scores can look trustworthy even when predictions fail. Think of picking the luckiest coin-flip guesser from a crowd: their streak looks sharp, yet the next flip is still a coin flip.

Suppose a lab has no signal. Each specimen's label is an independent fair coin, unrelated to its measurements. A team tries many rules and keeps the one with the fewest training mistakes. Next, they keep whichever fitted winner scores best on a small validation set—separate data for comparing models. Both scores look impressive, while a new label stays a coin flip.

Training can fit accidental patterns; model selection can fit accidental gaps in validation scores. Low training error alone neither establishes useful learning nor proves overfitting. Judging needs an appropriate target, a sound evaluation design, and room for sampling variation (luck in which data were sampled). The official cross-validation guide illustrates why memorizing labels gives a perfect training score without useful prediction. [scikit-learn 1.7, introduction](https://scikit-learn.org/1.7/modules/cross_validation.html).

This chapter shows both effects with exact arithmetic. Candidates are deliberately uninformative random prediction sheets, not polynomial curves or neural networks. Two knobs control it: B candidates searched during fitting, and C fitted winners compared on the same validation set. There is no distribution shift (the data source stays fixed): [generalization](/en/wiki/generalization/) covers that broader question, and [empirical risk](/en/wiki/empirical-risk/) defines the sample objective.
