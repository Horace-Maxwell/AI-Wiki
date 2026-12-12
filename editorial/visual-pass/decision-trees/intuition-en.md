<h2 id="intuition">Intuition: turn prediction into a sequence of questions</h2>

To predict whether equipment needs maintenance, a decision tree might first check whether vibration passes a threshold, and next check whether operating time passes another threshold. Each leaf stores a class distribution or a numeric prediction. Training selects these questions from data instead of having a person write every rule by hand.

On a continuous feature, a binary split typically has the form $x_j\leq t$. Partitioning regions recursively builds a piecewise prediction function. A small tree can be read directly, but a very deep tree is not necessarily easy to understand as a whole. For the broader methods, see the [scikit-learn tree guide](https://scikit-learn.org/stable/modules/tree.html) and [CS229 decision-tree notes, Sections 1.1–1.4](https://cs229.stanford.edu/summer2023/cs229-notes-decision_trees.pdf).
