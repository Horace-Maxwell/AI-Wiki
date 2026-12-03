# pid-control — fact sheet (research subagent, batch 016)

Fact cutoff 2026-09-04. Sources accessed 2026-12-03 by downloading the two open PDFs and reading `pdftotext` output of the pages listed in `data.json` → `sourceChecks`.

Source tags: `[fbs]` = astrom-murray-feedback-systems-2e-scoped-016 (Åström & Murray, *Feedback Systems*, 2nd ed., electronic v3.1.5, 2020-07-24; page numbers are the book's chapter-page numbers such as 11-4). `[mr]` = modern-robotics-preprint-2017-scoped-016 (Lynch & Park, *Modern Robotics*, May 2017 preprint; page numbers are the printed book page numbers).

## Scope

A **PID controller** forms its command from the present control error (P), its time integral (I) and its time derivative (D). This article covers: the ideal PID law and its two parameterisations (gains vs. integral/derivative times); what each term does (steady-state error, disturbance rejection, damping/prediction); PID on a robot joint as virtual spring + damper + integral, including the gravity steady-state error of PD control and the stability bound on the integral gain; tuning (Ziegler–Nichols step and frequency-response rules, their weaknesses, relay autotuning); and the practical additions that make PID usable — derivative filtering, setpoint weighting, actuator saturation and integrator windup with anti-windup, and discrete-time implementation.

Neighbours (link, do not repeat):
- `differential-equations` (written) — second-order ODEs, characteristic roots; assume.
- `cybernetics-history`, `wiener` (written) — history of feedback as an idea; link only.
- `robot-dynamics` — the joint model τ = Mθ̈ + h(θ, θ̇) and multi-joint dynamics; here only the single-joint model is used.
- `optimal-control`, `lqr`, `model-predictive-control` — model-based controllers that PID is contrasted with; mention only.
- `state-estimation`, `kalman-filter` — observer-based control; FBS contrasts PID's linear extrapolation with model-based prediction; mention only.
- `trajectory-optimization` and computed-torque/feedforward control (covered under `robot-dynamics`/`robotics-overview` map) — mention that PID alone does not remove tracking error on arbitrary trajectories.
- `fuzzy-control` (catalogue) — a different rule-based controller; not discussed.
- `robotics-overview` — map of the robotics cluster.

## Kind and level

`engineering`; level `intermediate`.

## Key claims

1. The ideal PID controller with error feedback is u = kp·e + ki∫e dτ + kd·de/dt, equivalently kp(e + (1/Ti)∫e + Td de/dt) with integral time Ti = kp/ki and derivative time Td = kd/kp; PID controllers were originally called three-term controllers. [fbs §11.1 eq. (11.1), pp. 11-2–11-3]
2. FBS describes the three terms as depending on present error (P), past errors (I) and anticipated future error (D); kp·e + kd·de/dt equals kp times a linear extrapolation of the error Td seconds ahead. [fbs §11.1 p. 11-1 and p. 11-5]
3. FBS contrasts PID with observer-based controllers: an observer-based controller predicts the future state with a model, PID uses linear extrapolation of the measured output, and PI uses no prediction. [fbs §11.1 p. 11-1]
4. FBS's chapter epigraph reports a survey (Desborough and Miller, 2002) of over eleven thousand controllers in refining, chemicals and pulp and paper, in which 97% of regulatory controllers used PID feedback. [fbs ch. 11 opening, p. 11-1] (Second-hand: the survey itself was not read.)
5. FBS also cites a survey of more than 100 boiler-turbine units in Guangdong, China: 94.4% of controllers were PI, 3.7% PID and 1.9% advanced control; derivative action is used rarely because linear extrapolation amplifies measurement noise and helps mainly where high gains are possible. [fbs §11.1 p. 11-1] (Second-hand.)
6. In hierarchical control systems, high-level (advanced) controllers give setpoints to PID controllers in a lower layer that connect directly to sensors and actuators. [fbs §11.1 p. 11-2]
7. With proportional control only, the steady-state error for a unit step is 1/(1 + kp·P(0)); for P(s) = 1/(s+1)³ and kp = 1, 2, 5 it is 0.5, 0.33, 0.17, and the loop becomes unstable at kp = 8. [fbs §11.1 eq. (11.2), pp. 11-3–11-4]
8. If a closed loop with integral action reaches a steady state, the error must be zero, because otherwise the integral term would not converge; the argument does not assume linearity or time invariance but does assume an equilibrium exists ("the magic of integral action"). [fbs §11.1 p. 11-4]
9. Early controllers removed steady-state error with a manually set reset value (a feedforward bias); integral action was first implemented as "automatic reset" — positive feedback of the output through a first-order low-pass filter, which gives the PI transfer function kp + kp/(sTi). [fbs §11.1 pp. 11-4–11-5, Fig. 11.3a]
10. For a unit step load disturbance, the integrated error IE = ∫e dt equals the needed steady control change divided by ki, so it is inversely proportional to ki; too large ki gives oscillation, poor robustness or instability. [fbs §11.1 p. 11-5]
11. A step in the reference makes the derivative term produce an impulse ("derivative kick"); letting P and D act only on the measured output (Fig. 11.1b) or using setpoint weights β, γ avoids this; the integral term must act on the full error to guarantee zero steady-state error; β is typically in 0–1 and γ is normally 0. [fbs §11.1 p. 11-6; §11.5 eq. (11.15), p. 11-20]
12. An ideal derivative has high gain at high frequency, so practical controllers replace kd·s with kd·s/(1 + sTf), Tf = Td/N, N typically 5–20. [fbs §11.5 p. 11-19]
13. Ziegler and Nichols published the first tuning rules in 1942: a step-response method using the intercepts a and τ of the steepest tangent, and a frequency-response method that raises a proportional gain until sustained oscillation to read the critical gain kc and period Tc. [fbs §11.3 pp. 11-11–11-12, Fig. 11.7, Table 11.1]
14. Original Ziegler–Nichols frequency-response settings: P kp = 0.5kc; PI kp = 0.45kc, Ti = Tc/1.2; PID kp = 0.6kc, Ti = Tc/2, Td = Tc/8. Step-response settings: P kp = 1/a; PI kp = 0.9/a, Ti = τ/0.3; PID kp = 1.2/a, Ti = τ/0.5, Td = 0.5τ. [fbs Table 11.1, p. 11-12]
15. FBS states the Ziegler–Nichols rules have two severe drawbacks: they use too little process information, and the resulting closed loops lack robustness. [fbs §11.3 p. 11-12]
16. FBS's further-reading note says the Ziegler–Nichols rules were developed from experiments with pneumatic simulators and Vannevar Bush's differential analyzer at MIT, and that O'Dwyer's handbook lists more than 1730 tuning rules. [fbs §11.6 p. 11-24] (Second-hand.)
17. Relay feedback can automate the Ziegler–Nichols oscillation experiment: a relay in the loop produces an oscillation at the critical period, and the first-harmonic approximation gives kc = 4d/(πa) for relay amplitude d and output amplitude a; many commercial PID controllers tune at the push of a button this way, then replace the relay with the tuned PID. [fbs §11.3 "Relay Feedback", pp. 11-14–11-15, Fig. 11.9]
18. When the actuator saturates, the feedback loop is effectively broken; the integral keeps growing while the error is nonzero, so the output stays saturated after the error changes sign and large transients result — integrator windup. [fbs §11.4 p. 11-15; also §1.6 p. 1-19]
19. One anti-windup method feeds the difference between the actuator-model output and the controller output back to the integrator through a gain kaw (back-calculation); larger kaw resets faster, but too large lets noise cause unwanted resets; kaw is chosen as a multiple of ki. [fbs §11.4 p. 11-16, Fig. 11.11]
20. A computer implementation should send the output to the actuator as soon as it is computed and update controller states afterwards to cut latency; FBS's discrete PID integrates I(k+1) = I(k) + ki·h·e(k) + (h/Taw)(sat(ua) − ua) and uses a backward difference for the filtered derivative, whose coefficient Tf/(Tf + h) lies in [0, 1) so the difference equation is stable for all h > 0. [fbs §11.5 eqs. (11.16)–(11.18), pp. 11-22–11-23]
21. On-off control has no parameters but typically makes the controlled variable oscillate; proportional control is linear only inside a limited error range set by the actuator limits. [fbs §1.6 eqs. (1.1)–(1.3), pp. 1-18–1-19]
22. For a robot joint, Modern Robotics writes PID as τ = Kp·θe + Ki∫θe dt + Kd·θ̇e with θe = θd − θ: Kp acts as a virtual spring, Kd as a virtual damper, and Ki reduces or removes steady-state error. [mr §11.4.1.1 eq. (11.23), pp. 422–423]
23. For a joint with inertia M and viscous friction b moving in a horizontal plane, PD setpoint control gives M θ̈e + (b + Kd) θ̇e + Kp θe = 0, so ωn = √(Kp/M) and ζ = (b + Kd)/(2√(Kp M)); critical damping (ζ = 1) gives no overshoot with a fast response. [mr §11.4.1.1 eqs. (11.25)–(11.26), pp. 423–424]
24. Kp cannot be raised without limit: actuator saturation, chattering torque, unmodelled flexibility and finite servo rate set practical limits. [mr §11.4.1.1 p. 424; also §11.3.1.2 p. 415]
25. Under gravity, PD control leaves a steady-state error satisfying Kp θe = mgr cos θ, because PD produces holding torque only when the error is nonzero; adding Ki > 0 lets the integral supply the holding torque at zero error. [mr §11.4.1.1 eq. (11.27), p. 424]
26. With a constant disturbance, PID setpoint error dynamics are third order with characteristic equation s³ + ((b+Kd)/M)s² + (Kp/M)s + Ki/M = 0; stability requires Kd > −b, Kp > 0 and (b + Kd)Kp/M > Ki > 0 — Ki has both a lower and an upper bound. [mr §11.4.1.1 eqs. (11.29)–(11.30), pp. 424–425, Fig. 11.14 p. 426]
27. Modern Robotics notes that Ki = 0 in many robot controllers because stability is paramount, and that integrator anti-windup limits how large the error integral may grow. [mr §11.4.1.1 p. 425]
28. Integral control does not eliminate tracking error along arbitrary trajectories; model-based feedforward (computed torque) is the robotics answer. [mr §11.4.1.1 p. 426, §11.4.1.2]
29. Robot controllers typically sample sensors and update commands at hundreds to a few thousand Hz; velocity is often obtained by differencing encoder positions plus a low-pass filter. [mr §11.1 p. 404]
30. For standard second-order error dynamics the overshoot is e^{−πζ/√(1−ζ²)} × 100% (ζ = 0.1 → 73%, 0.5 → 16%, 0.8 → 1.5%) and the 2% settling time is about four time constants. [mr §11.2.2.2 pp. 412–413]
31. Modern Robotics' single-joint example uses M = 0.5 kg·m², m = 1 kg, r = 0.1 m, b = 0.1 N·m·s/rad, PD gains Kd = 2 N·m·s/rad and Kp = 2.205 N·m/rad (critical damping) and Ki = 1 N·m/(rad·s), starting at θ = −π/2 with goal 0; the book says the relatively large Ki worsens the transient (overshoot) but removes the steady-state error. [mr p. 422; Fig. 11.13 caption and text, p. 425]

## Equations

Ideal PID (both forms):
$$u(t)=k_p e(t)+k_i\int_0^t e(\tau)\,d\tau+k_d\frac{de(t)}{dt}=k_p\left(e(t)+\frac{1}{T_i}\int_0^t e(\tau)\,d\tau+T_d\frac{de(t)}{dt}\right)$$
e = r − y control error; kp, ki, kd gains; Ti = kp/ki integral time; Td = kd/kp derivative time.

Transfer function and filtered derivative:
$$C(s)=k_p+\frac{k_i}{s}+\frac{k_d s}{1+sT_f},\qquad T_f=\frac{T_d}{N},\ N\approx 5\text{–}20$$

Proportional-only steady-state error for a unit step:
$$e_{ss}=\frac{1}{1+k_pP(0)}$$

Robot joint (MR 11.21, 11.23):
$$\tau=M\ddot\theta+mgr\cos\theta+b\dot\theta,\qquad \tau=K_p\theta_e+K_i\int\theta_e\,dt+K_d\dot\theta_e,\quad \theta_e=\theta_d-\theta$$

PD error dynamics (g = 0):
$$M\ddot\theta_e+(b+K_d)\dot\theta_e+K_p\theta_e=0,\qquad \omega_n=\sqrt{\frac{K_p}{M}},\quad \zeta=\frac{b+K_d}{2\sqrt{K_pM}}$$

PID third-order characteristic equation and integral-gain bound:
$$s^3+\frac{b+K_d}{M}s^2+\frac{K_p}{M}s+\frac{K_i}{M}=0,\qquad 0<K_i<\frac{(b+K_d)K_p}{M}$$

Overshoot of underdamped second-order error dynamics:
$$\text{overshoot}=e^{-\pi\zeta/\sqrt{1-\zeta^2}}\times 100\%$$

Discrete integral with back-calculation anti-windup (FBS 11.17):
$$I(t_{k+1})=I(t_k)+k_ih\,e(t_k)+\frac{h}{T_{aw}}\bigl(\operatorname{sat}(u_a)-u_a\bigr),\qquad T_{aw}=\frac{h}{k_{aw}}$$

## Worked example (`example.py`)

Original deterministic simulation, labelled synthetic, of Modern Robotics' single joint under gravity (claim 31 parameters), semi-implicit Euler with dt = 1e-4 s for 15 s, torque applied directly, derivative computed from the true joint velocity (θ̇d = 0). Runs in ≈0.3 s. Overshoot and 2% settling use MR's definitions relative to the final error at 15 s.

Printed numbers the prose should quote:
1. Bound (b + Kd)Kp/M = **9.261**. Largest real part of the linearised roots: Ki = 0.5 → −0.3132; Ki = 1 → −0.6367; Ki = 5 → −0.2320; Ki = 9 → −0.0119; Ki = 9.5 → **+0.0108** (unstable, just above the bound). (For Ki = 1 the roots are −2.927 and −0.637 ± 0.527j, checked separately with numpy.roots.)
2. Setpoint −π/2 → 0, no torque limit: PD steady error predicted by solving Kp·e = mgr·cos e: **0.4083 rad**; simulated PD final error **+0.4083 rad**, overshoot 0.1%, 2% settling 1.94 s. PID (Ki = 1): final error **−0.0001 rad**, overshoot **7.7%**, 2% settling **5.89 s**.
3. Same task, |τ| ≤ 1.2 N·m, Ki = 2 (still below the 9.261 bound):
   - no anti-windup: overshoot **37.3%**, settling 7.29 s, peak |∫e| 1.360, saturated 0.83 s;
   - back-calculation kaw = 5: overshoot **12.6%**, settling 7.22 s, peak |∫e| 0.792, saturated 0.24 s;
   - conditional integration (freeze integrator when saturated and the error pushes further into saturation): overshoot **16.8%**, settling 7.21 s, peak |∫e| 0.890, saturated 0.42 s.
   Final errors are −0.0014, −0.0002, −0.0005 rad.

Interpretation: anti-windup mainly cuts the overshoot (37% → 13–17%); in this toy the 2% settling times barely change (7.2–7.3 s). With dt = 2e-5 the outputs are identical except back-calculation overshoot 12.7% and conditional peak 0.889 — quote 12.6% (the printed value) and say "about 13%" if rounding.

## Exercises

1. **Understanding.** Why does a PD-controlled joint in a vertical plane stop short of its target, and why does adding an integral term fix it? *Answer:* At rest the joint needs a holding torque mgr cos θ. PD gives Kp θe + Kd θ̇e, which at rest is Kp θe, so torque exists only if θe ≠ 0; the joint settles where Kp θe = mgr cos θ (claim 25). With Ki > 0 the integral term can hold a nonzero value while θe = 0, supplying the holding torque; in the example PD stops 0.4083 rad short and PID ends at −0.0001 rad.
2. **Hand calculation.** (a) For M = 0.5, b = 0.1, Kd = 2, Kp = 2.205 check ζ and the Ki bound. (b) Ziegler–Nichols frequency test gives kc = 4, Tc = 2 s; find PID kp, Ti, Td, ki, kd. *Answer:* (a) ζ = (0.1 + 2)/(2√(2.205·0.5)) = 2.1/(2·1.05) = 1.0; bound = 2.1·2.205/0.5 = 9.261, so Ki = 9 is stable and 9.5 is not (matches roots −0.0119 and +0.0108). (b) kp = 0.6·4 = 2.4; Ti = 2/2 = 1 s; Td = 2/8 = 0.25 s; ki = kp/Ti = 2.4; kd = kp·Td = 0.6. Small-angle check for (a)'s PD gravity error: θe ≈ mgr/Kp = 0.981/2.205 = 0.445 rad, larger than the exact 0.4083 because cos θe < 1.
3. **Boundary / counterexample.** "Integral action always gives zero steady-state error." Give two cases where it does not. *Answer:* (i) The theorem needs a steady state to exist (claim 8): with Ki above the bound (e.g. 9.5 here) the loop is unstable and never settles. (ii) If the actuator cannot supply the needed holding torque — e.g. |τ| ≤ 0.9 N·m while holding at θ = 0 needs 0.981 N·m — no equilibrium exists at the target; the integral winds up without bound. Also (iii) along a general moving trajectory integral action does not remove tracking error (claim 28).
4. **Evidence judgment.** A colleague reports that adding anti-windup "made the controller faster" because settling went from 7.29 s to 7.22 s. *Answer:* The 0.07 s difference is small and depends on the 2% band definition; the robust effect in this toy is overshoot (37.3% → 12.6%) and peak integral (1.360 → 0.792). One synthetic plant and one step size cannot support a general speed claim; test several setpoint sizes and torque limits.
5. **Transfer / method choice.** A 6-joint arm must track fast, model-known trajectories with heavy payload changes. Is independent joint PID enough? *Answer:* PID with no model handles setpoints and slow disturbances, but integral action does not remove tracking error along arbitrary trajectories and gains are limited by saturation, flexibility and servo rate (claims 24, 28). Add model-based feedforward/computed torque (`robot-dynamics`) and keep PID as the feedback correction; if constraints matter, consider `model-predictive-control`; for multivariable coupling with a good linear model, `lqr`.

## Chinese terminology

| English | Chinese |
|---|---|
| PID control | PID 控制 |
| proportional / integral / derivative term | 比例项 / 积分项 / 微分项 |
| three-term controller | 三项控制器 |
| control error | 控制误差 |
| setpoint / reference | 设定值 / 参考信号 |
| proportional gain, integral gain, derivative gain | 比例增益、积分增益、微分增益 |
| integral time, derivative time | 积分时间、微分时间 |
| steady-state error | 稳态误差 |
| overshoot | 超调 |
| settling time (2%) | （2%）调节时间 |
| damping ratio | 阻尼比 |
| natural frequency | 自然频率 |
| critical damping / underdamped / overdamped | 临界阻尼 / 欠阻尼 / 过阻尼 |
| characteristic equation | 特征方程 |
| transfer function | 传递函数 |
| feedback / feedforward | 反馈 / 前馈 |
| closed loop / open loop | 闭环 / 开环 |
| load disturbance | 负载扰动 |
| automatic reset | 自动复位 |
| derivative kick | 微分冲击 |
| setpoint weighting | 设定值加权 |
| derivative filter | 微分滤波 |
| actuator saturation | 执行器饱和 |
| integrator windup | 积分饱和（积分器饱和） |
| anti-windup | 抗积分饱和 |
| back-calculation | 反算法（反馈复位） |
| conditional integration | 条件积分 |
| Ziegler–Nichols tuning | 齐格勒—尼科尔斯整定 |
| critical gain / critical period | 临界增益 / 临界周期 |
| relay autotuning | 继电器自整定 |
| on-off control | 开关控制 |
| servo rate | 伺服频率 |
| virtual spring / virtual damper | 虚拟弹簧 / 虚拟阻尼器 |
| computed torque control | 计算力矩控制 |
| sampling period | 采样周期 |
| backward difference | 后向差分 |

(Prior zh usage checked: 前馈, 增益, 闭环, 超调, 传递函数 already occur in zh articles; 积分饱和, 阻尼比, 稳态误差 do not yet appear, so these are new and should stay consistent.)

## Pitfalls for the writer

- The 97% and Guangdong percentages are FBS's citations of other surveys; say "FBS cites a 2002 survey…", not that the article verified them.
- Do not credit Minorsky (1922) or any other origin story: neither source read here gives it. FBS §11.6 only points to Bennett and Mindel for history. Say only that Ziegler–Nichols rules were first presented in 1942.
- FBS's cruise-control windup example is internally inconsistent about the integral gain (Fig. 11.10 caption says ki = 0.1, Example 11.6 text says ki = 0.2). Do not quote either number.
- "Integral action gives zero steady-state error" holds only if a steady state exists (stability, feasible actuation); not for arbitrary trajectories.
- Ziegler–Nichols values are starting points; FBS says the resulting loops lack robustness. Do not present them as optimal.
- The example's derivative uses the true velocity and continuous-time-like small steps; it does not model sensor noise, quantisation or sampling delay, so it cannot show why derivative filtering matters. Say so.
- The anti-windup comparison is one plant, one step, one torque limit; avoid general rankings of back-calculation vs. conditional integration.
- In MR the overshoot definition is computed on the error response; keep "overshoot relative to the initial error".
- Keep MR's sign convention θe = θd − θ.
