<h2 id="intuition">Which entries should a weight matrix change?</h2>

Picture a linear layer that turns two inputs into two outputs using a $2 \times 2$ weight matrix. One scalar loss scores its error. During training, you need to know how to nudge each of the four weights to lower that loss. **Matrix calculus** packages those four partial derivatives without hiding which input controls which output, so the **gradient** has the exact same shape as the weight matrix.

Getting transposes right is critical: a misplaced transpose can send updates to the wrong feature–output pair, and a square example may not reveal it. This article derives the multi-output least-squares gradient and checks a finite step with exact fractions. If matrix indices feel new, read [matrix multiplication](/en/wiki/matrix-multiplication/) and [partial derivatives](/en/wiki/partial-derivatives/) first.
