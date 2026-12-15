<h2 id="intuition">A loss decreasing once is a weak derivative test</h2>

Suppose a custom backward pass accidentally returns twice the true gradient. With a small learning rate, training can still push the loss down, so watching a loss curve does not necessarily expose the error. A derivative check asks a more direct question: does the claimed slope match how the loss actually changes under small, controlled perturbations?

For $f(x,y)=x^2y+\sin y$, the analytic gradient is $(2xy,x^2+\cos y)$. Because this small function has both interacting inputs and a nonlinear term, it tests more than a single linear operation. We can check each coordinate one by one and also check directional derivatives.
