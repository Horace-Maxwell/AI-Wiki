<h2 id="intuition">Let a strong feature sit out a few decisions</h2>

Suppose two sensors report the same binary switch state, and that switch state determines a device's label, while a third column records a varying nuisance reading. A greedy tree that sees all columns can keep choosing the first sensor, and drawing different training samples does not necessarily change that choice.

A random forest adds another random decision: at each eligible node, it shows the tree only a subset of the features. When the first sensor is left out, another feature gets a chance to compete. The split threshold is still chosen by a split criterion rather than drawn at random.

The small forest below combines bootstrap samples with a fresh feature subset at each node, recording both those subsets and the original sampled row indices so every tree's view can be inspected. In our constructed example, feature sampling spreads splits across both sensors and occasionally the nuisance column, while the forest's error on the chosen evaluation grid remains zero. More diverse trees are visible; better accuracy is not established.

Breiman's January 2001 author manuscript sets out a broad randomized-tree definition and then studies random input selection at each node with bootstrap sampling. The journal paper appeared in October 2001; those are different dates for the manuscript and publication, not competing invention dates. [Author manuscript, definition 1.1 and §§3.1–4](https://www.stat.berkeley.edu/~breiman/randomforest2001.pdf); [journal record](https://doi.org/10.1023/A:1010933404324).
