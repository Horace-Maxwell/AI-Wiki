<h2 id="intuition">A good average can conceal the wrong relationship</h2>

Suppose two hidden yes-or-no variables A and B have relative posterior weights [[2, 1], [1, 2]] across the four pairs (0,0), (0,1), (1,0), and (1,1). Matching pairs are twice as likely as mismatching ones. Dividing by the total weight 6 gives probability 1/3 for each matching pair and 1/6 for each mismatching pair. On average, A equals 1 half the time and B is 1 half the time, yet they tend to move together.

If we approximate that joint table with two independent coins — one for A and one for B — we can get both averages right (1/2 each) while losing the tendency for A and B to match. Simple mean-field variational inference makes this kind of trade: it keeps updates easy to compute by working inside a simpler family of distributions. Read [KL divergence](/en/wiki/kl-divergence/) and [Bayesian inference](/en/wiki/bayes-theorem/) first.
