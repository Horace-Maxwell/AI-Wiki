<h2 id="intuition">The computer did not store one tenth</h2>

Type `0.1 + 0.2 == 0.3` in Python and you get `False`. Addition is not broken or random. On standard binary64 hardware, each decimal number is converted to the nearest binary fraction, and the sum is rounded once more. The final bit pattern differs from converting `0.3` directly.

A finite binary fraction can represent `1/2` exactly, but not `1/10`. Just as decimal needs an endless string of `3`s for `1/3`, binary needs endless digits for `1/10`. Printing a short decimal only hides the trailing stored digits; it does not change the stored value. [Python floating-point tutorial, Section 15.1](https://docs.python.org/3/tutorial/floatingpoint.html#representation-error)
