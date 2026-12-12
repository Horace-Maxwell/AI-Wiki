<h2 id="intuition">A high average can conceal where the mistakes happen</h2>

Imagine a fictional character reader with one crude feature that classifies a mark as `left` or `right`. Its fixed rule predicts label 0 for left and label 1 for right. Characters appear in two styles, with probabilities assigned by hand so every number can be checked exactly:

| Style group | Share under P | Error within the group | Accuracy within the group |
|---|---:|---:|---:|
| plain | 95% | 2% | 98% |
| ornate | 5% | 40% | 60% |

Overall error under P is 3.9%, or 96.1% accuracy. That average is exact, yet it answers a different question from "how well does the reader handle ornate characters?" If future inputs mix both styles equally, overall error jumps to 21%, even though the rule and both conditional group errors never changed.

This chapter separates three distinct questions: performance on the examples used to fit or choose a model, risk on fresh examples from the same distribution, and risk when the distribution shifts. No single test score answers all three. The table above is a probability model, not a measurement of a real character-recognition system.
