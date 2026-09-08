"""Independent numeric checks for the original pose teaching program."""
import itertools
import unittest
import numpy as np
from pathlib import Path
import json,re,types
ROOT=Path(__file__).resolve().parents[1]
DRAFT=ROOT/'editorial/pending-010/pose-estimation'
def article(locale):
    return (ROOT/'src/content/articles'/locale/'pose-estimation.mdx').read_text()
def block(text, language):
    return re.findall(r'```'+language+r'\n(.*?)\n```',text,re.S)
api={'__name__':'pose_article_example'}
exec(block(article('en'),'python')[0],api)
m=types.SimpleNamespace(**api)


def numerical(array, objective, step=1e-6):
    result = np.zeros_like(array)
    for index in np.ndindex(array.shape):
        old = array[index]
        array[index] = old + step
        plus = objective()
        array[index] = old - step
        minus = objective()
        array[index] = old
        result[index] = (plus-minus)/(2*step)
    return result


class PoseGeometryTests(unittest.TestCase):
    def test_gaussian_center_fractional_boundary_and_visibility(self):
        target, valid = m.gaussian_targets([[0, 0], [.5, .5], [1, 1]], [2, 1, 0], (3, 4))
        np.testing.assert_array_equal(valid, [True, True, False])
        self.assertEqual(target[0, 0, 0], 1)
        self.assertAlmostEqual(target[0, 0, 1], np.exp(-.5))
        self.assertAlmostEqual(target[1, 0, 0], np.exp(-.25))
        self.assertEqual(target[1, 0, 0], target[1, 1, 1])
        self.assertEqual(target[2].sum(), 0)
        self.assertGreater(target[0, 2, 3], 0)  # untruncated, not a 3-sigma window

    def test_loss_visibility_and_exact_reduction(self):
        p = np.array([[[1., 3.]], [[2., 4.]], [[999., 999.]]])
        loss, grad = m.heatmap_loss(p, np.zeros_like(p), [1, 2, 0])
        self.assertEqual(loss, 7.5)
        np.testing.assert_array_equal(grad, [[[.5, 1.5]], [[1, 2]], [[0, 0]]])
        loss, grad = m.heatmap_loss(p, np.zeros_like(p), [0, 0, 0])
        self.assertEqual(loss, 0)
        np.testing.assert_array_equal(grad, np.zeros_like(p))

    def test_loss_gradient_every_coordinate(self):
        rng = np.random.default_rng(19)
        p, target = rng.normal(size=(2, 3, 4)), rng.normal(size=(2, 3, 4))
        derivative = m.heatmap_loss(p, target, [1, 0])[1]
        np.testing.assert_allclose(derivative, numerical(p, lambda: m.heatmap_loss(p, target, [1, 0])[0]), atol=2e-9)

    def test_argmax_order_tie_and_nonpositive_contract(self):
        z = np.full((2, 3, 4), -2.)
        z[0, 1, 2] = z[0, 2, 0] = -1
        xy, scores = m.argmax_xy(z)
        np.testing.assert_array_equal(xy, [[2, 1], [0, 0]])
        np.testing.assert_array_equal(scores, [-1, -2])

    def test_integral_gradient_every_logit_and_shift(self):
        z = np.random.default_rng(8).normal(size=(2, 3, 4))
        g = np.array([[.7, -.3], [-.2, 1.1]])
        for temperature in [.3, 1., 2.5]:
            xy, probability = m.integral_xy(z, temperature)
            derivative = m.integral_backward(g, probability, temperature)
            numeric = numerical(z, lambda: float((m.integral_xy(z, temperature)[0]*g).sum()))
            np.testing.assert_allclose(derivative, numeric, atol=1e-9, rtol=1e-6)
            np.testing.assert_allclose(derivative.sum(axis=(1, 2)), 0, atol=1e-14)
            np.testing.assert_allclose(m.integral_xy(z+500, temperature)[0], xy, atol=1e-12)

    def test_integral_uniform_and_two_peak_counterexample(self):
        xy, p = m.integral_xy(np.zeros((1, 3, 5)))
        np.testing.assert_allclose(xy, [[2, 1]])
        np.testing.assert_allclose(p, 1/15)
        z = np.full((1, 5, 7), -1000.)
        z[0, 2, [1, 5]] = 0
        xy, p = m.integral_xy(z)
        np.testing.assert_allclose(xy, [[3, 2]])
        self.assertEqual(p[0, 2, 3], 0)

    def test_affine_roundtrip_and_flip_identity_swap(self):
        points = np.array([[1., 2.], [4., 6.], [3., 1.]])
        matrix = np.array([[2., .5, 10.], [0., 3., -4.], [0., 0., 1.]])
        transformed = m.affine_points(points, matrix[:2])
        np.testing.assert_allclose(transformed[0], [13, 2])
        np.testing.assert_allclose(m.affine_points(transformed, np.linalg.inv(matrix)[:2]), points)
        flipped = m.flip_pose(points, 10, [1, 0, 2])
        np.testing.assert_array_equal(flipped, [[5, 6], [8, 2], [6, 1]])
        np.testing.assert_array_equal(m.flip_pose(flipped, 10, [1, 0, 2]), points)
        np.testing.assert_array_equal(points[0], [1, 2])  # input not mutated

    def test_paf_rectangular_strip_and_empty(self):
        field = m.paf_target([[1, 2]], [[4, 2]], (5, 6), radius=1.)
        expected = np.zeros_like(field)
        expected[1:4, 1:5, 0] = 1
        np.testing.assert_array_equal(field, expected)
        np.testing.assert_array_equal(m.paf_target(np.empty((0, 2)), np.empty((0, 2)), (2, 3)), np.zeros((2, 3, 2)))

    def test_paf_overlaps_average_and_opposite_cancel(self):
        field = m.paf_target([[1, 2], [4, 2]], [[4, 2], [1, 2]], (5, 6))
        np.testing.assert_array_equal(field, np.zeros_like(field))
        same = m.paf_target([[1, 2], [1, 2]], [[4, 2], [4, 2]], (5, 6))
        self.assertEqual(same[2, 2, 0], 1)

    def test_paf_integral_direction_and_bilinear(self):
        field = np.zeros((5, 6, 2)); field[..., 0] = 1
        self.assertAlmostEqual(m.paf_score(field, [0, 2], [5, 2]), 1)
        self.assertAlmostEqual(m.paf_score(field, [5, 2], [0, 2]), -1)
        self.assertAlmostEqual(m.paf_score(field, [2, 0], [2, 4]), 0)
        # A linear x field has midpoint quadrature exact at all sample counts.
        field[..., 0] = np.arange(6)[None, :]
        for samples in [1, 2, 17]:
            self.assertAlmostEqual(m.paf_score(field, [.2, 1.3], [4.6, 1.3], samples), 2.4)

    def test_matching_global_counterexample_and_empty(self):
        total, pairs = m.best_pairs([[.9, .8], [.8, 0]])
        self.assertAlmostEqual(total, 1.6)
        self.assertEqual(pairs, ((0, 1), (1, 0)))
        self.assertEqual(m.best_pairs(np.empty((0, 3))), (0., ()))
        self.assertEqual(m.best_pairs(np.empty((3, 0))), (0., ()))
        self.assertEqual(m.best_pairs([[1.]], threshold=1.), (0., ()))
        self.assertEqual(m.best_pairs([[-1.]], threshold=-2.), (0., ()))
        self.assertEqual(m.best_pairs([[1.], [1.]]), (1., ((1, 0),)))

    def test_matching_against_exhaustive_rectangular_assignments(self):
        rng = np.random.default_rng(47)
        for rows, cols in [(2, 4), (4, 2), (3, 3)]:
            scores = rng.normal(size=(rows, cols))
            totals = [0.]
            for assignment in itertools.product(range(-1, cols), repeat=rows):
                selected = [c for c in assignment if c >= 0]
                if len(selected) != len(set(selected)):
                    continue
                if any(scores[r, c] <= .1 for r, c in enumerate(assignment) if c >= 0):
                    continue
                totals.append(sum(scores[r, c] for r, c in enumerate(assignment) if c >= 0))
            total, pairs = m.best_pairs(scores, .1)
            self.assertAlmostEqual(total, max(totals))
            self.assertEqual(len({c for _, c in pairs}), len(pairs))

    def test_oks_sigma_factor_visibility_and_scale(self):
        truth = np.zeros((3, 2)); prediction = np.array([[2., 2.], [0., 0.], [100., 100.]])
        score = m.oks(prediction, truth, [1, 2, 0], 100., [.1]*3)
        self.assertAlmostEqual(score, (np.exp(-1)+1)/2)
        self.assertAlmostEqual(m.oks(prediction*2, truth, [1, 2, 0], 400., [.1]*3), score)
        self.assertIsNone(m.oks(prediction, truth, [0, 0, 0], 100., [.1]*3))

    def test_projection_nonunique_depth_and_principal_point(self):
        points = np.array([[1., 2., 10.], [-2., 1., 5.]])
        expected = [[30, 100], [-20, 100]]
        np.testing.assert_allclose(m.project(points, [100, 200], [20, 60]), expected)
        np.testing.assert_allclose(m.project(points), m.project(points*7))

    def test_mpjpe_absolute_root_relative_units_and_visibility(self):
        truth = np.array([[0., 0., 0.], [1., 0., 0.], [0., 1., 0.]])
        prediction = truth + [3., 4., 0.]
        self.assertEqual(m.mpjpe(prediction, truth, [2, 1, 0]), 5)
        self.assertEqual(m.mpjpe(prediction, truth, [2, 1, 0], root=0), 0)
        self.assertEqual(m.mpjpe(prediction*1000, truth*1000, [2, 1, 0]), 5000)
        self.assertIsNone(m.mpjpe(prediction, truth, [0, 0, 0]))
        with self.assertRaises(ValueError):
            m.mpjpe(prediction, truth, [0, 1, 2], root=0)

    def test_cnn_all_parameters_and_all_inputs_finite_differences(self):
        rng = np.random.default_rng(22)
        image = rng.uniform(.1, .4, (3, 4, 3))
        p = [np.abs(v)*.2+.05 for v in m.parameters(2)]  # safely away from ReLU kink
        target, _ = m.gaussian_targets([[1, 1], [2, 1], [0, 2]], [2, 1, 2], (3, 4))
        pred, cache = m.forward(image, p)
        loss, gradient = m.heatmap_loss(pred, target, [2, 1, 2])
        derivatives, dx = m.backward(p, cache, gradient)
        objective = lambda: m.heatmap_loss(m.forward(image, p)[0], target, [2, 1, 2])[0]
        self.assertEqual(sum(v.size for v in p), 127)
        for value, derivative in zip(p, derivatives):
            np.testing.assert_allclose(derivative, numerical(value, objective), atol=2e-9, rtol=2e-6)
        np.testing.assert_allclose(dx, numerical(image, objective), atol=2e-9, rtol=2e-6)
        self.assertGreater(np.linalg.norm(dx), 0)

    def test_relu_dead_branch_has_zero_body_gradient(self):
        p = m.parameters(); p[0][:] = 0; p[1][:] = -1
        output, cache = m.forward(np.ones((2, 3, 3)), p)
        derivatives, dx = m.backward(p, cache, np.ones_like(output))
        for value in derivatives[:3] + [dx]:
            np.testing.assert_array_equal(value, np.zeros_like(value))
        np.testing.assert_array_equal(derivatives[3], [6, 6, 6])

    def test_demo_loss_step_and_oracle_association(self):
        result = m.demo()
        self.assertLess(result['lossAfterOneStep'], result['lossBefore'])
        self.assertEqual(result['parameters'], 127)
        self.assertEqual(result['targetArgmaxXY'], [[4, 5], [10, 6], [7, 12]])
        self.assertEqual(result['pafPairs'], [[0, 0], [1, 1]])
        self.assertGreater(result['pafScores'][0][0], result['pafScores'][0][1])
        self.assertEqual(result['twoPeakExpectationXY'], [[3., 2.]])
        self.assertAlmostEqual(result['onePersonOKS'], np.exp(-1))

    def test_invalid_inputs_rejected(self):
        calls = [
            lambda: m.gaussian_targets([[0, 0]], [True], (2, 2)),
            lambda: m.gaussian_targets([[0, 0]], [3], (2, 2)),
            lambda: m.gaussian_targets([[0, 0]], [2], (0, 2)),
            lambda: m.gaussian_targets([[0, 0]], [2], (2, 2), sigma=0),
            lambda: m.heatmap_loss(np.zeros((1, 2, 3)), np.zeros((1, 3, 2)), [2]),
            lambda: m.integral_xy(np.zeros((1, 2, 2)), temperature=0),
            lambda: m.integral_xy(np.full((1, 2, 2), np.nan)),
            lambda: m.integral_backward([[1, 1]], np.ones((1, 2, 2))),
            lambda: m.flip_pose([[0, 0], [1, 1]], 4, [0, 0]),
            lambda: m.paf_target([[1, 1]], [[1, 1]], (3, 3)),
            lambda: m.paf_score(np.zeros((3, 3, 2)), [-1, 0], [2, 2]),
            lambda: m.paf_score(np.zeros((3, 3, 2)), [1, 1], [1, 1]),
            lambda: m.best_pairs(np.zeros((2, 13))),
            lambda: m.oks([[0, 0]], [[0, 0]], [2], 0, [.1]),
            lambda: m.oks([[0, 0]], [[0, 0]], [2], 1, [0]),
            lambda: m.project([[1, 1, 0]]),
            lambda: m.project([[1, 1, -1]]),
        ]
        for call in calls:
            with self.subTest(call=call), self.assertRaises(ValueError):
                call()


