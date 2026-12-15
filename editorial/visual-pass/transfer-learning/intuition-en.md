<h2 id="intuition">A useful source feature may discard the target's answer</h2>

A model trained to predict an object's width can learn to ignore its height. Keeping that representation helps on another width-related task, yet freezing it can make a height-related task impossible—no matter how well you train a new output head on top.

Transfer learning reuses knowledge from a source problem on a target problem. Reuse can concern examples, representations, parameters or relations; it is broader than downloading a pretrained neural network. [Pan and Yang's survey, Section 2](https://home.cse.ust.hk/~qyang/Docs/2009/tkde_transfer_learning.pdf#page=2), separates domain/task definitions and source-to-target roles. This chapter focuses on frozen features and parameter initialization. Read [linear regression](/en/wiki/linear-regression/) and [gradient descent](/en/wiki/gradient-descent/) first.
