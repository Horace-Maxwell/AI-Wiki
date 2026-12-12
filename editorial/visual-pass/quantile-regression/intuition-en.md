<h2 id="intuition">Ask about a tail, not only an average</h2>

Suppose a fictional machine produces an output y as a setting x changes, with five recorded pairs: `(0,0)`, `(1,1)`, `(2,2)`, `(3,3)` and `(4,10)`. Four follow y = x, while the last sits much higher. A mean model and an upper-quantile model answer different questions, and neither becomes the other merely by changing the label on a plot.

Quantile regression targets a chosen position in the conditional response distribution: a conditional median describes its middle, while a 0.9 quantile describes an upper threshold. A fitted quantile is a response value, not a probability, and fitting it does not make the threshold correct for future data.

At quantile level τ, predicting below an observed value incurs weight τ, while predicting above it incurs weight 1 − τ. At τ = 0.9, underprediction by one unit costs nine times as much as overprediction by one unit. The [Koenker–Bassett original paper, §3](https://www.maths.usyd.edu.au/u/jchan/GLM/Koenker%26Bassett1978QuantileReg.pdf#page=7) formulates regression quantiles through this asymmetric absolute loss.
