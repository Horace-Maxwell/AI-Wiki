<h2 id="intuition">Shorter names for common messages</h2>

Imagine a protocol with five message types. In a teaching model, “repeat” occurs half the time, while “add,” “replace,” “delete,” and “inspect” each occur one eighth of the time. A fixed-width binary code needs 3 bits per message because 2 bits distinguish only four types.

Assign prefix-free codes `0`, `100`, `101`, `110`, and `111` instead. No codeword is a prefix of another, so a receiver can tell where each message ends. The common message takes 1 bit and the four rarer ones take 3 bits, giving an average of $0.5\times1+4\times0.125\times3=2$ bits per message. Unequal probabilities create room to compress.
