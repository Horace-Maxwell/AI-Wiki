"""Independent finite oracles and boundary checks for the six original programs."""
import importlib.util
import itertools
import math
from pathlib import Path
import random
import unittest

BASE = Path(__file__).resolve().parents[1] / 'program-templates-015b'


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), BASE / (name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pg, rf, ac, ga, tr, pp = [load(n) for n in ('policy-gradients', 'reinforce', 'actor-critic',
                                          'advantage-estimation', 'trpo', 'ppo')]


def close_vector(test, got, want, places=8):
    test.assertEqual(len(got), len(want))
    for x, y in zip(got, want):
        test.assertAlmostEqual(x, y, places=places)


def episodes(theta):
    p = [1/(1+math.exp(-x)) for x in theta]
    for a, b in itertools.product((0, 1), repeat=2):
        branch = a+1
        weight = (p[0] if a else 1-p[0])*(p[branch] if b else 1-p[branch])
        yield weight, [(0, a, -0.1*a), (branch, b, float(b) if a else 0.4*(1-b))]


class PolicyGradientTests(unittest.TestCase):
    def test_probability_mass(self):
        for theta in ([0., 0., 0.], [8., -9., 2.]):
            self.assertAlmostEqual(sum(row[0] for row in pg.trajectories(theta)), 1.)

    def test_initial_objective_and_gradient(self):
        value, g = pg.evaluate([0., 0., 0.])
        self.assertAlmostEqual(value, 0.265)
        close_vector(self, g, [0.0425, -0.045, 0.1125])

    def test_finite_difference(self):
        for theta in ([0., 0., 0.], [0.2, -0.4, 0.7], [-3., 1., 2.], [4., -4., -2.]):
            for gamma in (0., 0.5, 0.9, 1.):
                with self.subTest(theta=theta, gamma=gamma):
                    close_vector(self, pg.evaluate(theta, gamma)[1], pg.finite_difference(theta, gamma))

    def test_time_baselines_cancel(self):
        close_vector(self, pg.evaluate([0.2, -0.4, 0.7])[1],
                     pg.evaluate([0.2, -0.4, 0.7], baseline=(17., -12.))[1])

    def test_full_trajectory_score_same_gradient(self):
        g = [0., 0., 0.]
        for w, (r0, r1), (s0, s1) in pg.trajectories([0.2, -0.4, 0.7]):
            for j in range(3):
                g[j] += w*(r0+0.9*r1)*(s0[j]+s1[j])
        close_vector(self, g, pg.evaluate([0.2, -0.4, 0.7])[1])

    def test_score_mean_zero(self):
        result = [0., 0., 0.]
        for w, _, (s0, s1) in pg.trajectories([0.2, -0.4, 0.7]):
            result = [x+w*(a+b) for x, a, b in zip(result, s0, s1)]
        close_vector(self, result, [0., 0., 0.])

    def test_missing_outer_gamma(self):
        g = pg.evaluate([0., 0., 0.], gamma=0.5)[1]
        wrong = pg.evaluate([0., 0., 0.], gamma=0.5, outer_discount=False)[1]
        self.assertAlmostEqual(g[0], wrong[0])
        self.assertAlmostEqual(g[2], 0.5*wrong[2])
        self.assertNotAlmostEqual(g[2], wrong[2])

    def test_gamma_zero_removes_later_parameters(self):
        close_vector(self, pg.evaluate([0., 0., 0.], gamma=0.)[1], [-0.025, 0., 0.])

    def test_invalid_inputs(self):
        for args in (([0., 0.],), ([0., 0., 0.], -0.1), ([math.nan]*3,)):
            with self.assertRaises(ValueError):
                pg.evaluate(*args)
        with self.assertRaises(ValueError):
            pg.finite_difference([0., 0., 0.], h=0.)


class ReinforceTests(unittest.TestCase):
    def test_expected_sample_gradient(self):
        theta = [0.2, -0.4, 0.7]
        for baseline in ([0., 0., 0.], [0.3, -2., 4.]):
            got = [0., 0., 0.]
            for weight, episode in episodes(theta):
                g, _ = rf.episode_gradient(theta, episode, baseline)
                got = [x+weight*y for x, y in zip(got, g)]
            close_vector(self, got, pg.finite_difference(theta))

    def test_episode_returns_and_input_immutability(self):
        theta, baseline = [0., 0., 0.], [0.2, 0.3, 0.4]
        before = (list(theta), list(baseline))
        g, returns = rf.episode_gradient(theta, [(0, 1, -0.1), (2, 1, 1.)], baseline)
        close_vector(self, returns, [0.8, 1.])
        close_vector(self, g, [0.3, 0., 0.27])
        self.assertEqual((theta, baseline), before)

    def test_exact_objective(self):
        for theta in ([0., 0., 0.], [0.2, -0.4, 0.7]):
            self.assertAlmostEqual(rf.expected_return(theta), pg.evaluate(theta)[0])

    def test_value_baseline_can_increase_variance(self):
        zero = rf.bernoulli_gradient_moments(0.8, 0.)
        value = rf.bernoulli_gradient_moments(0.8, 0.8)
        optimum = rf.bernoulli_gradient_moments(0.8, 0.2)
        for row in (zero, value, optimum):
            self.assertAlmostEqual(row['mean'], 4/25)
        self.assertAlmostEqual(zero['variance'], 4/625)
        self.assertAlmostEqual(value['variance'], 36/625)
        self.assertAlmostEqual(optimum['variance'], 0.)

    def test_reproducibility(self):
        self.assertEqual(rf.train(3, iterations=40), rf.train(3, iterations=40))

    def test_all_demo_seeds_and_both_baselines(self):
        for use in (False, True):
            for seed in range(8):
                row = rf.train(seed, use_baseline=use)
                with self.subTest(seed=seed, baseline=use):
                    self.assertGreater(row['return'], 0.7)
                    self.assertLessEqual(row['return'], 0.8)

    def test_zero_training(self):
        self.assertAlmostEqual(rf.train(iterations=0)['return'], 0.265)

    def test_invalid_settings(self):
        for kwargs in ({'batch_size': 0}, {'iterations': -1}, {'lr': math.nan}):
            with self.assertRaises(ValueError):
                rf.train(**kwargs)
        with self.assertRaises(ValueError):
            rf.bernoulli_gradient_moments(1., 0.)


class ActorCriticTests(unittest.TestCase):
    def test_termination_versus_time_limit(self):
        self.assertAlmostEqual(ac.td_error(2., 0.4, 10., True), 1.6)
        self.assertAlmostEqual(ac.td_error(2., 0.4, 10., False), 10.6)

    def test_exact_critic_expected_actor_gradient(self):
        theta = [0.2, -0.4, 0.7]
        p = [ac.sigmoid(x) for x in theta]
        values = [pg.evaluate(theta)[0], 0.4*(1-p[1]), p[2]]
        got = [0., 0., 0.]
        for weight, episode in episodes(theta):
            branch = episode[1][0]
            for t, (state, action, reward) in enumerate(episode):
                delta = reward+(0.9*values[branch] if t == 0 else 0.)-values[state]
                got[state] += weight*0.9**t*(action-p[state])*delta
        close_vector(self, got, pg.finite_difference(theta))

    def test_inexact_next_state_value_can_bias(self):
        theta = [0., 0., 0.]
        values = [0.265, 0.2, 1.5]  # right-state value error is +1.
        g0 = sum(w*(episode[0][1]-0.5)*ac.td_error(episode[0][2], values[0],
                     values[episode[1][0]], False) for w, episode in episodes(theta))
        self.assertAlmostEqual(g0-pg.evaluate(theta)[1][0], 0.225)

    def test_inexact_terminal_value_need_not_bias_gradient(self):
        p, incorrect_value = 0.8, 0.7
        g = (1-p)*(0-p)*ac.td_error(0., incorrect_value, 99., True)
        g += p*(1-p)*ac.td_error(1., incorrect_value, 99., True)
        self.assertAlmostEqual(g, p*(1-p))

    def test_first_episode_hand_calculation(self):
        row = ac.train(seed=0, episodes=1)
        close_vector(self, row['logits'], [0., -0.0144, 0.])
        close_vector(self, row['critic'], [0., 0.06, 0.])

    def test_collect_does_not_update_tables(self):
        theta, values = [0., 0., 0.], [0.1, 0.2, 0.3]
        ac.collect(theta, values, random.Random(4))
        self.assertEqual(theta, [0., 0., 0.])
        self.assertEqual(values, [0.1, 0.2, 0.3])

    def test_all_demo_seeds(self):
        for seed in range(8):
            row = ac.train(seed)
            self.assertGreater(row['return'], 0.7)
            self.assertLessEqual(row['return'], 0.8)
            self.assertTrue(math.isfinite(row['critic_max_error']))

    def test_invalid_settings(self):
        with self.assertRaises(ValueError):
            ac.td_error(0., 0., 0., False, gamma=1.1)
        with self.assertRaises(ValueError):
            ac.train(actor_lr=0.)


class AdvantageTests(unittest.TestCase):
    def test_exact_fraction_oracle(self):
        row = ga.gae([1., 2., 3.], [.2, .4, .6], [.4, .6, .8], [False]*3, [False, False, True])
        close_vector(self, row['deltas'], [29/25, 107/50, 78/25])
        close_vector(self, row['advantages'], [67472/15625, 5483/1250, 78/25])

    def test_lambda_one_telescopes_with_bootstrap(self):
        row = ga.gae([1., 2., 3.], [.2, .4, .6], [.4, .6, .8], [False]*3, [False]*3, lam=1.)
        close_vector(self, row['advantages'],
                     [1+0.9*2+0.9**2*3+0.9**3*.8-.2, 2+.9*3+.9**2*.8-.4, 3+.9*.8-.6])
        self.assertAlmostEqual(row['advantages'][0], 14033/2500)

    def test_zero_lambda_equals_td(self):
        row = ga.gae([1., 2.], [.2, .4], [.4, .8], [False]*2, [False]*2, lam=0.)
        self.assertEqual(row['advantages'], row['deltas'])

    def test_gamma_zero(self):
        row = ga.gae([1., 2.], [.2, .4], [10., 20.], [False]*2, [False]*2, gamma=0.)
        close_vector(self, row['advantages'], [.8, 1.6])

    def test_terminal_and_truncation(self):
        terminal = ga.gae([2.], [.4], [10.], [True], [False])
        truncated = ga.gae([2.], [.4], [10.], [False], [True])
        self.assertAlmostEqual(terminal['advantages'][0], 1.6)
        self.assertAlmostEqual(truncated['advantages'][0], 10.6)
        self.assertAlmostEqual(terminal['value_targets'][0], 2.)

    def test_truncation_stops_cross_episode_trace(self):
        row = ga.gae([1., 100.], [0., 0.], [2., 0.], [False, True], [True, False])
        close_vector(self, row['advantages'], [2.8, 100.])

    def test_true_termination_wins_when_both_flags(self):
        self.assertEqual(ga.gae([2.], [.4], [10.], [True], [True]),
                         ga.gae([2.], [.4], [10.], [True], [False]))

    def test_explicit_forward_sum_oracle(self):
        rng = random.Random(9)
        for _ in range(20):
            n = 7
            r, v, nv = [[rng.uniform(-2, 2) for _ in range(n)] for _ in range(3)]
            ends = [rng.random() < .2 for _ in range(n)]
            cuts = [rng.random() < .2 for _ in range(n)]
            row = ga.gae(r, v, nv, ends, cuts, gamma=.83, lam=.67)
            want = []
            for t in range(n):
                result = 0.
                for k in range(t, n):
                    result += (.83*.67)**(k-t)*(r[k]+(0. if ends[k] else .83*nv[k])-v[k])
                    if ends[k] or cuts[k]:
                        break
                want.append(result)
            close_vector(self, row['advantages'], want)

    def test_empty_and_invalid_arrays(self):
        self.assertEqual(ga.gae([], [], [], [], [])['advantages'], [])
        for args in (([1.], [], [], [], []), ([math.nan], [0.], [0.], [False], [False]),
                     ([1.], [0.], [0.], [0], [False])):
            with self.assertRaises(ValueError):
                ga.gae(*args)
        with self.assertRaises(ValueError):
            ga.gae([], [], [], [], [], lam=-1.)


class TrustRegionTests(unittest.TestCase):
    def test_surrogate_gradient_finite_difference(self):
        theta = [.2, -.4]
        rows, h = tr.batch(theta), 1e-5
        want = []
        for j in range(2):
            a, b = list(theta), list(theta)
            a[j] += h
            b[j] -= h
            want.append((tr.surrogate(a, rows)-tr.surrogate(b, rows))/(2*h))
        close_vector(self, tr.gradient(rows), want)

    def test_fisher_is_kl_hessian(self):
        theta, vec, h = [.2, -.4], [.7, -.3], 1e-4
        rows = tr.batch(theta)
        plus = [x+h*v for x, v in zip(theta, vec)]
        minus = [x-h*v for x, v in zip(theta, vec)]
        curvature = (tr.mean_kl(plus, rows)+tr.mean_kl(minus, rows))/h**2
        self.assertAlmostEqual(curvature, tr.dot(vec, tr.fisher_product(vec, rows, 0.)), places=7)

    def test_cg_known_system(self):
        product = lambda x: [4*x[0]+x[1], x[0]+3*x[1]]
        close_vector(self, tr.conjugate_gradient(product, [1., 2.]), [1/11, 7/11])

    def test_cg_zero_residual(self):
        self.assertEqual(tr.conjugate_gradient(lambda x: x, [0., 0.]), [0., 0.])

    def test_cg_nonpositive_curvature(self):
        for product in (lambda x: [-v for v in x], lambda x: [0.]*len(x)):
            with self.assertRaises(ValueError):
                tr.conjugate_gradient(product, [1., 2.])

    def test_backtracking_reject_restores_original(self):
        old = [.2, -.4]
        new, info = tr.trust_step(old, tr.batch(old), backtracks=0)
        self.assertEqual(new, old)
        self.assertIsNot(new, old)
        self.assertFalse(info['accepted'])
        self.assertEqual(info['reason'], 'line_search_failed')

    def test_actual_full_step_rejected_then_half_step_accepted(self):
        old = [-5.718394353194116, -7.826232910558913]
        limit = 0.013312618180956411
        new, info = tr.trust_step(old, tr.batch(old), limit=limit, damping=0.)
        self.assertTrue(info['accepted'])
        self.assertEqual(info['fraction'], .5)
        self.assertLessEqual(tr.mean_kl(new, tr.batch(old)), limit)
        full = [2*n-o for n, o in zip(new, old)]
        self.assertGreater(tr.mean_kl(full, tr.batch(old)), limit)

    def test_rejected_trial_restores_without_mutating_old(self):
        old = [-5.718394353194116, -7.826232910558913]
        before = list(old)
        new, info = tr.trust_step(old, tr.batch(old), limit=.013312618180956411,
                                  damping=0., backtracks=1)
        self.assertFalse(info['accepted'])
        self.assertEqual(new, before)
        self.assertEqual(old, before)

    def test_zero_advantage_is_noop(self):
        theta = [0., 0.]
        rows = tuple((x, w, old, 0., 0.) for x, w, old, _, _ in tr.batch(theta))
        new, info = tr.trust_step(theta, rows)
        self.assertEqual(new, theta)
        self.assertEqual(info['reason'], 'zero_gradient')

    def test_actual_kl_and_gain_on_all_demo_steps(self):
        theta = [0., 0.]
        for _ in range(12):
            old_return, rows = tr.expected_return(theta), tr.batch(theta)
            new, info = tr.trust_step(theta, rows)
            self.assertTrue(info['accepted'])
            self.assertLessEqual(tr.mean_kl(new, rows), .01)
            self.assertGreater(tr.expected_return(new), old_return)
            self.assertAlmostEqual(info['gain'], tr.expected_return(new)-old_return)
            theta = new
        self.assertGreater(tr.expected_return(theta), .98)

    def test_direction_and_local_curvature(self):
        old, h = math.log(4.), 1e-4
        self.assertNotAlmostEqual(tr.old_new_kl(old, 0.), tr.old_new_kl(0., old))
        for f in (lambda x: tr.old_new_kl(old, x), lambda x: tr.old_new_kl(x, old)):
            self.assertAlmostEqual((f(old+h)+f(old-h))/h**2, .16, places=7)

    def test_mean_kl_does_not_bound_each_state(self):
        rare = tr.old_new_kl(0., math.log(99.))
        self.assertLess(.001*rare, .01)
        self.assertGreater(rare, .01)

    def test_input_guards(self):
        with self.assertRaises(ValueError):
            tr.trust_step([0., 0.], tr.batch([1., 0.]))
        with self.assertRaises(ValueError):
            tr.fisher_product([1., 1.], tr.batch([0., 0.]), damping=-1.)


class PPOTests(unittest.TestCase):
    def test_sign_cases(self):
        for a, expected in ((2., [1.4, 2., 2.4]), (-2., [-1.6, -2., -2.6]), (0., [0., 0., 0.])):
            close_vector(self, [pp.clipped_term(r, a) for r in (.7, 1., 1.3)], expected)

    def test_lower_bound_is_on_unclipped_surrogate(self):
        for r in (0., .7, 1., 1.3, 100.):
            for a in (-3., 0., 2.):
                self.assertLessEqual(pp.clipped_term(r, a), r*a+1e-12)

    def test_gradient_finite_difference_in_all_regions(self):
        old, h = -.2, 1e-6
        for theta in (-2., -.2, .7, 2.):
            for action in (0, 1):
                for advantage in (-2., 0., 3.):
                    rows = ((action, pp.log_probability(old, action), advantage),)
                    numeric = (pp.objective_gradient(theta+h, rows)[0]-pp.objective_gradient(theta-h, rows)[0])/(2*h)
                    self.assertAlmostEqual(pp.objective_gradient(theta, rows)[1], numeric, places=7)

    def test_good_direction_flat_bad_direction_still_penalized(self):
        rows_good = ((1, -math.log(2), 1.),)
        rows_bad = ((1, -math.log(2), -1.),)
        self.assertEqual(pp.objective_gradient(2., rows_good)[1], 0.)
        self.assertLess(pp.objective_gradient(2., rows_bad)[1], 0.)

    def test_old_data_is_immutable(self):
        rows = pp.collect(.2, random.Random(3))
        before = tuple(rows)
        pp.update(.2, rows)
        self.assertEqual(rows, before)
        for action, logp, advantage in rows:
            self.assertAlmostEqual(logp, pp.log_probability(.2, action))
            self.assertAlmostEqual(advantage, action-pp.sigmoid(.2))

    def test_old_policy_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            pp.update(1., pp.collect(0., random.Random(2)))

    def test_one_large_step_overshoots_and_is_not_rolled_back(self):
        theta, info = pp.update(0., ((1, -math.log(2.), 1.),), lr=10.)
        self.assertEqual(info['steps'], 1)
        self.assertAlmostEqual(theta, 5.)
        self.assertGreater(info['max_ratio'], 1.2)
        self.assertGreater(info['kl'], .02)

    def test_exact_kl_can_differ_from_negative_sample_estimate(self):
        old, new = 0., 1.
        approximate = pp.log_probability(old, 1)-pp.log_probability(new, 1)
        self.assertLess(approximate, 0.)
        self.assertGreater(pp.old_new_kl(old, new), 0.)

    def test_log_probability_extremes(self):
        for theta in (-1000., 0., 1000.):
            logs = [pp.log_probability(theta, action) for action in (0, 1)]
            self.assertTrue(all(math.isfinite(x) for x in logs))
            self.assertAlmostEqual(sum(math.exp(x) for x in logs), 1.)

    def test_all_demo_seeds(self):
        for seed in range(8):
            row = pp.train(seed)
            self.assertGreater(row['return'], .9)
            self.assertLess(row['return'], 1.)

    def test_zero_epochs_and_zero_cycles(self):
        theta, info = pp.update(.2, pp.collect(.2, random.Random(2)), epochs=0)
        self.assertEqual(theta, .2)
        self.assertEqual(info['steps'], 0)
        self.assertEqual(info['kl'], 0.)
        self.assertEqual(pp.train(cycles=0)['return'], .5)

    def test_input_guards(self):
        for args in ((-1., 1.), (1., math.nan), (1., 1., 0.)):
            with self.assertRaises(ValueError):
                pp.clipped_term(*args)
        with self.assertRaises(ValueError):
            pp.objective_gradient(0., [])


if __name__ == '__main__':
    unittest.main()
