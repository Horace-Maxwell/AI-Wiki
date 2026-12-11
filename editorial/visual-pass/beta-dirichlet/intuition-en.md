<h2 id="intuition">A probability can itself be uncertain</h2>

Picture a three-button interface. You want to estimate the probability of each button being clicked next, but a single week of logs may not justify treating one estimated vector as exact. A categorical distribution describes which button gets clicked on a given visit; a Dirichlet distribution describes your uncertainty about the entire probability vector. Those are two different random objects—one click is a single category, whereas one Dirichlet draw is a full list of proportions summing to one.

With only two outcomes, tracking the first proportion is enough because the second is its complement, which gives the Beta distribution. A Beta(2,2) model leans toward probabilities near one half while still allowing values across the interval. Its density at one half is 1.5, which does not mean a 150% chance: a density only becomes a probability once you integrate it over an interval.
