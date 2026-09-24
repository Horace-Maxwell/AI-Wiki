<h2 id="intuition">How far do action probabilities move when parameters move a little?</h2>

Adding 0.5 to a logit changes a distribution differently when its original action probability is 0.5 or 0.99. TRPO constrains a change in policy distributions rather than relying only on Euclidean parameter distance. It computes a local candidate direction, then checks the actual KL and surrogate objective before accepting a step.[TRPO paper][trpo]

Our teaching environment has three contexts and one binary action before termination. Context weights are[0.3,0.4,0.3]. The first context rewards action 0; the others reward action 1, with reward 1 for the correct action. A two-parameter policy shares features[1,−1],[1,0.25],[1,1]. This retains distribution constraints, Fisher solving and backtracking while omitting long-trajectory occupancy changes.

<h2 id="theory">A local surrogate, a curvature model and a final check</h2>

Let theta0 be the data-collection policy and A0 a frozen advantage estimate under that policy. A new/old probability ratio reweights old-policy action samples, assuming positive old probability on the actions used. Omitting a theta-independent constant, the surrogate is:

$$
r_\theta(s,a)=\frac{\pi_\theta(a\mid s)}{\pi_{\theta_0}(a\mid s)},\qquad
L(\theta)=\mathbb E_{s\sim\mu_0,\,a\sim\pi_{\theta_0}}[r_\theta(s,a)A_0(s,a)].
$$

Mu0 denotes the chosen old-policy state weights. Using normalized discounted occupancy requires consistent positive normalization factors in the full objective. In a multi-step task, the surrogate retains the old state distribution and does not equal new-policy return. Under suitable conditions they agree to first order locally, but can diverge farther from the old policy.[Surrogate derivation][trpo]

We fix the KL direction to old||new. Define mean KL and its Hessian F at the old parameters:

$$
\overline D(\theta)=\mathbb E_{s\sim\mu_0}\sum_a\pi_{\theta_0}(a\mid s)\log\frac{\pi_{\theta_0}(a\mid s)}{\pi_\theta(a\mid s)},\qquad
F=\nabla_\theta^2\overline D(\theta_0).
$$

At the old point, KL and its gradient are zero, and the local quadratic model has Fisher curvature. Let g be the old-point surrogate gradient and Delta a parameter increment. For positive-definite F and nonzero g, the Lagrange conditions for a linear objective under a quadratic constraint give:

$$
\max_\Delta g^\top\Delta\quad\text{s.t.}\quad\tfrac12\Delta^\top F\Delta\leq\varepsilon,
\qquad x=F^{-1}g,\qquad
\Delta^*=\sqrt{\frac{2\varepsilon}{g^\top x}}\,x.
$$

This explains the natural-gradient direction and step scaling, but quadratic KL is only an approximation. F may be singular. The program adds0.01I when computing direction and scale, then checks the actual undamped KL. Damping changes the local metric, so the step is not the exact solution of the undamped problem.[Local solving and implementation][spintrpo]

There is no need to form a large dense F. For a shared-feature Bernoulli policy, its vector product is a direct sum. Conjugate gradient repeatedly calls this product to solve the linear system:

$$
Fv=\sum_s\mu_0(s)p_0(s)(1-p_0(s))x_s(x_s^\top v),\qquad
(F+\eta I)x=g.
$$

Conjugate gradient starts at x=0 with residual r=g and direction p=r. Each iteration uses alpha=(r·r)/(p·Hp) to update x and r, then forms the next conjugate direction using the new/old squared-residual ratio. A sufficiently small residual stops immediately; nonpositive curvature must not be used as a divisor. H is the damped operator. General implementations can obtain Hessian-vector products through automatic differentiation rather than matrix inversion.

Finally, test fractions 1,1/2,1/4 and so on from the same old-parameter starting point. Both conditions must hold; if all allowed trials fail, retain the original parameters:

$$
\theta_{\mathrm{trial}}=\theta_0+\alpha\Delta^*,\qquad
\overline D(\theta_{\mathrm{trial}})\leq\varepsilon,\qquad
L(\theta_{\mathrm{trial}})>L(\theta_0).
$$

