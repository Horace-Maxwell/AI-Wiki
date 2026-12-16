<h2 id="intuition">Keep one reading that describes most of the movement</h2>

Two sensors record four invented observations: (13,21), (11,23), (9,17), and (7,19). Suppose both channels have comparable units, and we only have room to store one number per observation plus a shared decoding rule. Keeping just the first sensor would discard the second sensor's changes, so we ask whether a combination can describe the observations more economically.

Subtract the mean (10,20) to get the centered points (3,1), (1,3), (−1,−3), and (−3,−1). They spread farther along the diagonal where both channels rise together than across it. Projecting onto that diagonal stores one signed coordinate per point. Decoding gives (12,22) for the first two observations and (8,18) for the last two, so each reconstruction has squared error 2 and the total squared error is 8.

Principal component analysis, or PCA, chooses orthogonal directions that maximize retained variance. Equivalently, it chooses a linear subspace giving the smallest total squared reconstruction error after centering. This equivalence concerns the specified geometry; it says nothing by itself about which features predict a later target. [MML, §§10.1–10.3](https://mml-book.github.io/book/mml-book.pdf#page=324)
