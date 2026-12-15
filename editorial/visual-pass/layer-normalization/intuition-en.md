<h2 id="intuition">Normalize a token, or normalize a whole sequence?</h2>

Picture a tensor of shape (2, 2, 3): two examples, two time steps, and three features. Saying “apply layer normalization” does not yet pin down what happens. Normalizing the last feature axis gives each token its own mean and spread. Normalizing the last two axes makes both time steps share one mean and spread. Both can be written as LayerNorm calls, yet they do different work.

[Ba, Kiros and Hinton's 2016 paper, Section 3](https://arxiv.org/pdf/1607.06450v1) computes statistics across a layer's hidden units for a single training case, and its recurrent form computes them at each time step. The fixed [PyTorch 2.8 LayerNorm documentation](https://docs.pytorch.org/docs/2.8/generated/torch.nn.LayerNorm.html) picks the trailing axes via `normalized_shape`, learns one scale and shift per element, and uses statistics from the current input in both training and evaluation.
