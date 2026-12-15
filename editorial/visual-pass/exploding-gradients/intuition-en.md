<h2 id="intuition">A derivative can grow before any number overflows</h2>

Suppose a recurrent computation multiplies its state by the same weight at every step. Even a modest weight above one can produce a large final state, and changing that shared weight affects every step. Because of that, the parameter derivative can grow much faster than looking at a single layer would suggest.

Exploding gradients refer to harmful growth in gradient magnitudes, often with depth or temporal distance. Infinity and NaN are possible numerical consequences, but a large finite gradient can already make an update destructive. A high loss alone is not enough to diagnose this mechanism.

[Pascanu, Mikolov and Bengio,2013, Sections 2.1–2.3](https://proceedings.mlr.press/v28/pascanu13.pdf#page=2) examines derivative products and sharp changes in the objective, and [D2L, Section 5.4.1.2](https://d2l.ai/chapter_multilayer-perceptrons/numerical-stability-and-init.html) introduces a matrix-product example. Here we use exact arithmetic to separate persistent growth, update overshoot and temporary amplification.
