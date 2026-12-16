<h2 id="intuition">A starting point can hide the network's width</h2>

A two-unit hidden layer has two slots to learn features. If both units start with the same incoming weights, biases and outgoing connections, they produce the same outputs and receive the same gradient updates. Under an update rule that treats them identically, they can stay copies forever: the architecture has two units, yet it behaves like one repeated feature.

Parameter initialization sets the state before the first update. Its jobs include avoiding such symmetry traps and setting a useful numerical scale. A random seed controls a draw; it does not decide whether the chosen distribution, scale or parameter ties are appropriate.

[D2L, Sections 5.4.1.3–5.4.2](https://d2l.ai/chapter_multilayer-perceptrons/numerical-stability-and-init.html) covers symmetry and initialization, and [Glorot and Bengio,2010, Section 4.2.1](https://proceedings.mlr.press/v9/glorot10a/glorot10a.pdf#page=5) analyzes scale under a linearized model. Read [multilayer perceptrons](/en/wiki/multilayer-perceptron/) and [gradient descent](/en/wiki/gradient-descent/) first.
