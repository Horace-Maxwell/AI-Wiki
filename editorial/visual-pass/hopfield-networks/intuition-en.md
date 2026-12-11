<h2 id="intuition">Intuition</h2>

A Hopfield network is a memory made of on/off units that are all wired to one another. It stores a few binary patterns (lists of on/off values) in its connection weights. Give it a damaged or partial cue, and units flip one at a time until it settles. Think of a ball rolling into the nearest valley: the network usually lands on the closest stored pattern.

John Hopfield (1982) asked whether useful computation could emerge from many simple interacting units, like magnetic domains in physics. His model is a content-addressable memory, also called an associative memory. Any large enough piece of a stored item brings back the whole item. Each stored item is a stable state that nearby states flow toward [Hopfield 1982, p. 2554][hopfield82].

The model also makes choices. Shown a mixed input $0.6 S_1 + 0.4 S_2$, a linear associative network gives a meaningless blend. Hopfield's nonlinear threshold units instead produce, with high probability, the output belonging to $S_1$ [Hopfield 1982, p. 2555][hopfield82].

Its units are two-state neurons like [McCulloch–Pitts neurons](/en/wiki/mcculloch-pitts/). Weights come from unit correlations, in the spirit of [Hebbian learning](/en/wiki/hebb-history/). With symmetric weights (equal in both directions), there is an energy function—a single score that never rises during one-at-a-time updates—so recall always stops at a stable state [Hopfield 1982, pp. 2554–2556][hopfield82].

The classical network holds only a small fraction as many patterns as it has units. A modern continuous version swaps the quadratic energy for one built on [log-sum-exp](/en/wiki/log-sum-exp/). Under stated assumptions, it stores exponentially many patterns. Its recall step is a [softmax](/en/wiki/softmax/) that its authors identify with transformer [attention](/en/wiki/attention/) [Ramsauer et al., pp. 1–5][ramsauer20].
