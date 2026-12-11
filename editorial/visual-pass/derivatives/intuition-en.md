<h2 id="intuition">Predict a small change first</h2>

Take the invented cost $f(x)=(x-3)^2+2$. At $x=4$, the cost is $3$. Nudge $x$ up by $0.1$ and the cost climbs to $3.21$—an average rate of $0.21/0.1=2.1$. Use a smaller nudge of $0.01$ and the rate drops to $2.01$.

Keep shrinking the nudge and that ratio gets closer and closer to $2$. This number measures how sensitive the cost is right at $x=4$. It does not mean every future step of $1$ will add $2$ to the cost. A **derivative** is local. When the operating point moves, you must compute it again.
