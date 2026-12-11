<h2 id="intuition">Reuse data to study an estimator's wobble</h2>

Suppose three observed task durations are 1, 2, and 6 minutes, with a mean of three minutes. How much might that mean shift if you collected a fresh sample? Because the true population distribution is unknown, the empirical bootstrap temporarily uses the observed sample as an approximation to it: draw three values with replacement from those three numbers, take their mean, and repeat.

One resample might be [1, 1, 6], and another might be [6, 6, 6]. Repeating values is the whole point: sampling all three without replacement would merely shuffle the same numbers and keep the mean fixed. Efron's 1979 paper describes this way of approximating a statistic's sampling distribution and connected it with earlier jackknife work. [Efron, 1979, Sections 1–2](https://blogs.helsinki.fi/bk-club/files/2012/05/Efron_Bootstrap_AS1979.pdf#page=2)

These resampled datasets are not new observations from the population. The bootstrap only approximates how an estimator behaves under the empirical stand-in for that population, and whether that approximation is useful depends on the estimator, the data, and the sampling assumptions.
