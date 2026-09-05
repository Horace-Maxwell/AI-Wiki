"""Independent event-space and distance checks for Naive Bayes and kNN articles."""
from collections import Counter
from fractions import Fraction as F
import itertools
import math
import random
import unittest
from test_sample_articles import example


class NaiveKnnArticleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nb=example('naive-bayes')
        cls.knn=example('knn')

    def test_multinomial_prediction_by_exact_joint_enumeration(self):
        model=self.nb['model'];predict=self.nb['predict_multinomial']
        # Independently specified event probabilities for the invented corpus.
        probabilities={
            'promo':dict(zip(['agenda','free','meeting','now','offer','unknown'],[F(x,11) for x in [1,2,1,2,4,1]])),
            'work':dict(zip(['agenda','free','meeting','now','offer','unknown'],[F(x,10) for x in [2,1,3,2,1,1]]))}
        vocabulary=list(probabilities['promo'])
        for c in probabilities:self.assertEqual(sum(probabilities[c].values()),1)
        for length in range(4):
            sums={c:F(0) for c in probabilities}
            for tokens in itertools.product(vocabulary,repeat=length):
                joint={c:F(1,2)*math.prod(probabilities[c][t] for t in tokens) for c in probabilities}
                expected={c:value/sum(joint.values()) for c,value in joint.items()}
                winner,actual=predict(model,tokens)
                for c in actual:self.assertAlmostEqual(actual[c],float(expected[c]),places=12)
                if joint['promo']!=joint['work']:
                    self.assertEqual(winner,max(joint,key=joint.get))
                for c in sums:sums[c]+=2*joint[c]
            self.assertEqual(sums,{'promo':1,'work':1})
        self.assertAlmostEqual(predict(model,['offer']*2)[1]['promo'],1600/1721,places=13)
        self.assertAlmostEqual(predict(model,['unknown'])[1]['promo'],10/21,places=13)

    def test_ordered_tokens_aggregate_to_multinomial_counts(self):
        p=(F(1,6),F(1,3),F(1,2))
        for n in range(6):
            count_mass=Counter()
            for sequence in itertools.product(range(3),repeat=n):
                counts=tuple(sequence.count(i) for i in range(3))
                count_mass[counts]+=math.prod(p[i] for i in sequence)
            for counts,mass in count_mass.items():
                coefficient=math.factorial(n)//math.prod(math.factorial(c) for c in counts)
                self.assertEqual(mass,coefficient*math.prod(q**c for q,c in zip(p,counts)))
            self.assertEqual(sum(count_mass.values()),1)

    def test_conditional_copy_and_pairwise_independence_countermodels(self):
        # A single copied signal: each class has only the 00 and 11 feature vectors.
        joint={(1,(1,1)):F(2,5),(1,(0,0)):F(1,10),
               (0,(1,1)):F(1,10),(0,(0,0)):F(2,5)}
        evidence=sum(p for (c,x),p in joint.items() if x==(1,1))
        self.assertEqual(joint[(1,(1,1))]/evidence,F(4,5))
        self.assertEqual(F(4,5)**2/(F(4,5)**2+F(1,5)**2),F(16,17))
        # Three pairwise-independent bits with an XOR constraint are not jointly independent.
        xor=[(a,b,a^b) for a,b in itertools.product((0,1),repeat=2)]
        for i,j in itertools.combinations(range(3),2):
            for a,b in itertools.product((0,1),repeat=2):
                self.assertEqual(sum(row[i]==a and row[j]==b for row in xor),1)
        self.assertEqual(F(sum(row==(0,0,0) for row in xor),4),F(1,4))
        self.assertNotEqual(F(1,4),F(1,2)**3)

    def test_bernoulli_presence_includes_absence(self):
        q={'A':(F(4,5),F(9,10)),'B':(F(3,5),F(1,10))}
        likelihood={c:{} for c in q}
        for c,probabilities in q.items():
            for bits in itertools.product((0,1),repeat=2):
                likelihood[c][bits]=math.prod(p if b else 1-p for p,b in zip(probabilities,bits))
            self.assertEqual(sum(likelihood[c].values()),1)
        # First feature alone favors A, but absence of the second strongly favors B.
        self.assertGreater(q['A'][0],q['B'][0])
        self.assertLess(likelihood['A'][(1,0)],likelihood['B'][(1,0)])

    def test_nb_domains_vocabulary_and_numerical_limits(self):
        fit=self.nb['fit_multinomial'];predict=self.nb['predict_multinomial'];model=self.nb['model']
        before=(model[1].copy(),{c:table.copy() for c,table in model[2].items()})
        predict(model,['never_seen','never_seen'])
        self.assertEqual(model[1],before[0]);self.assertEqual(model[2],before[1])
        winner,probabilities=predict(model,['offer']*2000)
        self.assertEqual(winner,'promo');self.assertAlmostEqual(sum(probabilities.values()),1)
        self.assertTrue(all(math.isfinite(x) for x in probabilities.values()))
        docs=[d.split() for d in ['offer offer now','offer free','meeting now','meeting agenda']]
        labels=['promo','promo','work','work']
        permuted=fit([d[::-1] for d in docs[::-1]],labels[::-1])
        for tokens in [[],['meeting','now'],['unknown','offer']]:
            self.assertEqual(predict(model,tokens),predict(permuted,tokens[::-1]))
        for args in [([],[]),([['word']],[]),([['word']],['A'],0),([['word']],['A'],-1),([['word']],['A'],.5),(['word'],['A'])]:
            with self.assertRaises(ValueError):fit(*args)
        for tokens in ['unsegmented', [1], ['']]:
            with self.assertRaises(ValueError):predict(model,tokens)

    def test_knn_heap_matches_independent_complete_sort(self):
        fit=self.knn['fit_knn'];query=self.knn['query_knn'];rng=random.Random(820)
        for n in range(1,10):
            for d in range(1,5):
                x=[tuple(F(rng.randrange(-4,5)) for _ in range(d)) for _ in range(n)]
                labels=[rng.choice(['A','B','C']) for _ in x]
                test=tuple(F(rng.randrange(-4,5)) for _ in range(d))
                for standardized in [False,True]:
                    model=fit(x,labels,standardize=standardized)
                    # Pairwise difference identity estimates the population variance without centering.
                    scales=[sum((a[j]-b[j])**2 for a in x for b in x)/(2*n*n) for j in range(d)]
                    scales=[s if standardized and s else F(1) for s in scales]
                    expected=sorted((sum((a-b)**2/s for a,b,s in zip(row,test,scales)),i) for i,row in enumerate(x))
                    for k in range(1,n+1):
                        votes=Counter(labels[i] for distance,i in expected[:k])
                        winner=min(votes,key=lambda c:(-votes[c],c))
                        self.assertEqual(query(model,test,k),(winner,expected[:k]))

    def test_knn_scaling_ties_and_invariance(self):
        fit=self.knn['fit_knn'];query=self.knn['query_knn']
        points=[(1,1000),(3,0)];labels=['A','B']
        self.assertEqual(query(fit(points,labels),(0,0),1),('B',[(9,1)]))
        self.assertEqual(query(fit(points,labels,True),(0,0),1),('A',[(5,0)]))
        original=[(0,1),(2,4),(3,-1),(5,2)];label=['A','A','B','B'];test=(1,2)
        model=fit(original,label,True)
        transformed=[(-3*x+7,20*y-5) for x,y in original]
        changed=fit(transformed,label,True)
        for k in range(1,5):self.assertEqual(query(model,test,k),query(changed,(4,35),k))
        tie=fit([(-1,0),(1,0),(0,1)],['C','B','A'])
        self.assertEqual(query(tie,(0,0),1)[0],'C')
        self.assertEqual(query(tie,(0,0),3)[0],'A')
        majority=fit([(0,),(2,),(5,)],['A','B','A'])
        for x in [-100,0,3,100]:self.assertEqual(query(majority,(x,),3)[0],'A')

    def test_knn_self_match_and_valid_domains(self):
        fit=self.knn['fit_knn'];query=self.knn['query_knn']
        # Leave one row out by identity: another zero-distance point remains legitimate.
        x=[(0,),(0,),(2,)];y=['A','B','A']
        self.assertEqual(query(fit(x,y),x[0],1)[0],'A')
        self.assertEqual(query(fit(x[1:],y[1:]),x[0],1)[0],'B')
        constant=fit([(3,0),(3,2)],['A','B'],True)
        self.assertEqual(constant[2],(1,1))
        self.assertEqual(query(constant,(3,0),1)[0],query(constant,(1000,0),1)[0])
        for points,labels in [([],[]),([()],['A']),([(1,),(1,2)],['A','B']),([(1.,)],['A']),([(1,)],[''])]:
            with self.assertRaises(ValueError):fit(points,labels)
        model=fit([(0,),(1,)],['A','B'])
        for q,k in [((0,),0),((0,),3),((0,),True),((0,1),1),((.5,),1)]:
            with self.assertRaises(ValueError):query(model,q,k)
        with self.assertRaises(ValueError):fit([(0,)],['A'],'yes')

    def test_nn_noise_risk_and_cube_volume(self):
        # No feature information: an independently chosen training label retains label noise.
        probabilities={0:F(1,5),1:F(4,5)}
        risk=sum(p*q for a,p in probabilities.items() for b,q in probabilities.items() if a!=b)
        self.assertEqual(risk,F(8,25));self.assertGreater(risk,F(1,5))
        self.assertEqual(risk,2*F(1,5)*(1-F(1,5)))
        self.assertAlmostEqual(.01**(1/2),.1)
        self.assertAlmostEqual(.01**(1/10),.6309573444801932)
        self.assertAlmostEqual(.01**(1/100),.954992586021436)


if __name__=='__main__':unittest.main()
