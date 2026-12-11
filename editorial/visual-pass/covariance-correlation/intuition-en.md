<h2 id="intuition">Do two errors move together?</h2>

Suppose two models predict on the same set of cases. Knowing each model's own error variance still leaves open how much averaging their predictions will help: their errors might offset each other, or both might fail on the same cases. Covariance checks whether the two deviations from their own means tend to share the same sign. Keeping each case paired matters—shuffling one model's errors breaks the pairing and changes the question.

Take three invented, equally weighted pairs $(0,0)$, $(1,2)$, and $(2,1)$. Both coordinates have mean 1, and the products of centered deviations are $1$, $0$, and $0$, giving covariance $1/3$. Since both variances equal $2/3$, the correlation is $1/2$. Scaling the first coordinate by 100 multiplies covariance by 100 while leaving correlation unchanged: covariance keeps measurement units, whereas correlation removes positive scaling.
