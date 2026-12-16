<h2 id="intuition">Estimate a gradient without reading every example</h2>

A training objective often averages many per-example losses. A minibatch computes an update from a smaller group instead of the whole dataset. That can cut the work needed before each update and make array operations efficient, while adding sampling variation. Batch size therefore affects both statistics and execution cost.

[Deep Learning, Sections 8.1.3 and 8.3.1](https://www.deeplearningbook.org/contents/optimization.html) describes gradient estimates from examples. [D2L, Section 12.5.2](https://d2l.ai/chapter_optimization/minibatch-sgd.html) gives the minibatch average and the independent-sampling standard-error argument. Here we compare two sampling laws exactly so that “random batch” does not hide the assumptions.

Read [empirical risk](/en/wiki/empirical-risk/) and [expectation and variance](/en/wiki/expectation-variance/). All calculations below concern a finite training objective at a specified parameter, not an estimate of test performance.
