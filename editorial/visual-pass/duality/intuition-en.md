<h2 id="intuition">A good candidate is more convincing when you know a lower bound</h2>

A feasible solution to a minimization problem shows one cost you can actually reach. What it cannot tell you is how much lower some other solution might go. A lower bound supplies the missing floor: no feasible choice can beat that number. When your candidate's cost meets that floor, you have proved it is optimal.

**Lagrangian duality** builds lower bounds like this from constraint multipliers, turning the hunt for the tightest floor into a second optimization problem. Its dual variables need not look like the original decision variables, and a useful lower bound can still exist even when the original problem is hard to solve.

Begin with [Lagrange multipliers](/en/wiki/lagrange-multipliers/) and [KKT conditions](/en/wiki/kkt/). We keep the same minimization setup: inequalities are $c_i(x)\le 0$ with nonnegative multipliers, and equality multipliers are unrestricted.
