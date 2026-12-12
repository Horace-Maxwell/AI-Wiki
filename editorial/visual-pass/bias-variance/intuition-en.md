<h2 id="intuition">A worse fit can make a better prediction</h2>

Suppose a sensor measures a true quantity of 1/2, and each reading adds independent noise of −1 or +1 with equal chance. These numbers define a teaching experiment; they are not measurements from a real device. From two readings, the sample mean is unbiased: on average across all four equally likely training sequences it hits 1/2, and its expected squared error on the two training points is 1/2. Yet on a fresh reading from the same sensor, its expected squared error is 3/2, because the two-point average swings widely around the truth.

Shrinking that average toward zero by a factor of 1/3 intentionally introduces bias: its average prediction drops to 1/6, and its expected training error rises from 1/2 to 5/6. Even so, its expected squared error on a fresh reading falls from 3/2 to 7/6. The shrink rule accepts a small systematic miss in exchange for a much larger drop in how much the prediction jumps from one sample to the next.

That trade-off is the bias-variance decomposition for squared error: expected error on an independent new observation splits into irreducible noise, squared bias, and estimator variance. Shrinking too far—to zero—removes all variance but pushes squared bias up to 1/4, raising expected test error back to 5/4. A better fit on the training sample does not by itself promise better predictions on new data.

Bias measures the difference between an average fitted prediction and the target conditional mean. Variance measures how much that prediction changes when the training procedure is repeated. Neither is the error of one particular prediction. [Deep Learning, Section 5.4.4](https://www.deeplearningbook.org/contents/ml.html) relates their squared-error contributions; the example here computes them without simulation noise.

<BiasVarianceFigure locale="en" />
