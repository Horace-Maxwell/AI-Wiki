<h2 id="intuition">Two tasks can lend each other evidence</h2>

Suppose two sensors measure similar quantities, each with only a few noisy readings. Fitting them separately ignores possible similarity, whereas forcing them to share the exact same mean can wipe out a real difference. Multi-task learning sits between those extremes by sharing parameters, representations, or constraints while still keeping task-specific outputs.

[Caruana's Multitask Learning, Sections 1.1–1.3](https://www.cs.cornell.edu/~caruana/mlj97.pdf#page=1), studies learning related tasks together, including shared neural representations. It is a family of approaches, not one optimizer. [Pan and Yang's survey, Section 2.1](https://home.cse.ust.hk/~qyang/Docs/2009/tkde_transfer_learning.pdf#page=2), contrasts simultaneous task learning with a source-to-target transfer emphasis. The terminology overlaps; an experiment should specify which tasks are optimized and which results matter.

Our example fits two scalar regression means with a coupling penalty, making both the benefit and the harm of sharing exact without a neural network. Read [bias and variance](/en/wiki/bias-variance/) and [regularization](/en/wiki/regularization/) first.
