<h2 id="intuition">Large misses count more than proportionally</h2>

Suppose a model must predict a single constant for three target durations $[2, 2, 8]$. Predicting 2 gives squared errors $[0, 0, 36]$, with mean 12. Predicting 4 gives $[4, 4, 16]$, with mean 8. Squared loss accepts two small errors to shrink one large miss.

Absolute loss chooses differently: mean absolute error is 2 at prediction 2, lower than $8/3$ at prediction 4. Neither preference is universal. Squaring reflects a specific error cost and statistical target, so choose it when those properties match the task.
