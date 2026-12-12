<h2 id="intuition">Measure the extra log loss from using the wrong forecast</h2>

A toy signal is red with probability 3/4 and blue with probability 1/4, while a reference predictor assigns 1/2 to each color. Compared with a predictor that knows the target probabilities, how much extra log loss does the reference pay on average? On red, the reference pays an extra log loss of $\log(0.75/0.5)=\log 1.5 > 0$; on blue, it actually does better, with $\log(0.25/0.5)=\log 0.5 < 0$.

Averaging those per-outcome differences under the target probabilities gives about 0.130812 nats—the Kullback–Leibler divergence from the target to the reference. Individual terms can be negative, but the full expectation between two valid probability distributions cannot. That distinction matters when a small evaluation sample happens to draw many blue outcomes: its sample excess log loss can be negative without disproving the theorem.
