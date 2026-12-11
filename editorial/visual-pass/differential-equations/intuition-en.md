<h2 id="intuition">A decay model can grow on your computer</h2>

Imagine a quantity that loses a fixed fraction of its current value per unit time. The true continuous model decays smoothly toward zero. Pick a careless time step, however, and a numerical solver can flip signs every step or even grow without bound. The wild behavior you see may come from the solver, not the system you modeled.

A differential equation states how a state changes, and an initial condition picks out one trajectory. Solving it means finding a function of time, not just a single root. In AI, differential equations show up in control, continuous-time state models, and differential-equation-based generative methods.

This chapter focuses on an ordinary differential equation (ODE). A partial differential equation also takes derivatives with respect to multiple independent variables, such as space and time. Read [derivatives](/en/wiki/derivatives/) and [finite differences](/en/wiki/finite-differences/) first.
