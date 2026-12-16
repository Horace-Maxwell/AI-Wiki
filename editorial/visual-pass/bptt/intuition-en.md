<h2 id="intuition">A state receives a local loss and a future loss</h2>

The loss at time three can depend on a weight that was used at times one, two and three. Backpropagation through time, or BPTT, adds up these routes through the unfolded computation. It does not make a separate trainable weight for each time step, and it does not update a weight as soon as the backward loop hits one use.

[Deep Learning, Section 10.2.2](https://www.deeplearningbook.org/contents/rnn.html) works out reverse accumulation on an unrolled RNN. [Pascanu, Mikolov and Bengio's 2013 paper, Section 2.1](https://proceedings.mlr.press/v28/pascanu13.pdf) studies the products of time-step derivatives that make recurrent training hard. Here a linear scalar recurrence lets us check the whole algorithm with exact fractions, including a deliberately truncated gradient.
