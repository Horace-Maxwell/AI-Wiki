<h2 id="intuition">Two scores, two different questions</h2>

Four customers have feature values 0, 1, 10 and 11. A clustering puts the first two together and the last two together. The grouping looks tidy: each pair is close, and a wide gap separates the pairs. Yet if the category we care about alternates across the records as A, B, A, B, those neat geometric groups disagree with it.

Nothing went wrong with the arithmetic; we simply asked two different questions. An internal measure uses features, distances and cluster assignments to judge geometric structure, whereas an external measure compares assignments against a reference partition. A third question, stability, asks whether reasonable changes to the data or fitting choices keep the result intact. Practical usefulness requires another check against the task itself.

This chapter computes a silhouette score and an adjusted Rand index (ARI) on the same small dataset. The geometric grouping gets a silhouette near 0.90 but an ARI of −0.5 against the specified categories. Grouping by those categories gives ARI 1 but a negative silhouette. You can reproduce both results without installing a clustering library.

Evaluation takes an existing partition as input. The functions below do not fit [k-means](/en/wiki/kmeans/) or [DBSCAN](/en/wiki/dbscan/). Keeping fitting and evaluation separate makes it easier to see which records, distances and labels each score actually uses.
