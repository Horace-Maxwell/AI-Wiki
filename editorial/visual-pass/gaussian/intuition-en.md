<h2 id="intuition">A center and a scale do different jobs</h2>

Suppose a simple model uses a Gaussian distribution for a machine's position error. The mean $\mu$ shifts where the curve is centered, while the standard deviation $\sigma$ controls how wide it spreads. Shifting the center alone never makes the error tighter, whereas shrinking $\sigma$ pulls probability inward—making the central peak taller so the total area stays 1.

For a concrete example, take $\mu=10$ and $\sigma=2$. Here 8 and 12 sit one standard deviation below and above the center. The probability of landing between 8 and 12 equals the area under the curve across $[8,12]$, not the curve's height at 8 or 12. Notice too that calling the error Gaussian is an explicit modeling assumption; knowing only a mean and variance never guarantees a bell curve.
