<h2 id="intuition">Two smooth responses, two different centers</h2>

A score can be any real number. Sigmoid squashes it into (0, 1), while tanh squashes it into (−1, 1). Near zero, both respond noticeably to small changes; far from zero, both flatten out. That flattening is called saturation, and it affects the derivatives passed through a network.

The logistic sigmoid fits a Bernoulli output or a gate between zero and one. Tanh allows signed outputs and is symmetric around zero. Neither range alone proves that its outputs are well calibrated or that a network will train easily. [D2L, Sections 5.1.2.2–5.1.2.3](https://d2l.ai/chapter_multilayer-perceptrons/mlp.html) provides the definitions and derivative shapes. [Deep Learning, Section 6.2.2.2](https://www.deeplearningbook.org/contents/mlp.html) explains why the loss paired with a sigmoid changes the consequences of saturation.

Read [artificial neurons](/en/wiki/artificial-neuron/) and the [chain rule](/en/wiki/chain-rule/) first. We will compare mathematical values, floating-point values and loss derivatives rather than infer all three from one plot.
