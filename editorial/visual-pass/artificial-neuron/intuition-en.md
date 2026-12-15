<h2 id="intuition">A small calculator with an adjustable response</h2>

Picture a sorting machine that takes in two measurements. It multiplies each measurement by a weight, adds a bias, and passes the total through a response function. That is how a common artificial neuron computes its output. A positive weight pushes the score up when its input grows; a negative weight pulls it down. Even when every input is zero, the bias sets the starting level.

The word “neuron” is a loose analogy. This scalar calculation does not simulate ion channels, spikes, dendritic dynamics or the physiology of a brain cell. [Deep Learning, Chapter 6, opening discussion](https://www.deeplearningbook.org/contents/mlp.html) explicitly treats the biological inspiration as loose. [D2L, Section 5.1.1](https://d2l.ai/chapter_multilayer-perceptrons/mlp.html) describes layers built from affine maps and elementwise nonlinearities. Our example isolates one such unit so every number remains visible.

Read [dot products](/en/wiki/inner-products/) and the [chain rule](/en/wiki/chain-rule/) first. The [perceptron algorithm](/en/wiki/perceptron/) is a particular threshold-based learning rule; “artificial neuron” names a broader building block.
