"""Independent arithmetic, adjoint and finite-difference checks for the draft."""
import unittest
import numpy as np
from pathlib import Path
import re, json, types

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'mask-rcnn.mdx').read_text()

api={'__name__':'article_example'}
exec(re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1],api)
m=types.SimpleNamespace(**api)


class MaskBranchChecks(unittest.TestCase):
    def test_affine_plane_offset(self):
        y, x = np.indices((5, 5))
        feature = (x+2*y)[:, :, None]
        for aligned, expected in [(False, [[4.5, 5.5], [6.5, 7.5]]),
                                  (True, [[3., 4.], [5., 6.]])]:
            out, _ = m.roi_align(feature, [[1, 1, 3, 3]], (2, 2), aligned=aligned)
            np.testing.assert_allclose(out[0, :, :, 0], expected)

    def test_native_boundary_and_legacy_size(self):
        x = np.full((2, 2, 1), 7.)
        out, cache = m.roi_align(x, [[1.9, 0, 2, 1]], (1, 1))
        self.assertEqual(float(out.sum()), 0.)
        np.testing.assert_array_equal(m.roi_backward(np.ones_like(out), cache), 0.)
        # Exactly -1 or H is still in the border interval; beyond it is zero.
        for y, expected in [(-1., 7.), (-1.00001, 0.), (2., 7.), (2.00001, 0.)]:
            value = sum(weight*x[yy, xx, 0] for yy, xx, weight in m.interpolation(2, 2, y, 0))
            self.assertAlmostEqual(value, expected)

    def test_adaptive_equals_explicit_counts(self):
        rng = np.random.default_rng(2)
        x = rng.normal(size=(8, 8, 2))
        # width 5 / output 2 -> ceil 2.5 = 3 samples along both axes.
        box = [[1., 1., 6., 6.]]
        a = m.roi_align(x, box, (2, 2), samples=-1)[0]
        b = m.roi_align(x, box, (2, 2), samples=3)[0]
        np.testing.assert_allclose(a, b)

    def test_scale_and_rectangular_output(self):
        y, x = np.indices((8, 9))
        f = np.stack([x, y], axis=-1)
        result = m.roi_align(f, [[2, 2, 14, 10]], (2, 3), scale=.5)[0]
        np.testing.assert_allclose(result[0, :, :, 0], [[2, 4, 6], [2, 4, 6]])
        np.testing.assert_allclose(result[0, :, :, 1], [[2, 2, 2], [4, 4, 4]])

    def test_roi_linear_operator_and_transpose(self):
        x = np.arange(16., dtype=float).reshape(4, 4, 1)/7
        box = [[-.2, .1, 2.7, 3.2]]
        result, cache = m.roi_align(x, box, (2, 2))
        # Explicit matrix assembled by probing each input basis vector.
        columns = []
        for i in range(x.size):
            basis = np.zeros_like(x)
            basis.flat[i] = 1
            columns.append(m.roi_align(basis, box, (2, 2))[0].ravel())
        matrix = np.stack(columns, axis=1)
        g = np.array([.2, -.1, .7, 1.1]).reshape(result.shape)
        np.testing.assert_allclose(result.ravel(), matrix@x.ravel())
        np.testing.assert_allclose(m.roi_backward(g, cache).ravel(), matrix.T@g.ravel())

    def test_overlapping_rois_accumulate(self):
        x = np.ones((4, 4, 1))
        box = [0., 0., 3., 3.]
        one, c1 = m.roi_align(x, [box], (2, 2))
        two, c2 = m.roi_align(x, [box, box], (2, 2))
        np.testing.assert_allclose(m.roi_backward(np.ones_like(two), c2),
                                   2*m.roi_backward(np.ones_like(one), c1))

    def test_selected_bce_no_class_competition(self):
        z = np.zeros((1, 2, 2, 3))
        y = np.array([[[1, 0], [0, 1]]])
        loss, grad = m.selected_bce(z, y, [1])
        self.assertAlmostEqual(loss, np.log(2))
        np.testing.assert_array_equal(grad[..., [0, 2]], 0)
        np.testing.assert_allclose(grad[..., 1], (.5-y)/4)
        z[..., 0], z[..., 2] = -1000, 1000
        self.assertEqual(m.selected_bce(z, y, [1])[0], loss)

    def test_bce_soft_target_finite_difference(self):
        z = np.array([[[[-.7, .2], [1.1, -2.]]]])
        target = np.array([[[.25, .8]]])
        loss, grad = m.selected_bce(z, target, [0])
        eps = 1e-5
        for index in np.ndindex(z.shape):
            old = z[index]
            z[index] = old+eps
            high = m.selected_bce(z, target, [0])[0]
            z[index] = old-eps
            low = m.selected_bce(z, target, [0])[0]
            z[index] = old
            self.assertAlmostEqual((high-low)/(2*eps), grad[index], places=9)
        self.assertGreater(loss, 0)

    def test_extreme_bce_is_finite(self):
        z = np.array([[[[-1000.], [1000.]]]])
        with np.errstate(over='raise', invalid='raise'):
            loss, g = m.selected_bce(z, np.array([[[1., 0.]]]), [0])
        self.assertEqual(loss, 1000.)
        np.testing.assert_array_equal(g.ravel(), [-.5, .5])

    def test_target_projection_is_soft_and_matched(self):
        masks = np.zeros((2, 4, 4), np.uint8)
        masks[1, 1, 1] = 1
        # One bilinear sample at (.5,.5) gives .25 from the foreground (1,1).
        target = m.project_targets(masks, [[0, 0, 1, 1]], [1], (1, 1))
        np.testing.assert_allclose(target, [[[.25]]])
        np.testing.assert_array_equal(m.project_targets(masks, [[0, 0, 1, 1]], [0], (1, 1)), 0.)

    def test_upconv_literal_phase(self):
        x = np.array([[[2.], [3.]]])
        k = np.arange(1., 5.).reshape(2, 2, 1, 1)
        out = m.upconv(x, k, np.zeros(1))
        np.testing.assert_allclose(out[:, :, 0], [[2, 4, 3, 6], [6, 8, 9, 12]])
        dx, (dk, db) = m.up_backward(x, k, np.ones_like(out))
        np.testing.assert_allclose(dx, 10.)
        np.testing.assert_allclose(dk, 5.)
        np.testing.assert_allclose(db, 8.)

    def test_every_head_parameter_and_feature_gradient(self):
        x = np.linspace(.1, 1., 25).reshape(5, 5, 1)
        p = m.parameters(channels=1, hidden=1, classes=2)
        # Strictly positive internal activations keep finite differences away
        # from ReLU kinks; different output channels avoid a symmetric example.
        for key, value in m.arrays(p).items():
            value[:] = np.linspace(.02, .08, value.size).reshape(value.shape)
        boxes = [[.3, .4, 3.3, 3.4], [1., 1., 4., 4.]]
        target = np.array([[[0., 1.], [.25, .75]], [[1., 0.], [.5, 1.]]])
        labels = np.array([0, 1])
        def objective():
            return m.selected_bce(m.mask_forward(x, boxes, p, (1, 1))[0], target, labels)[0]
        z, cache = m.mask_forward(x, boxes, p, (1, 1))
        _, dz = m.selected_bce(z, target, labels)
        dp, dx = m.mask_backward(p, cache, dz)
        eps = 1e-5
        for key, array in {**m.arrays(p), 'features': x}.items():
            expected = dx if key == 'features' else dp[key]
            for index in np.ndindex(array.shape):
                old = array[index]
                array[index] = old+eps
                high = objective()
                array[index] = old-eps
                low = objective()
                array[index] = old
                np.testing.assert_allclose((high-low)/(2*eps), expected[index], atol=2e-10, rtol=2e-5)

    def test_empty_positive_batch(self):
        p = m.parameters()
        x = np.ones((4, 4, 2))
        z, cache = m.mask_forward(x, np.empty((0, 4)), p)
        loss, dz = m.selected_bce(z, np.empty((0, 6, 6)), np.empty(0, int))
        self.assertEqual(loss, 0.)
        grads, dx = m.mask_backward(p, cache, dz)
        self.assertEqual(z.shape, (0, 6, 6, 2))
        for g in [*grads.values(), dx]:
            np.testing.assert_array_equal(g, 0.)

    def test_invalid_roi_inputs(self):
        x = np.ones((4, 4, 1))
        for boxes in ([[0, 0, 0, 1]], [[0, 0, 1, np.nan]], [], [[0, 0, 1]]):
            with self.assertRaises(ValueError):
                m.roi_align(x, boxes)
        for kwargs in ({'samples': 0}, {'samples': -2}, {'samples': 1.5},
                       {'size': (0, 2)}, {'scale': 0}, {'aligned': 1}):
            with self.assertRaises(ValueError):
                m.roi_align(x, [[0, 0, 1, 1]], **kwargs)

    def test_invalid_bce_and_targets(self):
        z = np.zeros((1, 2, 2, 2))
        y = np.zeros((1, 2, 2))
        for labels in ([2], [-1], [.5], []):
            with self.assertRaises(ValueError):
                m.selected_bce(z, y, labels)
        with self.assertRaises(ValueError):
            m.selected_bce(z, y+1.1, [0])
        with self.assertRaises(ValueError):
            m.project_targets(np.zeros((1, 4, 4)), [[0, 0, 1, 1]], [1])
        with self.assertRaises(ValueError):
            m.roi_backward(np.zeros((1,)), m.roi_align(np.ones((4, 4, 1)), [[0, 0, 1, 1]])[1])

    def test_default_architecture_and_actual_step(self):
        result = m.demo()
        self.assertEqual(result['parameters'], 176)
        self.assertEqual(result['logitShape'], [2, 6, 6, 2])
        self.assertLess(result['lossAfterOneStep'], result['lossBefore'])
        self.assertGreater(result['featureGradientNorm'], 0)
        self.assertEqual(result['nonzeroParameterGradientArrays'], 12)
        self.assertGreater(result['fractionalTargetPixels'], 0)

    def test_dead_relu_counterexample(self):
        result = m.demo(seed=7)
        self.assertEqual(result['featureGradientNorm'], 0.)
        self.assertEqual(result['nonzeroParameterGradientArrays'], 1)
        # A smaller loss alone does not prove that gradients reached the features.
        self.assertLess(result['lossAfterOneStep'], result['lossBefore'])


class BilingualChecks(unittest.TestCase):
    def test_equations_code_citations_exercises_and_figure(self):
        en,zh=(article_text(lang) for lang in ['en','zh'])
        for pattern in [r'```python\n(.*?)\n```',r'```text\n(.*?)\n```',r'\$\$(.*?)\$\$',r'https://[^)\s]+']:
            self.assertEqual(re.findall(pattern,en,re.S),re.findall(pattern,zh,re.S))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),8)
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(section.count('<strong>'),4)


if __name__ == '__main__':
    unittest.main()
