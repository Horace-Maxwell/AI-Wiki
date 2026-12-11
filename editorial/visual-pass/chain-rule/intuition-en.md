<h2 id="intuition">A change passes through two stages</h2>

Picture a two-step calculation: first turn $x$ into $u=2x-1$, then turn $u$ into $L=u^3$. Nudge $x$ and $u$ moves; $u$ moves and $L$ moves. The first step doubles any small nudge (rate $2$), and the second scales it by $3u^2$ at the current $u$. Put together, the overall rate is $6u^2$.

Plug in $x=2$: you get $u=3$ and $L=27$. The true derivative of $L$ with respect to $x$ is $54$. If you forget the inner factor of $2$, you wrongly get $27$. The **chain rule** multiplies local rates like these directly, so you never have to expand the whole formula first.
