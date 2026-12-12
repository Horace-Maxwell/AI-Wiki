<h2 id="intuition">Two sensors can be misleading when read separately</h2>

A fictional sorting station records two sensor readings for each object. Within either class, the readings tend to rise together. A point that looks unusual on each coordinate separately may be ordinary along that shared direction, while a small step against the correlation can matter a great deal.

Linear discriminant analysis (LDA) models each class as a Gaussian cloud with its own center and a common covariance matrix. It combines how plausible the measurements are within a class with that class's prior probability. The resulting pairwise decision boundaries are straight, even though computing the rule requires a covariance estimate. The official guide derives this classifier and its Mahalanobis geometry. [scikit-learn 1.7, §1.2.2](https://scikit-learn.org/1.7/modules/lda_qda.html#mathematical-formulation-of-the-lda-and-qda-classifiers).

Our small example classifies the same query twice: first with both classes equally likely, then with an 80% prior for B. Nothing about the measured class centers or spread changes; the preferred class does. This is an exercise in a fitted probability model, not a measured result from a sorting system.

LDA also names a supervised projection method associated with Fisher's separation criterion. The classifier and the projection share mathematics, but finding a direction does not by itself supply class priors, a decision threshold, or calibrated probabilities. Keep those tasks separate as we work through the model.
