<h2 id="intuition">A corner does not have to be rounded away</h2>

An absolute-value penalty encourages small weights to become exactly zero, which helps keep a model sparse. The catch is its sharp corner at zero, where ordinary derivatives break down. Smoothing that corner out changes the problem you actually wanted to solve. Proximal methods keep the sharp corner intact by handling the penalty with a tiny, often exact, cleanup step.

In our worked example, we combine a smooth coupled quadratic with an L1 penalty. Each iteration takes one ordinary gradient step on the smooth quadratic, then applies soft thresholding to handle the L1 penalty. After a few steps, one coordinate snaps to exact zero while the other keeps moving toward its optimum.

Read [convexity](/en/wiki/convexity/), [Lasso](/en/wiki/lasso/), and [gradient descent](/en/wiki/gradient-descent/) first. The main guarantees here rely on convex functions; calling a method “proximal” does not automatically cover arbitrary nonconvex penalties.
