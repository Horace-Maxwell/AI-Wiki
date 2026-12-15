<h2 id="intuition">Carry a state instead of restarting the calculation</h2>

A sequence model reads a new input while keeping a state from earlier ones. If you reset that state before every element, the same small network may still run with no shape error—yet its recurrent context is gone. If you carry the state into an unrelated sequence, it can mix information that belongs apart.

[Deep Learning, Sections 10.1–10.2](https://www.deeplearningbook.org/contents/rnn.html) explains recurrence by unfolding one shared transition through time. The fixed [PyTorch 2.8 RNN documentation](https://docs.pytorch.org/docs/2.8/generated/torch.nn.RNN.html) describes an Elman-style recurrence with tanh or ReLU. This chapter builds one tanh layer and keeps state values, trainable parameters and optional output readout separate.
