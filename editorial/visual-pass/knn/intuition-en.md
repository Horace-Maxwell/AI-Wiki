<h2 id="intuition">Ask nearby examples, but first define nearby</h2>

Suppose you have labeled examples and a new case to classify. Instead of fitting a line or a neural network, you keep the examples, find the $k$ nearest ones, and let their labels vote. That method is k-nearest neighbors, or kNN. It shifts much of the work to prediction time. The premise is that nearby inputs provide useful information about the new label; a distance formula cannot establish that premise by itself.

Take two invented training vectors: class A at $(1,1000)$ and class B at $(3,0)$, with query $(0,0)$ and $k=1$. Raw squared Euclidean distances are 1,000,001 for A and 9 for B, so B wins. Now divide each squared feature difference by that feature's training variance—1 and 250,000—turning the distances into 5 and 9, so A wins instead. Neither answer is automatically correct. The example shows that feature units and scaling are part of the classifier, not cosmetic preprocessing.
