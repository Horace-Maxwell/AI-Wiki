<h2 id="intuition">The first two centers can miss half the picture</h2>

Five calibration settings sit at (−2,0), (−1,1), (0,0), (8,0), and (9,1), and we want two representatives. Picking the first two records places both centers on the left and leaves a squared-distance cost of 184. Picking records 0 and 4 instead brings the cost down to 8. Before any iterative refinement runs, the starting positions have already changed the problem faced by the next step.

k-means++ makes the second choice depend on what the first center still represents poorly. A distant point gets more probability, but is not certain to be chosen. This chapter follows those probabilities exactly. The [k-means algorithm](/en/wiki/kmeans/) explains the later assignment and mean-update steps; initialization chooses where those steps begin.
