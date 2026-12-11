<h2 id="intuition">The direction can be right while the step is wrong</h2>

Think of standing on a narrow hillside valley where the walls rise steeply on one side while the floor slopes gently along the length. Looking at the ground right under your feet tells you which way goes downhill fastest, but it does not tell you how far you can safely step before hitting the opposite wall.

On the simple valley $f(x, y) = \frac{1}{2}(x^2 + 9y^2)$, starting at $(2, 2)$ gives a value of 20 and a gradient of $(2, 18)$. Stepping downhill with learning rate $0.1$ lands at $(1.8, 0.2)$ and drops the value to $1.8$. Using the same direction with rate $0.3$ jumps across the valley to $(1.4, -3.4)$ and pushes the value up to $53$. The direction was right, but the step overshot the steep wall.

Gradient descent splits every update into two choices: pick the local downhill direction, then pick a step size that stays safe. Read [derivatives](/en/wiki/derivatives/), [partial derivatives](/en/wiki/partial-derivatives/), and [convexity](/en/wiki/convexity/) first.
