<h2 id="intuition">The final answer fits, but the intermediate value does not</h2>

Suppose two choices have unnormalized log scores of `1000` and `1001`. Their combined log weight is $\log(e^{1000}+e^{1001})$, which is about `1001.313262`. That final number fits easily in ordinary binary64, yet computing $e^{1000}$ and $e^{1001}$ along the way overflows immediately.

The log-sum-exp trick shifts the scores to a safe scale before taking exponentials. This is useful when adding tiny probabilities in log space, normalizing classifier scores, or merging alternative paths. Multiplying probabilities turns into adding logs; **adding** probabilities requires log-sum-exp. Mixing up the two changes the probability model. [Deep Learning, Section 4.1](https://www.deeplearningbook.org/contents/numerical.html)
