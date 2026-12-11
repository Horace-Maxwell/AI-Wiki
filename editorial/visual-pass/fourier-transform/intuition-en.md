<h2 id="intuition">The same signal can be described by its ingredients</h2>

A sampled signal may mix a constant offset, a slow wave, and a faster wave. Reading its values over time blends those ingredients together. A Fourier representation separates them, showing how much of each frequency component is present along with its phase.

This is a change of viewpoint, not a claim that every real process repeats periodically. It is useful in audio, image filtering, numerical solvers, and model diagnostics. What a frequency bin means depends on the sampling interval, the observation duration, and the normalization.

Read [scalars and vectors](/en/wiki/scalars-vectors/) and [inner products](/en/wiki/inner-products/) first. Here $i^2=-1$ and $\exp(i\theta)=\cos\theta+i\sin\theta$; a complex number $a+ib$ stores real part $a$ and imaginary part $b$. If complex numbers are new, treat the real and imaginary parts as cosine and sine weights, with phase recording how they align.
