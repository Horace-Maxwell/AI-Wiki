<h2 id="intuition">How many arrivals, and how long until the next?</h2>

Picture a teaching model where arrivals occur at a steady average rate of two per minute. Asking “how many arrive in the next half-minute?” calls for an integer count, while asking “how long until the next arrival?” calls for a nonnegative duration. The two questions use different units and follow different distributions.

Knowing the average rate alone still leaves both answers open: two arrivals scheduled on the dot each minute and irregular bursts can share the exact same long-run rate. To connect counts and waiting times, we explicitly assume a **homogeneous Poisson process** when modeling the stream. Under that model, a half-minute window has expected count 1, the probability of zero arrivals is $e^{-1}\approx0.3679$, and the probability of waiting at most half a minute is $1-e^{-1}\approx0.6321$.

Those last two numbers sum to 1 because “still waiting after half a minute” is the exact same event as “zero arrivals in that half-minute.” That identity bridges Poisson counts and exponential waits, though it does not force arbitrary real-world count data to follow either formula.
