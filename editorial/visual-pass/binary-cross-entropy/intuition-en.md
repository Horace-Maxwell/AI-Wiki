<h2 id="intuition">The same accuracy can hide different probability errors</h2>

Two binary models can both predict the right class on a positive example while assigning probabilities 0.51 and 0.99. Zero-one accuracy scores both identically, but binary cross-entropy (BCE) tracks how much probability was placed on the observed outcome and penalizes confident errors heavily.

BCE serves as both a training objective and a probability-sensitive evaluation quantity. It is not the same as classification accuracy, a decision threshold or a cost matrix. [Deep Learning, Section 6.2.2.2](https://www.deeplearningbook.org/contents/mlp.html) derives the Bernoulli output loss, and the fixed [PyTorch 2.8 BCEWithLogitsLoss documentation](https://docs.pytorch.org/docs/2.8/generated/torch.nn.BCEWithLogitsLoss.html) defines logit input, positive-class weighting and reduction semantics. Our implementation below is independent standard-library code, not a PyTorch execution.

Read [Bernoulli and binomial distributions](/en/wiki/bernoulli-binomial/) and [sigmoid and tanh](/en/wiki/sigmoid-tanh/) first. This chapter focuses on what the loss estimates and what weighting changes, rather than repeating the activation's saturation comparison.
