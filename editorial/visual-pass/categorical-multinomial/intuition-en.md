<h2 id="intuition">Three labels, two different questions</h2>

Picture a simple request router that sends each incoming request to a cache, a calculator, or a search service with probabilities $1/2$, $1/3$, and $1/6$. Assume requests are independent and keep those same probabilities throughout (these are invented teaching numbers, not live production data).

For a single request, we ask which **category** it hits. For three requests, we can instead ask for **counts**: how likely are two cache hits, one calculator hit, and zero search hits? The specific sequence cache–cache–calculator has probability $1/12$, yet cache–calculator–cache and calculator–cache–cache produce the same count vector. Summing all three disjoint sequences gives $1/4$.

The categorical distribution describes one label, while the multinomial distribution describes a count vector from a fixed number of repeated categorical draws. Keeping the two separate avoids dropping that factor of three. Storing the labels as 0, 1, and 2 is convenient in code, but those codes are plain identifiers unless the problem supplies a meaningful order or distance—they do not mean search is twice calculator or that cache sits closer to calculator. A one-hot vector represents the label without smuggling in fake spacing.
