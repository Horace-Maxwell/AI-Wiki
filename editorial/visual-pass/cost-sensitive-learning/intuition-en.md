<h2 id="intuition">The most likely label need not be the best action</h2>

Suppose a toy inspection system gives a part a 1/5 probability of being defective. Passing a defective part costs nine loss points, flagging a sound part costs one, and correct decisions cost zero. Although the part is more likely sound than defective, passing it carries an expected loss of 9/5 while flagging it carries an expected loss of 4/5. Under these specified penalties, flagging is the better action.

That calculation does not change the probability that the part is defective; it changes how you act on that probability. Cost-sensitive learning and decision-making separate the prediction target from the consequences of choosing an action. Elkan's [original paper, §1](https://cseweb.ucsd.edu/~elkan/rescale.pdf) states the minimum-expected-cost rule and uses cost rows for decisions and columns for true classes.

The nine-to-one penalties are chosen for this teaching task. They cannot be inferred from a class being rare, and changing them requires a reason outside the observed class counts. A decision penalty may represent time, resource use or another stated objective; its units and reference point must be consistent.
