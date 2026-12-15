<h2 id="intuition">A promise about existence, with conditions</h2>

When someone says, “A neural network can approximate any function,” ask four questions first: on which domain, under which error measure, with which activation, and with how many units? Without those details, the sentence can suggest guarantees that the mathematics never supplied.

Universal approximation is a density statement about a family of functions: every target in a specified class can be approached arbitrarily closely under a specified notion of error. It does not identify a trained model. [Cybenko's 1989 paper, Theorem 2, printed page 308](https://web.njit.edu/~usman/courses/cs675_fall20/10.1.1.441.7873.pdf#page=6) gives the continuous sigmoidal case below. [Deep Learning, Section 6.4.1](https://www.deeplearningbook.org/contents/mlp.html) discusses why representability leaves optimization and generalization unresolved.

Start with [multilayer perceptrons](/en/wiki/multilayer-perceptron/) and [norms](/en/wiki/norms/). We state one precise theorem, sketch why it works, then build a separate, explicitly solvable example so approximation error becomes concrete.
