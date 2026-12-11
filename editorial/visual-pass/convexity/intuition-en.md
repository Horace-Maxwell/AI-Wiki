<h2 id="intuition">Mix two choices without leaving the allowed region</h2>

Picture a recipe made from three ingredients whose nonnegative shares add up to one. Average any two valid recipes and you get another valid recipe. That means the allowed region is convex. Now compare a hollow circle: two points on the rim can have a midpoint inside the circle, off the rim itself. So the rim is not a convex set, while the filled disk is.

Next, assign a cost to each recipe. A convex cost means mixing two valid recipes costs no more than mixing their costs. That is a precise inequality, not just a rough picture of a bowl. This geometry is what lets certain local optimization conditions imply global conclusions. [Convex Optimization, Sections 2.1 and 3.1](https://www.seas.ucla.edu/~vandenbe/cvxbook/bv_cvxbook.pdf#page=35)
