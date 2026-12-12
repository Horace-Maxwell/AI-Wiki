<h2 id="intuition">Compute the inner product without building every feature</h2>

A straight line in the original coordinates may be too restrictive. Adding squares and cross-products lets a linear model capture a curved pattern, though expanding the feature vector can make it large. The kernel trick is an algebraic way to use some of those models while computing feature inner products directly.

Let phi map an input into a real inner-product space, where a kernel returns the inner product. If a model's feature-space weight vector is a linear combination of training features, its score can be written entirely in kernel evaluations:

$$
k(x,z)=\langle\phi(x),\phi(z)\rangle,\qquad w=\sum_{i=1}^{n}\alpha_i\phi(x_i),\qquad f(z)=\langle w,\phi(z)\rangle=\sum_{i=1}^{n}\alpha_i k(x_i,z).
$$

That last equality is the trick: substitute the expansion for w and use linearity of the inner product. We still need a learning rule to choose the coefficients. This chapter supplies coefficients to check the representation; it does not claim to train a classifier by constructing a kernel matrix.

Algorithms that can be expressed using these inner products can often be rewritten in this form. An arbitrary algorithm that uses feature coordinates in other ways cannot be converted just by replacing one dot product. The Stanford notes demonstrate how the coefficient representation can remain closed under particular learning updates. [CS229, §§1.1–1.3](https://cs229.stanford.edu/summer2023/cs229-notes3.pdf)
