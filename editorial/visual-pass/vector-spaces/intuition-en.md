<h2 id="intuition">Does adding valid data produce valid data?</h2>

Think of two forms that each have three number slots: a balanced budget sheet and a pie chart of percentages. Both fit in the same three-dimensional array, yet they allow different operations. If the three coordinates are net balances that must sum to zero, adding two balanced accounts stays balanced. If they are three class probabilities, each distribution sums to 1, but adding two distributions gives a total of 2.

This is a question of **closure**—whether an operation keeps results inside the set—not array shape. A **vector space** allows vector addition and arbitrary scalar scaling without ever leaving the space. Probability distributions can be stored as real vectors, yet the set of valid distributions is not a vector space under ordinary addition.

Knowing which operations are allowed helps you judge whether dimension reduction, superposition, or optimization breaks a model's constraints. Bounded image pixels behave the same way: valid images are not closed under every real scaling.
