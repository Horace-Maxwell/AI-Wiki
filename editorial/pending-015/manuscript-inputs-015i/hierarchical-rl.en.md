<h2 id="intuition">How many steps are hidden inside “go to the door”?</h2>

A navigation system can say “move right” at every step or “go to the door, then ask again.” The second interface reduces high-level calls without removing the intervening route. If a skill pauses, detours or fails, treating it as one ordinary action can misprice reward and time.

<strong>Hierarchical reinforcement learning</strong> organizes decisions at different levels. This article focuses on temporal abstraction: a high-level choice starts a closed-loop behavior lasting several steps, while its internal policy still reads the state at each step. It need not be a fixed action sequence or require a coarser state representation. [The options framework][options]

Our original example is a corridor from position 0 to 6. Moving right advances with probability 0.8 and otherwise stays put; moving left behaves similarly. An ordinary step earns −0.02, entering position 6 earns one, and discount is 0.9. A policy can move step by step or call “reach 3” followed by “reach 6.” Both take 7.5 environment steps on average, but require 7.5 versus two high-level decisions.

A single “reach the finish” skill can require just one call. Yet if it often moves left at position 2, it takes fifteen steps on average and has lower value. Fewer calls do not imply better task efficiency; that is why our example retains a poor skill.

<h2 id="theory">A skill model needs a clock</h2>

An option has an initiation set, an internal policy and a termination probability. They specify where it is available, how to choose the next action and whether control returns to the higher level after arriving at a new state. [Definition and termination order][options]

$$
o=(I_o,\pi_o,\beta_o),\qquad
s\in I_o,\quad a_t\sim\pi_o(\cdot\mid s_t),\quad
\Pr(\text{terminate on arrival at }s_{t+1})=\beta_o(s_{t+1}).
$$

Under this convention, execute at least one step before checking termination. An option that always ends after one step is a primitive action. A timeout depending on elapsed execution requires a clock in the state or a history-dependent semi-Markov option; it cannot silently be represented by termination based only on position.

Let τ be duration. Internal rewards are discounted by actual primitive steps, and continuation value is discounted by the realized execution time. Define the cumulative reward model r and discounted exit kernel K:

$$
r_o(s)=\mathbb E\left[\sum_{j=0}^{\tau-1}\gamma^j r_{t+j+1}\mid s,o\right],\qquad
K_o(s,s')=\mathbb E[\gamma^\tau\mathbf1\{s_{t+\tau}=s'\}\mid s,o].
$$

A row of K sums to expected gamma-to-duration, not one. It combines exit state and time; renormalizing it would discard time information. The paper calls this a multi-time model, and even a primitive action's K already includes one discount factor. [Equations 6–7][options]

With a fixed option set, the high level obeys a semi-Markov Bellman equation:

