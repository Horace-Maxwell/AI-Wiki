<h2 id="intuition">Build a weighted neighborhood, then lay it out</h2>

Six archive items have measured coordinates `(0,0), (1,0), (3,1), (9,4), (11,4), (14,6)`. We want a one-dimensional arrangement that keeps important local relationships visible. A straight projection is one option. UMAP takes another route: it builds locally scaled neighbor connections, combines them into a weighted graph, and then moves low-dimensional points to represent that graph.

These are two separate computational stages. Constructing the graph alone does not produce an embedding. Our complete teaching program performs both: it builds a small graph and then optimizes all displayed coordinates. Its full edge cross entropy drops from about `6.889781` to `3.209096` over 100 accepted updates.

The graph and objective come from the UMAP framework, though this is a deliberately small variant: exact neighbor search, one-dimensional output, a fixed curve exponent, supplied initialization, and full-gradient descent. It is not a reimplementation of every default in `umap-learn`. The original work motivates the construction using geometry and topology; the practical representation here is its weighted graph of pairwise connections. [Author paper, 2020 revision](https://arxiv.org/abs/1802.03426v3)