The paper's theoretical bound involves maximum statewise changes and exact advantages. Practical sampled mean KL, estimated advantages and local models provide different conditions. Suppose an ordinary state is unchanged while a rare state of weight 0.001 changes Bernoulli probability from 0.5 to 0.99:

$$
D_{\mathrm{rare}}=D_{\mathrm{KL}}(\operatorname{Bern}(0.5)\Vert\operatorname{Bern}(0.99))\approx1.614463,\qquad
\overline D=0.001D_{\mathrm{rare}}\approx0.001614<0.01.
$$

A passing average permits a large rare-state change. In real RL, surrogate error, finite data and occupancy changes further affect return; small mean KL is not a per-state or per-update performance guarantee.

<h2 id="implementation">Even a two-dimensional solver keeps backtracking and restoration</h2>

The standard-library program exactly enumerates three contexts and two actions. It uses old||new KL, damping 0.01, KL limit 0.01 and at most 12 halving trials for each of 12 updates. Advantages and distributions are known exactly here; this is not a complete trajectory-sampled TRPO trainer. Old probabilities and advantages remain fixed within each solve and line search.

{{PROGRAM}}

Return rises from 0.5 to about 0.986579. All 12 steps pass actual-KL and surrogate-gain checks; the last KL is about 0.003776. Since a one-step contextual task has fixed context weights, its surrogate gain exactly equals true return improvement. That equality cannot be transferred directly to longer tasks with changing state occupancy.

For N contexts and d parameters, one Fisher product costs O(Nd) time and O(d) working space. K conjugate-gradient iterations cost about O(KNd), with J backtracking trials adding O(JNd). An explicit dense F requires O(d squared) storage; this program never builds it. Tests cover zero gradients, zero residuals, nonpositive curvature and retaining parameters after failed backtracking.

<h2 id="limitations">Specify both direction and distance</h2>

KL is asymmetric. Old||new and new||old share the local Fisher at the old point but need not give the same distant values or backtracking decisions. The pinned Spinning Up documentation uses new||old, its TF1 categorical implementation uses old||new, and its Gaussian implementation uses new||old. This article uses the paper's direction consistently and checks an asymmetric example.[Documentation and implementation][spintrpo]

Poor rare-state coverage, advantage error, nearly singular Fisher matrices and distribution shift can weaken practical constraints. Stricter backtracking increases computation and may reject many updates. PPO uses a surrogate convenient for first-order optimization, but clipping does not impose the same hard KL constraint.

<h2 id="exercises">Audit a candidate against its acceptance rule</h2>

1. Does a candidate pass if KL is acceptable but the surrogate falls? <strong>Answer:</strong> No. Actual KL must stay within the limit and the surrogate must strictly improve. Exhausting the trials returns the old parameters.
2. Solve[[4,1],[1,3]] times x=[1,2]. <strong>Answer:</strong> x=[1/11,7/11]. Substitution gives 1 and 2 in the two rows, providing an independent conjugate-gradient check rather than trusting a convergence flag alone.
3. Why does mean KL 0.001614 not prove all state KL values are below 0.01? <strong>Answer:</strong> The rare state's KL is about 1.614, reduced in the mean by weight 0.001. Mean and maximum constraints differ.
4. What evaluation must be added when extending the program to a multi-step environment? <strong>Answer:</strong> Collect independent new-policy trajectories to evaluate true return and state coverage rather than only old-state surrogate gain. Specify advantage estimation, sampling error, truncation and KL direction as well.

<h2 id="research">Keep the theoretical bound separate from the practical update</h2>

The reading covers TRPO PDF 1–6, with 3/4 viewed. Publisher metadata confirms 32nd ICML 2015, PMLR 37:1889–1897. The paper minimizes cost; this article consistently maximizes reward. Later result tables and separately attached proofs were not audited.[TRPO][trpo]

At Spinning Up commit 038665d, TRPO documentation 1–134, selected TF1 trpo.py ranges and all161 core.py lines were read for conjugate gradient, KL direction and backtracking. The PyTorch file is only an unimplemented stub. No upstream code was executed or copied; these results are exact contextual teaching calculations.[Implementation reference][spintrpo]
