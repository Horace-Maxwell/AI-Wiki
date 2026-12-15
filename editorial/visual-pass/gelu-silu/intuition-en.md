<h2 id="intuition">A smooth gate can dip below zero</h2>

ReLU keeps positive inputs and discards negative ones. GELU and SiLU instead multiply the input by a smooth weight between zero and one. Negative inputs are partly retained, while very negative inputs get weights close to zero. Because of that, the curves dip below zero before rising: they are smooth, yet not monotone.

This matters when reading a local derivative. A negative derivative is not necessarily a coding error; it can be part of the chosen activation. Conversely, “smooth” does not mean “nonzero derivative everywhere.” Each function has a stationary point on its negative side.

[Hendrycks and Gimpel's GELU paper, fixed v 5, Section 2](https://arxiv.org/pdf/1606.08415v5#page=2) defines Gaussian weighting and approximations. [Elfwing, Uchibe and Doya, fixed v 3, Section 2.2](https://arxiv.org/pdf/1702.03118v3#page=3) defines SiLU and its derivative-based companion dSiLU. Start with [sigmoid and tanh](/en/wiki/sigmoid-tanh/) and [Gaussian distributions](/en/wiki/gaussian/).
