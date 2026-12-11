<h2 id="intuition">A forecast with an error allowance</h2>

Suppose you want to estimate $e^{0.2}$ starting from $0$, where the value is $1$, the slope is $1$, and the second derivative is $1$. Combining those three local numbers gives $1 + 0.2 + 0.2^2/2 = 1.22$, while the actual value is about $1.221402758$—leaving $0.001402758$ unaccounted for.

The estimate is useful because it is cheap, and it becomes trustworthy when we also control the missing $0.001402758$. A **Taylor polynomial** packages derivatives at one point into a local approximation. Taylor's theorem supplies a remainder showing how that approximation differs from the function. A finite approximation and an infinite series are different claims. [Hunter, Theorem 8.46 and Section 10.7](https://www.math.ucdavis.edu/~hunter/intro_analysis_pdf/intro_analysis.pdf#page=164)

<TaylorFigure locale="en" />
