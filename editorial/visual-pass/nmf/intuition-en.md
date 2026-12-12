<h2 id="intuition">Build a record by adding components</h2>

A catalogue records three nonnegative measurements for each of four objects, and we ask whether a few reusable patterns can explain the table. Nonnegative matrix factorization, or NMF, approximates every column by adding nonnegative multiples of nonnegative component columns. A component cannot explain one feature by adding it and then subtracting another component's contribution.

That restriction can make a decomposition easier to inspect. It does not guarantee that each component is sparse, unique, or a meaningful physical part. The choice of measurements, scaling, loss and number of components still determines what the model can express. [Lee and Seung's algorithms paper](https://proceedings.neurips.cc/paper/2000/file/f9d1152547c0bde01830b7e8bd60024c-Paper.pdf) studies nonnegative factors under two different reconstruction criteria; the present chapter uses squared error.

Our table is small enough to check exactly, with columns `(4,0,4)`, `(0,3,3)`, `(4,3,7)` and `(2,3,5)`. Components `(1,0,1)` and `(0,1,1)` reconstruct it with zero error because the third measurement adds the first two in this constructed example. We keep that factorization as an independent certificate and start the algorithm from different factors so the calculation can show both progress and unfinished work.
