<h2 id="intuition">The next four trials are not the unknown probability</h2>

After three successes and one failure, a Beta(2,2) prior updates to a Beta(5,3) posterior for the unknown success probability $p$, with posterior mean $5/8$. Now you want to plan for the next four trials. Should you plug in $p = 5/8$ as if it were known for sure?

Plugging in $5/8$ gets the expected number of successes right ($4 \times 5/8 = 2.5$), but it understates how uncertain the count is. Averaging over the posterior gives variance $5/4$, while a fixed-$5/8$ binomial model gives only $15/16$. If $p$ happens to be higher than $5/8$, that pushes all four future trials up together, which raises the chance of extreme counts.

A posterior distribution is about unknown parameters. A **posterior predictive distribution** is about future observations, averaging the observation model over that parameter uncertainty. [MML, Section 8.4.2](https://mml-book.github.io/book/mml-book.pdf#page=280) explains prediction by marginalizing parameters, and [Stan's prediction guide](https://mc-stan.org/docs/stan-users-guide/posterior-prediction.html#posterior-predictive-distribution) states the predictive integral.
