<h2 id="intuition">A small coefficient can become exactly zero</h2>

Imagine a small regression model with two centered features whose ordinary least squares coefficients are 3 and $1/2$. If you want a simpler model that uses fewer features, you can trade some training fit for a penalty on the sum of absolute coefficient values. Unlike ridge shrinkage, Lasso's optimum can land exactly at zero.

In a four-point invented example with feature rows $(1,0), (-1,0), (0,1), (0,-1)$ and responses $3, -3, 1/2, -1/2$, using the average-loss convention below with $\lambda = 1/2$ gives coefficients $(2, 0)$. The first weight shrinks from 3 to 2, while the second drops all the way to zero. This happens because of the penalty's shape, not because the second feature has been proved irrelevant to the world.

“Lasso” stands for least absolute shrinkage and selection operator. Tibshirani's [1996 paper, Sections 1–2](https://rss.onlinelibrary.wiley.com/doi/abs/10.1111/j.2517-6161.1996.tb02080.x) introduced the method via a constraint on the sum of absolute coefficients; below we work with the related penalized objective to derive a direct coordinate-descent solver.
