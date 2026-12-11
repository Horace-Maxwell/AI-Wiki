<h2 id="intuition">The average need not be an observed value</h2>

Suppose an invented batch job finishes in 0, 2, or 8 minutes with probabilities $1/4$, $1/2$, and $1/4$. Weighting each duration by its probability gives an expected time of 3 minutes, even though no single run ever takes 3 minutes. Now compare that with a second system that always takes 3 minutes. Both have the same average, yet they behave very differently.

Expectation gives you the probability-weighted center of a distribution, while variance measures how widely outcomes scatter around that center in squared units. Neither number alone describes the whole distribution or tells you how often a deadline will be missed. With a 5-minute deadline, the variable job misses $1/4$ of the time (whenever it hits 8 minutes), while the constant 3-minute system never misses.
