"""Exact small active-sign systems independently check coordinate descent."""
from pathlib import Path
from fractions import Fraction as F
import contextlib,copy,io,itertools,json,math,random,re,unittest
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'elastic-net.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
EXPECTED_STDOUT=re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n'
N={'__name__':'article_example'}
exec(CODE,N)

STATS={'exact_fits':0,'sign_patterns':0}


def solve(matrix,rhs):
    n=len(rhs);a=[list(row)+[y] for row,y in zip(matrix,rhs)]
    for j in range(n):
        pivot=next((i for i in range(j,n) if a[i][j]),None)
        if pivot is None:return None
        a[j],a[pivot]=a[pivot],a[j];v=a[j][j];a[j]=[x/v for x in a[j]]
        for i in range(n):
            if i!=j:
                v=a[i][j];a[i]=[x-v*y for x,y in zip(a[i],a[j])]
    return tuple(a[i][-1] for i in range(n))


def exact_fit(X,y,lam,mix):
    # Centering only: all quantities stay rational. No coordinate updates.
    n=len(X);p=len(X[0]);means=[sum(F(row[j]) for row in X)/n for j in range(p)]
    ym=sum(map(F,y))/n;z=[[F(row[j])-means[j] for j in range(p)] for row in X];v=[F(t)-ym for t in y]
    a,b=lam*mix,lam*(1-mix)
    H=[[sum(row[j]*row[k] for row in z)/n+(b if j==k else 0) for k in range(p)] for j in range(p)]
    c=[sum(row[j]*t for row,t in zip(z,v))/n for j in range(p)]
    candidates=[]
    for signs in itertools.product((-1,0,1),repeat=p):
        STATS['sign_patterns']+=1;active=[j for j,s in enumerate(signs) if s]
        values=solve([[H[j][k] for k in active] for j in active],[c[j]-a*signs[j] for j in active])
        if values is None:continue
        w=[F(0)]*p
        for j,t in zip(active,values):w[j]=t
        if any(w[j]*signs[j]<=0 for j in active):continue
        g=[c[j]-sum(H[j][k]*w[k] for k in range(p)) for j in range(p)]
        if any(g[j]!=a*signs[j] if signs[j] else abs(g[j])>a for j in range(p)):continue
        objective=sum((t-sum(row[j]*w[j] for j in range(p)))**2 for row,t in zip(z,v))/(2*n)+a*sum(map(abs,w))+b*sum(t*t for t in w)/2
        candidates.append((tuple(w),ym-sum(m*t for m,t in zip(means,w)),objective))
    assert len(candidates)==1,candidates
    STATS['exact_fits']+=1
    return candidates[0]


