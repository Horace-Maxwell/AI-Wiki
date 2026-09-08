import unittest
import numpy as np
from pathlib import Path
import re, json, types

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'instance-segmentation.mdx').read_text()

api={'__name__':'article_example'}
exec(re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1],api)
m=types.SimpleNamespace(**api)


class InstanceChecks(unittest.TestCase):
    def setUp(self):
        self.gt = np.zeros((2, 4, 5), bool)
        self.gt[0, :2, :2] = 1
        self.gt[1, 2:, 3:] = 1

    def test_connectivity(self):
        diagonal = np.eye(3, dtype=bool)
        self.assertEqual(m.components(diagonal, 4).max(), 3)
        self.assertEqual(m.components(diagonal, 8).max(), 1)

    def test_partition_and_no_background_label(self):
        labels = m.components(self.gt.any(axis=0))
        np.testing.assert_array_equal(labels > 0, self.gt.any(axis=0))
        self.assertEqual(labels.max(), 2)
        self.assertEqual(labels[0, 0], 1)
        self.assertEqual(labels[3, 4], 2)

    def test_overlap_survives_mask_stack(self):
        masks = np.ones((2, 2, 2), bool)
        masks[1, 0, 0] = 0
        np.testing.assert_allclose(m.mask_iou(masks, masks), [[1, .75], [.75, 1]])
        self.assertTrue(np.any(masks.sum(axis=0) > 1))

    def test_same_box_disjoint_masks(self):
        diagonal = np.eye(2, dtype=bool)[None]
        np.testing.assert_array_equal(m.mask_iou(diagonal, ~diagonal), [[0.]])

    def test_duplicate_counts_as_false_positive(self):
        pred = self.gt[[0, 0, 1]]
        result = m.evaluate(self.gt, [1, 1], pred, [1, 1, 1], [.9, .8, .7])
        self.assertEqual(result['truePositive'], [True, False, True])
        self.assertEqual(result['matchedTruthIndices'], [0, -1, 1])
        # 51 recall thresholds (0 through .50) take precision 1; 50 take 2/3.
        self.assertAlmostEqual(result['ap101'], (51+50*2/3)/101)

    def test_false_positive_before_true_positive(self):
        predicted = np.stack([np.zeros((4, 5), bool), self.gt[0]])
        result = m.evaluate(self.gt[:1], [1], predicted, [1, 1], [.9, .8])
        self.assertAlmostEqual(result['ap101'], .5)

    def test_threshold_is_inclusive(self):
        pred = self.gt[:1].copy()
        pred[0, 0] = 0
        result = m.evaluate(self.gt[:1], [1], pred, [1], [.9], threshold=.5)
        self.assertEqual(result['ap101'], 1.)
        self.assertEqual(m.evaluate(self.gt[:1], [1], pred, [1], [.9], threshold=.50001)['ap101'], 0.)

    def test_category_filter_and_missing_gt(self):
        result = m.evaluate(self.gt, [1, 2], self.gt, [1, 2], [.8, .9])
        self.assertEqual(result['groundTruthCount'], 1)
        self.assertEqual(result['detectionIndices'], [0])
        self.assertEqual(result['ap101'], 1.)
        self.assertIsNone(m.evaluate(self.gt, [1, 2], self.gt, [1, 2], [.8, .9], category=3)['ap101'])

    def test_stable_ties_and_cap(self):
        result = m.evaluate(self.gt, [1, 1], self.gt, [1, 1], [.9, .9], max_detections=1)
        self.assertEqual(result['detectionIndices'], [0])
        self.assertAlmostEqual(result['ap101'], 51/101)

    def test_equal_iou_uses_later_gt(self):
        # Mirrors the explicitly documented >= update order, not uniqueness of
        # GT identities in an ordinary scene; only a matching tie fixture.
        g = self.gt[[0, 0]]
        result = m.evaluate(g, [1, 1], g[:1], [1], [.9])
        self.assertEqual(result['matchedTruthIndices'], [1])

    def test_empty_predictions_and_image(self):
        empty = np.empty((0, 4, 5), bool)
        result = m.evaluate(self.gt, [1, 1], empty, np.empty(0, int), [])
        self.assertEqual(result['ap101'], 0.)
        self.assertEqual(result['truePositive'], [])
        pred, scores, labels = m.baseline(np.zeros((4, 5)))
        self.assertEqual(pred.shape, (0, 4, 5))
        self.assertEqual(scores.shape, (0,))
        np.testing.assert_array_equal(labels, 0)

    def test_foreground_overlap_is_not_instance_quality(self):
        result = m.demo()
        self.assertAlmostEqual(result['bridgedForegroundIoU'], .96)
        np.testing.assert_allclose(result['bridgedPairwiseIoU'], [[.48, .48]])
        self.assertEqual(result['separateAP50_101'], 1.)
        self.assertEqual(result['bridgedAP50_101'], 0.)

    def test_invalid_data(self):
        with self.assertRaises(ValueError):
            m.components(np.array([[.5]]))
        with self.assertRaises(ValueError):
            m.components(np.ones((2, 2)), 6)
        with self.assertRaises(ValueError):
            m.mask_iou(self.gt, np.ones((1, 2, 2)))
        for kwargs in ({'threshold': 0}, {'threshold': 1.1}, {'max_detections': 0}):
            with self.assertRaises(ValueError):
                m.evaluate(self.gt, [1, 1], self.gt, [1, 1], [.9, .8], **kwargs)
        with self.assertRaises(ValueError):
            m.evaluate(self.gt*0, [1, 1], self.gt, [1, 1], [.9, .8])
        with self.assertRaises(ValueError):
            m.evaluate(self.gt, [1, 1], self.gt, [1, 1], [.9, np.nan])


class BilingualChecks(unittest.TestCase):
    def test_equations_code_citations_exercises_and_figure(self):
        en,zh=(article_text(lang) for lang in ['en','zh'])
        for pattern in [r'```python\n(.*?)\n```',r'```text\n(.*?)\n```',r'\$\$(.*?)\$\$',r'https://[^)\s]+']:
            self.assertEqual(re.findall(pattern,en,re.S),re.findall(pattern,zh,re.S))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),6)
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(section.count('<strong>'),4)
        data=json.loads((Path(__file__).resolve().parents[1]/'public/examples/vision/instance-segmentation/data.json').read_text())
        self.assertEqual(data['result'],m.demo())
        masks=np.array(data['truthMasks'],bool)
        self.assertEqual(masks.sum(axis=(1,2)).tolist(),[12,12])
        merged=np.array(data['mergedLabels'])>0
        np.testing.assert_allclose(m.mask_iou(merged[None],masks),[[.48,.48]])


if __name__ == '__main__':
    unittest.main()
