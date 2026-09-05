from pathlib import Path
from fractions import Fraction as F
import contextlib,copy,io,random,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'xgboost.mdx').read_text()
def fence(lang,kind):return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]
CODE=fence('en','python');N={'__name__':'article'};exec(CODE,N)


def normal_equation_oracle(xs,g,h,lam,gamma):
    # Fit intercept + right-indicator, whose regularization matrix is not diagonal.
    H=sum(h);G=sum(g);a=-G/(H+lam)
    candidates=[(None,a,a)]
    vals=sorted(set(xs))
    for lo,hi in zip(vals,vals[1:]):
        t=(lo+hi)/2;right=[i for i,x in enumerate(xs) if x>t]
        Hr=sum(h[i] for i in right);Gr=sum(g[i] for i in right)
        m00=H+2*lam;m01=Hr+lam;m11=Hr+lam
        det=m00*m11-m01*m01
        a=(-G*m11+Gr*m01)/det
        b=(-Gr*m00+G*m01)/det
        candidates.append((t,a,a+b))
    records=[]
    for t,a,b in candidates:
        fitted=tuple(a if t is None or x<=t else b for x in xs)
        weights=(a,) if t is None else (a,b)
        objective=sum((gi*w+hi*w*w/2 for gi,hi,w in zip(g,h,fitted)),F())
        objective+=gamma*len(weights)+lam*sum(w*w for w in weights)/2
        records.append(N['Stump'](t,a,b,objective))
    best=min(enumerate(records),key=lambda v:(v[1].score,v[0]))[1]
    return {'root':records[0],'candidates':tuple(records[1:]),'chosen':best,'net_gain':records[0].score-best.score}


class XGBoostTests(unittest.TestCase):
    def test_correlated_basis_normal_equations(self):
        rng=random.Random(611)
        for n in (1,3,5):
            for rep in range(3):
                xs=tuple(F(rng.randrange(4)) for _ in range(n))
                g=tuple(F(rng.randrange(-5,6),3) for _ in range(n))
                h=tuple(F(rng.randrange(1,5),2) for _ in range(n))
                for lam,gamma in ((F(),F()),(F(1,3),F()),(F(2),F(1,4))):
                    self.assertEqual(N['propose'](xs,g,h,lam,gamma),normal_equation_oracle(xs,g,h,lam,gamma))

    def test_split_penalty_is_subtracted_once_and_ties_keep_root(self):
        for gamma,want in ((F(3,4),F(1,2)),(F(1),None),(F(5,4),None)):
            audit=N['propose']((0,1),(-1,1),(1,1),0,gamma)
            self.assertEqual(audit['chosen'].threshold,want)
            self.assertEqual(audit['candidates'][0].score,2*gamma-1)
        self.assertEqual(N['propose']((0,1),(-1,1),(1,1),0,F(3,4))['net_gain'],F(1,4))

    def test_stagewise_full_objective_and_shrinkage(self):
        for xs,y in [((0,1,2,3),(0,0,4,4)),((0,0,1,3),(1,-1,2,7))]:
            for eta in (F(1),F(1,2),F(1,100)):
                model=N['fit'](xs,y,3,1,F(1,2),eta,0)
                pred=(F(),)*len(y);old_total=sum(F(t)**2 for t in y)/2;penalties=F()
                for step in model['trace']:
                    g=tuple(a-b for a,b in zip(pred,y))
                    expected=normal_equation_oracle(tuple(map(F,xs)),g,(F(1),)*len(y),F(1),F(1,2))
                    self.assertEqual(step['audit'],expected)
                    t=expected['chosen'];ws=(t.left,) if t.threshold is None else (t.left,t.right)
                    pred=tuple(a+eta*(t.left if t.threshold is None or x<=t.threshold else t.right) for a,x in zip(pred,xs))
                    loss=sum((a-b)**2 for a,b in zip(pred,y))/2
                    penalties+=F(1,2)*len(ws)+sum((eta*w)**2 for w in ws)/2
                    total=loss+penalties
                    self.assertEqual(step['half_sse'],loss)
                    self.assertEqual(step['predictions'],pred)
                    self.assertEqual(step['applied_objective_change'],total-old_total)
                    old_total=total
                self.assertEqual(N['predict'](model,xs),pred)
        small=N['fit']((0,1),(-1,1),1,0,F(1,10),F(1,100))['trace'][0]
        self.assertEqual(small['audit']['chosen'].score,F(-4,5))
        self.assertEqual(small['applied_objective_change'],F(1801,10000))

    def test_positive_curvature_and_ridge_weight(self):
        a=N['propose']((1,1),(-2,-4),(F(1,2),F(3,2)),1,0)
        self.assertEqual(a['chosen'].left,2)
        self.assertEqual(a['chosen'].score,-6)
        b=N['propose']((1,1),(-2,-4),(F(1,2),F(3,2)),4,0)
        self.assertEqual(b['chosen'].left,1)
        self.assertLess(abs(b['chosen'].left),abs(a['chosen'].left))
        scaled=N['propose']((1,1),(-4,-8),(1,3),2,0)
        self.assertEqual(scaled['chosen'].left,a['chosen'].left)
        self.assertEqual(scaled['chosen'].score,2*a['chosen'].score)

    def test_zero_rounds_zero_gradients_order_and_inputs(self):
        xs=[0,1,2];g=[0,0,0];h=[1,1,1];before=copy.deepcopy((xs,g,h))
        a=N['propose'](xs,g,h,1,2)
        self.assertIsNone(a['chosen'].threshold);self.assertEqual(a['chosen'].left,0)
        self.assertEqual(a['chosen'].score,2)
        self.assertEqual((xs,g,h),before)
        data=((0,1,2),(0,1,0));model=N['fit'](*data,rounds=0,base=F(2,3))
        self.assertEqual(N['predict'](model,(-1,5)),(F(2,3),)*2)
        self.assertEqual(N['predict'](model,()),())
        self.assertEqual(N['propose']((0,1,2),(-2,3,1),(1,2,4)),
                         N['propose']((2,1,0),(1,3,-2),(4,2,1)))

    def test_invalid_inputs(self):
        for xs,g,h in [((),(),()),((0,),(1,),(0,)),((0,),(1,),(-1,)),((0,),(),(1,)),((True,),(1,),(1,)),((0,),(1.0,),(1,))]:
            with self.assertRaises(ValueError):N['propose'](xs,g,h)
        for kwargs in ({'lam':-1},{'gamma':-1},{'eta':0},{'eta':2},{'rounds':True},{'rounds':-1},{'base':0.0}):
            with self.assertRaises(ValueError):N['fit']((0,),(1,),**kwargs)
        model=N['fit']((0,),(1,),rounds=0)
        for bad in (None,[True],[1.0]):
            with self.assertRaises(ValueError):N['predict'](model,bad)

    def test_bilingual_example(self):
        self.assertEqual(CODE,fence('zh','python'));buf=io.StringIO()
        with contextlib.redirect_stdout(buf):exec(CODE,{'__name__':'__main__'})
        for lang in ('en','zh'):
            self.assertEqual(buf.getvalue().rstrip(),fence(lang,'text'))
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',article_text(lang)),['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'^\$\$(.*?)\$\$$',article_text('en'),re.M),re.findall(r'^\$\$(.*?)\$\$$',article_text('zh'),re.M))


if __name__=='__main__':unittest.main()
