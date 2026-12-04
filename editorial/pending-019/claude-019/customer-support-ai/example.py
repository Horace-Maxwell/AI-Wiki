# A synthetic support queue: route tickets by intent, let an assistant answer
# only above a confidence threshold, send the rest to people. All data are invented.
import numpy as np

rng = np.random.default_rng(2019)
N = 20000
INTENTS = ["password", "billing", "payroll", "bank_transfer", "tax_form", "refund_policy", "other"]
SHARE = np.array([0.30, 0.20, 0.18, 0.12, 0.08, 0.07, 0.05])
HAS_ARTICLE = np.array([True, True, True, True, True, False, False])  # knowledge-base coverage
EASE = np.array([9.0, 6.0, 5.0, 4.0, 3.0, 3.0, 2.0])  # higher = easier to answer well
HUMAN_RESOLVE = 0.85  # assumed share of human-handled tickets that get resolved
ROUTE_ACC = 0.92  # assumed accuracy of the intent classifier

true = rng.choice(len(INTENTS), size=N, p=SHARE)
wrong_route = rng.random(N) > ROUTE_ACC
pred = np.where(wrong_route, (true + rng.integers(1, len(INTENTS), N)) % len(INTENTS), true)
print("intent routing: accuracy %.3f, misrouted tickets %d of %d" % (np.mean(pred == true), np.sum(pred != true), N))

# Grounded answers: chance of a correct reply p depends on the topic; confidence tracks p.
p = rng.beta(EASE[true], 1.5)
grounded = HAS_ARTICLE[pred]
p = np.where(pred != true, 0.10, p)  # wrong article retrieved: reply is usually wrong
p = np.where(~grounded, 0.30, p)  # no article: the model improvises a policy
conf = np.where(grounded & (pred == true), p + rng.normal(0, 0.05, N), rng.beta(EASE[pred], 1.5))
conf = np.clip(conf, 0, 1)
correct = rng.random(N) < p
human_ok = rng.random(N) < HUMAN_RESOLVE
print("no automation: %d human tickets, resolved %.3f" % (N, human_ok.mean()))


def run(tau, gate):
    auto = (conf >= tau) & (grounded if gate else True)
    wrong = auto & ~correct
    resolved = np.sum(auto & correct) + np.sum(~auto & human_ok)
    return auto, wrong, resolved


for gate in (False, True):
    print()
    print("assistant answers when confidence >= tau%s:" % ("  (and a KB article was retrieved)" if gate else ""))
    print("   tau  automated  wrong/auto  wrong per 1000  policy errors  human tickets  resolved")
    for tau in (0.50, 0.70, 0.80, 0.90, 0.95):
        auto, wrong, resolved = run(tau, gate)
        policy = np.sum(wrong & (true == INTENTS.index("refund_policy")))
        print("  %.2f     %5.3f       %5.3f          %5.1f          %4d          %5d     %5.3f"
              % (tau, auto.mean(), wrong.sum() / max(auto.sum(), 1), 1000 * wrong.mean(), policy,
                 N - auto.sum(), resolved / N))

C_WRONG, C_HUMAN = 10.0, 1.0  # a wrong automated answer costs ten human handlings
print()
print("cost rule: automate when confidence > 1 - C_human/C_wrong = %.2f" % (1 - C_HUMAN / C_WRONG))
for tau in (0.50, 0.70, 0.80, 0.90, 0.95):
    auto, wrong, _ = run(tau, True)
    print("  tau %.2f  cost per ticket %.3f" % (tau, (C_WRONG * wrong.sum() + C_HUMAN * (N - auto.sum())) / N))

# Illustration only: uneven gains from suggested replies by agent experience.
# Invented rule: the assistant closes half the gap to a ceiling, minus a small checking cost.
tenure = rng.uniform(0, 24, 400)
base = 1.6 + 1.2 * (1 - np.exp(-tenure / 5)) + rng.normal(0, 0.08, 400)
CEIL = 2.9
assisted = base + 0.5 * (CEIL - base) - 0.03
print()
print("illustration: resolutions per hour before and after an assistant (invented model)")
for lo, hi in ((0, 2), (2, 6), (6, 12), (12, 24)):
    m = (tenure >= lo) & (tenure < hi)
    print("  tenure %2d-%2d months: %.2f -> %.2f  (%+.0f%%)"
          % (lo, hi, base[m].mean(), assisted[m].mean(), 100 * (assisted[m].mean() / base[m].mean() - 1)))
print("  all agents: %+.0f%%" % (100 * (assisted.mean() / base.mean() - 1)))