class ElasticNetChecks(unittest.TestCase):
    def test_exact_active_sign_reference(self):
        rng=random.Random(50021)
        for _ in range(24):
            X=tuple(tuple(rng.randrange(-3,4) for _ in range(3)) for _ in range(5));y=tuple(rng.randrange(-5,6) for _ in X)
            lam=F(rng.choice((1,2,4)),2);mix=rng.choice((F(0),F(1,4),F(1,2),F(3,4)))
            w,c,obj=exact_fit(X,y,lam,mix)
            got=N['fit'](X,y,float(lam),float(mix),standardize=False,tol=1e-11)
            self.assertEqual(got['status'],'converged')
            for value,expected in zip(got['coef'],w):self.assertAlmostEqual(value,float(expected),delta=2e-8)
            self.assertAlmostEqual(got['intercept'],float(c),delta=2e-8)
            self.assertAlmostEqual(got['objective'],float(obj),delta=2e-8)

    def test_grouping_and_lasso_nonuniqueness(self):
        X=((-1,-1,-1),(-1,-1,1),(1,1,-1),(1,1,1));y=(7,7,13,13)
        en=N['fit'](X,y);lasso=N['fit'](X,y,l1_ratio=1)
        self.assertEqual(lasso['weights'],(2.0,0.0,0.0))
        for got,expected in zip(en['weights'],(1,1,0)):self.assertAlmostEqual(got,expected,delta=1e-9)
        w,intercept,obj=exact_fit(X,y,F(1),F(1,2));self.assertEqual(w,(F(1),F(1),F(0)))
        self.assertEqual(intercept,10);self.assertEqual(obj,2)
        # Every nonnegative split summing to 2 has the same Lasso objective.
        for first in (F(0),F(1,2),F(1),F(2)):
            candidate=(first,2-first,F(0))
            residual=[F(value-10)-sum(F(x)*w for x,w in zip(row,candidate)) for row,value in zip(X,y)]
            objective=sum(r*r for r in residual)/8+sum(map(abs,candidate))
            self.assertEqual(objective,F(5,2))
            self.assertEqual(float(objective),lasso['objective'])
        self.assertTrue(all(abs(a-b)<1e-8 for a,b in zip(N['predict'](en,X),N['predict'](lasso,X))))

    def test_near_collinearity_bound_with_conditions(self):
        x=(-1,-1,1,1);z=(-1,1,-1,1);X=tuple((u,u+0.1*v) for u,v in zip(x,z));y=tuple(3*u for u in x)
        model=N['fit'](X,y,tol=1e-12);w=model['weights'];self.assertGreater(w[0]*w[1],0)
        columns=[[(row[j]-model['means'][j])/model['scales'][j] for row in X] for j in range(2)]
        corr=sum(a*b for a,b in zip(*columns))/4
        residual=[a-b for a,b in zip(y,N['predict'](model,X))]
        bound=math.sqrt(sum(r*r for r in residual)/4)*math.sqrt(2*(1-corr))/0.5
        self.assertLessEqual(abs(w[0]-w[1]),bound+1e-10)
        negative=N['fit'](tuple((u,-u) for u in x),y)
        self.assertAlmostEqual(negative['weights'][0],-negative['weights'][1],delta=1e-9)

    def test_intercept_scaling_and_replication(self):
        X=((-1,-1),(-1,1),(1,-1),(1,1));y=(6,8,12,14)
        original=N['fit'](X,y);changed=tuple((1000*a+7,b-3) for a,b in X)
        shifted=N['fit'](changed,tuple(v+5 for v in y))
        for a,b in zip(N['predict'](original,X),N['predict'](shifted,changed)):self.assertAlmostEqual(a+5,b,delta=1e-9)
        self.assertAlmostEqual(original['coef'][0]/1000,shifted['coef'][0],delta=1e-12)
        repeated=N['fit'](X+X,y+y)
        for a,b in zip(original['weights'],repeated['weights']):self.assertAlmostEqual(a,b,delta=1e-12)
        constant=N['fit'](((1,5),(2,5),(3,5)),(2,4,6))
        self.assertEqual(constant['coef'][1],0)
        self.assertEqual(N['fit'](((),()),(2,4))['intercept'],3)
        self.assertEqual(N['fit'](((7,),),(20,))['intercept'],20)
        tiny=5e-324
        self.assertEqual(N['fit'](((),()),(tiny,tiny))['intercept'],tiny)

    def test_stopping_and_zero_threshold(self):
        X=((-1,-1),(1,1));y=(-3,3)
        zero=N['fit'](X,y,max_sweeps=0);self.assertEqual(zero['status'],'max-iterations');self.assertEqual(zero['sweeps'],0)
        one=N['fit'](X,y,max_sweeps=1);self.assertEqual(one['status'],'max-iterations');self.assertGreater(one['kkt_error'],0.5)
        finished=N['fit'](X,y);self.assertEqual(finished['status'],'converged');self.assertLessEqual(finished['kkt_error'],1e-10)
        self.assertEqual(N['fit'](X,y,lam=10,max_sweeps=0)['status'],'converged')
        self.assertEqual(N['soft'](0.5,0.5),0)
        self.assertEqual(N['soft'](-2,0.5),-1.5)

    def test_invalid_and_numerical_range(self):
        for X,y in [([],[]),([[1],[1,2]],[1,2]),([[1]],[1,2]),([[True]],[1]),([[float('nan')]],[1]),([[1]],['1'])]:
            with self.assertRaises(ValueError):N['fit'](X,y)
        for kw in [dict(lam=0),dict(lam=-1),dict(l1_ratio=2),dict(l1_ratio=True),dict(tol=0),dict(max_sweeps=True),dict(standardize=1),dict(lam=5e-324)]:
            with self.assertRaises(ValueError):N['fit'](((-1,),(1,)),(-1,1),**kw)
        for X in [((1e308,),(-1e308,)),((1e-300,),(-1e-300,))]:
            with self.assertRaises(ValueError):N['fit'](X,(-1,1))
        model=N['fit'](((1,),(2,)),(1,2))
        with self.assertRaises(ValueError):N['predict'](model,[(1,2)])
        with self.assertRaises(ValueError):N['predict'](model,[(float('inf'),)])
        self.assertEqual(N['predict'](model,[]),())

    def test_inputs_and_full_stdout(self):
        X=[[-1,-1],[1,1]];y=[-3,3];before=copy.deepcopy((X,y))
        model=N['fit'](X,y);self.assertEqual((X,y),before)
        frozen=copy.deepcopy(model);N['predict'](model,X);self.assertEqual(model,frozen)
        output=io.StringIO()
        with contextlib.redirect_stdout(output):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(output.getvalue(),EXPECTED_STDOUT)

    def test_bilingual_contract(self):
        docs=DOCS
        for text in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',text,re.S)[1],CODE.rstrip())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
            self.assertEqual(json.loads(text.split('---',2)[1])['review'],'checked')
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':unittest.main()
