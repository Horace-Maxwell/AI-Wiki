import itertools
import math
from pathlib import Path
import runpy
import unittest

import re

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'object-detection.mdx').read_text()

api = {'__name__': 'article_example'}
exec(re.search(r'```python\n(.*?)\n```', article_text('en'), re.S)[1], api)
iou, components, ap, evaluate = (api[k] for k in ('iou', 'components', 'ap_from_flags', 'evaluate'))


class DetectionTests(unittest.TestCase):
    def test_geometry_against_pixel_sets(self):
        boxes = list(itertools.product(range(3), range(3), range(1, 4), range(1, 4)))
        boxes = [b for b in boxes if b[2] > b[0] and b[3] > b[1]]
        for a, b in itertools.product(boxes, repeat=2):
            def pixels(c):
                return set(itertools.product(range(c[0], c[2]), range(c[1], c[3])))
            p, q = pixels(a), pixels(b)
            self.assertAlmostEqual(iou(a, b), len(p & q)/len(p | q))
        self.assertAlmostEqual(iou((0,0,2e150,2e150), (1e150,0,3e150,2e150)), 1/3)
        self.assertEqual(iou((-3,-2,-1,0), (-3,-2,-1,0)), 1)

    def test_components_have_independent_labels(self):
        image = [[0, .9, .9, 0, 0], [0, .9, .9, 0, .7]]
        found = components(image)
        self.assertEqual([b for b, _ in found], [(1,0,3,2), (4,1,5,2)])
        self.assertEqual([round(s, 1) for _, s in found], [.9, .7])
        self.assertEqual(len(components(image, min_area=2)), 1)

    def test_connectivity_and_brightness_failure(self):
        self.assertEqual(len(components([[1,0], [0,1]])), 2)
        self.assertEqual(len(components([[1,.6,1]])), 1)
        self.assertEqual(components([[.5,.5]]), [])

    def test_duplicate_and_exact_ap_values(self):
        truth = {'a': [(0,0,2,2), (4,0,6,2)]}
        preds = [('a',(0,0,2,2),.9), ('a',(0,0,2,2),.8), ('a',(4,0,6,2),.7)]
        result = evaluate(truth, preds)
        self.assertEqual(result['flags'], [1,0,1])
        self.assertAlmostEqual(result['AP'], 5/6)
        self.assertAlmostEqual(ap([1,0,1],2,11), 28/33)
        self.assertAlmostEqual(ap([1,0,1],2,101), 253/303)

    def test_exhaustive_ap_independent_recall_levels(self):
        for n in range(7):
            for flags in itertools.product((0,1), repeat=n):
                for positives in range(max(1, sum(flags)), 5):
                    points = [(sum(flags[:k]), sum(flags[:k])/k) for k in range(1,n+1)]
                    expected = sum(max((p for hits,p in points if hits >= j), default=0)
                                   for j in range(1,positives+1)) / positives
                    self.assertAlmostEqual(ap(flags, positives), expected)

    def test_threshold_image_id_and_ties(self):
        truth = {'a': [(0,0,2,2)]}
        pred = [('a',(0,0,1,2),.9)]
        self.assertEqual(evaluate(truth,pred)['flags'], [0])
        self.assertEqual(evaluate(truth,pred,.49)['flags'], [1])
        tied = [('b',(0,0,2,2),.5), ('a',(0,0,2,2),.5)]
        self.assertEqual(evaluate(truth,tied)['flags'], [0,1])
        self.assertAlmostEqual(evaluate(truth,tied)['AP'], .5)

    def test_duplicate_not_redirected_to_second_best(self):
        truth = {'a': [(0,0,2,2), (.2,0,2.2,2)]}
        self.assertEqual(evaluate(truth,[('a',(0,0,2,2),.9), ('a',(0,0,2,2),.8)])['flags'], [1,0])

    def test_empty_cases(self):
        self.assertEqual(components([]), [])
        self.assertEqual(components([[]]), [])
        self.assertEqual(evaluate({'a':[(0,0,1,1)]},[])['AP'], 0)
        self.assertIsNone(evaluate({}, [('a',(0,0,1,1),1)])['AP'])

    def test_invalid_inputs(self):
        for b in [(0,0,0,1), (0,0,1), (0,0,math.inf,1), (-1e308,0,1e308,1)]:
            with self.assertRaises(ValueError): iou(b, (0,0,1,1))
        for image in [[[0],[1,0]], [[math.nan]], [[-1]]]:
            with self.assertRaises(ValueError): components(image)
        for flags, count, samples in [([2],2,None), ([1,1],1,None), ([],0,1), ([],True,None)]:
            with self.assertRaises(ValueError): ap(flags,count,samples)
        with self.assertRaises(ValueError): evaluate({}, [('a',(0,0,1,1),math.nan)])
        with self.assertRaises(ValueError): evaluate({}, [], math.nan)


    def test_bilingual_equations_program_and_exercises(self):
        en, zh = (article_text(lang) for lang in ['en', 'zh'])
        self.assertEqual(re.findall(r'```python\n(.*?)\n```',en,re.S), re.findall(r'```python\n(.*?)\n```',zh,re.S))
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',en,re.S), re.findall(r'\$\$(.*?)\$\$',zh,re.S))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text), ['intuition','theory','implementation','limitations','exercises','research'])
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(len(re.findall(r'<strong>',section)),4)

if __name__ == '__main__':
    unittest.main()
