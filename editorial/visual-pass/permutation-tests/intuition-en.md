<h2 id="intuition">What would the labels look like under the null?</h2>

Six recorded scores are 1, 2, 3, 4, 5, and 6. Group A received 4, 5, and 6; group B received 1, 2, and 3, giving a mean difference of 3. Rather than reaching for a normal approximation, ask which other ways of assigning three of these six observations to group A would have been possible under the null. There are twenty assignments in total: only one gives a difference of at least 3, and two give an absolute difference of at least 3.

The permission to swap group labels is the core assumption. Shuffling data is trivial; justifying why the shuffle is valid is the statistical work. The [permute project guide](https://statlab.github.io/permute/user/index.html) grounds permutation tests in exchangeability: the allowed transformations leave the null distribution unchanged. Read [p-values](/en/wiki/p-values/) and [probability axioms](/en/wiki/probability-axioms/) first.
