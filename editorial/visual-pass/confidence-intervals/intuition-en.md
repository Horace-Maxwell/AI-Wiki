<h2 id="intuition">Twenty passes are not a guarantee</h2>

A model passes all twenty independent test cases, giving a 100% observed success rate. Would you promise it will never fail? A single point estimate cannot tell you how much uncertainty is left. Under an i.i.d. Bernoulli model for failures, a two-sided 95% Wilson interval for the failure probability is approximately [0, 0.1611]—so zero observed failures can still sit alongside real uncertainty.

A confidence interval is a procedure that turns random data into a range for a fixed parameter. Its confidence level describes how often that procedure covers the parameter under repeated sampling and stated assumptions; it does not automatically give a probability distribution for the parameter after seeing one dataset. [MIT 18.05, Class 23, interpretation](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/mit18_05_s22_statistics.pdf#page=144)

Picture drawing a fresh batch of twenty cases from the same population over and over and applying the same rule each time. The intervals shift with each sample while the population failure probability stays fixed. There is one more catch: Wilson is an approximate procedure, so "95%" is its nominal level rather than a guarantee of exact 95% coverage at every sample size and probability. Next we compute its actual coverage directly.
