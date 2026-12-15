<h2 id="intuition">Move the boundary after an unhelpful prediction</h2>

Start with two invented observations: −1 belongs to class −1, and 1 belongs to class +1. We want a linear score $b+wx$ that is negative on the first point and positive on the second. One way to find suitable parameters is to adjust them after one observation at a time. This is the modern binary **perceptron learning rule**.

Start at $(b,w)=(0,0)$, where both points sit on the boundary. Seeing the first point updates the parameters to $(-1,1)$. The second point still has score zero, so another update gives $(0,2)$, producing scores −2 and +2. Each update uses the labeled point itself to shift the boundary, without differentiating the threshold decision.

That small example raises a natural question: will these corrections eventually stop, or can fixing one point keep breaking another? The answer depends on whether the chosen features allow a strict linear separation. The convergence theorem explains both the guarantee and its limits.
