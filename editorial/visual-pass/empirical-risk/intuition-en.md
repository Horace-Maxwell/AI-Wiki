<h2 id="intuition">The optimizer can be right about the sample and wrong about the world</h2>

Consider a small synthetic classification task with three input bins — low, middle, and high, encoded as 0, 1, and 2. Before seeing any data, we restrict the learner to four binary prediction rules; the labels carry no extra physical meaning in this example.

| Rule | Low | Middle | High |
|---|---:|---:|---:|
| none | 0 | 0 | 0 |
| high-only | 0 | 0 | 1 |
| from-middle | 0 | 1 | 1 |
| all | 1 | 1 | 1 |

Suppose the observed sample is `(low,0), (low,0), (low,0), (high,0)`. Only `none` makes zero mistakes; every other allowed rule makes at least one, so an exact optimizer picks `none`.

In this teaching example, we also know the true population: low with label 0 has probability 1/2, middle with label 1 has probability 1/3, and high with label 0 has probability 1/6. Under that population, the chosen rule `none` has error 1/3, while `from-middle` has error 1/6. The optimizer did its assigned job faithfully; the sample simply never contained the middle bin.

Empirical risk minimization, or ERM, names that assigned job: choose a predictor with the lowest average loss on the observed sample, which is not the same as directly minimizing population loss. Shalev-Shwartz and Ben-David draw this distinction before restricting the learner to a hypothesis class ([Understanding Machine Learning, §§2.2–2.3](https://www.cs.huji.ac.il/~shais/UnderstandingMachineLearning/)).
