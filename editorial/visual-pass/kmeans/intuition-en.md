<h2 id="intuition">The same four points can produce two answers</h2>

Imagine four kiosks on a small map at A=(−2,−1), B=(−2,1), C=(2,−1), and D=(2,1). We want two representative locations, scored by the sum of squared Euclidean distances from each kiosk to its assigned representative. This is an invented geometry problem: squared distance is the stated objective, not a claim about actual travel cost.

Pairing the two left kiosks and the two right kiosks places the representatives at (−2,0) and (2,0). Each point sits one unit from its representative, so the total squared error is 4. Pairing the bottom row and the top row instead places them at (0,−1) and (0,1). Each point is now two units away, giving a total squared error of 16. A sketch makes the first grouping look better.

Even so, Lloyd's k-means algorithm can stop at either answer. Starting the two centers at A and B leads to the horizontal grouping; starting at A and C finds the vertical grouping. The algorithm improves its current answer; its stopping rule does not compare every possible grouping.
