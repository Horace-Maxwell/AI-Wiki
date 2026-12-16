<h2 id="intuition">Two uses, one parameter</h2>

Suppose one scalar weight is used in two layers. If both layers point to the same shared parameter, both uses contribute to its update. If they just start with the same number, they are still two separate parameters. Starting at the same value does not create a constraint that their later updates must solve the same optimization problem.

[Deep Learning, Section 9.2](https://www.deeplearningbook.org/contents/convnets.html) defines parameter sharing and explains how a convolutional kernel reuses weights across spatial positions. [Bengio and colleagues' 2003 language-model paper, Sections 1.2 and 2](https://jmlr.org/papers/volume3/bengio03a/bengio03a.pdf) gives another setting: one word-feature table is shared across context positions. What is reused is the parameter itself, not necessarily its input or output.
