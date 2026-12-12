<h2 id="intuition">Two copies of a sensor should not create two independent discoveries</h2>

Suppose a small teaching dataset contains two identical sensor columns and an unrelated alternating column, with target 10 plus three times the sensor reading:

| First sensor | Duplicate sensor | Alternating column | Target |
|---:|---:|---:|---:|
| −1 | −1 | −1 | 7 |
| −1 | −1 | 1 | 7 |
| 1 | 1 | −1 | 13 |
| 1 | 1 | 1 | 13 |

Both sensor columns carry the exact same signal. Under an L1 penalty alone, many splits of their combined weight can tie for best. Adding a positive L2 penalty makes unequal splits more costly while letting L1 still set coefficients to zero. That combined penalty is elastic-net regularization.

It does not establish that either sensor causes the target. Nor does the artificial duplicate represent two independent measurements. The example isolates a question about the fitted model: how should a penalty distribute weight across interchangeable columns?

Zou and Hastie’s 2005 paper studied this grouping effect. Its terminology needs care: the paper first defines a combined penalized objective, called the naïve elastic net, and later rescales its solution. The modern API convention used below minimizes the combined objective directly; we do not apply the paper’s separate rescaling. [Original paper, §§2.1, 2.3 and 3.2](https://hastie.su.domains/Papers/B67.2%20(2005)%20301-320%20Zou%20%26%20Hastie.pdf).
