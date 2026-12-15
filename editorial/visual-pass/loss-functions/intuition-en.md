<h2 id="intuition">Two correct classifications can give different training signals</h2>

Suppose a binary example has label 1. Predictions of 0.6 and 0.9 both count as correct at threshold 0.5, yet their negative log losses differ: approximately 0.5108 versus 0.1054. A training objective can distinguish predictions that an accuracy count treats as identical.

A loss ties together three choices: what the network's output represents, what a label means, and which errors cost more. Backpropagation differentiates that choice; it cannot repair a mismatch between the chosen loss and the intended task. Even with the same data and architecture, changing the loss can change the fitted answer.
