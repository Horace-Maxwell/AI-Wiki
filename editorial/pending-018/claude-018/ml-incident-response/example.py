import numpy as np

# Synthetic incident simulator for a model-backed decision service.
# All rates, delays and costs are invented to show proportions only.
N = 20000
TRAFFIC = 500            # decisions per minute
BASE_ERR = 0.05          # error rate of the healthy system

ERR = {"broken": 0.30, "fallback": 0.09, "kill_switch": 0.07, "healthy": BASE_ERR}
EXCESS = {k: TRAFFIC * (v - BASE_ERR) for k, v in ERR.items()}

# bad_release: the new model's weights are bad; the previous version is fine.
# upstream_bug: a feature from another team breaks; old and new models both read it.
# The fallback is a simple model that does not use that feature; the kill switch
# turns that feature off for a model trained to tolerate it missing.
WORKS = {
    "bad_release": {"rollback": True, "fallback": True, "kill_switch": False},
    "upstream_bug": {"rollback": False, "fallback": True, "kill_switch": True},
}


def lognormal(rng, median, sigma):
    return median * np.exp(sigma * rng.standard_normal(N))


def simulate(scenario, strategy, detect_delay):
    """Return minutes to stop most harm, and excess bad decisions until the full fix."""
    rng = np.random.default_rng(2018)   # same 20000 incidents for every strategy
    t_detect = detect_delay + rng.uniform(0.0, 5.0, N)   # wait for the next 5-minute check
    t_ack = lognormal(rng, 4.0, 0.5)                     # page acknowledged
    t_triage = lognormal(rng, 10.0, 0.5)                 # assess impact, pick an action
    t_fix = lognormal(rng, 180.0, 0.6)                   # root cause, patch, test, deploy
    t_act = lognormal(rng, 1.0, 0.4)                     # scale for the prepared action
    start = t_detect + t_ack + t_triage
    full_fix = start + t_fix

    if strategy == "roll_forward":
        return full_fix, EXCESS["broken"] * full_fix, start

    act = {"rollback": (6.0, "healthy"), "fallback": (3.0, "fallback"),
           "kill_switch": (2.0, "kill_switch")}[strategy]
    mitigated = start + act[0] * t_act
    residual = EXCESS[act[1]]
    if not WORKS[scenario][strategy]:
        # the action is tried, does not help, and the team falls back to the full fix
        full_fix = full_fix + (mitigated - start)
        mitigated, residual = full_fix, 0.0

    mitigated = np.minimum(mitigated, full_fix)
    harm = EXCESS["broken"] * mitigated + residual * (full_fix - mitigated)
    return mitigated, harm, start


start = simulate("bad_release", "roll_forward", 0.0)[2]
print(f"median minutes from fault to a chosen action: {np.median(start):.0f}")
print("excess bad decisions per minute:",
      {k: round(v, 1) for k, v in EXCESS.items()})
print()
print("scenario       strategy      median_TTM  p90_TTM  mean_harm")
for scenario in ("bad_release", "upstream_bug"):
    for strategy in ("roll_forward", "rollback", "fallback", "kill_switch"):
        ttm, harm, _ = simulate(scenario, strategy, detect_delay=0.0)
        print(f"{scenario:<14} {strategy:<13} {np.median(ttm):>10.0f} "
              f"{np.percentile(ttm, 90):>8.0f} {harm.mean():>10.0f}")

print()
print("detection: input check vs outcome monitor with delayed labels (bad_release, rollback)")
for name, delay in (("input_check", 0.0), ("labels_2h", 120.0), ("labels_24h", 1440.0)):
    ttm, harm, _ = simulate("bad_release", "rollback", detect_delay=delay)
    print(f"{name:<12} median_TTM {np.median(ttm):>6.0f}  mean_harm {harm.mean():>8.0f}")

print()
# A silent unit bug: an upstream service starts sending amounts in cents, not dollars.
rng = np.random.default_rng(7)
amount_train = rng.lognormal(3.0, 1.0, 5000)
lo, hi = np.percentile(amount_train, [0.5, 99.5])
bucket_ok = rng.lognormal(3.0, 1.0, 1000)
bucket_bad = 100.0 * rng.lognormal(3.0, 1.0, 1000)
for name, bucket in (("healthy bucket", bucket_ok), ("cents bucket", bucket_bad)):
    out = np.mean((bucket < lo) | (bucket > hi))
    print(f"{name:<15} share outside training range {out:.3f}")

print()
# Alert fatigue: many independent per-column checks, each with a 1% false-alarm rate.
for checks in (10, 50, 200):
    print(f"{checks:>3} checks: chance of at least one false alarm per run {1 - 0.99 ** checks:.3f}")
