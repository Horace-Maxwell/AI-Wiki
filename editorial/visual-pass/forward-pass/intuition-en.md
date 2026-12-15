<h2 id="intuition">Run the model before asking it to learn</h2>

A forward pass runs a model with its current parameters. Starting from the inputs, it computes each step only after its inputs are ready. Training uses a forward pass to get predictions and often a loss, then a backward pass for derivatives, and then an optimizer step to update parameters. These are separate operations.

A wrong forward value cannot be repaired by a correct derivative of that wrong computation. Shape checks, intermediate values, and a tiny scalar reference therefore belong near the start of debugging. This chapter runs a small batch through two affine layers with a ReLU between them and keeps every intermediate array visible.

[D2L, Sections 5.3.1–5.3.2](https://d2l.ai/chapter_multilayer-perceptrons/backprop.html) explains dependency order and intermediate variables. [Deep Learning, Chapter 6 opening discussion](https://www.deeplearningbook.org/contents/mlp.html) describes feedforward function composition. Read [matrix multiplication](/en/wiki/matrix-multiplication/) and [multilayer perceptrons](/en/wiki/multilayer-perceptron/) first.
