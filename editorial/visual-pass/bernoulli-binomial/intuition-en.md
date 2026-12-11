<h2 id="intuition">One outcome or a count of outcomes?</h2>

Suppose a simple model says each of four independent requests fails with probability $1/4$. Record a failure as 1 and a completion as 0. A single request has just two outcomes, modeled by a Bernoulli distribution. The total number of failures across all four requests can be 0, 1, 2, 3, or 4, modeled by a binomial distribution.

The specific sequence $1,1,0,0$ has probability $9/256$. Yet the event “exactly two failures” has probability $54/256$—six times larger—because those two failures can land in any two of the four slots. Treating a count as if it were a single ordered sequence drops those extra arrangements. Keep in mind that this model is hypothetical: a shared outage that knocks out requests together would break the independence assumption.
