<h2 id="intuition">Reading a batch is not always an optimizer step</h2>

A log that says “two epochs, batch size four” does not tell you how many parameter updates occurred. The dataset may have a short final batch, gradients may be accumulated across several batches, and a partial accumulation window may be flushed or discarded at an epoch boundary.

For a finite dataset, an epoch commonly means one planned pass under the chosen sampler. A microbatch is one group evaluated together. An optimizer step is one application of the parameter-update rule. These counters can differ even in a small, single-process training loop.

The fixed [PyTorch 2.8 data-loading documentation](https://docs.pytorch.org/docs/2.8/data.html) distinguishes sampler order, batching, and `drop_last`. [Deep Learning, Section 8.3.1, Algorithm 8.1](https://www.deeplearningbook.org/contents/optimization.html) separates estimating a gradient from applying an update. The complete loop below tracks all three counters and performs actual rational-valued updates.
