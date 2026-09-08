import copy
import unittest
import numpy as np
from pathlib import Path
import re,json,types

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'segment-anything.mdx').read_text()

api={'__name__':'article_example'}
exec(re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1],api)
m=types.SimpleNamespace(**api)


class SamChecks(unittest.TestCase):
    def setUp(self):
        self.p = m.make_parameters()
        self.image = np.random.default_rng(5).normal(size=(2, 3, 32))

    def test_fourier_coordinates_have_known_values(self):
        frequencies = np.eye(2)
        actual = m.position([[.5, .5], [.75, .5]], frequencies)
        np.testing.assert_allclose(actual, [[0, 0, 1, 1], [0, 0, -1, 1]], atol=1e-15)

    def test_dense_grid_uses_xy_pixel_centers(self):
        grid = m.grid_position((2, 3), self.p['frequencies'])
        points = np.array([[1/6, 1/4], [1/2, 1/4], [5/6, 1/4],
                           [1/6, 3/4], [1/2, 3/4], [5/6, 3/4]])
        np.testing.assert_allclose(grid.reshape(6, 32), m.position(points, self.p['frequencies']))

    def test_type_embedding_and_half_pixel_shift(self):
        pos, _ = m.encode_prompts(self.p, (2, 3), (16, 24), [[3., 4.]], [1])
        neg, _ = m.encode_prompts(self.p, (2, 3), (16, 24), [[3., 4.]], [0])
        expected = m.position([[3.5/24, 4.5/16]], self.p['frequencies'])[0]
        np.testing.assert_allclose(pos[0], expected+self.p['point_types'][1])
        np.testing.assert_allclose(pos[0]-neg[0], self.p['point_types'][1]-self.p['point_types'][0])
        np.testing.assert_array_equal(pos[1], self.p['not_point'])

    def test_missing_point_erases_coordinates(self):
        a, _ = m.encode_prompts(self.p, (2, 3), (16, 24), [[0, 0]], [-1])
        b, _ = m.encode_prompts(self.p, (2, 3), (16, 24), [[999, -80]], [-1])
        np.testing.assert_array_equal(a, b)
        np.testing.assert_array_equal(a[0], self.p['not_point'])

    def test_box_corners_and_padding_rule(self):
        point = [[2, 3]]
        box = [1, 2, 10, 11]
        sparse, _ = m.encode_prompts(self.p, (2, 3), (16, 24), point, [1], box)
        expected = m.position((np.array(box).reshape(2, 2)+.5)/[24, 16], self.p['frequencies'])
        self.assertEqual(sparse.shape, (3, 32))  # Point plus two corners, no padding token.
        np.testing.assert_allclose(sparse[1:], expected+self.p['point_types'][2:4])

    def test_absent_and_empty_point_sets_differ(self):
        absent, dense = m.encode_prompts(self.p, (2, 3), (16, 24))
        empty, _ = m.encode_prompts(self.p, (2, 3), (16, 24), np.empty((0, 2)), np.empty(0, int))
        self.assertEqual(absent.shape, (0, 32))
        self.assertEqual(empty.shape, (1, 32))
        np.testing.assert_array_equal(dense, np.broadcast_to(self.p['no_mask'], (2, 3, 32)))

    def test_dense_logits_are_not_binarized(self):
        sparse, a = m.encode_prompts(self.p, (2, 3), (16, 24), mask=np.zeros((8, 12)))
        _, b = m.encode_prompts(self.p, (2, 3), (16, 24), mask=np.arange(96).reshape(8, 12)/10-5)
        self.assertEqual(sparse.shape, (0, 32))
        self.assertEqual(a.shape, (2, 3, 32))
        self.assertGreater(float(np.max(np.abs(a-b))), 1e-3)
        self.assertFalse(np.allclose(a, self.p['no_mask']))

    def test_attention_matches_explicit_weighted_sum(self):
        eye = [np.eye(4), np.zeros(4)]
        p = {key: eye for key in ['q', 'k', 'v', 'out']}
        q = np.array([[1., 0, 0, 1.]])
        k = np.array([[1., 0, 1., 0], [0., 1., 0, 1.]])
        v = np.array([[2., 3., 5., 7.], [11., 13., 17., 19.]])
        result = m.attention(q, k, v, p, 2)[0]
        weight = np.exp(1/np.sqrt(2))/(np.exp(1/np.sqrt(2))+1)
        expected = np.r_[weight*v[0, :2]+(1-weight)*v[1, :2],
                         (1-weight)*v[0, 2:]+weight*v[1, 2:]]
        np.testing.assert_allclose(result, expected)

    def test_attention_is_stable_with_large_scores(self):
        eye = [np.eye(4), np.zeros(4)]
        p = {key: eye for key in ['q', 'k', 'v', 'out']}
        with np.errstate(over='raise', invalid='raise'):
            value = m.attention(np.full((1, 4), 1000.), np.full((2, 4), 1000.), np.arange(8.).reshape(2, 4), p, 2)
        np.testing.assert_allclose(value, [[2, 3, 4, 5]])

    def test_first_self_attention_has_no_residual(self):
        p = copy.deepcopy(self.p)
        for block in p['blocks']:
            for key in ['self', 'to_image', 'to_tokens']:
                for pair in block[key].values():
                    for array in pair:
                        array.fill(0)
            for pair in block['mlp']:
                for array in pair:
                    array.fill(0)
        for pair in p['final_attention'].values():
            for array in pair:
                array.fill(0)
        q, _, _ = m.two_way(p, self.image, np.zeros_like(self.image), p['output_tokens'])
        np.testing.assert_array_equal(q, 0.)

    def test_two_way_updates_image_tokens(self):
        sparse, dense = m.encode_prompts(self.p, (2, 3), (16, 24), [[4, 5]], [1])
        tokens = np.concatenate([self.p['output_tokens'], sparse])
        _, updated, trace = m.two_way(self.p, self.image+dense,
                                     m.grid_position((2, 3), self.p['frequencies']), tokens)
        self.assertGreater(float(np.max(np.abs(updated-(self.image+dense)))), .1)
        self.assertEqual(trace, [{'tokens': [7, 32], 'imageSequence': [6, 32]}]*2)

    def test_sparse_order_invariance(self):
        points, labels = np.array([[1, 2], [5, 6], [9, 8]]), np.array([1, 0, 1])
        s, d = m.encode_prompts(self.p, (2, 3), (16, 24), points, labels)
        t, e = m.encode_prompts(self.p, (2, 3), (16, 24), points[::-1], labels[::-1])
        a, b = m.decode(self.p, self.image, s, d), m.decode(self.p, self.image, t, e)
        np.testing.assert_allclose(a['allLogits'], b['allLogits'], atol=1e-12)
        np.testing.assert_allclose(a['allQuality'], b['allQuality'], atol=1e-12)

    def test_single_uses_dedicated_token_not_best_multimask(self):
        p = copy.deepcopy(self.p)
        p['quality'][-1][0].fill(0)
        p['quality'][-1][1][:] = [-2, .1, 5, .2]
        s, d = m.encode_prompts(p, (2, 3), (16, 24), [[4, 5]], [1])
        single, multi = m.decode(p, self.image, s, d, False), m.decode(p, self.image, s, d, True)
        np.testing.assert_array_equal(single['logits'], multi['allLogits'][:1])
        np.testing.assert_array_equal(multi['logits'], multi['allLogits'][1:])
        self.assertEqual(single['quality'].tolist(), [-2])
        self.assertEqual(multi['quality'].tolist(), [.1, 5., .2])
        self.assertFalse(np.allclose(single['logits'][0], multi['logits'][1]))

    def test_transpose_literal_phases(self):
        x = np.array([[[2.], [3.]]])
        p = [np.arange(1., 5.).reshape(2, 2, 1, 1), np.zeros(1)]
        np.testing.assert_allclose(m.transpose2(x, p)[..., 0], [[2, 4, 3, 6], [6, 8, 9, 12]])

    def test_channel_layer_norm_and_gelu(self):
        x = np.array([[[1., 3.], [4., 4.]]])
        result = m.norm(x, [np.ones(2), np.zeros(2)], 1e-6)
        np.testing.assert_allclose(result[0, 0], [-1/np.sqrt(1+1e-6), 1/np.sqrt(1+1e-6)])
        np.testing.assert_array_equal(result[0, 1], 0.)
        np.testing.assert_allclose(m.gelu(np.array([-1., 0., 1.])), [-.15865525393145707, 0, .8413447460685429])

    def test_resize_rounding_scales_each_axis(self):
        # 333*1024/1000 rounds to341: do not reuse1.024 for the rounded y scale.
        self.assertEqual(m.resize_shape((333, 1000), 1024), (341, 1024))
        actual = m.transform_coords([[500, 166.5]], (333, 1000), 1024)
        np.testing.assert_allclose(actual, [[512, 170.5]])

    def test_half_pixel_bilinear_known_ramp(self):
        result = m.resize_logits(np.array([[[0., 4.]]]), (1, 4))
        np.testing.assert_allclose(result, [[[0, 1, 3, 4]]])

    def test_postprocess_crops_before_original_resize(self):
        masks = np.arange(16.).reshape(1, 4, 4)
        result = m.postprocess(masks, (2, 4), (2, 4), 4)
        np.testing.assert_array_equal(result, masks[:, :2])
        # A direct resize of the padded square would retain a different y range.
        self.assertFalse(np.allclose(result, m.resize_logits(masks, (2, 4))))

    def test_stability_uses_logits_and_strict_thresholds(self):
        logits = np.array([[[2., 0.], [-2., 1.]], [[-2., -3.], [-4., -5.]]])
        score = m.stability(logits)
        self.assertAlmostEqual(score[0], 1/3)
        self.assertTrue(np.isnan(score[1]))
        np.testing.assert_allclose(m.stability(logits[:1], offset=0), [1.])

    def test_inputs_not_mutated_and_feedback_changes_output(self):
        result = m.demo()
        self.assertTrue(result['inputEmbeddingUnchanged'])
        self.assertEqual(result['allMaskShape'], [4, 8, 12])
        self.assertEqual(result['multimaskShape'], [3, 8, 12])
        self.assertEqual(result['singleMaskShape'], [1, 8, 12])
        self.assertGreater(result['negativePointLogitDifference'], .1)
        self.assertGreater(result['denseFeedbackLogitDifference'], .1)

    def test_invalid_contracts(self):
        with self.assertRaises(ValueError):
            m.make_parameters(width=12)
        with self.assertRaises(ValueError):
            m.encode_prompts(self.p, (2, 3), (16, 24), [[1, 2]], [2])
        with self.assertRaises(ValueError):
            m.encode_prompts(self.p, (2, 3), (16, 24), box=[1, 2, 1, 5])
        with self.assertRaises(ValueError):
            m.encode_prompts(self.p, (2, 3), (16, 24), mask=np.ones((4, 6)))
        with self.assertRaises(ValueError):
            m.postprocess(np.zeros((1, 4, 4)), (5, 5), (2, 2), 4)
        with self.assertRaises(ValueError):
            m.resize_shape((1, 10000), 10)
        with self.assertRaises(ValueError):
            m.decode(self.p, np.full((2, 3, 32), np.nan), np.empty((0, 32)), self.image)


class BilingualChecks(unittest.TestCase):
    def test_equations_code_references_exercises_and_figure(self):
        en,zh=(article_text(lang) for lang in ['en','zh'])
        for pattern in [r'```python\n(.*?)\n```',r'```text\n(.*?)\n```',r'\$\$(.*?)\$\$',r'https://[^)\s]+',r'\]\[([a-z0-9-]+)\]']:
            self.assertEqual(re.findall(pattern,en,re.S),re.findall(pattern,zh,re.S))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),8)
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(section.count('<strong>'),4)
        data=json.loads((Path(__file__).resolve().parents[1]/'public/examples/vision/segment-anything/data.json').read_text())
        actual = m.demo()
        for key, expected in data['result'].items():
            if key in ['quality', 'negativePointLogitDifference', 'denseFeedbackLogitDifference']:
                np.testing.assert_allclose(actual[key], expected, atol=1e-12, rtol=1e-12)
            else:
                self.assertEqual(actual[key], expected)
        self.assertEqual(data['singleIndices'],[0])
        self.assertEqual(data['multiIndices'],[1,2,3])
        self.assertEqual(data['outputTokenCount'],5)
        self.assertFalse(data['imageEncoderImplemented'])

if __name__ == '__main__':
    unittest.main()
