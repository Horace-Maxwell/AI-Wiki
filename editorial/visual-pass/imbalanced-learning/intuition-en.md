<h2 id="intuition">Ninety-five percent correct, and every rare item missed</h2>

In a fictional catalogue of 100 connector photos, five show a rare connector and 95 show a common one. Labeling every photo “common” reaches 95% accuracy while missing all five rare connectors. Both statements are true; the percentage simply hides which class was served.

Imbalanced learning studies unequal class representation and how it affects training and evaluation. “Minority” describes frequency, not importance or mistake cost. A rare class with thousands of varied examples can be easier to learn than a balanced class represented by a handful of ambiguous examples. Absolute counts, coverage, label quality and class overlap matter alongside the ratio.

This chapter keeps one score table fixed to check what a threshold catches, how results change when the class mix shifts, and what training resampling can legitimately alter. It does not assume that rare connectors deserve any particular error cost; that decision belongs in the [cost-sensitive learning topic](/en/wiki/cost-sensitive-learning/).
