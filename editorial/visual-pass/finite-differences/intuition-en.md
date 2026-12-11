<h2 id="intuition">Estimate a slope by asking for two nearby values</h2>

Suppose you can run a loss function, but you cannot see its derivative code. Call it at two nearby inputs, divide the output change by the input change, and you get a finite-difference slope estimate. That makes finite differences useful for diagnostics and for functions available only through an evaluator.

There is a catch: shrinking the gap does not keep improving a floating-point estimate forever. Eventually two nearby inputs or outputs become too close to tell apart. We first isolate the pure mathematical error with exact fractions, then show a tiny floating-point step that returns zero for a nonzero derivative.

Read [derivatives](/en/wiki/derivatives/), [Taylor expansions](/en/wiki/taylor-expansion/) and [floating point](/en/wiki/floating-point/) first. Finite differences approximate derivatives; they are not automatic differentiation.
