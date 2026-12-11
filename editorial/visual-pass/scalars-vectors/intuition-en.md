<h2 id="intuition">How do you add two shopping lists?</h2>

A single number is a <strong>scalar</strong>; an ordered list of numbers is a <strong>coordinate vector</strong>. AI models often pack each observation into a vector. Think of a vector as a fixed-column shopping slip: every slot has one fixed meaning.

Suppose a shop tracks only apples and bread, apples first and bread second. The order $x=(3,2)$ means three apples and two loaves. Combining it with $y=(1,4)$ gives $(4,6)$. These are invented teaching values, not collected data.

The order's total price is one number, a scalar, while the item counts form a vector. Order is part of the meaning. If the second order puts bread before apples, adding the arrays may run without error yet give the wrong order.

AI systems often store an observation as a feature vector—say, sensor readings in two frequency bands. A vector need not be a physical arrow; arrows just give a geometric picture of adding and scaling. Turning data into a vector does not make every arithmetic operation meaningful.
