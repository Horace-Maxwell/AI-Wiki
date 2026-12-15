<h2 id="intuition">A guarantee about repeating the learning experiment</h2>

Suppose a sorting device needs to flag items above an unknown threshold. You label a small random sample, fit a threshold, and put it to work. A useful guarantee specifies two separate things: how much population error you can tolerate, and how often the learning procedure may miss that target if you draw a fresh training sample from scratch.

**Probably approximately correct learning**, or **PAC learning**, keeps those two allowances distinct. The accuracy parameter ε bounds the predictor's population error, while the failure parameter δ bounds the probability that training returns a predictor exceeding that error. Neither is a confidence score for a single item. They describe two different random experiments: first drawing a training set, and then drawing a future item for the learned predictor.

We use modern binary classification with labeled IID examples. Valiant's 1984 paper established a computational framework for probabilistic learning, but its particular protocol supplies positive examples and may permit queries; it also uses a one-sided error requirement. Those details are not silently replaced by the modern protocol implemented here. [Original paper, §§2–3, pp. 1136–1137](https://courses.grainger.illinois.edu/ece544na/fa2014/valiant84.pdf#page=3).
