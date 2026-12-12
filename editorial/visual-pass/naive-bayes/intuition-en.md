<h2 id="intuition">A few word counts can make a useful first classifier</h2>

Take four invented messages. Label `offer offer now` and `offer free` as `promo`, and `meeting now` and `meeting agenda` as `work`. Now a new message arrives saying `offer offer`. Training word counts point toward `promo`, so the question is how to turn those counts into a repeatable classification rule.

Naive Bayes assigns each class a prior weight and then combines evidence across features using a deliberately simple model. In the implementation below, both classes start with equal prior probability. After smoothing, an `offer` token has probability $4/11$ under `promo` and $1/10$ under `work`. Seeing `offer` twice gives a likelihood ratio of $1600/121$ and a normalized `promo` score of $1600/1721$, about 0.9297. That last number is conditional on fitted model parameters, not a measured guarantee that 92.97% of such predictions will be correct.
