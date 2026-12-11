<h2 id="intuition">One large error or two smaller errors?</h2>

Picture two prediction methods whose two residual coordinates are in the same units: one misses by $a=(5,0)$ (one big miss and one exact hit), while the other misses by $b=(3,3)$ (two smaller misses). Which error is smaller? Adding absolute errors favors $a$, with 5 rather than 6. Checking the single worst error favors $b$, with 3 rather than 5. Neither calculation is wrong; they simply define “size” differently.

A **norm** is a rule that assigns a length to a vector, and taking the norm of the difference between two vectors defines a distance. Choosing a norm is a modeling decision: it sets how coordinate errors combine and shapes what a training procedure prefers for both errors and parameters. This is a constructed example, not proof that one metric is always better.
