<h2 id="intuition">Your neighbors can change your normalized value</h2>

A value of three is high inside a batch of one, two, and three. The same three is low inside a batch of three, ten, and twenty. Batch normalization does that comparison inside a network: it shifts and scales each batch using the batch's own mean and spread, then applies a learned scale and shift.

The [2015 paper by Ioffe and Szegedy, Algorithm 1](https://proceedings.mlr.press/v37/ioffe15.pdf) defines this step. It treats each feature on its own and does not remove all links between features. During training, a sample's output depends on the other samples in its batch. During ordinary inference with stored statistics, that same sample can run alone.

This difference shows up when you reproduce a model. The fixed [PyTorch 2.8 BatchNorm 1d documentation](https://docs.pytorch.org/docs/2.8/generated/torch.nn.BatchNorm1d.html) uses one denominator for the training forward variance and a different one when updating the stored running variance. Calling both “the variance” can hide a real numerical gap.
