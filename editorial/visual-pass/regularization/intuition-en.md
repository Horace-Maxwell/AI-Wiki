<h2 id="intuition">A good fit still leaves choices</h2>

Suppose a model can explain the training observations with several very different functions. Which one should it use on new inputs? Training loss alone may not decide. Regularization changes the preference among fits: it may discourage large weights, restrict a function's shape, impose a useful invariance, or stop a training process before it fits every fluctuation.

The word does not name one algorithm. [Deep Learning, Chapter 7](https://www.deeplearningbook.org/contents/regularization.html) groups several ways of influencing generalization under it. Whether a particular choice helps depends on whether its preference suits the task. Pulling a coefficient toward zero helps some problems and hurts others; [bias and variance](/en/wiki/bias-variance/) gives a small experiment where this can be calculated exactly.

We will compare three precise choices on one two-coordinate problem: a quadratic penalty, an absolute-value penalty, and early stopping. This makes it possible to see what changes, without treating every method as a synonym for “make the model smaller.”
