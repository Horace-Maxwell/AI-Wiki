<h2 id="intuition">Choose the coefficients the kernel trick left open</h2>

A calibration table records responses 1, 3 and 3 at settings (0,0), (1,0) and (0,1). We want a smooth correction surface, not a rule that must reproduce every measurement. A polynomial kernel lets the surface bend, while a ridge penalty controls the size of the fitted feature-space weight.

The [kernel trick](/en/wiki/kernel-trick/) explains how to calculate a score once its coefficients are known. Kernel ridge regression (KRR) chooses those coefficients by minimizing squared error plus a squared-norm penalty. Its objective differs from the ε-insensitive loss used by support vector regression. [Fixed scikit-learn 1.7.2 guide](https://scikit-learn.org/1.7/modules/kernel_ridge.html).

Our exact example fits the two-coordinate kernel k(x,z)=(1+x·z)². It includes a separate unpenalized intercept by default, using training-feature centering; that is an explicit option of this teaching implementation. It also offers the no-separate-intercept model. Neither setting learns a kernel or tunes its penalty automatically.
