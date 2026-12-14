<h2 id="intuition">A forecast must come before its answer</h2>

Two inspection rules try to predict whether the next batch will fail a quality check, and you only learn the answer after making the forecast. Once the result arrives, you can score both rules and adjust how much you trust each one for the next batch. Scoring today's forecast after updating it with today's answer would erase the problem you intended to solve.

Online learning studies sequential decisions of this kind, where the essential order is prediction, feedback, and update. It does not mean that the software needs an internet connection. Nor does feeding a dataset to an optimizer one row at a time automatically evaluate an online learner: its losses must be recorded before each row's feedback is used. Shalev-Shwartz states this protocol explicitly. [Online Learning and Online Convex Optimization, introduction, pp. 108–110](https://www.cs.huji.ac.il/~shais/papers/OLsurvey.pdf#page=4).

We will combine a fixed list of experts with Hedge. An expert can be a rule, a model, or a human forecaster, because the algorithm only needs each expert's loss after every round. Our program uses binary expert losses and exact fractions so you can see both the forecast weights and the cost paid before each update. It is a small replay of a full-information protocol, not a network service or a reinforcement-learning agent.
