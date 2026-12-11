<h2 id="intuition">Getting close is different from arriving</h2>

Try plugging $x=1$ into $f(x)=(x^2-1)/(x-1)$: a calculator refuses because you would divide by zero. Yet numbers just below $1$ or just above $1$ all give answers close to $2$. There is no clash here—the formula has a hole at $1$, while its nearby values head straight for $2$.

Now picture a classifier that outputs $0$ below a threshold and $1$ at or above it. Two inputs right on opposite sides of the cutoff can be as close as you like, yet their labels still differ by $1$. Small input nudges no longer mean small output nudges, and that jump is what **continuity** rules out.

**Limits** turn the vague idea of “getting close” into an exact test instead of trusting a short table of numbers. They underpin [derivatives](/en/wiki/derivatives/), convergence arguments and error analysis. This chapter starts with one-variable real functions at an interior accumulation point of their domain.
