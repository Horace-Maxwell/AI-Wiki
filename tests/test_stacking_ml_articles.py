from pathlib import Path
from fractions import Fraction as F
import contextlib,copy,io,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'stacking.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'article'};exec(CODE,N)


def reference(rows,q,penalty):
    # Solve the uncentered two-by-two normal equations by Cramer's rule.
    n=len(rows);sx=sum(x for x,y in rows);sy=sum(y for x,y in rows)
    sxx=sum(x*x for x,y in rows)+penalty;sxy=sum(x*y for x,y in rows)
    det=n*sxx-sx*sx
    a=F(sy*sxx-sx*sxy,det);b=F(n*sxy-sx*sy,det)
    order=sorted((abs(x-q),x,i,y) for i,(x,y) in enumerate(rows))
    return a+b*q,F(order[0][3])


class StackingTests(unittest.TestCase):
    def test_independent_base_fits_and_oof_alignment(self):
        for n in (2,3,5,7,9):
            rows=tuple((F(i-3,2),F((7*i)%11-4)) for i in range(n))
            folds=tuple(i%min(n,3) for i in range(n))
            for penalty in (F(1,3),F(2)):
                model=N['fit_stack'](rows,folds,penalty)
                expected=[]
                for i,(x,y) in enumerate(rows):
                    train=[v for j,v in enumerate(rows) if folds[j]!=folds[i]]
                    expected.append(reference(train,x,penalty))
                self.assertEqual(model['oof'],tuple(expected))
                qs=(F(-7),F(1,3),F(12))
                self.assertEqual(N['base_predictions'](model['bases'],qs),tuple(reference(rows,q,penalty) for q in qs))
                self.assertEqual(sorted(i for train,valid in model['splits'] for i in valid),list(range(n)))
                self.assertTrue(all(not set(train)&set(valid) and len(train)+len(valid)==n for train,valid in model['splits']))

    def test_meta_minimum_via_exact_quadratic_stationarity(self):
        cases=[(((0,2),(2,0)),(1,1)),(((1,1),(2,2)),(7,-3)),(((0,2),),(9,)),(((0,2),),(-1,))]
        cases += [(tuple((F(i%3),F((i+s)%5)) for i in range(4)),tuple(F((i*s)%7-2) for i in range(4))) for s in range(1,9)]
        for pairs,y in cases:
            out=N['meta_weight'](pairs,y);a=out['alpha']
            def loss(t):return sum((v-((1-t)*p+t*q))**2 for (p,q),v in zip(pairs,y))
            # Exact symmetric finite differences of a quadratic, no ratio formula.
            derivative=(loss(a+1)-loss(a-1))/2
            curvature=loss(a+1)+loss(a-1)-2*loss(a)
            self.assertGreaterEqual(curvature,0)
            if a==0:self.assertGreaterEqual(derivative,0)
            elif a==1:self.assertLessEqual(derivative,0)
            else:self.assertEqual(derivative,0)
            self.assertEqual(out['unique'],curvature>0)
            for k in range(11):self.assertLessEqual(loss(a),loss(F(k,10)))
        self.assertEqual(N['meta_weight'](((0,2),(2,0)),(1,1)),{'alpha':F(1,2),'unique':True})
        self.assertEqual(N['meta_weight'](((1,1),(2,2)),(7,-3)),{'alpha':F(0),'unique':False})

    def test_excluded_fold_label_perturbation(self):
        rows=tuple((i,2*i+1) for i in range(6));folds=(0,1,2,0,1,2)
        original=N['fit_stack'](rows,folds)
        for f in range(3):
            changed=tuple((x,y+1000*(i+1) if folds[i]==f else y) for i,(x,y) in enumerate(rows))
            revised=N['fit_stack'](changed,folds)
            for i in range(6):
                if folds[i]==f:self.assertEqual(original['oof'][i],revised['oof'][i])
            self.assertNotEqual(original['bases'],revised['bases'])

    def test_executed_leakage_and_interior_examples(self):
        rows=tuple((i,2*i+1) for i in range(6));folds=(0,1,2,0,1,2)
        m=N['fit_stack'](rows,folds);self.assertEqual(m['alpha'],0)
        naive=N['meta_weight'](N['base_predictions'](m['bases'],tuple(range(6))),tuple(y for x,y in rows))
        self.assertEqual(naive['alpha'],1)
        self.assertEqual(N['predict'](m,(6,7)),(F(467,37),F(537,37)))
        self.assertEqual(N['mse'](N['predict'](m,(6,7)),(13,15)),F(260,1369))
        self.assertEqual(N['mse'](N['predict'](dict(m,alpha=naive['alpha']),(6,7)),(13,15)),10)
        self.assertEqual(N['mse'](tuple(a for a,b in m['oof']),tuple(y for x,y in rows)),F(2715,23716))
        interior=N['fit_stack'](tuple(enumerate((0,1,1,4,3,3))),folds)
        self.assertEqual(interior['alpha'],F(15151,105395))

    def test_contracts_duplicates_ties_and_preservation(self):
        rows=[[0,1],[0,3],[2,5]];folds=[0,1,2];before=copy.deepcopy((rows,folds))
        m=N['fit_stack'](rows,folds);self.assertEqual((rows,folds),before)
        self.assertEqual(N['predict'](m,()),())
        self.assertEqual(N['base_predictions'](m['bases'],(0,))[0][1],1)
        # Positive penalty makes a one-row/constant-feature base fit well defined.
        self.assertEqual(N['base_predictions'](N['fit_bases'](((F(3),F(8)),),F(1)),(10,)),((8,8),))
        for bad_rows,bad_folds,penalty in [([],[],1),([(0,1)],[0],1),([(0,1),(1,2)],[0,0],1),([(0,1),(1,2)],[0,True],1),([(0,1),(1,2)],[0,-1],1),([(0,1),(1,2)],[0],1),([(0,1),(1,2)],[0,1],0),([(0,1),(1,2)],[0,1],True),([(0,1),(1,float('nan'))],[0,1],1),([(0,1),(True,2)],[0,1],1),([(0,1),(1,2,3)],[0,1],1)]:
            with self.assertRaises(ValueError):N['fit_stack'](bad_rows,bad_folds,penalty)
        for xs in ((0,True),(0,float('inf')),None):
            with self.assertRaises(ValueError):N['predict'](m,xs)
        for p,y in [((),()),((1,),()),((1,),(True,))]:
            with self.assertRaises(ValueError):N['mse'](p,y)

    def test_complete_bilingual_code_equations_and_answers(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',docs[1],re.S)[1])
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        for doc in docs:
            self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',doc,re.S)[1]+'\n')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',doc)),4)


if __name__=='__main__':unittest.main()
