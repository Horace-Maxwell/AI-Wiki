from pathlib import Path
from fractions import Fraction as F
from math import lcm
import contextlib,copy,io,itertools,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'cost-sensitive-learning.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'tested'};exec(CODE,N)


def ticket_reference(p,costs):
    n=lcm(*(v.denominator for v in p));outcomes=[y for y,value in enumerate(p) for _ in range(int(value*n))]
    risks=tuple(sum(row[y] for y in outcomes)/n for row in costs)
    return risks,tuple(i for i,risk in enumerate(risks) if risk==min(risks))


class CostSensitiveChecks(unittest.TestCase):
    def test_equal_probability_ticket_reference(self):
        queries=0
        for counts in ((1,2,3),(0,2,1),(1,0,0),(2,2,2)):
            p=tuple(F(n,sum(counts)) for n in counts)
            for base in range(6):
                costs=tuple(tuple(F((base+a*2+y*3)%7,1+a%2) for y in range(3)) for a in range(4))
                expected,winners=ticket_reference(p,costs);got=N['decide'](p,costs)
                self.assertEqual(got['risks'],expected);self.assertEqual(got['minimizers'],winners)
                self.assertEqual(got['action'],winners[0]);queries+=1
        self.assertEqual(queries,24)

    def test_binary_threshold_and_review_intersections(self):
        binary=((0,9),(1,0));review=binary+((F(3,10),F(3,10)),)
        for numerator in range(21):
            p=F(numerator,20);got=N['decide']((1-p,p),binary)
            self.assertEqual(got['minimizers'],(0,) if p<F(1,10) else (1,) if p>F(1,10) else (0,1))
        self.assertEqual(N['decide']((F(29,30),F(1,30)),review)['minimizers'],(0,2))
        self.assertEqual(N['decide']((F(3,10),F(7,10)),review)['minimizers'],(1,2))
        for p in (F(1,20),F(1,5),F(1,2)):
            self.assertEqual(N['decide']((1-p,p),review)['action'],2)
        self.assertEqual(N['decide']((1,0),review)['action'],0)
        self.assertEqual(N['decide']((0,1),review)['action'],1)

    def test_units_column_offsets_and_permutations(self):
        p=(F(1,6),F(1,3),F(1,2));costs=((0,3,8),(4,0,2),(1,2,1));base=N['decide'](p,costs)
        changed=tuple(tuple(100*v+j for j,v in enumerate(row)) for row in costs)
        got=N['decide'](p,changed);offset=sum(j*v for j,v in enumerate(p))
        self.assertEqual(got['minimizers'],base['minimizers']);self.assertEqual(got['risks'],tuple(100*r+offset for r in base['risks']))
        for order in itertools.permutations(range(3)):
            result=N['decide'](tuple(p[j] for j in order),tuple(tuple(row[j] for j in order) for row in costs))
            self.assertEqual(result,base)
        dominated=costs+(tuple(c+1 for c in costs[0]),)
        self.assertNotIn(3,N['decide'](p,dominated)['minimizers'])
        # A weakly worse row can tie when its only extra cost has probability zero.
        self.assertEqual(N['decide']((1,0),((0,1),(0,0)))['minimizers'],(0,1))

    def test_weighted_objective_stationarity_and_inversion(self):
        for numerator in range(1,12):
            p=F(numerator,12)
            for w0,w1 in ((1,1),(1,9),(3,2)):
                q=N['weighted_probability'](p,w0,w1)
                self.assertEqual(w0*(1-p)/(1-q)-w1*p/q,0)
                self.assertEqual(N['weighted_probability'](q,w0,w1,inverse=True),p)
                self.assertEqual(N['weighted_probability'](p,7*w0,7*w1),q)
                self.assertEqual(N['weighted_probability'](1-p,w1,w0),1-q)
        for p in (F(0),F(1),F(1,10**100)):
            self.assertEqual(N['weighted_probability'](N['weighted_probability'](p,1,9),1,9,inverse=True),p)
        q=N['weighted_probability'](F(1,20),1,9);self.assertEqual(q,F(9,28))
        self.assertEqual(N['decide']((1-q,q),((0,9),(1,0)))['action'],1)

    def test_inputs_and_complete_bilingual_example(self):
        p=[F(1,4),F(3,4)];c=[[0,9],[1,0]];before=copy.deepcopy((p,c));N['decide'](p,c);self.assertEqual((p,c),before)
        for args in (([],c),([1,1],c),([-1,2],c),([True,0],c),([.5,.5],c),(p,[]),(p,[[1]]),(p,[[-1,0]]),(p,[[False,1]]),(p,[[1.,0]])):
            with self.assertRaises(ValueError):N['decide'](*args)
        for args in ((F(1,2),0,1),(F(1,2),1,-1),(2,1,1),(True,1,1),(.5,1,1)):
            with self.assertRaises(ValueError):N['weighted_probability'](*args)
        with self.assertRaises(ValueError):N['weighted_probability'](F(1,2),1,1,inverse=1)
        self.assertEqual(N['decide']((1,),((7,),))['minimum'],7)
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        docs=[article_text(l) for l in ('en','zh')]
        for t in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',t,re.S)[1],CODE)
            self.assertEqual(re.search(r'```text\n(.*?)\n```',t,re.S)[1]+'\n',out.getvalue())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',t),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(t.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':unittest.main()