class BilingualChecks(unittest.TestCase):
    def test_bilingual_contract_and_references(self):
        en, zh = article('en'), article('zh')
        for language in ['python', 'text']:
            self.assertEqual(len(block(en, language)), 1)
            self.assertEqual(block(en, language), block(zh, language))
        for pattern in [r'\$\$(.*?)\$\$', r'^\[([a-z-]+)\]: (https://\S+)$', r'\]\[([a-z-]+)\]']:
            self.assertEqual(re.findall(pattern, en, re.S | re.M), re.findall(pattern, zh, re.S | re.M))
        for text in [en, zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">', text), ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$', text, re.S)), 8)
            exercise = text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ', exercise, re.M)), 4)
            self.assertEqual(exercise.count('<strong>'), 4)
            definitions = dict(re.findall(r'^\[([a-z-]+)\]: (https://\S+)$', text, re.M))
            self.assertEqual(len(definitions), 20)
            self.assertTrue(set(re.findall(r'\]\[([a-z-]+)\]', text)) <= definitions.keys())
            self.assertNotIn('@@', text)

    def test_embedded_result_is_actual_program_output(self):
        recorded = json.loads(block(article('en'), 'text')[0])
        actual = api['demo']()
        self.assertEqual(recorded.keys(), actual.keys())
        for key in actual:
            if key == 'scope':
                self.assertEqual(recorded[key], actual[key])
            else:
                np.testing.assert_allclose(recorded[key], actual[key], rtol=1e-12, atol=1e-12)
        standalone = (ROOT/'editorial/pending-010/preflight-010m/pose_geometry.py').read_text().rstrip()
        self.assertEqual(block(article('en'), 'python')[0], standalone)

    def test_metadata_sources_and_topic_links(self):
        metadata = json.loads((DRAFT/'metadata.json').read_text())['pose-estimation']
        sources = {s['id']: s for s in metadata['sources']}
        self.assertEqual(len(sources), 20)
        catalogue = {line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        self.assertTrue(set(metadata['prerequisites']+metadata['related']) <= catalogue)
        self.assertEqual({c['source'] for c in metadata['sourceChecks']}, sources.keys())
        for locale in ['en', 'zh']:
            header = json.loads(article(locale).split('---', 2)[1])
            self.assertEqual(set(header['sources']), sources.keys())
            self.assertEqual(header['locale'], locale)
            self.assertIn(header['review'], ['written', 'checked'])
        self.assertEqual(metadata['quiz']['answer'], 0)

    def test_computed_figure_matches_original_operators(self):
        data=json.loads((ROOT/'public/examples/vision/pose-estimation/data.json').read_text())
        self.assertTrue(data['associationFieldIsOracle'])
        self.assertEqual(data['cnnParameters'],127)
        np.testing.assert_allclose(data['expectedXY'],[3,2])
        np.testing.assert_allclose(np.asarray(data['probabilities']).sum(),1)
        self.assertEqual(data['probabilities'][2][3],0)
        for key,value in m.demo().items():
            if key=='scope': self.assertEqual(data['result'][key],value)
            else: np.testing.assert_allclose(data['result'][key],value,rtol=1e-12,atol=1e-12)

if __name__ == '__main__':
    unittest.main()
