<h2 id="intuition">A tree of merges keeps several resolutions</h2>

Five toy timing offsets sit at 0, 1, 4, 5, and 9 minutes. At a fine resolution, 0 and 1 group together, and 4 and 5 group together. The next step is less obvious: should those two pairs merge, or should 9 join the pair near 5? The answer depends on what “close groups” means.

Agglomerative hierarchical clustering starts with each observation in its own cluster and repeatedly merges one chosen pair. Rather than returning a single partition, it records every merge in a tree, and a cut picks a resolution afterward. Divisive methods build a hierarchy by splitting instead; this chapter implements the agglomerative case. A dendrogram is a record of that algorithm's decisions, not proof of a natural genealogy or a probability that two objects share a cause.

Unlike [k-means](/en/wiki/kmeans/), this construction needs neither initial centers nor a fixed final k during fitting. It still requires a dissimilarity, a linkage rule, and a tie convention. Different choices can produce different hierarchies from identical observations.
