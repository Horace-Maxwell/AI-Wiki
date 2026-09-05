from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import Counter
from decimal import Decimal, localcontext, ROUND_CEILING
import contextlib, io, math, re, unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'pac-learning.mdx').read_text()


def fence(lang, kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python');N={'__name__':'article'};exec(CODE,N)


def exhaustive_hypothesis(n,sample):
    allowed=[t for t in range(n+1) if all(int(x>=t)==y for x,y in sample)]
    if not allowed:raise ValueError('no consistent hypothesis')
    return allowed[0]


def histories(weights,target,m):
    # Direct ordered samples, scored against every hypothesis; no threshold DP.
    n=len(weights);counts=Counter();denominator=sum(weights)**m
    for xs in product(range(n),repeat=m):
        sample=tuple((x,int(x>=target)) for x in xs)
        counts[exhaustive_hypothesis(n,sample)]+=math.prod(weights[x] for x in xs)
    return tuple(F(counts[t],denominator) for t in range(target+1))


class PACLearningTests(unittest.TestCase):
    def test_exact_audit_against_ordered_samples(self):
        for weights in ((1,1),(1,2),(0,1,2),(2,1,1)):
            n=len(weights)
            for target in range(n+1):
                for m in range(5):
                    got=N['audit'](weights,target,m,F(1,4))
                    expected=histories(weights,target,m)
                    self.assertEqual(got['threshold_mass'],expected)
                    risks=tuple(F(sum(w for x,w in enumerate(weights) if (x>=t)!=(x>=target)),sum(weights)) for t in range(target+1))
                    self.assertEqual(got['risks'],risks)
                    self.assertEqual(got['expected_risk'],sum(p*r for p,r in zip(expected,risks)))
                    self.assertEqual(got['failure'],sum(p for p,r in zip(expected,risks) if r>F(1,4)))
                    self.assertEqual(sum(expected),1)

    def test_learner_matches_all_hypotheses_including_inconsistent(self):
        n=3;examples=tuple(product(range(n),(0,1)))
        for length in range(4):
            for sample in product(examples,repeat=length):
                try:expected=exhaustive_hypothesis(n,sample)
                except ValueError:
                    with self.assertRaises(ValueError):N['learn'](n,sample)
                else:
                    self.assertEqual(N['learn'](n,sample),expected)
                    self.assertTrue(all(int(x>=expected)==y for x,y in sample))

    def test_critical_interval_and_main_confidence(self):
        weights=(1,2,1,3,2,1);target=4;eps=F(1,5);delta=F(1,20)
        for m in (0,1,4,8,9,15,40):
            result=N['audit'](weights,target,m,eps)
            self.assertEqual(result['failure'],F(7,10)**m)
            self.assertLessEqual(float(result['failure']),math.exp(-m/5)+1e-15)
        self.assertGreater(N['audit'](weights,target,8,eps)['failure'],delta)
        self.assertLessEqual(N['audit'](weights,target,9,eps)['failure'],delta)
        with localcontext() as ctx:
            ctx.prec=60
            bound=(Decimal(20).ln()/Decimal('0.2')).to_integral_value(rounding=ROUND_CEILING)
        self.assertEqual(bound,15)

    def test_strict_accuracy_boundary_and_zero_mass(self):
        self.assertEqual(N['audit']((1,1),1,0,F(1,2))['failure'],0)
        self.assertEqual(N['audit']((1,1),1,0,F(49,100))['failure'],1)
        self.assertEqual(N['learn'](3,((0,0),)),1)
        got=N['audit']((1,0,1),2,1,F(1,10))
        self.assertEqual(got['risks'][1],0)
        self.assertEqual(got['threshold_mass'][2],0)
        self.assertEqual(got['threshold_mass'][1],F(1,2))

    def test_extreme_targets_and_empty_samples(self):
        for m in (0,1,7):
            result=N['audit']((0,3,0),0,m,F(1,3))
            self.assertEqual(result['threshold_mass'],(F(1),))
            self.assertEqual(result['failure'],0)
        self.assertEqual(N['learn'](3,()),0)
        self.assertEqual(N['learn'](3,((2,0),)),3)
        self.assertEqual(N['learn'](3,((0,1),)),0)
        self.assertEqual(N['audit']((0,0,1),3,1,F(1,3))['threshold_mass'],(0,0,0,1))

    def test_reordering_repetition_and_weight_scaling(self):
        sample=[(0,0),(2,0),(4,1)];before=list(sample)
        answer=N['learn'](6,sample)
        self.assertEqual(answer,3)
        self.assertEqual(N['learn'](6,list(reversed(sample))),answer)
        self.assertEqual(N['learn'](6,sample*3),answer)
        self.assertEqual(sample,before)
        for m in (0,1,5):
            self.assertEqual(N['audit']((1,0,3),2,m,F(1,3)),N['audit']((7,0,21),2,m,F(1,3)))

    def test_uniform_bound_on_small_distributions(self):
        # Focused cases, including empty bad intervals and mass-one critical sets.
        for weights in ((1,),(1,0),(0,1),(1,1,1),(1,3,2)):
            for target in range(len(weights)+1):
                for eps in (F(1,10),F(1,2)):
                    risks=N['audit'](weights,target,0,eps)['risks']
                    bad=[t for t,r in enumerate(risks) if r>eps]
                    for m in (0,1,3):
                        expected=(1-risks[bad[-1]])**m if bad else F(0)
                        self.assertEqual(N['audit'](weights,target,m,eps)['failure'],expected)

    def test_input_validation(self):
        for n in (0,-1,True,2.0):
            with self.assertRaises(ValueError):N['learn'](n,())
        for sample in (((0,),),((0,0,1),),((False,0),),((0,True),),((-1,0),),((3,0),),((0,2),),((0.,0),),'bad'):
            with self.assertRaises(ValueError):N['learn'](3,sample)
        for weights in ((),(0,0),(1,-1),(True,1),(1.,1),'bad'):
            with self.assertRaises(ValueError):N['audit'](weights,0,1,F(1,2))
        for target in (-1,3,True,1.0):
            with self.assertRaises(ValueError):N['audit']((1,1),target,1,F(1,2))
        for m in (-1,True,1.0):
            with self.assertRaises(ValueError):N['audit']((1,1),1,m,F(1,2))
        for eps in (0,1,F(-1,2),True,.5,'0.5'):
            with self.assertRaises(ValueError):N['audit']((1,1),1,1,eps)

    def test_bilingual_fences_and_actual_output(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),fence('en','text')+'\n')
        self.assertEqual(fence('en','text'),fence('zh','text'))
        self.assertEqual(CODE,fence('zh','python'))
        docs=[article_text(lang) for lang in ('en','zh')]
        for d in docs:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',d)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))


if __name__=='__main__':unittest.main()
