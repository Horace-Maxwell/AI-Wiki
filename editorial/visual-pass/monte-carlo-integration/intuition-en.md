<h2 id="intuition">Estimate an integral by averaging random evaluations</h2>

Suppose you want a model's average loss across a whole distribution, but you cannot check every possible input. Instead, you draw a representative sample of inputs, compute the loss on each one, and take the average. **Monte Carlo integration** turns an integral into a statistical estimation problem.

Unlike a fixed-grid quadrature rule, its error comes from random sampling. A different random draw produces a different estimate. Fixing a reproducible seed preserves one particular run; it does not make that estimate exact or measure its uncertainty by itself.

Here we estimate the integral of $x^2$ on $[0, 1]$, where the exact value $1/3$ lets us inspect how the method behaves. Read [integration](/en/wiki/integration/), [expectation and variance](/en/wiki/expectation-variance/), and [random seeds](/en/wiki/random-seeds/) first.
