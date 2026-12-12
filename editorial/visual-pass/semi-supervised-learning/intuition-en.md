<h2 id="intuition">Unlabeled examples supply structure, not answers</h2>

Suppose you know the category of two documents while holding many more without labels. Similarities among the unlabeled documents may suggest where a category extends, yet they cannot by themselves tell you which similarities matter for that category.

Semi-supervised learning combines labeled and unlabeled training examples. Graph propagation is one approach; pseudo-labeling, consistency regularization, and generative models rely on other assumptions. By contrast, [active learning](/en/wiki/active-learning/) asks for additional labels. [Settles's survey, Section 7.1](https://burrsettles.com/pub/settles.activelearning.pdf#page=46), discusses both the distinction and ways to combine them.

Our laboratory is a five-node chain 0–1–2–3–4 where only node 0 (label 0) and node 4 (label 1) are revealed. Hidden labels at nodes 1, 2, and 3 enter only for evaluation, never for propagation. Read [supervised learning](/en/wiki/supervised-learning/) and [linear systems](/en/wiki/linear-systems/) first.
