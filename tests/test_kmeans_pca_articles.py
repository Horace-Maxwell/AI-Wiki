"""Exact partition oracles and independent spectral checks for clustering/PCA examples."""
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
import itertools
import math
from pathlib import Path
import random
import re
import unittest
from test_sample_articles import example


def pairwise_cluster_cost(points, labels):
    """SSE from pairwise distances, without computing the article's centroids."""
    result = F(0)
    for label in set(labels):
        group = [p for p, c in zip(points, labels) if c == label]
        result += sum((sum((F(a)-F(b))**2 for a, b in zip(p, q))
                       for p, q in itertools.combinations(group, 2)), start=F(0))/len(group)
    return result


def binary_partition_costs(points):
    return [pairwise_cluster_cost(points, (0,)+tail)
            for tail in itertools.product((0, 1), repeat=len(points)-1) if any(tail)]


def rational_covariance(points):
    n = len(points)
    mean = [sum(F(p[j]) for p in points)/n for j in (0, 1)]
    z = [[F(p[j])-mean[j] for j in (0, 1)] for p in points]
    c = [[sum(p[i]*p[j] for p in z)/n for j in (0, 1)] for i in (0, 1)]
    return mean, c


class ClusteringProjectionChecks(unittest.TestCase):
    def test_four_kiosks_against_all_seven_unordered_partitions(self):
        lloyd = example('kmeans')['lloyd']
        points = [(-2, -1), (-2, 1), (2, -1), (2, 1)]
        self.assertEqual(Counter(binary_partition_costs(points)),
                         Counter({F(4): 1, F(16): 1, F(20): 1, F(40, 3): 4}))
        horizontal = lloyd(points, [points[0], points[1]])
        vertical = lloyd(points, [points[0], points[2]])
        self.assertEqual(horizontal['trace'], (32, 16, 16))
        self.assertEqual(vertical['trace'], (8, 4, 4))
        self.assertEqual(horizontal['centers'], ((0, -1), (0, 1)))
        self.assertEqual(vertical['centers'], ((-2, 0), (2, 0)))
        self.assertGreater(horizontal['sse'], min(binary_partition_costs(points)))

    def test_random_rational_runs_against_partition_oracles_and_fixed_point_conditions(self):
        lloyd = example('kmeans')['lloyd']
        rng = random.Random(260905)
        for _ in range(60):
            points = [(F(rng.randrange(-8, 9), 3), F(rng.randrange(-8, 9), 2))
                      for _ in range(6)]
            result = lloyd(points, [points[0], points[-1]])
            labels, centers = result['labels'], result['centers']
            self.assertEqual(result['sse'], pairwise_cluster_cost(points, labels))
            self.assertGreaterEqual(result['sse'], min(binary_partition_costs(points)))
            self.assertTrue(all(a >= b for a, b in zip(result['trace'], result['trace'][1:])))
            for j, center in enumerate(centers):
                members = [p for p, label in zip(points, labels) if label == j]
                if members:
                    for axis in (0, 1):
                        self.assertEqual(center[axis], sum(p[axis] for p in members)/len(members))
            for point, label in zip(points, labels):
                distances = [sum((x-y)**2 for x, y in zip(point, center)) for center in centers]
                self.assertEqual(label, min(range(2), key=distances.__getitem__))

    def test_exact_rigid_motion_and_uniform_scale_equivariance(self):
        lloyd = example('kmeans')['lloyd']
        points = [(0, 0), (1, 2), (-2, 3), (8, 1), (9, -1)]
        initial = [(0, 0), (8, 1)]
        base = lloyd(points, initial)
        for scale in (F(1), F(3), F(1, 7)):
            def move(p):
                x, y = p
                return (scale*(F(3, 5)*x-F(4, 5)*y)+F(2, 3),
                        scale*(F(4, 5)*x+F(3, 5)*y)-F(7, 3))
            result = lloyd([move(p) for p in points], [move(p) for p in initial])
            self.assertEqual(result['labels'], base['labels'])
            self.assertEqual(result['centers'], tuple(move(p) for p in base['centers']))
            self.assertEqual(result['trace'], tuple(scale*scale*v for v in base['trace']))

    def test_ties_empty_clusters_extreme_k_and_iteration_limit(self):
        lloyd = example('kmeans')['lloyd']
        points = [(-2, -1), (-2, 1), (2, -1), (2, 1)]
        same = lloyd([(3, 3)]*4, [(3, 3), (3, 3)])
        self.assertEqual(same['labels'], (0, 0, 0, 0))
        self.assertEqual(same['sse'], 0)
        duplicate = lloyd(points, [points[0], points[0]])
        self.assertEqual(duplicate['sse'], 4)
        with self.assertRaises(RuntimeError):
            lloyd(points, [points[0], points[0]], max_steps=1)
        one = lloyd(points, [(200, 200)])
        self.assertEqual(one['centers'], ((0, 0),))
        self.assertEqual(one['sse'], 20)
        self.assertEqual(lloyd(points, points)['sse'], 0)
        one_dim = lloyd([(0,), (2,), (8,), (10,)], [(0,), (10,)])
        self.assertEqual(one_dim['centers'], ((1,), (9,)))
        self.assertEqual(one_dim['sse'], 4)
        for data, centers in [([], [(0,)]), ([()], [()]), ([(1,), (1, 2)], [(0,)]),
                              ([(1,)], [(0, 0)]), ([(1,)], [(0,), (2,)]),
                              ([(.1,)], [(0,)]), ([(True,)], [(0,)])]:
            with self.assertRaises(ValueError):
                lloyd(data, centers)
        for limit in (0, -1, True, .5):
            with self.assertRaises(ValueError):
                lloyd([(0,)], [(0,)], limit)

    def test_centroid_improvement_identity_for_arbitrary_old_centers(self):
        lloyd = example('kmeans')['lloyd']
        points = [(F(2, 3), 1), (4, -2), (-1, 5)]
        mean = tuple(sum(F(p[j]) for p in points)/3 for j in (0, 1))
        for initial in [(0, 0), (10, -4), (F(1, 2), F(-1, 3))]:
            result = lloyd(points, [initial])
            improvement = 3*sum((a-b)**2 for a, b in zip(mean, initial))
            self.assertEqual(result['trace'][0]-result['sse'], improvement)
            self.assertEqual(result['sse'], pairwise_cluster_cost(points, (0, 0, 0)))

    def test_pca_sensor_example_covariance_projector_and_singular_value_identity(self):
        ns = example('pca')
        points = [(13, 21), (11, 23), (9, 17), (7, 19)]
        model = ns['fit_pca2'](points)
        mean, covariance = rational_covariance(points)
        self.assertEqual(mean, [10, 20])
        self.assertEqual(covariance, [[5, 3], [3, 5]])
        self.assertEqual(model['covariance'], ((5., 3.), (3., 5.)))
        u, v = model['axes']
        for direction in (u, v):
            self.assertAlmostEqual(sum(t*t for t in direction), 1., places=14)
        self.assertAlmostEqual(sum(a*b for a, b in zip(u, v)), 0., places=14)
        for i, j in itertools.product((0, 1), repeat=2):
            self.assertAlmostEqual(u[i]*u[j], .5, places=14)
        reconstruction = ns['inverse2'](model, ns['transform2'](model, points))
        target = [(12, 22), (12, 22), (8, 18), (8, 18)]
        for actual, expected in zip(reconstruction, target):
            for a, b in zip(actual, expected):
                self.assertAlmostEqual(a, b, places=14)
        sse = sum((a-b)**2 for p, q in zip(points, reconstruction) for a, b in zip(p, q))
        self.assertAlmostEqual(sse, 8., places=13)
        self.assertAlmostEqual(sse, math.sqrt(8)**2, places=13)
        self.assertAlmostEqual(model['variances'][0], 8., places=14)
        self.assertAlmostEqual(model['variances'][1], 2., places=14)
        self.assertAlmostEqual(model['ratios'][0], .8, places=14)

    def test_pca_random_cases_against_decimal_eigenvalues_and_angle_grid(self):
        ns = example('pca')
        rng = random.Random(7019)
        for _ in range(24):
            points = [(rng.randrange(-12, 13), rng.randrange(-12, 13)) for _ in range(7)]
            model = ns['fit_pca2'](points)
            mean, covariance = rational_covariance(points)
            with localcontext() as context:
                context.prec = 75
                def decimal(value):
                    return Decimal(value.numerator)/Decimal(value.denominator)
                a, b, c = decimal(covariance[0][0]), decimal(covariance[0][1]), decimal(covariance[1][1])
                discriminant = ((a-c)**2+4*b*b).sqrt()
                expected = [float((a+c+discriminant)/2), float((a+c-discriminant)/2)]
            for actual, target in zip(model['variances'], expected):
                self.assertAlmostEqual(actual, target, delta=4e-14)
            reconstruction = ns['inverse2'](model, ns['transform2'](model, points))
            sse = sum((a-b)**2 for p, q in zip(points, reconstruction) for a, b in zip(p, q))
            self.assertAlmostEqual(sse, 7*expected[1], delta=3e-13)
            # Independent directions provide upper bounds on the optimal residual.
            z = [(float(p[0]-mean[0]), float(p[1]-mean[1])) for p in points]
            for i in range(721):
                t = math.pi*i/720
                trial_sse = sum((-math.sin(t)*x+math.cos(t)*y)**2 for x, y in z)
                self.assertLessEqual(sse, trial_sse+3e-13)
            for axis, variance in zip(model['axes'], model['variances']):
                for i in (0, 1):
                    product = sum(float(covariance[i][j])*axis[j] for j in (0, 1))
                    self.assertAlmostEqual(product, variance*axis[i], delta=4e-14)

    def test_sign_rotation_degeneracy_rank_one_and_constant_data(self):
        ns = example('pca')
        isotropic = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        model = ns['fit_pca2'](isotropic)
        for angle in (0., .29, 1., math.pi/4):
            u = (math.cos(angle), math.sin(angle))
            rotated = dict(model, axes=(u, (-u[1], u[0])))
            rebuilt = ns['inverse2'](rotated, ns['transform2'](rotated, isotropic))
            self.assertAlmostEqual(sum((a-b)**2 for p, q in zip(isotropic, rebuilt)
                                       for a, b in zip(p, q)), 2., places=14)
        points = [(13, 21), (11, 23), (9, 17), (7, 19)]
        model = ns['fit_pca2'](points)
        flipped = dict(model, axes=tuple(tuple(-v for v in axis) for axis in model['axes']))
        self.assertEqual(ns['inverse2'](model, ns['transform2'](model, points)),
                         ns['inverse2'](flipped, ns['transform2'](flipped, points)))
        rank_one = [(2, 4), (3, 6), (-1, -2)]
        model = ns['fit_pca2'](rank_one)
        self.assertAlmostEqual(model['variances'][1], 0., delta=1e-28)
        rebuilt = ns['inverse2'](model, ns['transform2'](model, rank_one))
        self.assertLess(sum((a-b)**2 for p, q in zip(rank_one, rebuilt) for a, b in zip(p, q)), 1e-27)
        constant = ns['fit_pca2']([(3, 4)]*5)
        self.assertEqual(constant['variances'], (0., 0.))
        self.assertIsNone(constant['ratios'])
        for n in (3, 7, 49):
            constant = ns['fit_pca2']([(.1, 9.7)]*n)
            self.assertEqual(constant['mean'], (.1, 9.7))
            self.assertIsNone(constant['ratios'])

    def test_training_mean_translation_row_permutation_and_two_component_roundtrip(self):
        ns = example('pca')
        points = [(13, 21), (11, 23), (9, 17), (7, 19)]
        model = ns['fit_pca2'](points)
        moved = [(x+30, y-9) for x, y in reversed(points)]
        translated = ns['fit_pca2'](moved)
        self.assertEqual(translated['covariance'], model['covariance'])
        self.assertEqual(translated['mean'], (40., 11.))
        self.assertEqual(translated['axes'], model['axes'])
        before = repr(model)
        test_points = [(14, 24), (100, -50)]
        heldout_scores = ns['transform2'](model, test_points)
        self.assertAlmostEqual(heldout_scores[0][0], 4*math.sqrt(2), places=14)
        self.assertEqual(repr(model), before)
        self.assertNotEqual(ns['fit_pca2'](points+test_points)['mean'], model['mean'])
        all_scores = ns['transform2'](model, test_points, components=2)
        rebuilt = ns['inverse2'](model, all_scores)
        for p, q in zip(test_points, rebuilt):
            for a, b in zip(p, q):
                self.assertAlmostEqual(a, b, places=12)
        self.assertEqual(ns['transform2'](model, []), [])
        self.assertEqual(ns['inverse2'](model, []), [])

    def test_feature_units_and_predictive_counterexample(self):
        ns = example('pca')
        points = list(itertools.product((-10, 10), (-1, 1)))
        model = ns['fit_pca2'](points)
        self.assertEqual(model['axes'][0], (1., 0.))
        self.assertAlmostEqual(model['ratios'][0], 100/101, places=14)
        grouped = {}
        for p, score in zip(points, ns['transform2'](model, points)):
            grouped.setdefault(score, []).append(int(p[1] > 0))
        self.assertTrue(all(sorted(labels) == [0, 1] for labels in grouped.values()))
        # Changing only the second feature's unit makes it the leading component.
        scaled = ns['fit_pca2']([(x, 100*y) for x, y in points])
        self.assertAlmostEqual(abs(scaled['axes'][0][1]), 1., places=14)
        standardized = ns['fit_pca2']([(x/10, y) for x, y in points])
        self.assertEqual(standardized['variances'], (1., 1.))

    def test_pca_input_contracts(self):
        ns = example('pca')
        for data in ([], [(1, 2)], [(1, 2, 3), (2, 3, 4)], [(1,), (2,)],
                     [(math.nan, 0), (1, 2)], [(math.inf, 0), (1, 2)],
                     [(1e101, 0), (1, 2)], [('bad', 0), (1, 2)]):
            with self.assertRaises(ValueError):
                ns['fit_pca2'](data)
        model = ns['fit_pca2']([(1, 2), (3, 4)])
        for count in (0, 3, True, 1.5):
            with self.assertRaises(ValueError):
                ns['transform2'](model, [(0, 0)], count)
        for scores in ([()], [(1, 2, 3)], [(math.nan,)], [(math.inf,)], [(1e102,)]):
            with self.assertRaises(ValueError):
                ns['inverse2'](model, scores)

    def test_bilingual_code_display_equations_and_six_anchors(self):
        root = Path(__file__).resolve().parents[1]
        for topic in ('kmeans', 'pca'):
            bodies = [(root/f'src/content/articles/{locale}/{topic}.mdx').read_text()
                      for locale in ('en', 'zh')]
            self.assertEqual(re.findall(r'```python\n([\s\S]*?)```', bodies[0]),
                             re.findall(r'```python\n([\s\S]*?)```', bodies[1]))
            self.assertEqual(re.findall(r'^\$\$(.+)\$\$$', bodies[0], re.M),
                             re.findall(r'^\$\$(.+)\$\$$', bodies[1], re.M))
            for body in bodies:
                self.assertEqual(re.findall(r'<h2 id="([^"]+)"', body),
                                 ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])
            self.assertEqual(bodies[1].count('<strong>答案：</strong>'), 4)


if __name__ == '__main__':
    unittest.main()
