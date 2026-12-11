<h2 id="intuition">Two knobs, three readings</h2>

Imagine a toy sensor with two knobs, $a$ and $b$, and three readings: $a^2+b$, $ab$, and $\sin a$. Turn the first knob a little and all three readings may move. Turn the second knob and the third reading stays still. One slope cannot record all of those responses, but a table with one row per reading and one column per knob can.

That table is the **Jacobian**. It records the local linear response of a differentiable vector-valued function. For a linear map those entries stay fixed everywhere; for a nonlinear sensor they may change with the knob settings and must be evaluated at a specified input. [MML, Section 5.3](https://mml-book.github.io/book/mml-book.pdf#page=155)
