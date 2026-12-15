<h2 id="intuition">When a unit stops responding to its training data</h2>

Suppose a unit should predict 1, yet its preactivation is −1. With ReLU, its output is 0 and its local input slope is also 0. The loss can ask to increase the output, while the activation passes no gradient back to the bias. This is one mechanism behind a dead ReLU: the unit stays on its inactive side for all relevant training inputs.

“Dead” is a statement about inputs and updates, not just one negative number. A unit inactive on one example can be active on another. Other parameters, changing upstream features, momentum or a different update rule can move it. Our demonstration deliberately isolates a bias-only unit with fixed input so that the obstruction can be proved.

[Deep Learning, Sections 6.3–6.3.1](https://www.deeplearningbook.org/contents/mlp.html) discusses rectified units and derivative conventions. [He and colleagues, ICCV 2015, Section 2.1](https://www.cv-foundation.org/openaccess/content_iccv_2015/papers/He_Delving_Deep_into_ICCV_2015_paper.pdf#page=2) defines PReLU and its learned negative-side slope. Read [artificial neurons](/en/wiki/artificial-neuron/) before tracing the updates below.
