<h2 id="intuition">How unlikely is a large estimation error?</h2>

An average test loss will differ from its population mean. A concentration inequality puts an explicit upper bound on how likely that gap is to exceed a chosen tolerance, using stated assumptions about the observations—so it can give a finite-sample guarantee without relying on an asymptotic normal approximation.

The trade-off for generality is looseness: a bound can be completely valid yet sit far above the true tail probability. Here we compare two standard bounds against an exact binomial tail to see why one familiar bound is not always sharper than another.

Read [expectation and variance](/en/wiki/expectation-variance/), [independence](/en/wiki/independence/) and [laws of large numbers](/en/wiki/law-large-numbers/) first.
