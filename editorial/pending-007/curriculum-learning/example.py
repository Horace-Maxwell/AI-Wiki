from fractions import Fraction as F

SCHEDULE = [F(0)] * 4 + [F(1, 4)] * 2 + [F(1, 2)] * 2 + [F(1)] * 4


def objective(theta, alpha):
    if not 0 <= alpha <= 1:
        raise ValueError('Curriculum weight must be in [0, 1].')
    return ((theta - 1) ** 2 + 9 * alpha * theta ** 2) / (2 * (1 + alpha))


def gradient(theta, alpha):
    objective(theta, alpha)
    return ((theta - 1) + alpha * 9 * theta) / (1 + alpha)


def train(schedule):
    if not schedule or len(schedule) > 64 or schedule[-1] != 1 or any(a > b for a, b in zip(schedule, schedule[1:])):
        raise ValueError('Use 1 to 64 nondecreasing weights ending at 1.')
    theta, records = F(0), []
    for alpha in schedule:
        # Both component gradients are evaluated, including at alpha=0.
        theta -= F(1, 10) * gradient(theta, alpha)
        records.append((theta, objective(theta, alpha), objective(theta, F(1))))
    return records, 2 * len(schedule)


if __name__ == '__main__':
    for name, schedule in [('curriculum', SCHEDULE), ('full from start', [F(1)] * 12)]:
        records, cost = train(schedule)
        theta, stage_loss, target_loss = records[-1]
        print(name, 'gradient evaluations', cost, 'theta', round(float(theta), 12),
              'target loss', round(float(target_loss), 12))
    print('target optimum', float(F(1, 10)), 'minimum loss', float(F(9, 40)))
