<h2 id="intuition">Why the serial number wins the wrong contest</h2>

Suppose a workshop records twenty devices: ten work normally and ten have a fault. Each device carries a unique serial number, while a sensor splits the twenty devices into two groups of ten, each containing nine devices of one class and one of the other.

Splitting on the serial number produces twenty perfectly pure leaves; splitting on the sensor produces two mostly pure leaves. On these training records, information gain chooses the serial number. Yet when a new device arrives with an unseen serial number, that apparent perfection offers no reusable branch rule.

This is a constructed example, not evidence that every identifier is useless. Its purpose is to expose what the scoring rule rewards. The [decision-tree chapter](/en/wiki/decision-trees/) covers recursive partitioning; here we audit the choice of one categorical test and keep that calculation separate from the historical ID3 and C4.5 systems.

Quinlan's 1986 paper describes ID3's information-gain rule and, in §7, notes its bias toward attributes with many outcomes, already presenting the average-or-better-gain filter used with gain ratio. Thus “C4.5 divides gain by another entropy” leaves out a consequential selection step. [Original paper, pp. 90 and 100–102](https://www.seas.upenn.edu/~cis520/papers/quinlan.pdf#page=20).
