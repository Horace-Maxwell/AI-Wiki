<h2 id="intuition">Score predictions against what actually happens</h2>

A toy classifier always outputs the same three-category probabilities. In the target population, categories A, B, and C occur with probabilities $p=(1/2,1/4,1/4)$. Model M reports that same vector, while model N reports $q=(0.8,0.1,0.1)$. Both choose A when asked for their most likely category, so both achieve the same top-choice accuracy of one half—yet are their probability forecasts equally good?

Cross-entropy separates them: using natural logarithms, M scores about 1.039721 nats per observation and N scores about 1.262864 nats. N's stronger confidence in A helps on half the observations, but its smaller probabilities on B and C cost more on the other half. These constructed distributions make the tradeoff visible without a dataset or training run.

The averaging weights must come from the target population. If N evaluated itself under its own predicted probabilities, it would weight the outcomes it already expects—measuring N's predictive entropy, about 0.639032 nats, rather than its loss on the target population. Confidence alone does not answer the evaluation question.
