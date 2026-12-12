<h2 id="intuition">A map that spends its space on neighbors</h2>

Six exhibits have two measured features: `(0,0), (1,0), (0,1), (8,8), (9,8), (8,9)`. A one-dimensional display cannot keep every distance among them. Which relationships should get the scarce space?

t-SNE turns nearby relationships into probabilities, then moves the displayed points so a second probability distribution resembles the first. The coordinates are optimization variables. They are not predictions of a hidden physical position.

Our complete example reduces these two-dimensional observations to one dimension. It fits local probability scales, builds a symmetric target, evaluates the Student-t map objective, and updates every displayed coordinate. After 100 accepted updates, its KL objective drops from about `0.621114` to `0.000438`. This is a small transparent optimization, with supplied initialization and full all-pairs calculations in floating point. It omits the original optimizer's acceleration techniques.

Van der Maaten and Hinton's 2008 paper introduced t-SNE as a development of stochastic neighbor embedding. Its main change is a heavy-tailed similarity function in the display, paired with symmetric input probabilities. [Original paper](https://www.jmlr.org/papers/volume9/vandermaaten08a/vandermaaten08a.pdf)
