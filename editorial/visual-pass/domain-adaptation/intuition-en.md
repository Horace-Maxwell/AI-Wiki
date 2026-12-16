<h2 id="intuition">The deployment population can change the best restricted model</h2>

A classifier trained where one input category is common may be deployed where that category is rare. Its source score measures performance on the old mixture, not automatically on the new one. Domain adaptation tackles a related prediction task across different source and target domains, using whatever target information the protocol allows.

Unsupervised domain adaptation gives you target inputs without target training labels, whereas supervised or semi-supervised variants include some target labels. [Pan and Yang's survey, Sections 2 and 4](https://home.cse.ust.hk/~qyang/Docs/2009/tkde_transfer_learning.pdf#page=3), distinguishes transfer settings and domain differences. Terminology varies, so state exactly which source/target data are available. Read [importance sampling](/en/wiki/importance-sampling/) and [generalization](/en/wiki/generalization/) first.
