<h2 id="intuition">A separator needs a scale before its margin can be compared</h2>

Put negative examples at x=−2 and −1, and positive examples at x=1 and 2. Predicting by the sign of x or by the sign of 10x gives the exact same labels. The second rule's raw scores are ten times larger, yet its boundary has not moved. Calling it ten times better separated would confuse score scale with geometry.

A support vector machine chooses a decision function together with a normalization and an optimization objective. In a separable problem, hard-margin classification seeks a separating hyperplane with a large geometric margin. Soft-margin classification permits violations and trades their total hinge penalty against the squared norm of the feature-space weight vector. The output is a signed decision score, not automatically a probability.

We will derive the usual binary formulation, then solve a restricted version exactly: one numeric feature, with intercept fixed at zero. That restriction makes it possible to inspect a complete optimum certificate using only rational arithmetic. It also excludes separators that need a translated boundary; the example will show why that matters.
