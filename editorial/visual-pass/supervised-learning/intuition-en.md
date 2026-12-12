<h2 id="intuition">Learn a rule from examples with answers</h2>

A workshop logs a sensor reading together with whether a later inspection required rechecking the item. A supervised learning model takes past pairs of readings and outcomes, then predicts the outcome for a new reading—the inspection result provides supervision during training, even though it need not be available when a new prediction is made.

The choice of label is part of the task definition. Predicting how long an inspection takes is regression, whereas predicting a recheck category is classification; the same sensor input can serve either task depending on the label. Labels can come from people, instruments, or recorded events, and may be noisy or incomplete. [D2L, Section 1.3.1](https://d2l.ai/chapter_introduction/index.html)
