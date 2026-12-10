import numpy as np

# Synthetic, illustrative only: a loan pipeline with four contributors.
# vendor -> supplies applicant data; developer -> trains and ships the model;
# deployer -> decides where the model is used; operator -> may override.
rng = np.random.default_rng(0)
N = 2000
STAGES = ["vendor", "developer", "deployer", "operator"]

income = rng.uniform(20, 120, N)          # thousand EUR
debt = rng.uniform(0.0, 0.6, N)           # debt-to-income ratio
years = rng.integers(0, 21, N)            # years employed
self_employed = rng.random(N) < 0.25
sme_channel = rng.random(N) < 0.15        # small-business applicants
operator_id = rng.integers(0, 4, N)
noise = rng.normal(0.0, 0.4, N)

W_INC, W_DEBT, W_YEARS, BIAS = 0.06, -5.0, 0.15, -3.0
SME_EXTRA = 0.8   # assets the consumer model cannot see

def score(inc):
    return W_INC * inc + W_DEBT * debt + W_YEARS * years + BIAS

true_score = score(income) + np.where(sme_channel, SME_EXTRA, 0.0)
eligible = true_score + noise >= 0

# Faults, each owned by one contributor
batch = np.arange(N) // 200
vendor_fault = batch == 6                          # income stored at 0.6x
developer_fault = (np.arange(N) >= 1000) & self_employed   # model v2 bug
deployer_fault = sme_channel                       # out of intended purpose
operator_fault = (operator_id == 3) & (debt > 0.4) # unwritten override rule

def decide(fix=()):
    inc = income if "vendor" in fix else np.where(vendor_fault, 0.6 * income, income)
    s = score(inc)
    if "developer" not in fix:
        s = s - np.where(developer_fault, 1.0, 0.0)
    if "deployer" in fix:
        s = s + np.where(deployer_fault, SME_EXTRA, 0.0)
    approve = s >= 0
    if "operator" not in fix:
        approve = approve & ~operator_fault
    return approve

approved = decide()
wrong = np.flatnonzero(eligible & ~approved)

# But-for test: removing which single contributor's fault flips the denial?
fixed = {st: decide(fix=(st,)) for st in STAGES}
fixed_all = decide(fix=tuple(STAGES))
active = {"vendor": vendor_fault, "developer": developer_fault,
          "deployer": deployer_fault, "operator": operator_fault}
causes, overdet = [], []
for i in wrong:
    c = tuple(st for st in STAGES if fixed[st][i])
    od = not c and bool(fixed_all[i])
    if od:
        c = tuple(st for st in STAGES if active[st][i])
    causes.append(c)
    overdet.append(od)

print("Synthetic pipeline (seed 0, not tuned)")
print(f"applications={N} eligible={int(eligible.sum())} wrongful_denials={len(wrong)}")
single = {st: 0 for st in STAGES}
for c, od in zip(causes, overdet):
    if len(c) == 1 and not od:
        single[c[0]] += 1
print("causes of wrongful denials:")
for st in STAGES:
    print(f"  one but-for cause: {st:<10s} {single[st]:4d}")
n_multi = sum(1 for c, od in zip(causes, overdet) if len(c) >= 2 and not od)
n_over = sum(overdet)
n_none = sum(1 for c in causes if not c)
print(f"  2+ but-for causes (each needed)   {n_multi:4d}")
print(f"  overdetermined (no single fix)    {n_over:4d}")
print(f"  no fault (residual model error)   {n_none:4d}")

def investigate(visible):
    missing = [st for st in STAGES if st not in visible]
    found = residual = open_case = 0
    for c in causes:
        if any(st in visible for st in c):
            found += 1
        elif not missing:
            residual += 1
        else:
            open_case += 1
    return found, residual, open_case

print()
print(f"Attribution from logs ({len(wrong)} wrongful denials)")
print(f"{'logs available':<20s} {'cause':>6s} {'resid':>6s} {'open':>6s} {'open%':>6s}")
scenarios = [
    ("all four", STAGES),
    ("no vendor log", ["developer", "deployer", "operator"]),
    ("no developer log", ["vendor", "deployer", "operator"]),
    ("no deployer log", ["vendor", "developer", "operator"]),
    ("no operator log", ["vendor", "developer", "deployer"]),
    ("operator log only", ["operator"]),
]
for name, vis in scenarios:
    f, r, o = investigate(vis)
    print(f"{name:<20s} {f:6d} {r:6d} {o:6d} {100 * o / len(wrong):6.1f}")
print("cause: a contributing fault is visible in the logs")
print("resid: no fault anywhere, confirmed because all logs exist")
print("open: no fault visible, but a missing log could hide one")

# Recourse: counterfactual income for one vendor-caused denial
idx = [i for i, c, od in zip(wrong, causes, overdet) if c == ("vendor",) and not od][0]
recorded = 0.6 * income[idx]
s_wo_income = score(0.0)[idx] - (1.0 if developer_fault[idx] else 0.0)
needed = -s_wo_income / W_INC
print()
print(f"Recourse example: application #{idx}")
print(f"  debt ratio {debt[idx]:.3f}, years employed {years[idx]}, "
      f"model v2 bug applies: {bool(developer_fault[idx])}")
print(f"  recorded income {recorded:.1f}k, decision: deny")
print(f"  counterfactual: approve if income >= {needed:.1f}k (other inputs fixed)")
print(f"  applicant's actual income {income[idx]:.1f}k -> grounds to contest the record")