$$
V_{\mathcal O}^*(s)=\max_{o:\,s\in I_o}
\left[r_o(s)+\sum_{s'}K_o(s,s')V_{\mathcal O}^*(s')\right].
$$

There is no continuation value after the terminal state. When learning option Q-values directly from trajectories, a completed execution supplies the following target and update:

$$
y=\sum_{j=0}^{\tau-1}\gamma^j r_{t+j+1}
+\gamma^\tau\mathbf1\{s_{t+\tau}\text{ nonterminal}\}\max_{o'}Q(s_{t+\tau},o'),
\qquad Q(s_t,o)\leftarrow Q(s_t,o)+\alpha(y-Q(s_t,o)).
$$

This is an option-level sample update. Our program instead estimates models and runs value iteration; those are not the same experimental procedure. A data-collection time limit is also not necessarily natural termination. The program raises an error if its guard is reached rather than fabricating a terminating sample.

A small state space allows exact models. Let C contain probabilities of reaching a nonterminal state and continuing the option after one step. Let E contain probabilities of terminating at each state after one step, and let rπ be expected one-step reward. For an option that terminates with finite expected duration:

$$
r_o=(I-\gamma C)^{-1}r_\pi,\quad
K_o=(I-\gamma C)^{-1}\gamma E,\quad
B_o=(I-C)^{-1}E,\quad
\mathbb E[\tau]=(I-C)^{-1}\mathbf1.
$$

B is the undiscounted exit distribution. Starting “reach 3” from zero takes 3/0.8=3.75 steps on average. Expected gamma-to-duration is approximately 0.676949, whereas gamma-to-mean-duration is approximately 0.673611. They differ. If duration and exit state are correlated, multiplying two marginal averages introduces another error.

Skills cannot create returns unavailable through underlying actions. A fixed skill set may restrict policies; including all primitive actions preserves the original choices. [Restricted optimality][options]

$$
V_{\mathcal O}^*(s)\le V^*(s),\qquad
\mathcal A\subseteq\mathcal O\Rightarrow V_{\mathcal O}^*(s)=V^*(s).
$$

This concerns the optimal value of representable policies, not finite-sample learning speed. Skill acquisition, model estimation error and decision overhead still need separate accounting.

Skills can also be learned. Option-Critic mixes the value of continuing a skill with reselecting one, and learns internal policies and termination. The following arrival value explains the local direction of changing termination while Q and V are held fixed: [Arrival value and termination gradients][critic]

$$
U(o,s')=(1-\beta_o(s'))Q(s',o)+\beta_o(s')V(s'),\qquad
\left.\frac{\partial U}{\partial\beta_o(s')}\right|_{Q,V\ \mathrm{fixed}}=V(s')-Q(s',o).
$$

When continuing is worse than reselecting, more termination helps locally. Full parameter gradients also involve visitation weights and value propagation; this partial derivative is not a complete trainer. All five internal policies in our program are handcrafted, not trained with Option-Critic.

<h2 id="implementation">Record value, environment steps and decisions separately</h2>

The code requires NumPy and connects three checkable calculations: exact option models, synchronous value iteration and models estimated from complete skill trajectories. Sampled models receive execution results only; exact models are used for comparison and evaluation, not inserted into sampled planning updates. Each initiation state is sampled separately, so this is a resettable generative experiment rather than learning from one continuous online trajectory.

{{PROGRAM}}

| Scheme | True start value | Expected environment steps | Expected high-level decisions |
|---|---:|---:|---:|
| Primitive left/right | 0.411013 | 7.5 | 7.5 |
| Reach 3, then reach 6 | 0.411013 | 7.5 | 2.0 |
| Detouring skill only | 0.162170 | 15.0 | 1.0 |

Exact augmented planning also permits primitive actions and preserves optimal value. Among equal-valued choices, the program does not additionally minimize decision count. A particular combination selected through floating-point ties is not a strict efficiency advantage. Synchronous sweep counts also omit skill-model construction cost.

Below are <strong>model-predicted values</strong> for all eight seeds at three sampling budgets. Each cell represents a selected policy after resettable collection and planning. All twenty-four policies have exact true value about 0.411013, so prediction errors can be checked directly.

| Seed | 8 runs per initiation pair | 32 runs per initiation pair | 128 runs per initiation pair |
|---|---:|---:|---:|
| 0 | 0.44073 | 0.43013 | 0.41086 |
| 1 | 0.43780 | 0.42518 | 0.42140 |
| 2 | 0.44505 | 0.42827 | 0.41907 |
| 3 | 0.48125 | 0.45024 | 0.40952 |
| 4 | 0.41723 | 0.42552 | 0.42174 |
| 5 | 0.45624 | 0.45355 | 0.42464 |
| 6 | 0.42615 | 0.42392 | 0.41858 |
| 7 | 0.42424 | 0.42676 | 0.41421 |

The augmented set has eighteen legal state-option initiation pairs, so budget N gives 18N executions. With N=32 and seed 0, 576 option executions consume 875 actual environment steps; they are not 576 environment samples. The three budgets consume 1747, 6912 and 27788 total environment steps across eight seeds, with mean absolute value errors about 0.030074, 0.021933 and 0.006901. Lower aggregate error is not a per-seed monotonic guarantee; the 128-run budget retains underestimates too.

Dense linear solves cost about O(S³) per exact option model. A planning sweep costs about O(S²O), with O(S²O) model storage. Sampling cost depends on total realized duration, not just call count. Fewer high-level decisions here do not shorten the physical route or establish general training acceleration.

<h2 id="limitations">When do skills become restrictions?</h2>

A poor skill can complicate an easy task. If the high level must wait for termination, it cannot change its mind mid-execution. States needing precise intervention may become inaccessible through coarse skills. Keeping primitives restores expressive choices but does not ensure finite exploration finds them.

Skill models depend on internal policies and termination rules. When those change during learning, old r and K may no longer describe a stable interface. Nested execution also requires tracking the active skill; a flattened policy observing only the original environment state need not be Markov. [Composition and history dependence][options]

Specifying subgoals, learning internal behavior and learning when to stop are distinct problems. Immediate termination, prolonged execution or duplicate skill behaviors can make nominal hierarchy unhelpful. This program checks termination, discounting and planning, not complex skill discovery, transfer or robot control.

<h2 id="exercises">Include the clock in your answer</h2>

1. An option receives rewards zero, zero and one, then naturally terminates the episode after three steps. With gamma 0.9, what is the target?

   <strong>Answer:</strong> It is 0+0.9×0+0.9²×1=0.81, without terminal bootstrap. If only the option ended while the environment continued, add 0.9³ times continuation value.

2. Traversing three cells takes 3.75 steps on average. Why not multiply continuation value by 0.9^3.75?

   <strong>Answer:</strong> Compute discount from each realized duration before averaging. Here E[0.9^τ]≈0.676949 while 0.9^Eτ≈0.673611. Applying an exponential and taking an expectation generally do not commute.

3. Is one call to the detouring skill more efficient than two segmented calls?

   <strong>Answer:</strong> It uses fewer calls, but takes fifteen rather than 7.5 environment steps and returns 0.162170 rather than 0.411013. Specify the resource and task metric instead of selecting one favorable count.

4. Can you make “reach 3” terminate after five execution steps merely by changing position-dependent beta?

   <strong>Answer:</strong> No. The same position could occur at step one or five with different stopping decisions. Add elapsed time to the state or define a history-dependent option and rebuild its model. A collection guard cannot impersonate this deliberately specified termination rule.

<h2 id="research">From fixed skills to learned skills</h2>

Options place primitive actions and extended closed-loop behavior in one value framework; first inspect time, internal rewards and the exit interface. [Original framework][options] Option-Critic then learns internal policies and termination. Align call-and-return execution, initiation-everywhere assumptions and arrival-based termination gradients when reading it. [Fixed preprint version][critic]

The exact model here is a measuring tool, not a capability available in every environment. In an unknown visual environment, locate data costs and model error before deciding whether the high-level interface saves the resource you care about.
