<h2 id="intuition">Learn a correction to an existing signal</h2>

Suppose the mapping we want is almost the identity: an input x should mostly pass through, with a small change. A residual block makes that baseline part of the structure. One path carries x, another computes a change F(x), and the output adds them. When F(x) is zero, the input stays unchanged, so the learned branch does not have to rebuild it.

[He and colleagues' CVPR 2016 paper, Sections 3.1–3.2](https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/He_Deep_Residual_Learning_CVPR_2016_paper.pdf) writes the target change as H(x)−x and discusses projection shortcuts when dimensions change. Their later [Identity Mappings paper, Section 2](https://arxiv.org/pdf/1603.05027v3) separates the skip path from the activation applied after addition. That distinction matters: ReLU(x+0) is not the identity for negative x.
