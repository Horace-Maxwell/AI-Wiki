from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import copy,math,re,runpy,unittest
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'empirical-risk.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
EXPECTED_STDOUT=re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n'
N={'__name__':'article_example'}
exec(CODE,N)
M=N



def histogram_oracle(hypotheses,sample):
    counts=Counter(sample);n=len(sample);loss={}
    for name,predictions in hypotheses:
        bits=sum(v<<i for i,v in enumerate(predictions))
        loss[name]=F(sum(c for (x,y),c in counts.items() if (bits>>x&1)^y),n)
    minimum=min(loss.values())
    winners=tuple(name for name,_ in hypotheses if loss[name]==minimum)
    return loss,minimum,winners


class EmpiricalRiskTests(unittest.TestCase):
    def check(self,H,sample):
        loss,minimum,winners=histogram_oracle(H,sample);r=M['erm'](H,sample)
        self.assertEqual(dict(r['risks']),loss);self.assertEqual(r['minimum'],minimum)
        self.assertEqual(r['minimizers'],winners);self.assertEqual(r['chosen'],winners[0])
        return r

    def test_main_and_population(self):
        r=self.check(M['H'],M['SAMPLE'])
        self.assertEqual(r['chosen'],'none')
        self.assertEqual(tuple(risk for _,risk in r['risks']),(F(0),F(1,4),F(1,4),F(1)))
        risk=dict(M['population_risks'](M['H'],M['POPULATION']))
        self.assertEqual(tuple(risk.values()),(F(1,3),F(1,2),F(1,6),F(2,3)))
        self.assertEqual(risk[r['chosen']]-min(risk.values()),F(1,6))

    def test_all_eighty_one_sample_histories(self):
        pop=dict(M['population_risks'](M['H'],M['POPULATION']))
        masses=(F(1,2),F(1,3),F(1,6));labels=(0,1,0)
        total=F();bad=F();epsilon=math.sqrt(math.log(160)/8)
        for xs in product(range(3),repeat=4):
            sample=tuple((x,labels[x]) for x in xs);r=self.check(M['H'],sample)
            mass=math.prod(masses[x] for x in xs);total+=mass
            gap=max(abs(dict(r['risks'])[h]-pop[h]) for h in pop)
            if float(gap)>epsilon:bad+=mass
            # Deterministic ERM inequality using the actual uniform deviation.
            self.assertLessEqual(pop[r['chosen']]-min(pop.values()),2*gap)
            for h,empirical in r['risks']:
                eta=empirical-r['minimum']
                self.assertLessEqual(pop[h]-min(pop.values()),2*gap+eta)
        self.assertEqual(total,1);self.assertEqual(bad,F(1,1296));self.assertLess(bad,F(1,20))

    def test_all_binary_functions_and_noisy_pairs(self):
        H=tuple((str(bits),tuple(bits>>x&1 for x in range(3))) for bits in range(8))
        pairs=tuple(product(range(3),range(2)))
        for sample in product(pairs,repeat=2):self.check(H,sample)
        contradictory=self.check(H,((0,0),(0,1)))
        self.assertEqual(contradictory['minimum'],F(1,2));self.assertEqual(len(contradictory['minimizers']),8)

    def test_ties_and_order(self):
        first=self.check(M['H'],((0,0),));last=self.check(M['H'][::-1],((0,0),))
        self.assertEqual(first['minimizers'],('none','high-only','from-middle'))
        self.assertEqual(first['chosen'],'none');self.assertEqual(last['chosen'],'from-middle')
        risk=dict(M['population_risks'](M['H'],M['POPULATION']))
        self.assertNotEqual(risk[first['chosen']],risk[last['chosen']])

    def test_repeated_data_mass_and_no_mutation(self):
        H=[(name,list(pred)) for name,pred in M['H']];sample=list(M['SAMPLE']);before=copy.deepcopy((H,sample))
        self.assertEqual(M['erm'](H,sample),M['erm'](H,sample*3));self.assertEqual((H,sample),before)
        split=((0,0,1,4),(0,0,1,4),(1,1,1,3),(2,0,1,6),(0,1,0,7))
        self.assertEqual(M['population_risks'](H,split),M['population_risks'](H,M['POPULATION']))
        # Copying one Bernoulli outcome 100 times leaves deviation 1/2 with probability one.
        claimed_iid_bound=2*math.exp(-2*100*.49**2)
        self.assertLess(claimed_iid_bound,1e-20)
        for label in (0,1):
            result=M['erm']((('zero',(0,)),('one',(1,))),[(0,label)]*100)
            self.assertTrue(all(abs(r-F(1,2))==F(1,2) for _,r in result['risks']))

    def test_bound_arithmetic(self):
        eps=math.sqrt(math.log(2*4/.05)/(2*4))
        self.assertAlmostEqual(eps,.796490255,8);self.assertGreater(2*eps,1)
        sufficient=math.ceil(2*math.log(160)/(.2**2))
        self.assertEqual(sufficient,254)
        self.assertLessEqual(2*math.sqrt(math.log(160)/(2*sufficient)),.2)

    def test_hypothesis_and_sample_errors(self):
        bad=[([],[(0,0)]),([('x',())],[(0,0)]),([('',(0,))],[(0,0)]),
             ([('x',(0,)),('x',(1,))],[(0,0)]),([('x',(0,)),('y',(0,))],[(0,0)]),
             ([('x',(0,)),('y',(0,1))],[(0,0)]),([('x',(True,))],[(0,0)]),
             (M['H'],[]),(M['H'],[(3,0)]),(M['H'],[(True,0)]),
             (M['H'],[(0,False)]),(M['H'],[(0,2)]),(M['H'],'bad')]
        for H,S in bad:
            with self.assertRaises(ValueError):M['erm'](H,S)

    def test_population_errors(self):
        for dist in [[],[(0,0,1,2)],[(0,0,-1,1)],[(0,0,1,0)],[(0,0,True,1)],
                     [(0,0,1.,1)],[(4,0,1,1)],[(0,False,1,1)],[(0,0,1)]]:
            with self.assertRaises(ValueError):M['population_risks'](M['H'],dist)
        noisy=((0,0,1,2),(0,1,1,2))
        self.assertTrue(all(r==F(1,2) for _,r in M['population_risks'](M['H'],noisy)))

    def test_bilingual_contract(self):
        docs=DOCS
        for d in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',d,re.S)[1],CODE.rstrip())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':unittest.main()
