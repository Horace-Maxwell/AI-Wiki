<h2 id="intuition">One extreme reading can move the whole fit</h2>

Suppose five fictional calibration readings are 0, 1, 1, 2 and 100, and we want one common level. Ordinary least squares picks their mean, 104/5 = 20.8, far above the four readings clustered near one. Replacing 100 with 10000 drags the mean all the way to 2000.8.

With the Huber loss and a cutoff of one response unit, the fitted level stays 4/3 in both cases. The remote observation still contributes to the fit, yet making its already large residual a hundred times larger no longer increases that contribution. This is a constructed illustration of a specified loss, not proof that the remote reading is erroneous.

Robust regression asks how a fitted relationship changes when some observations depart from its intended data model. A method needs a stated kind of departure: extreme responses, unusual predictor values, heavy tails and recording errors need not affect it in the same way. This chapter develops Huber M-estimation, then uses a high-leverage counterexample to show the boundary of its protection. [Official scikit-learn guide, version 1.7.2, §1.1.16.4](https://scikit-learn.org/1.7/modules/linear_model.html#huber-regression).
