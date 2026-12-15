<h2 id="intuition">Intuition: decompose an error into local influences</h2>

A prediction might multiply an input by a weight, pass it through a nonlinear function, and compare the result with a target. To improve the weight, ask how a small increase changes the loss. Re-running the network to perturb each parameter one by one is expensive. Backpropagation instead reuses intermediate values from the forward pass and sends the final loss's influence backward through each operation.

Backpropagation computes derivatives; it does not specify the parameter-update rule. Optimizers such as SGD or Adam use those gradients to decide the updates. D2L explains forward computation, backward computation, and computation graphs. The classic 1986 paper helped popularize this training method, but does not establish that all the underlying mathematics originated that year. [D2L](https://d2l.ai/chapter_multilayer-perceptrons/backprop.html), [classic paper](https://doi.org/10.1038/323533a0)
