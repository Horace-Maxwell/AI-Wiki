from pathlib import Path
from fractions import Fraction as F
from itertools import combinations, product
from math import exp, fsum, log
import contextlib, copy, io, random, re, unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'linear-discriminant-analysis.mdx').read_text()


def fence(lang, kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python')
N={'__name__':'article'}
exec(CODE,N)


def invert(matrix):
    # Rational Gauss-Jordan elimination, not Cholesky or triangular solving.
    d=len(matrix)
    a=[list(row)+[F(i==j) for j in range(d)] for i,row in enumerate(matrix)]
    for j in range(d):
        pivot=next(i for i in range(j,d) if a[i][j])
        a[j],a[pivot]=a[pivot],a[j]
        z=a[j][j];a[j]=[v/z for v in a[j]]
        for i in range(d):
            if i!=j:
                z=a[i][j];a[i]=[v-z*w for v,w in zip(a[i],a[j])]
    return [row[d:] for row in a]


def oracle(X,y,queries,ridge,weights=None):
    classes=sorted(set(y));d=len(X[0]);n=len(X)
    groups={k:[tuple(map(F,row)) for row,c in zip(X,y) if c==k] for k in classes}
    means={k:tuple(sum(row[j] for row in group)/len(group) for j in range(d))
           for k,group in groups.items()}
    # The sum of within-class pairwise outer differences divided by the
    # class count equals centered scatter; this does not reuse residual code.
    cov=[[sum((a[i]-b[i])*(a[j]-b[j])/len(group)
              for group in groups.values() for a,b in combinations(group,2))/n
          for j in range(d)] for i in range(d)]
    A=[[cov[i][j]+(F(ridge) if i==j else 0) for j in range(d)] for i in range(d)]
    inverse=invert(A)
    prior=weights or {k:len(groups[k]) for k in classes}
    prior={k:F(prior[k])/sum(prior.values()) for k in classes}
    reports=[]
    for row in queries:
        scores=[]
        for k in classes:
            delta=[F(x)-m for x,m in zip(row,means[k])]
            squared=sum(delta[i]*inverse[i][j]*delta[j] for i in range(d) for j in range(d))
            scores.append(-float(squared)/2+log(float(prior[k])))
        masses=[exp(s-max(scores)) for s in scores]
        reports.append((scores,tuple(m/fsum(masses) for m in masses)))
    return means,cov,inverse,reports


class LDATests(unittest.TestCase):
    def fixture(self):
        spread=((2,1),(-2,-1),(0,1),(0,-1))
        return spread+tuple((x+2,y) for x,y in spread),('A',)*4+('B',)*4

    def test_known_covariance_scores_and_prior(self):
        X,y=self.fixture();m=N['fit_lda'](X,y)
        self.assertEqual(m['means'],((0,0),(2,0)))
        self.assertEqual(m['covariance'],((2,1),(1,1)))
        self.assertEqual(m['priors'],(.5,.5))
        equal=N['predict'](m,((1.5,1),))[0]
        self.assertEqual(equal['label'],'A')
        self.assertAlmostEqual(equal['scores'][1]-equal['scores'][0],-1)
        weighted=N['fit_lda'](X,y,prior_weights={'A':1,'B':4})
        pred=N['predict'](weighted,((1.5,1),))[0]
        self.assertEqual(pred['label'],'B')
        self.assertAlmostEqual(pred['probabilities'][1],4/(4+exp(1)))
        for key in ('means','covariance','regularized','coefficients'):
            self.assertEqual(m[key],weighted[key])

    def test_rational_pairwise_covariance_and_density_oracle(self):
        rng=random.Random(119)
        for d,K,ridge in product((1,2,3),(2,3),(0,F(1,4))):
            X=[];y=[]
            for k in range(K):
                center=[rng.randint(-3,3) for _ in range(d)]
                X.append(center);y.append(chr(65+k))
                for j in range(d):
                    for sign in (-1,1):
                        row=center[:];row[j]+=sign*(j+1)
                        if d>1:row[(j+1)%d]+=sign
                        X.append(row);y.append(chr(65+k))
            queries=[[rng.randint(-4,4) for _ in range(d)] for _ in range(4)]
            weights={chr(65+k):k+1 for k in range(K)}
            means,cov,inverse,expected=oracle(X,y,queries,ridge,weights)
            model=N['fit_lda'](X,y,float(ridge),weights)
            for i in range(d):
                for j in range(d):self.assertAlmostEqual(model['covariance'][i][j],float(cov[i][j]),11)
            for k,mean in enumerate(means.values()):
                for j in range(d):
                    self.assertAlmostEqual(model['means'][k][j],float(mean[j]),11)
                    target=sum(inverse[j][l]*mean[l] for l in range(d))
                    self.assertAlmostEqual(model['coefficients'][k][j],float(target),10)
            for got,(scores,probs) in zip(N['predict'](model,queries),expected):
                for j in range(K):
                    self.assertAlmostEqual(got['scores'][j]-got['scores'][0],scores[j]-scores[0],9)
                    self.assertAlmostEqual(got['probabilities'][j],probs[j],11)
                if max(scores)-sorted(scores)[-2]>1e-8:
                    self.assertEqual(got['label'],model['classes'][max(range(K),key=scores.__getitem__)])

    def test_affine_change_and_row_replication(self):
        X,y=self.fixture();Q=((1.5,1),(-2,3),(4,2))
        transform=lambda row:(2*row[0]+row[1]+10,row[1]-3)
        original=N['fit_lda'](X,y,prior_weights={'A':2,'B':3})
        changed=N['fit_lda'](tuple(map(transform,X)),y,prior_weights={'A':20,'B':30})
        for a,b in zip(N['predict'](original,Q),N['predict'](changed,tuple(map(transform,Q)))):
            self.assertEqual(a['label'],b['label'])
            for p,q in zip(a['probabilities'],b['probabilities']):self.assertAlmostEqual(p,q,11)
        repeated=N['fit_lda'](X*3,y*3,prior_weights={'A':2,'B':3})
        for key in ('means','covariance','priors'):
            self.assertEqual(original[key],repeated[key])

    def test_singular_singletons_and_pivot_guard(self):
        for X,y in ((((0,0),(1,1)),('A','B')),
                    (((0,0),(1,1),(2,2),(3,3)),('A','A','B','B'))):
            with self.assertRaises(ValueError):N['fit_lda'](X,y)
            model=N['fit_lda'](X,y,ridge=.5)
            self.assertEqual(len(N['predict'](model,X)),len(X))
        X=((-1,0),(1,0),(0,1e-8),(0,-1e-8))*2
        with self.assertRaises(ValueError):N['fit_lda'](X,('A',)*4+('B',)*4)
        self.assertEqual(N['fit_lda'](X,('A',)*4+('B',)*4,ridge=.01)['dimension'],2)

    def test_ties_class_order_empty_batch_and_inputs_unchanged(self):
        X=[[-1],[1],[-1],[1]];y=['B','B','A','A'];weights={'B':1,'A':1}
        before=copy.deepcopy((X,y,weights))
        model=N['fit_lda'](X,y,prior_weights=weights)
        self.assertEqual(model['classes'],('A','B'))
        self.assertEqual(N['predict'](model,[[0]])[0]['label'],'A')
        self.assertEqual(N['predict'](model,[]),())
        self.assertEqual((X,y,weights),before)
        # Identical means leave priors as the only class distinction.
        unequal=N['fit_lda'](X,y,prior_weights={'A':1,'B':2})
        self.assertTrue(all(r['label']=='B' for r in N['predict'](unequal,[[-3],[0],[4]])))

    def test_covariance_denominator_and_ridge_units(self):
        X,y=self.fixture();query=((1.5,1),)
        ml=N['fit_lda'](X,y,prior_weights={'A':1,'B':2.5})
        modified=copy.deepcopy(ml)
        factor=len(X)/(len(X)-len(set(y)))
        modified['coefficients']=tuple(tuple(v/factor for v in c) for c in ml['coefficients'])
        modified['offsets']=tuple((off-log(p))/factor+log(p) for off,p in zip(ml['offsets'],ml['priors']))
        # The log-prior ratio lies between 3/4 and 1: changing the
        # covariance denominator moves this query across the boundary.
        a=N['predict'](ml,query)[0];b=N['predict'](modified,query)[0]
        self.assertNotEqual(a['probabilities'],b['probabilities'])
        self.assertEqual((a['label'],b['label']),('A','B'))
        ridge=N['fit_lda'](X,y,ridge=.5)
        scaled=N['fit_lda'](tuple((10*x,z) for x,z in X),y,ridge=.5)
        a=N['predict'](ridge,query)[0];b=N['predict'](scaled,((15,1),))[0]
        self.assertGreater(abs(a['probabilities'][0]-b['probabilities'][0]),.001)

    def test_numeric_range_and_prior_edges(self):
        X,y=self.fixture()
        for weights in ({'A':0,'B':1},{'A':-1,'B':1},{'A':True,'B':1},
                        {'A':1},{'A':1,'B':2,'C':1},{'A':float('nan'),'B':1},
                        {'A':5e-324,'B':1e308}):
            with self.assertRaises(ValueError):N['fit_lda'](X,y,prior_weights=weights)
        model=N['fit_lda'](X,y,prior_weights={'A':1e308,'B':1e308})
        self.assertEqual(model['priors'],(.5,.5))
        # Preserve exactly constant tiny class means even when naive division
        # of each observation by its class count would underflow.
        tiny=N['fit_lda'](((5e-324,),)*4,('A','A','B','B'),ridge=1)
        self.assertEqual(tiny['means'],((5e-324,),(5e-324,)))
        for bad in (float('inf'),float('nan'),10**1000):
            with self.assertRaises(ValueError):N['fit_lda'](((bad,),(1,)),('A','B'),ridge=1)
        with self.assertRaises(ValueError):N['fit_lda'](((1e308,),(-1e308,),(0,)),('A','A','B'))

    def test_invalid_shapes_types_and_prediction(self):
        for X,y in (((),()),(((),()),('A','B')),(((1,),(2,)),('A',)),
                    (((1,),(2,)),('A','A')),(((1,),(2,3)),('A','B')),
                    (((True,),(2,)),('A','B')),(((1,),(2,)),('','B')),
                    (((1,),(2,)),(1,'B')),('12',('A','B'))):
            with self.assertRaises(ValueError):N['fit_lda'](X,y,ridge=1)
        X,y=self.fixture()
        for ridge in (-1,True,float('nan'),'1'):
            with self.assertRaises(ValueError):N['fit_lda'](X,y,ridge)
        model=N['fit_lda'](X,y)
        for query in ('bad',((1,),),((1,2,3),),((1,True),),((1,float('inf')),)):
            with self.assertRaises(ValueError):N['predict'](model,query)

    def test_complete_bilingual_program_and_stdout(self):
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
