<h2 id="intuition">Four examples become two reference points</h2>

Suppose a toy sorter measures two numeric features. Class A has `(-2,2)` and `(2,2)`, whose average is `(0,2)`. Class B has `(5,-1)` and `(7,1)`, whose average is `(6,0)`. A nearest-centroid classifier stores those two averages and assigns any new observation to the closer one.

For query `(2,0)`, the squared distances are 8 to A and 16 to B, so it chooses A. There is no neighbor vote: each class gets one representative regardless of how many training rows it has. Nor does the method discover clusters, because the given labels decide which rows are averaged. When a single representative summarizes each class reasonably well, this serves as a compact baseline; the fixed [scikit-learn 1.7.2 guide, §1.6.5](https://scikit-learn.org/1.7/modules/neighbors.html#nearest-centroid-classifier) outlines this representation and its limitations.

Now divide the first feature by 10 before measuring distance. The same query `(2,0)` has squared distances 4.04 to A and 0.16 to B, flipping the answer to B. “Closest” only becomes meaningful after specifying the features and their scales.
