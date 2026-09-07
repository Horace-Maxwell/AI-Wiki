"""Independent finite differences, hand examples and representation boundaries."""
import unittest
import numpy as np
from numpy.testing import assert_allclose
from pathlib import Path
import re

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'yolo.mdx').read_text()

api={'__name__':'article_example'}
exec(re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1],api)
assign, decode, objective, linear_head, decode_v3 = (api[n] for n in ['assign','decode','objective','linear_head','decode_v3'])


def example():
    return np.array([.5,.5,np.sqrt(.4),np.sqrt(.2),.7,
                     .1,.1,.2,.2,.2, .8,.2]).reshape(1,1,12)


def differences(function, x, epsilon=1e-6):
    result = np.zeros_like(x)
    for index in np.ndindex(x.shape):
        plus, minus = x.copy(), x.copy()
        plus[index] += epsilon
        minus[index] -= epsilon
        result[index] = (function(plus)-function(minus))/(2*epsilon)
    return result


class YoloChecks(unittest.TestCase):
    def test_hand_loss_and_scores(self):
        p = example()
        plan = assign(p, [(0,.5,.5,.4,.2)])
        self.assertEqual(plan[0][2], 0)
        loss, parts, _ = objective(p, plan)
        assert_allclose([parts[k] for k in ['coordinate','object','noobject','class']],
                        [0,.09,.02,.08], atol=1e-14)
        self.assertAlmostEqual(loss, .19)
        boxes, scores = decode(p)
        assert_allclose(boxes[0,0,0], [.3,.4,.7,.6])
        assert_allclose(scores[0,0], [[.56,.14],[.16,.04]])

    def test_multicell_gradient_with_frozen_assignment_and_iou(self):
        # Two positive cells and two background cells; verify every output slot.
        p = np.random.default_rng(73).uniform(.1,.8,(2,2,12))
        plan = assign(p, [(0,.2,.3,.3,.2), (1,.8,.7,.2,.3)])
        for layout in [p, np.asfortranarray(p), p[:,::-1,:]]:
            _, _, gradient = objective(layout, plan)
            numeric = differences(lambda value: objective(value, plan)[0], layout)
            assert_allclose(gradient, numeric, atol=2e-8, rtol=2e-7)

    def test_background_and_nonresponsible_masks(self):
        p = np.tile(example(), (2,2,1))
        plan = assign(p, [(1,.75,.75,.4,.2)])
        _, parts, grad = objective(p, plan)
        raw = grad[...,:10].reshape(2,2,2,5)
        assert_allclose(raw[0,0,:,:4], 0)
        assert_allclose(grad[0,0,10:], 0)
        assert_allclose(raw[0,0,:,4], [.7,.2])
        winner = plan[0][2]
        self.assertAlmostEqual(raw[1,1,1-winner,4], p[1,1,5*(1-winner)+4])
        expected = .5*(np.sum(p[...,[4,9]]**2)-p[1,1,5*winner+4]**2)
        self.assertAlmostEqual(parts['noobject'], expected)

    def test_zero_iou_distance_fallback_and_tie(self):
        p = example()
        p[0,0,:10] = [.05,.05,.1,.1,.2, .3,.3,.1,.1,.2]
        truth = [(0,.8,.8,.1,.1)]
        plan = assign(p, truth)
        self.assertEqual(plan[0][2], 1)
        self.assertEqual(plan[0][5], 0)
        p[0,0,5:10] = p[0,0,:5]
        self.assertEqual(assign(p, truth)[0][2], 0)
        p[0,0,5:9] = [.8,.8,np.sqrt(.1),np.sqrt(.1)]
        self.assertEqual(assign(p, truth)[0][2], 1)
        self.assertAlmostEqual(assign(p, truth)[0][5], 1)

    def test_negative_root_same_box_different_training_error(self):
        positive = example()
        positive[0,0,2] = .5
        negative = positive.copy()
        negative[0,0,2] = -.5
        assert_allclose(decode(positive)[0], decode(negative)[0])
        plan = assign(positive, [(0,.5,.5,.25,.2)])
        loss_a = objective(positive, plan)[0]
        loss_b = objective(negative, plan)[0]
        self.assertAlmostEqual(loss_b-loss_a, 5)

    def test_cell_offsets_and_shared_class_rank(self):
        p = np.tile(example(), (2,2,1))
        boxes, scores = decode(p)
        assert_allclose((boxes[1,0,0,:2]+boxes[1,0,0,2:])/2, [.25,.75])
        assert_allclose(boxes[1,0,0,2:]-boxes[1,0,0,:2], [.4,.2])
        self.assertEqual(np.linalg.matrix_rank(scores[1,0]), 1)
        plan = assign(p, [(0,.25,.75,.4,.2)])
        self.assertEqual(plan[0][:2], (1,0))
        assert_allclose(plan[0][4][:2], [.5,.5])

    def test_same_cell_collision_is_explicit(self):
        with self.assertRaisesRegex(ValueError, 'two truth objects'):
            assign(example(), [(0,.3,.3,.1,.1),(1,.7,.7,.2,.2)])

    def test_empty_truth_only_confidence_loss_and_zero_area_box(self):
        p = example()
        self.assertEqual(assign(p, []), [])
        loss, parts, gradient = objective(p, [])
        self.assertAlmostEqual(loss, .265)
        self.assertEqual(parts['coordinate']+parts['object']+parts['class'], 0)
        expected = np.zeros_like(p)
        expected[...,[4,9]] = [.7,.2]
        assert_allclose(gradient, expected)
        p[0,0,[2,3,7,8]] = 0
        self.assertEqual(assign(p, [(0,.5,.5,.4,.2)])[0][5], 0)

    def test_true_head_gradient_and_one_step(self):
        features = np.array([1.,2.,3.]) / np.sqrt(14)
        weights = np.outer(features, example().ravel())
        p = linear_head(features, weights, 1, 2, 2)
        plan = assign(p, [(0,.5,.5,.4,.2)])
        gradient = np.outer(features, objective(p,plan)[2].ravel())
        numeric = differences(lambda w: objective(linear_head(features,w,1,2,2),plan)[0], weights)
        assert_allclose(gradient, numeric, atol=2e-9, rtol=1e-6)
        updated = linear_head(features, weights-.1*gradient,1,2,2)
        self.assertAlmostEqual(objective(updated,plan)[0], .125)

    def test_iou_target_is_detached_not_recomputed_in_gradient(self):
        p = example()
        p[0,0,0] = .55  # A partial-overlap point away from IoU's kink.
        truth = [(0,.5,.5,.4,.2)]
        frozen = assign(p,truth)
        actual = objective(p,frozen)[2][0,0,0]
        fixed = differences(lambda v: objective(v,frozen)[0], p)[0,0,0]
        moving = differences(lambda v: objective(v,assign(v,truth))[0], p)[0,0,0]
        self.assertAlmostEqual(actual,fixed,places=7)
        self.assertGreater(abs(actual-moving), .1)

    def test_invalid_shapes_values_weights_and_targets(self):
        for p in [np.zeros((2,3,12)), np.zeros((1,1,10)),
                  np.full((1,1,12),np.nan), np.zeros((0,0,12))]:
            with self.assertRaises(ValueError): decode(p)
        for b in [0,-1,True,1.5]:
            with self.assertRaises(ValueError): decode(example(), b)
        for truth in [[(2,.5,.5,.2,.2)], [(0,1,.5,.2,.2)],
                      [(0,.5,.5,0,.2)], [(0,.5,.5,.2,np.inf)]]:
            with self.assertRaises(ValueError): assign(example(),truth)
        for weight in [-1,np.nan,np.inf]:
            with self.assertRaises(ValueError): objective(example(),[],coord_weight=weight)
        plan = assign(example(),[(0,.5,.5,.4,.2)])
        with self.assertRaises(ValueError): objective(example(),plan+plan)
        with self.assertRaises(ValueError): linear_head([1.],np.zeros((2,12)),1,2,2)
        p = example()
        p[0,0,2] = 1e200
        with self.assertRaises(ValueError): decode(p)

    def test_v3_anchor_decode_and_independent_classes(self):
        logits = np.zeros((2,3,2,8))
        anchors = np.array([[.4,.2],[.1,.3]])
        logits[1,2,1,2:4] = np.log([2,.5])
        boxes, scores = decode_v3(logits, anchors)
        b = boxes[1,2,1]
        assert_allclose((b[:2]+b[2:])/2,[5/6,.75])
        assert_allclose(b[2:]-b[:2],[.2,.15])
        assert_allclose(scores, .25)
        # Independent sigmoid classes can all approach one: there is no softmax.
        logits[...,4:] = 1000
        assert_allclose(decode_v3(logits,anchors)[1], 1)
        self.assertEqual(sum(s*s*3 for s in [13,26,52]),10647)
        self.assertEqual(sum(s*s*3*85 for s in [13,26,52]),904995)

    def test_v3_invalid_inputs_and_stable_sigmoid(self):
        for anchors in [[[0,.2]], [[-.1,.2]], [[np.inf,.2]], [[.1,.2],[.2,.3]]]:
            with self.assertRaises(ValueError): decode_v3(np.zeros((1,1,1,7)),anchors)
        p = np.zeros((1,1,1,7))
        p[...,0] = -1000
        p[...,1] = 1000
        p[...,4] = -1000
        boxes,scores = decode_v3(p,[[.4,.2]])
        assert_allclose((boxes[0,0,0,:2]+boxes[0,0,0,2:])/2,[0,1])
        assert_allclose(scores,0)
        p[...,2] = 1000
        with self.assertRaises(ValueError): decode_v3(p,[[.4,.2]])


    def test_bilingual_equations_code_citations_and_exercises(self):
        en,zh=(article_text(lang) for lang in ['en','zh'])
        for pattern in [r'```python\n(.*?)\n```',r'\$\$(.*?)\$\$']:
            self.assertEqual(re.findall(pattern,en,re.S),re.findall(pattern,zh,re.S))
        self.assertEqual(sorted(re.findall(r'https://[^)\s]+',en)),sorted(re.findall(r'https://[^)\s]+',zh)))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),6)
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(section.count('<strong>'),4)

if __name__ == '__main__':
    unittest.main()
