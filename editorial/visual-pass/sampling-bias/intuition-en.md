<h2 id="intuition">More data from the wrong doorway</h2>

Imagine measuring a model's average error across three equally important cases whose fixed losses are 0, 2, and 8. The target average is 10/3. A logging system preferentially records the easy case, selecting the three cases with probabilities 1/2, 1/3, and 1/6 on each draw. The average recorded loss tends toward 2 rather than 10/3, and collecting millions of draws can make that wrong average extremely precise.

This deliberately complete toy population lets us separate the target from the data-collection mechanism without guessing an unobserved ground truth. In a real benchmark, start by naming the unit and target population: requests, users, hospitals, languages, or time periods do not imply the same weighting. Read [expectation](/en/wiki/expectation-variance/) and [conditional probability](/en/wiki/conditional-probability/) first.
