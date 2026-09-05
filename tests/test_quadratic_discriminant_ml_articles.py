from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal, getcontext, localcontext
from math import atan2, cos, sin, hypot, exp, fsum, log
import contextlib, copy, io, random, re, unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'quadratic-discriminant.mdx').read_text()


def fence(lang,kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python')
N={'__name__':'article'}
exec(CODE,N)


def reference(records,point,ridge,weights=None):
    groups={label:[(F(u),F(v)) for c,u,v in records if c==label]
            for label in sorted({r[0] for r in records})}
    scores=[];moments=[];distances=[]
    weights=weights or {k:len(v) for k,v in groups.items()}
    for label,rows in groups.items():
        m=tuple(sum(row[j] for row in rows)/len(rows) for j in range(2))
        centered=[(u-m[0],v-m[1]) for u,v in rows]
        a=sum(u*u for u,v in centered)/len(rows)+F(ridge)
        b=sum(u*v for u,v in centered)/len(rows)
        c=sum(v*v for u,v in centered)/len(rows)+F(ridge)
        moments.append((m,(a,b,c)))
        # Independent orthogonal eigendecomposition: no explicit inverse,
        # two-by-two distance numerator or second-moment subtraction.
        af,bf,cf=map(float,(a,b,c));angle=atan2(2*bf,af-cf)/2
        plus=(af+cf+hypot(af-cf,2*bf))/2
        minus=(af+cf-hypot(af-cf,2*bf))/2
        u,v=(float(F(point[j])-m[j]) for j in range(2))
        first=cos(angle)*u+sin(angle)*v
        second=-sin(angle)*u+cos(angle)*v
        q=first*first/plus+second*second/minus
        prior=F(weights[label])/sum(weights.values())
        scores.append(log(float(prior))-(log(plus)+log(minus)+q)/2)
        distances.append(q)
    masses=[exp(s-max(scores)) for s in scores]
    return moments,distances,scores,tuple(m/fsum(masses) for m in masses)


class QDATests(unittest.TestCase):
    def fixture(self):
        corners=((-1,-1),(-1,1),(1,-1),(1,1))
        return tuple(('A',u,v) for u,v in corners)+tuple(('B',2*u,2*v) for u,v in corners)

    def test_volume_counterexample_and_circle(self):
        model=N['fit_qda'](self.fixture())
        self.assertEqual(tuple(r['determinant'] for r in model),(1,16))
        center=N['classify'](model,(0,0))
        self.assertAlmostEqual(float(center['probabilities'][0]),.8,14)
        near=N['classify'](model,(1,0));far=N['classify'](model,(2,0))
        self.assertEqual(near['squared_distances'],(1,F(1,4)))
        self.assertEqual((near['label'],far['label']),('A','B'))
        for point in ((0,0),(1,0),(2,0),(-2,0),(1,2)):
            answer=N['classify'](model,point)
            with localcontext(N['context']()):gap=answer['scores'][1]-answer['scores'][0]
            expected=3*sum(x*x for x in point)/8-log(4)
            self.assertAlmostEqual(float(gap),expected,13)

    def test_eigen_density_reference(self):
        rng=random.Random(513)
        corners=((-1,-1),(-1,1),(1,-1),(1,1))
        for seed in range(3):
            for K in (2,3):
                for ridge in (0,F(1,3)):
                    rows=[]
                    for k in range(K):
                        x0,y0=rng.randint(-2,2),rng.randint(-2,2)
                        rows.extend((chr(65+k),x0+(k+1)*u+v,y0+(k+2)*v) for u,v in corners)
                    weights={chr(65+k):k+1 for k in range(K)}
                    model=N['fit_qda'](rows,ridge,weights)
                    for _ in range(4):
                        point=(rng.randint(-3,3),rng.randint(-3,3))
                        moments,distances,scores,probs=reference(rows,point,ridge,weights)
                        got=N['classify'](model,point)
                        for k,row in enumerate(model):
                            self.assertEqual((row['mean'],row['covariance']),moments[k])
                            self.assertAlmostEqual(float(got['squared_distances'][k]),distances[k],10)
                            self.assertAlmostEqual(float(got['scores'][k]),scores[k],10)
                            self.assertAlmostEqual(float(got['probabilities'][k]),probs[k],12)

    def test_prior_region_removal_and_ties(self):
        records=self.fixture()
        model=N['fit_qda'](records,prior_weights={'A':1,'B':8})
        for point in ((0,0),(1,0),(-3,2),(100,100)):
            self.assertEqual(N['classify'](model,point)['label'],'B')
        same=tuple(('B',u,v) for c,u,v in records[:4])+records[:4]
        model=N['fit_qda'](same)
        self.assertEqual(tuple(row['label'] for row in model),('A','B'))
        self.assertEqual(N['classify'](model,(2,3))['probabilities'],(Decimal('.5'),Decimal('.5')))
        self.assertEqual(N['classify'](model,(2,3))['label'],'A')

    def test_common_covariance_reduces_to_affine_gap(self):
        records=self.fixture()[:4]+tuple(('B',u+3,v-1) for c,u,v in self.fixture()[:4])
        model=N['fit_qda'](records,prior_weights={'A':2,'B':3})
        for point in ((0,0),(1,2),(-2,4)):
            row=N['classify'](model,point)
            with localcontext(N['context']()):gap=row['scores'][1]-row['scores'][0]
            self.assertAlmostEqual(float(gap),3*point[0]-point[1]-5+log(1.5),13)

    def test_affine_invariance_and_duplicate_records(self):
        records=self.fixture();weights={'A':2,'B':3}
        transform=lambda u,v:(2*u+v+100,v-7)
        moved=tuple((k,*transform(u,v)) for k,u,v in records)
        first=N['fit_qda'](records,prior_weights=weights)
        second=N['fit_qda'](moved,prior_weights=weights)
        for point in ((0,0),(1,0),(2,3)):
            a=N['classify'](first,point);b=N['classify'](second,transform(*point))
            self.assertEqual(a['squared_distances'],b['squared_distances'])
            self.assertEqual(a['label'],b['label'])
            for u,v in zip(a['probabilities'],b['probabilities']):
                self.assertAlmostEqual(float(u),float(v),14)
        repeated=N['fit_qda'](records*3,prior_weights=weights)
        for a,b in zip(first,repeated):
            for key in ('mean','empirical','covariance','determinant','prior','log_scale'):
                self.assertEqual(a[key],b[key])

    def test_singular_class_and_ridge(self):
        sparse=self.fixture()[:4]+(('B',0,0),('B',1,1))
        with self.assertRaises(ValueError):N['fit_qda'](sparse)
        regular=N['fit_qda'](sparse,ridge=F(1,2))
        self.assertEqual(regular[1]['empirical'],(F(1,4),)*3)
        self.assertEqual(regular[1]['determinant'],F(1,2))
        single=N['fit_qda']((('A',0,0),('B',1,1)),ridge=1)
        self.assertEqual(tuple(r['covariance'] for r in single),((1,0,1),)*2)
        with self.assertRaises(ValueError):N['fit_qda']((('A',0,0),('B',1,1)))

    def test_exact_large_shift_and_decimal_context(self):
        records=self.fixture();shift=10**40
        moved=tuple((k,u+shift,v-shift) for k,u,v in records)
        first=N['fit_qda'](records);second=N['fit_qda'](moved)
        self.assertEqual(tuple(r['empirical'] for r in first),tuple(r['empirical'] for r in second))
        self.assertEqual(N['classify'](first,(1,0)),N['classify'](second,(1+shift,-shift)))
        with localcontext() as ctx:
            ctx.prec=7
            self.assertEqual(N['classify'](N['fit_qda'](records),(1,0)),N['classify'](first,(1,0)))
        tiny=N['fit_qda'](records,prior_weights={'A':1,'B':F(1,10**400)})
        self.assertGreater(N['classify'](tiny,(0,0))['probabilities'][1],0)

    def test_input_contract_and_preservation(self):
        records=[list(row) for row in self.fixture()];before=copy.deepcopy(records)
        weights={'A':F(1,3),'B':F(2,3)};old=copy.deepcopy(weights)
        model=N['fit_qda'](records,prior_weights=weights)
        self.assertEqual(records,before);self.assertEqual(weights,old)
        for invalid in ((),(('A',1,2),),((1,1,2),('B',1,2)),(('A',1),('B',1,2)),
                        (('A',1,2,3),('B',1,2)),(('A',True,2),('B',1,2)),
                        (('A',1.,2),('B',1,2)),(('',1,2),('B',1,2)),'bad'):
            with self.assertRaises(ValueError):N['fit_qda'](invalid,ridge=1)
        for ridge in (-1,1.,True,'1'):
            with self.assertRaises(ValueError):N['fit_qda'](records,ridge)
        for w in ({'A':0,'B':1},{'A':-1,'B':1},{'A':1},{'A':1,'B':1,'C':1},
                  {'A':1.,'B':1},{'A':True,'B':1}):
            with self.assertRaises(ValueError):N['fit_qda'](records,prior_weights=w)
        for point in ((),(1,),(1,2,3),(True,1),(1.,2),'bad'):
            with self.assertRaises(ValueError):N['classify'](model,point)

    def test_bilingual_program_output_and_structure(self):
        output=io.StringIO()
        with contextlib.redirect_stdout(output):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(output.getvalue(),fence('en','text')+'\n')
        self.assertEqual(CODE,fence('zh','python'))
        self.assertEqual(fence('en','text'),fence('zh','text'))
        texts=[article_text(lang) for lang in ('en','zh')]
        for text in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',text)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',texts[0],re.S),re.findall(r'\$\$(.*?)\$\$',texts[1],re.S))


if __name__=='__main__':unittest.main()
