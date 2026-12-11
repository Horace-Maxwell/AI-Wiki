<h2 id="intuition">How does an item receive a score?</h2>

Suppose you rate a product using two numbers on agreed scales: benefit and cost. With preference weights $w=(2,-1)$ and item features $x=(3,4)$, the score is $2\times3-1\times4=2$. Higher benefit raises the score, while higher cost lowers it. This invented example shows how an operation between two vectors compresses multiple inputs into a single scalar.

That operation is the **dot product**: multiply matching coordinates and add them up. It can act as a weighted score or, in Euclidean space, measure how closely two directions align. Because a dot product can be large simply because a vector is longer, comparing directions alone requires normalizing for length.
