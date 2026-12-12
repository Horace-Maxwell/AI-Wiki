<h2 id="intuition">The program stays the same; the fitted answer changes</h2>

A fictional clock reports a tick count that differs from a reference clock. Three paired readings are `(0,1)`, `(2,4)`, and `(4,7)`, giving differences of 1, 2, and 3 ticks. A simple learner estimates a single constant correction of 2 ticks and adds it to future readings.

Here the programmer decided what can be learned—one constant offset—while the data determined its value. Swapping in a different training set can change the fitted offset without altering a line of code, and once fitted, that offset can be applied repeatedly without any further learning. That separation is central to machine learning.

Mitchell frames a learning problem around three explicit choices: a task, a source of experience, and a performance measure. For the clock example, those choices are concrete:

| Choice | Clock example |
|---|---|
| Task | Predict the reference reading from the clock reading |
| Experience | Paired readings available for fitting |
| Performance measure | Mean squared error on separate readings |

Saying a system “learned” is incomplete until all three choices are specified, and improving on the fitting data is a different claim from improving on future cases. [Mitchell, introductory slides 11–13](https://www.cs.cmu.edu/afs/cs.cmu.edu/project/theo-20/www/mlbook/ch1.pdf#page=11).
