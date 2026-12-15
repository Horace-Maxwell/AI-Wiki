<h2 id="intuition">A short route can still cancel another route</h2>

Adding a shortcut gives a signal a second path through a computation graph, but it does not decide how the paths combine. Two derivatives can reinforce each other, one can be blocked, or they can cancel out completely.

The [2016 Identity Mappings paper, Section 2](https://arxiv.org/pdf/1603.05027v3) studies direct signal flow in residual units when both the skip path and the step after addition are identities. That result applies to one specific merge. [U-Net's 2015 architecture, Section 2](https://arxiv.org/pdf/1505.04597v1) uses skips in another way: it crops features from the contracting path and concatenates them with upsampled features. Concatenating features is not the same operation as adding them.

This chapter studies graph paths and reverse accumulation. [Residual connections](/en/wiki/residual-connections/) separately studies learning a correction to a baseline mapping.
