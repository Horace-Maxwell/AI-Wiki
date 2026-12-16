<h2 id="intuition">Limit the proposed signal without confusing the norm</h2>

The gradient vector (3, 4) has Euclidean norm 5. To cap the whole vector at norm 2 without changing its direction, multiply both entries by 2/5 to get (1.2, 1.6). Clipping each coordinate to [−2, 2] instead gives (2, 2), which has norm √8 and points in a different direction. These are different operations.

[Pascanu, Mikolov and Bengio,2013, Section 3.2, Algorithm 1](https://proceedings.mlr.press/v28/pascanu13.pdf#page=6) rescales the norm when it exceeds a threshold, and the fixed [PyTorch 2.8 clip_grad_norm_ documentation](https://docs.pytorch.org/docs/2.8/generated/torch.nn.utils.clip_grad_norm_.html) defines a norm across the gradients of the supplied parameter collection. This chapter implements its own pure list operation, using those definitions to make the scope of the norm clear.

Read [vector norms](/en/wiki/norms/) and [exploding gradients](/en/wiki/exploding-gradients/) first. Clipping can limit a finite gradient; it cannot reconstruct information already lost to nonfinite arithmetic.
