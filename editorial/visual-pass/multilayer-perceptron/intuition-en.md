<h2 id="intuition">Two simple detectors can make XOR</h2>

Two switches control a signal that should turn on when exactly one switch is on. This is XOR: (0,0) and (1,1) map to 0, while (1,0) and (0,1) map to 1. A single affine score plus a threshold cannot separate these four corners. A small network can first detect which input is larger, then add the two positive differences.

A multilayer perceptron, or MLP, stacks parameterized layers with nonlinear activations between them. The name does not mean that each unit is trained with the classical perceptron update. Modern MLPs commonly use differentiable or piecewise differentiable units trained with gradients. [D2L, Sections 5.1.1.2–5.1.1.3](https://d2l.ai/chapter_multilayer-perceptrons/mlp.html) explains hidden layers and why affine layers alone collapse; [Deep Learning, Chapter 6 opening and Section 6.4](https://www.deeplearningbook.org/contents/mlp.html) separates network composition from architecture selection.

Here we build a network by specifying its weights. There is no optimizer and no claim that training discovered those weights. First read [matrix multiplication](/en/wiki/matrix-multiplication/) and [artificial neurons](/en/wiki/artificial-neuron/).
