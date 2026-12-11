<h2 id="intuition">An algebraically correct formula can lose the answer</h2>

Ask how much bigger $\sqrt{1+x}$ is than $1$ when $x = 10^{-16}$. The true answer is close to $5 \times 10^{-17}$. Yet computing `sqrt(1+x)-1` directly in binary64 can return zero: forming `1+x` has already rounded back to `1`, and the final subtraction exposes the digits that were lost earlier.

Multiply top and bottom by the conjugate $\sqrt{1+x}+1$, and the exact same mathematical function becomes

$$\sqrt{1+x}-1=\frac{x}{\sqrt{1+x}+1},\qquad x\geq-1.$$

Now the tiny $x$ stays intact in the numerator and is simply divided by a number near $2$, giving a useful answer where the direct formula failed. Choosing a computation that preserves accuracy for a fixed mathematical function is the core of numerical stability. [Goldberg, Cancellation](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html)
