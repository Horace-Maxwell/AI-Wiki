<h2 id="intuition">Keep only one direction</h2>

Imagine pinning a point $x=(2,3)^\top$ onto a board, then being told you can only slide a bead along one straight wire through the origin in the direction $u=(1,2)^\top$. Valid approximations are multiples of $u$, such as $(1,2)^\top$, $(2,4)^\top$, or points between or beyond them. Which bead position sits closest to $x$? Here you minimize the distance between the data point and its approximation, not the distance to the origin.

Geometrically, drop a straight perpendicular line from $x$ onto the wire. Where it lands is the **orthogonal projection**. In this example, the closest point is $p=(1.6,3.2)^\top$, leaving a residual $r=(0.4,-0.2)^\top$. Checking $r^\top u=0$ confirms that the residual meets the allowed direction at a right angle.

Projection keeps the part of $x$ that lies along the chosen direction and drops the perpendicular part. It solves a constrained approximation problem, yet it does not prove that the dropped part is noise. If your task relies on that perpendicular direction, projecting can hurt predictions.
