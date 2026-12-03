# Batch 016 plan (Claude, 2026-12-03)

Pipeline per topic: research subagent (RESEARCH.md) → Claude writer subagent drafts zh/en from facts.md (BRIEF.md) → Gemini app style pass on each article's opening sections (AI-tell list + humanized rewrite, folded in by the main session without changing facts, numbers, formulas or code; recorded in review.json) → independent Claude check (CHECKER.md) → `scripts/integrate-claude-016.py stage|record` → site checks → commit.
Parallelism kept small on purpose (user: "一次性的并行少一点"): at most 3 subagents at once.

| Group | Topics |
|---|---|
| A agents | browser-agents, coding-agents, computer-use-agents, agent-sandboxing, agent-permissions, agent-protocols, agent-failure-recovery |
| B robot foundations | robotics-overview, rigid-transformations, robot-kinematics, inverse-kinematics, robot-dynamics, pid-control |
| C control | optimal-control, lqr, model-predictive-control, trajectory-optimization, visual-servoing |
| D estimation | state-estimation, kalman-filter, extended-kalman-filter, particle-filter, localization, slam, occupancy-maps, sensor-fusion |
| E planning, manipulation | rrt, probabilistic-roadmaps, grasping, manipulation, locomotion |
| F robot learning | sim-to-real, domain-randomization, behavior-cloning, dagger, diffusion-policy, vision-language-action, robot-datasets, teleoperation |
| G embodied practice | embodied-evaluation, human-robot-interaction, robot-safety |
| H causal | causal-inference, correlation-causation, structural-causal-models, causal-graphs, confounding, collider-bias, backdoor-adjustment, frontdoor-adjustment |

## Why Gemini only does the style pass (2026-12-03)
The Gemini CLI has no saved Google login and the user could not log in, so the macOS app is used. The app does not expose reply text or a Copy button to background control; long replies can only be read from screenshots, which costs more than having Claude write them. Gemini therefore reviews short passages (one screen each) instead of drafting whole articles.
