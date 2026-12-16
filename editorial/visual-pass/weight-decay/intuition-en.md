<h2 id="intuition">Where does the penalty enter the update?</h2>

Two training runs both report “weight decay 0.2.” One shrinks the vector (2, −1) to (1.96, −0.92), and the other reaches (1.96, −0.98). Neither result alone identifies a bug. What is missing is whether the shrinkage enters the gradient before coordinate scaling or acts directly on the parameters.

An L2 penalty changes the objective. Decoupled weight decay changes the update rule. For plain gradient descent they can produce the same step under matched coefficient conventions. Once the optimizer treats coordinates differently, that shortcut needs checking. [Deep Learning, Section 7.1.1, equations 7.2–7.5](https://www.deeplearningbook.org/contents/regularization.html) derives the plain-gradient case. [Loshchilov and Hutter, Section 2 of the fixed v 3 paper](https://arxiv.org/abs/1711.05101v3) makes the distinction explicit for adaptive optimization.
