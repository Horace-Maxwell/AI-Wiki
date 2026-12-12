<h2 id="intuition">Counts, probabilities and measurements need different models</h2>

A fictional scanner counts events over observation periods of different lengths. In setting 0 it records 2 events in one hour and 4 in two hours; in setting 1 it records 3 in one hour and 9 in three hours. Comparing raw counts mixes two effects: the operating setting and how long we observed.

A rate model separates them. The two fitted rates should be 2 and 3 events per hour, so a two-hour prediction gives an expected count of 4 or 6. These are means of distributions, not promises that the next observations will equal those numbers.

Generalized linear models (GLMs) connect a response distribution, a linear predictor, and a function relating that predictor to the response mean. [Linear regression](/en/wiki/linear-regression/) and [logistic regression](/en/wiki/logistic-regression/) are familiar members; this chapter uses a count model to show what their common structure adds, rather than deriving those two methods again. [Stanford CS229, chapter 3](https://cs229.stanford.edu/main_notes.pdf#page=31).
