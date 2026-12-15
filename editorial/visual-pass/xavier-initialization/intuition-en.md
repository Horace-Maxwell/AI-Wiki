<h2 id="intuition">Two directions ask for different scales</h2>

A dense layer with two inputs and six outputs sums two weighted terms for each forward output, while in reverse each input gradient can sum six weighted terms. A weight scale that preserves typical forward variance does not necessarily preserve typical backward variance. Xavier initialization compromises between these two counts.

The rule is also called Glorot initialization. [Glorot and Bengio,2010, Section 4.2.1](https://proceedings.mlr.press/v9/glorot10a/glorot10a.pdf#page=5) derives a normalized initialization in a linearized regime, and [D2L, Section 5.4.2.2](https://d2l.ai/chapter_multilayer-perceptrons/numerical-stability-and-init.html) explains the variance calculation. This chapter makes that compromise explicit using an exactly enumerable two-input, six-output example.

Read [parameter initialization](/en/wiki/initialization/) and [expectation and variance](/en/wiki/expectation-variance/) first. The formulas concern an initialization distribution and specified independence assumptions, not a guarantee about every finite sampled matrix.
