<h2 id="intuition">Which result should appear first?</h2>

A search engine can find several relevant pages and still put them in an unhelpful order. Learning to rank trains a scoring rule that orders candidates inside a single query. Its training data can be relevance grades, pairwise preferences, or user feedback.

The query matters. A page that answers one question well can be irrelevant to another, so both comparisons and evaluation should keep query groups intact. We will train one shared scalar weight on two tiny queries, check its gradient, and measure the resulting rankings. Read [logistic regression](/en/wiki/logistic-regression/) and [gradient descent](/en/wiki/gradient-descent/) first.
