<h2 id="intuition">Act on two coordinates without building a giant matrix</h2>

Imagine a table with one number for every row-and-column pair, and suppose you want to apply one linear map to the rows and another to the columns. You can either flatten the table into one long vector and multiply by one huge matrix, or apply the two small matrices on the left and right. **Tensor products** explain why these descriptions agree.

Unlike elementwise multiplication, a dot product or a contraction, forming a tensor product does not sum away coordinates: later contractions may sum over indices, while the product itself keeps both coordinate roles intact. It is also more specific than simply storing numbers in a grid.

This chapter works in finite-dimensional real spaces with a chosen basis. Read [vector spaces](/en/wiki/vector-spaces/), [matrix multiplication](/en/wiki/matrix-multiplication/), and [tensors and shapes](/en/wiki/tensors/) first.
