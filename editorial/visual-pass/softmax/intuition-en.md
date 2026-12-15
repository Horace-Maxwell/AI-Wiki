<h2 id="intuition">A score of 1000 is not a probability</h2>

A classifier gives three document categories scores of 1000, 1001, and 999. The second category ranks first, yet those raw numbers do not express uncertainty: they neither lie between zero and one nor sum to one. Softmax turns these scores, often called logits, into roughly 0.245, 0.665, and 0.090.

Only score differences matter. Subtracting 1000 from every score yields 0, 1, and −1 and leaves the distribution unchanged. That helps both with understanding the model and with avoiding numerical overflow. A logit is an unconstrained real score; calling it a probability before normalization confuses two different quantities.
