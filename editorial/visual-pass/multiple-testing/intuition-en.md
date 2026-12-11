<h2 id="intuition">Twenty chances to find something surprising</h2>

Suppose a team tests twenty model variants against one baseline. Even if every null hypothesis is true, twenty independent tests that each reject 5% of the time have a 1−0.95²⁰ (about 64%) chance of flagging at least one false alarm. That figure assumes independent tests with exact 0.05 size; because model comparisons usually share the same test set, they are dependent. Treat it as a warning about repeated chances, not a formula for every benchmark.

Before looking at any results, define the hypothesis family: which datasets, metrics, subgroups, and model variants support the same claim? Reporting only the smallest p-value hides how many shots were taken. Read [p-values](/en/wiki/p-values/) and [statistical power](/en/wiki/statistical-power/) first.
