<h2 id="intuition">A shape is a set of slots, not a complete description</h2>

Picture two sentences, each padded to three token positions, with two numbers recorded for every token. You can store them in a grid of shape $(2, 3, 2)$: the first axis picks the sentence, the second picks the token position, and the third picks the feature. If you swap the two axes of length 2, the shape still reads $(2, 3, 2)$, but every number now sits in the wrong role.

Because of that, a label like “input: $2 \times 3 \times 2$” is weaker than “input: batch × token × channel.” Many model bugs leave every axis length untouched while quietly mixing examples together or normalizing across the wrong axis.

Following the array convention in [Deep Learning, §2.1](https://www.deeplearningbook.org/contents/linear_algebra.html), a **tensor** is a grid of numbers that generalizes scalars, vectors, and matrices to any number of axes. This chapter uses that convention and names every axis explicitly; the [tensor products](/en/wiki/tensor-products/) chapter covers the algebraic product of spaces.
