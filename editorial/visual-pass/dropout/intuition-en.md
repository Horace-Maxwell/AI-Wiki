<h2 id="intuition">Remove a feature, then compensate for its absence</h2>

Suppose two features contribute +2 and −2 to a prediction. Together they cancel. If each is dropped independently half the time, the prediction sometimes swings strongly positive and sometimes strongly negative. Matching the average prediction does not remove that extra uncertainty, and squared loss notices it.

Dropout inserts random masks during training. The [2014 paper, Sections 1 and 4](https://jmlr.org/papers/volume15/srivastava14a/srivastava14a.pdf) describes independently retaining units and sharing parameters across the resulting subnetworks. Its basic convention rescales outgoing weights for inference. The fixed [PyTorch 2.8 Dropout documentation](https://docs.pytorch.org/docs/2.8/generated/torch.nn.Dropout.html) instead rescales retained activations during training, leaving the dropout operation as identity during evaluation.

We use that second convention, called inverted dropout. To avoid a common notation trap, q always means **keep probability** here. The PyTorch argument p means drop probability, so p=1−q. The original paper uses p for retention.
