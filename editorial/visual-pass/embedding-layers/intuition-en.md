<h2 id="intuition">An integer selects a row; it does not measure meaning</h2>

A token ID of 12 is not twice as meaningful as ID 6. Token IDs are labels that pick rows from an embedding table, and each picked row is a real-valued vector that later computation can use. If an ID appears more than once, it selects the same parameter row again, so the gradients from its uses must accumulate.

[Bengio and colleagues' 2003 paper, Section 2](https://jmlr.org/papers/volume3/bengio03a/bengio03a.pdf) stores word features as a vocabulary-by-feature matrix learned jointly with a language model. The fixed [PyTorch 2.8 Embedding documentation](https://docs.pytorch.org/docs/2.8/generated/torch.nn.Embedding.html) describes it as a lookup table where input indices fetch matching vectors. Looking up a row is the layer operation; a useful representation comes from the training task, data and surrounding model.
