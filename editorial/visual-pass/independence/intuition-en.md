<h2 id="intuition">Learning one answer may change the other</h2>

Picture two binary test flags, $X$ and $Y$, where all four pairs $(0,0)$, $(0,1)$, $(1,0)$, and $(1,1)$ have equal probability. Learning the first flag leaves the second equally likely to be $0$ or $1$. In this model, the two flags are **independent**.

Now suppose a dashboard shows only $Z = X \mathbin{\mathrm{xor}} Y$, which equals $1$ when the flags differ. Once you know $Z = 0$, seeing $X$ tells you $Y$ immediately because they must match. Independence before seeing the dashboard does not guarantee independence after conditioning on its message.

| $X$ | $Y$ | $Z$, flags differ | Joint probability |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 1/4 |
| 0 | 1 | 1 | 1/4 |
| 1 | 0 | 1 | 1/4 |
| 1 | 1 | 0 | 1/4 |
