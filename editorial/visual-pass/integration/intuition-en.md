<h2 id="intuition">A rate becomes an amount when you add it over time</h2>

A server's power draw varies through the day, so a single watt reading cannot tell you total energy consumption. You have to accumulate power over time. In the same way, a probability density at one input cannot tell you a model's expected loss. You have to combine losses across possible inputs, weighted by density.

**Integration** describes this accumulation, while **numerical quadrature** approximates it from a limited set of function evaluations. They are related but different objects. The integral is defined by the mathematical function and domain, whereas an approximation also depends on sample locations and a rule for combining them.

This chapter treats continuous real-valued functions on a finite interval. Begin with [limits and continuity](/en/wiki/limits-continuity/) and [derivatives](/en/wiki/derivatives/). General measure-theoretic integration and high-dimensional Monte Carlo methods are separate topics.
