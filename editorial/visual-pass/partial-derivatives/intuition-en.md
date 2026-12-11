<h2 id="intuition">How should two controls move together?</h2>

Picture a panel with two knobs controlling the invented score $f(x,y)=x^2+xy+2y^2$, currently set at $(1,-1)$. Turn only the $x$ knob up a tiny bit and the score rises at rate $1$. Turn only the $y$ knob up and it changes at rate $-3$, so it falls. Each number assumes the other knob stays still.

In practice you usually turn both knobs at once, so a single partial derivative is not enough. Packing all per-knob rates into one vector gives the **gradient**. When the function is differentiable, that one vector predicts the first-order change from any small enough combined move.
