from pathlib import Path
import itertools
import math
import runpy
import unittest

import re

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'nonmaximum-suppression.mdx').read_text()

api = {'__name__':'article_example'}
exec(re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1],api)
hard, soft, iou = (api[name] for name in ['hard_nms','soft_nms','iou'])


class NMSTests(unittest.TestCase):
    def test_reselection_and_analytic_decay(self):
        boxes=[(0,0,2,2),(.1,0,2.1,2),(4,0,6,2)]; scores=[.9,.85,.8]
        self.assertEqual(hard(boxes,scores),[0,2])
        linear=soft(boxes,scores); gaussian=soft(boxes,scores,method='gaussian')
        self.assertEqual([i for i,s in linear],[0,2,1])
        self.assertAlmostEqual(linear[-1][1], .85*(2/21))
        self.assertAlmostEqual(gaussian[-1][1], .85*math.exp(-(19/21)**2/.5))
        self.assertEqual(scores,[.9,.85,.8])

    def test_boundary_is_intentionally_different(self):
        boxes=[(0,0,2,2),(0,0,1,2)]
        self.assertEqual(iou(*boxes), .5)
        self.assertEqual(hard(boxes,[1,.8],.5),[0,1])
        self.assertEqual(soft(boxes,[1,.8],.5),[(0,1),(1,.4)])
        self.assertEqual(hard([boxes[0],boxes[0]],[1,.8],1),[0,1])
        self.assertEqual(soft([boxes[0],boxes[0]],[1,.8],1),[(0,1)])

    def test_class_isolation_and_ties(self):
        boxes=[(0,0,2,2)]*3
        self.assertEqual(hard(boxes,[1,1,1],classes=[0,0,1]),[0,2])
        self.assertEqual(soft(boxes,[1,1,1],classes=[0,0,1]),[(0,1),(2,1)])
        self.assertEqual(hard(boxes,[-2,-1,-3]),[1])

    def test_gaussian_penalties_accumulate(self):
        boxes=[(0,0,2,2),(2,0,4,2),(1,0,3,2)]
        selected=soft(boxes,[1,.9,.8],method='gaussian')
        self.assertEqual([i for i,s in selected],[0,1,2])
        self.assertAlmostEqual(selected[-1][1],.8*math.exp(-4/9))
        self.assertEqual(soft(boxes,[1,.9,.8],threshold=0,method='gaussian'),selected)

    def test_greedy_is_not_maximum_compatible_weight(self):
        boxes=[(1,0,3,2),(0,0,2,2),(2,0,4,2)]; scores=[.9,.8,.8]
        subsets=[s for n in range(4) for s in itertools.combinations(range(3),n)
                 if all(iou(boxes[i],boxes[j]) <= .3 for i,j in itertools.combinations(s,2))]
        optimal=max(subsets,key=lambda s:sum(scores[i] for i in s))
        self.assertEqual(optimal,(1,2))
        self.assertAlmostEqual(sum(scores[i] for i in optimal),1.6)
        self.assertEqual(hard(boxes,scores,.3),[0])

    def test_hard_compatibility_and_suppression_witness(self):
        boxes=[(x,0,x+2,2) for x in range(5)]; scores=[.3,.9,.4,.7,.6]
        for threshold in [0,.2,.5,1]:
            keep=hard(boxes,scores,threshold)
            self.assertTrue(all(iou(boxes[i],boxes[j])<=threshold for i,j in itertools.combinations(keep,2)))
            for dropped in set(range(5))-set(keep):
                self.assertTrue(any(scores[k]>scores[dropped] and iou(boxes[k],boxes[dropped])>threshold for k in keep))
            self.assertEqual(hard(boxes,[3*s+7 for s in scores],threshold),keep)

    def test_score_floor_and_empty(self):
        self.assertEqual(hard([],[]),[])
        self.assertEqual(soft([],[]),[])
        self.assertEqual(soft([(0,0,1,1)],[.5],min_score=.5),[])
        self.assertEqual(soft([(0,0,1,1)],[0]),[])

    def test_rejected_inputs(self):
        b=[(0,0,1,1)]
        for args in [(b,[]),(b,[math.nan])]:
            with self.assertRaises(ValueError): hard(*args)
        for kwargs in [{'threshold':math.nan},{'classes':[0,1]},{'classes':[.1]}]:
            with self.assertRaises(ValueError): hard(b,[1],**kwargs)
        for kwargs in [{'sigma':0},{'sigma':math.inf},{'min_score':-1},{'method':'unknown'}]:
            with self.assertRaises(ValueError): soft(b,[1],**kwargs)
        with self.assertRaises(ValueError): soft(b,[-1])


    def test_bilingual_equations_code_and_exercises(self):
        en,zh=(article_text(lang) for lang in ['en','zh'])
        for pattern in [r'```python\n(.*?)\n```',r'\$\$(.*?)\$\$']:
            self.assertEqual(re.findall(pattern,en,re.S),re.findall(pattern,zh,re.S))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(section.count('<strong>'),4)

if __name__ == '__main__':
    unittest.main()
