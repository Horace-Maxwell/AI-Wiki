<h2 id="intuition">An error signal can become too small to matter</h2>

A model can still have a large prediction error while an early layer receives only a tiny derivative. The chain of operations in between can shrink the signal before it arrives. That is different from a small gradient near a useful optimum, or a zero gradient caused by a disconnected computation.

Both depth in a feedforward network and elapsed steps in an unrolled recurrent network produce products of derivatives. [Pascanu, Mikolov and Bengio,2013, Sections 1–2.1](https://proceedings.mlr.press/v28/pascanu13.pdf#page=2) analyzes temporal components using Jacobians, and [D2L, Section 5.4.1](https://d2l.ai/chapter_multilayer-perceptrons/numerical-stability-and-init.html) introduces the feedforward case. Here we use exact two-dimensional examples to separate norm bounds from actual directions.

Read the [chain rule](/en/wiki/chain-rule/), [Jacobian](/en/wiki/jacobian/) and [sigmoid and tanh](/en/wiki/sigmoid-tanh/) first. The program measures input derivatives and transported gradients at fixed parameters; it does not train a recurrent model.
