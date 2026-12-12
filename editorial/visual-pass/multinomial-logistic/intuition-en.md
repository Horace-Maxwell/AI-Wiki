<h2 id="intuition">Choose one label from several alternatives</h2>

Suppose a laboratory sorts readings into three mutually exclusive signal classes. Each observation has two numeric features and exactly one correct class. Three independent yes/no scores would not automatically describe a single choice: all three could be high at once.

<strong>Multinomial logistic regression</strong> fits the classes jointly. Each class gets an affine score, and one shared softmax denominator turns those scores into a categorical distribution. “Multinomial” here names the classification model; it is not polynomial regression, and this implementation does not model several simultaneous labels.

The [binary logistic regression](/en/wiki/logistic-regression/), [softmax](/en/wiki/softmax/) and [cross-entropy](/en/wiki/cross-entropy/) chapters supply the building blocks. This chapter connects them into a fitted multiclass model, including the choices that make its parameters interpretable. Stanford's CS229 §2.3 derives the joint likelihood and gradient. [Notes dated August 23, 2026, pp. 25–27](https://cs229.stanford.edu/main_notes.pdf#page=26).
