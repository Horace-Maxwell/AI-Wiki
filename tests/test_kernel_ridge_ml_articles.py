from pathlib import Path
from fractions import Fraction as F
from itertools import product
import contextlib,copy,io,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'kernel-ridge.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
A={'__name__':'article'};exec(CODE,A)
def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def feature(x):
    z=(F(1),F(x[0]),F(x[1]));return tuple(a*b for a in z for b in z)
def solve(a,b):
    a=[list(map(F,row))+[F(v)] for row,v in zip(a,b)]
    for j in range(len(a)):
        p=next(i for i in range(j,len(a)) if a[i][j]);a[j],a[p]=a[p],a[j]
        v=a[j][j];a[j]=[x/v for x in a[j]]
        for i in range(len(a)):
            if i!=j:
                v=a[i][j];a[i]=[x-v*y for x,y in zip(a[i],a[j])]
    return tuple(row[-1] for row in a)
def primal(x,y,rho,intercept):
    phi=[feature(v) for v in x];n=len(x)
    mu=tuple(sum(v[j] for v in phi)/n for j in range(9)) if intercept else (F(0),)*9
    ym=sum(map(F,y))/n if intercept else F(0)
    z=[tuple(a-b for a,b in zip(v,mu)) for v in phi]
    matrix=[[sum(row[i]*row[j] for row in z)+(rho if i==j else 0) for j in range(9)] for i in range(9)]
    rhs=[sum(row[i]*(v-ym) for row,v in zip(z,y)) for i in range(9)]
    w=solve(matrix,rhs);return w,ym-dot(w,mu),phi

class KernelRidgeTests(unittest.TestCase):
    def test_primal_solve_and_global_increment_certificate(self):
        cases=[([(0,0)],[4]), ([(0,0),(1,0),(0,1)],[1,3,3]),
               ([(0,0),(0,0),(1,2)],[-1,3,2]),
               ([(0,1),(2,-1),(-1,2),(3,1)],[0,2,-3,4])]
        for (x,y),intercept,average in product(cases,(False,True),(False,True)):
            rho=F(2,3)*len(x) if average else F(2,3)
            model=A['fit'](x,y,F(2,3),average,intercept)
            w,b,phi=primal(x,y,rho,intercept)
            expected=tuple(dot(w,p)+b for p in phi)
            self.assertEqual(model['predictions'],expected)
            self.assertEqual(model['norm_squared'],dot(w,w))
            qs=[(F(1,3),F(2,5)),(4,-2)]
            self.assertEqual(A['predict'](model,qs),tuple(dot(w,feature(q))+b for q in qs))
            def objective(v,c):return sum((t-dot(v,p)-c)**2 for t,p in zip(y,phi))+rho*dot(v,v)
            # Check the global increment identity in arbitrary feature directions,
            # including directions outside the training span and bias changes.
            for seed in (1,2,3):
                change=tuple(F((i*seed)%5-2,3) for i in range(9))
                bias_change=F(seed-2,2) if intercept else F(0)
                changed=tuple(a+d for a,d in zip(w,change))
                diff=objective(changed,b+bias_change)-objective(w,b)
                predicted=sum((dot(change,p)+bias_change)**2 for p in phi)+rho*dot(change,change)
                self.assertEqual(diff,predicted)
                self.assertGreaterEqual(diff,0)
            self.assertTrue(all(p>0 for p in model['pivots']))

    def test_mean_loss_conversion_and_shrinkage(self):
        x=[(0,0),(1,0),(0,1)];y=[1,3,3]
        a=A['fit'](x,y,1,True);b=A['fit'](x,y,3,False)
        self.assertEqual(a['alpha'],b['alpha'])
        self.assertEqual(a['objective']*3,b['objective'])
        self.assertNotEqual(A['fit'](x,y,1,False)['alpha'],a['alpha'])
        low=A['fit'](x,y,F(1,10));high=A['fit'](x,y,10)
        self.assertLessEqual(high['norm_squared'],low['norm_squared'])
        self.assertGreaterEqual(high['sse'],low['sse'])

    def test_singular_gram_and_coefficient_representatives(self):
        x=[(0,0),(0,0)];m=A['fit'](x,[0,2])
        self.assertEqual(m['alpha'],(-1,1));self.assertEqual(m['predictions'],(1,1))
        self.assertEqual(m['norm_squared'],0)
        # For a raw repeated basis, adding (1,-1) changes no function.
        raw=A['fit'](x,[0,2],intercept=False)
        shifted=copy.deepcopy(raw);shifted['alpha']=(raw['alpha'][0]+1,raw['alpha'][1]-1)
        self.assertEqual(A['predict'](raw,[(0,0),(2,3)]),A['predict'](shifted,[(0,0),(2,3)]))
        for y in ([4,4],[0,2]):
            model=A['fit'](x,y)
            self.assertEqual(sum(model['alpha']),0)
            self.assertEqual(A['predict'](model,[(9,9)]),(sum(y)/2,))

    def test_intercept_and_training_mean_not_query_mean(self):
        x=[(0,0),(0,0)];y=[4,4]
        self.assertEqual(A['fit'](x,y)['predictions'],(4,4))
        self.assertEqual(A['fit'](x,y,intercept=False)['predictions'],(F(8,3),F(8,3)))
        x=[(0,0),(1,0),(0,1)];y=[1,3,3];m=A['fit'](x,y)
        qs=[(1,1),(2,0)]
        self.assertEqual(A['predict'](m,qs),tuple(A['predict'](m,[q])[0] for q in qs))
        reverse=A['fit'](list(reversed(x)),list(reversed(y)))
        self.assertEqual(A['predict'](m,qs),A['predict'](reverse,qs))

    def test_contracts_and_preservation(self):
        x,y=[[0,0],[1,0]],[1,2];before=copy.deepcopy((x,y));m=A['fit'](x,y)
        self.assertEqual((x,y),before);self.assertEqual(A['predict'](m,[]),())
        for kw in ({'penalty':0},{'penalty':-1},{'penalty':True},{'average':1},{'intercept':0}):
            with self.assertRaises(ValueError):A['fit'](x,y,**kw)
        for xx,yy in (([],[]),([(0,0)],[True]),([(0,0)],[]),([(0.0,0)],[1]),([(0,)],[1])):
            with self.assertRaises(ValueError):A['fit'](xx,yy)
        with self.assertRaises(ValueError):A['predict'](m,[(0,0),(True,0)])
        with self.assertRaises(ValueError):A['solve_spd'](((F(1),F(2)),(F(2),F(1))),(F(1),F(1)))

    def test_bilingual_code_and_output(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',docs[1],re.S)[1])
        output=io.StringIO()
        with contextlib.redirect_stdout(output):exec(CODE,{'__name__':'__main__'})
        for text in docs:
            self.assertEqual(output.getvalue().strip(),re.search(r'```text\n(.*?)\n```',text,re.S)[1])
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',text)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':unittest.main()
