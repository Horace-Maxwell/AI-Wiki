<h2 id="intuition">Can the class fit every labeling of these points?</h2>

Place three distinct objects on a table and give each one a binary label. A classifier might fit the particular labels you picked. Now flip those labels through every possible combination: can the same class of classifiers match all eight assignments, switching to a different classifier in the class whenever needed?

That is a **shattering** question. It asks what a hypothesis class can express as a whole, not what one trained model or one successful optimization run achieves. VC dimension measures the largest number of points on which the class can realize every binary labeling. The abbreviation names Vapnik and Chervonenkis. [Stanford CS229, §4, pp. 9–10](https://cs229.stanford.edu/notes_archive/cs229-notes4.pdf#page=9).

This chapter computes the answer for a small, explicitly listed class and returns direct evidence: a hypothesis for every labeling of a shattered set, plus a missing labeling for every candidate set one size larger. Thresholds, intervals, and planar separators show why the geometry of the class matters more than counting parameter slots. The [PAC learning chapter](/en/wiki/pac-learning/) explains the statistical guarantees to which this combinatorial quantity connects.
