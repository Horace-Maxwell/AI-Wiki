<h2 id="intuition">A cluster need not survive at the same distance as its neighbor</h2>

A maintenance cart records seven stopping positions along a corridor: 0, 1, 2, 10, 12, 14 and 30 metres. The first three stops form a tight group, the next three are more spread out, and the last stop sits far away. One distance threshold can sometimes recover this pattern, but picking it gets awkward when dense groups have internal gaps and sparse groups sit near other points.

HDBSCAN builds a hierarchy across distance scales, simplifies it, and picks nonoverlapping branches using a persistence score. The chosen branches can live over different ranges of scales. It still depends on the distance representation and parameters; it does not discover an objectively correct taxonomy. Campello, Moulavi and Sander introduced this hierarchy and stability selection in their [2013 paper](https://link.springer.com/chapter/10.1007/978-3-642-37456-2_14).

Two controls answer different questions. `min_samples` sets the neighborhood used to measure local crowding, while `min_cluster_size` sets which branches are large enough to count as clusters. Increasing one does not substitute for increasing the other. We will keep both explicit and trace every decision in an exact one-dimensional calculation.
