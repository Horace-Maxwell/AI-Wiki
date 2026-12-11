# Batch 8, round 2

The kit now warns when a scene has fewer than 4 or more than 8 steps. I fixed the kkt and duality zh intuition wording myself.

## lagrange-multipliers
1. multiplier-sensitivity: split step 3 so the takeaway bar gets its own step (at least 4 steps).

## kkt
1. kkt-four-checks: use at least 4 steps.
2. box-kkt-cases: label the gradient rows "∇f = x−a = −2" (and +2), and make each row yellow in the step whose caption names it.

## duality
1. primal-vs-dual-bounds and iterate-gap-vs-sign-error: use at least 4 steps each, one change per step, with a takeaway last.

## integration
1. In trapezoid-vs-simpson, the label l-sq sits about 50 px left of its curve. Move it next to the curve, but not under the trapezoid boxes (the lint checks this).
2. trapezoid-vs-simpson: move the takeaway bar (bar, bt) from step 3 to step 4.
3. In intuition-en.md, split the long sentences joined by dashes and semicolons back into short ones, and keep the scope paragraph separate. I fixed the zh wording myself.

## convexity
1. In the saddle scene, step 3 reveals the curve, the chord and the gap at once. Show the curve in its own step, then the chord and the −1 gap (5 steps in total). I fixed the zh hedge (可能) and removed 违反凸性 from the zh caption myself.

(taylor-expansion and derivatives: I made the remaining fixes myself; nothing to do.)
