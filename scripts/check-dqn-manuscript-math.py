"""Independent exact arithmetic for 014j prose and exercise answers.

This verifies the small worked examples, not DQN convergence or sampling of the
original environment. Binds the current full manuscripts as inspected inputs.
"""
from pathlib import Path
from fractions import Fraction as F
import argparse
import hashlib
import itertools
import json

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-014'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    assert not args.output.exists()
    rows = {}
    residual = F(1, 5) - F(3, 5)
    assert residual == F(-2, 5)
    loss = residual ** 2 / 2
    new_q = F(1, 5) - F(1, 10) * residual
    assert loss == F(2, 25) and new_q == F(6, 25)
    rows['selected_action_exercise'] = dict(loss=str(loss), gradient=str(residual), updated_q=str(new_q))
    returns = [F(9, 10) ** i for i in range(4)]
    assert returns == [F(1), F(9, 10), F(81, 100), F(729, 1000)]
    average = (4 * returns[-1] + 4 * F(1, 5)) / 8
    assert average == F(929, 2000)
    rare = (F(1, 4) / 2) ** 4
    assert rare == F(1, 4096)
    rows['dqn_environment'] = dict(right_values=list(map(str, reversed(returns))),
                                   seed_mean=str(average), fixed_exit_policy_path_probability=str(rare),
                                   continuing_target=str(1 + F(9, 10) * 3), terminal_target='1')
    outcomes = list(itertools.product(range(3), repeat=3))
    distinct = [o for o in outcomes if len(set(o)) == 3]
    probability = 1 - F(len(distinct), len(outcomes))
    assert probability == F(7, 9)
    # Fixed record contributions; every ordered batch counted equally.
    values = [F(2), F(3), F(4)]
    means = [sum(values[i] for i in o) / 3 for o in outcomes]
    assert sum(means) / len(means) == F(3)
    no_replace = list(itertools.permutations(range(3), 2))
    assert sum(sum(values[i] for i in o) / 2 for o in no_replace) / len(no_replace) == F(3)
    rows['replay'] = dict(total=27, all_distinct=6, repeated_probability=str(probability),
                          retained_mean='3', historical_mean='2', both_uniform_batch_expectations='3')
    tau, initial, running = F(1, 4), F(2), F(2)
    sequence = [F(1), F(2), F(3), F(4), F(5), F(6)]
    checked = []
    for u, value in enumerate(sequence, 1):
        running = (1 - tau) * running + tau * value
        closed = (1 - tau) ** u * initial + tau * sum(
            (1 - tau) ** (u - k) * v for k, v in enumerate(sequence[:u], 1))
        assert running == closed
        checked.append(str(running))
    assert (1 - tau) * F(2) + tau * F(10) == F(4)
    ys, q = [F(1), F(3)], F(1)
    mean = sum(ys) / 2
    sample_loss = sum((v - q) ** 2 for v in ys) / 2
    mean_loss = (mean - q) ** 2
    variance = sum((v - mean) ** 2 for v in ys) / 2
    assert (sample_loss, mean_loss, variance) == (F(2), F(1), F(1))
    rows['targets'] = dict(soft_recurrence_with_nonzero_initial=checked,
                           soft_exercise='4', sampled_error='2', mean_error='1', variance='1')
    files = [p for p in (P / 'drafts-014j').rglob('*.mdx')] + [Path(__file__)]
    with args.output.open('x') as f:
        json.dump(dict(status='passed', scope='Exact worked-example arithmetic and finite batch enumeration; not an algorithm convergence proof.',
                       calculations=rows, files={str(p.relative_to(R)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}), f, indent=2)
        f.write('\n')
    print('Loss sign, finite MDP, eight-seed mean, replay enumeration, Polyak expansion and variance examples passed.')


if __name__ == '__main__':
    main()
