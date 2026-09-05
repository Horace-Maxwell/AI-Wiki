from pathlib import Path
from fractions import Fraction as F
import contextlib,copy,io,itertools,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'quantile-regression.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'tested'};exec(CODE,N)


def certificate(rows,beta,tau):
    # Dual feasibility and equality certify optimality over ALL coefficient values.
    a,b=beta;r=[F(y)-a-b*x for x,y in rows];zero=[i for i,u in enumerate(r) if u==0]
    fixed={i:tau if u>0 else tau-1 for i,u in enumerate(r) if u}
    for p,q in itertools.combinations(zero,2):
        xp,xq=rows[p][0],rows[q][0]
        if xp==xq:continue
        others=[i for i in zero if i not in (p,q)]
        for values in itertools.product((tau-1,tau),repeat=len(others)):
            alpha=fixed|dict(zip(others,values));s=-sum(alpha.values());t=-sum(alpha[i]*rows[i][0] for i in alpha)
            aq=(t-xp*s)/(xq-xp);ap=s-aq
            if tau-1<=ap<=tau and tau-1<=aq<=tau:
                alpha[p],alpha[q]=ap,aq
                assert len(alpha)==len(rows)
                assert sum(alpha.values())==sum(alpha[i]*rows[i][0] for i in alpha)==0
                return sum(alpha[i]*rows[i][1] for i in alpha)
    raise AssertionError(('No global dual certificate',rows,beta,tau))


class QuantileRegressionChecks(unittest.TestCase):
    def test_global_dual_certificates(self):
        fits=0
        for ys in ((0,1,2,3,10),(3,-1,4,0,2),(0,0,0,0,0),(4,3,2,1,0),(0,2,0,2,0),(2,2,-1,3,4)):
            rows=tuple(enumerate(ys))
            for tau in (F(1,4),F(1,2),F(3,4)):
                model=N['fit'](rows,tau);fits+=1
                for beta in model['vertices']:
                    lower=certificate(rows,beta,tau)
                    self.assertEqual(lower/len(rows),model['mean_loss'])
                # Independently score surrounding rational coefficient probes.
                for a,b in itertools.product((F(-3),F(1,3),F(7)),repeat=2):
                    residuals=[F(y)-a-b*x for x,y in rows]
                    cost=sum(max(tau*u,(tau-1)*u) for u in residuals)
                    self.assertGreaterEqual(cost/len(rows),model['mean_loss'])
        self.assertEqual(fits,18)

    def test_nonunique_solution_polygon(self):
        rows=((0,0),(0,2),(1,0),(1,2));model=N['fit'](rows)
        expected=((F(0),F(0)),(F(0),F(2)),(F(2),F(-2)),(F(2),F(0)))
        self.assertEqual(model['vertices'],expected);self.assertEqual(model['mean_loss'],F(1,2))
        for a in model['vertices']:
            self.assertEqual(certificate(rows,a,F(1,2)),2)
            for b in model['vertices']:
                beta=tuple((x+y)/2 for x,y in zip(a,b))
                self.assertEqual(sum(abs(F(y)-beta[0]-beta[1]*x)/2 for x,y in rows),2)
        self.assertEqual(N['predict'](model,(F(1,2),)),(0,))

    def test_equivariance_multiplicity_and_no_mutation(self):
        rows=[[0,0],[1,1],[2,2],[3,3],[4,10]];before=copy.deepcopy(rows)
        for tau in (F(1,4),F(1,2),F(3,4)):
            model=N['fit'](rows,tau);self.assertEqual(rows,before)
            self.assertEqual(N['fit'](rows*3,tau)['vertices'],model['vertices'])
            self.assertEqual(N['fit'](rows[::-1],tau),model)
            changed=N['fit']([(x,2*y+7+3*x) for x,y in rows],tau)
            expected={(2*a+7,2*b+3) for a,b in model['vertices']}
            self.assertEqual(set(changed['vertices']),expected)
            self.assertEqual(changed['mean_loss'],2*model['mean_loss'])
            negated=N['fit']([(x,-y) for x,y in rows],1-tau)
            self.assertEqual(set(negated['vertices']),{(-a,-b) for a,b in model['vertices']})
            snapshot=copy.deepcopy(model);N['predict'](model,(-1,0,10));self.assertEqual(model,snapshot)

    def test_numerical_example_crossing_and_exact_range(self):
        rows=((0,0),(1,1),(2,2),(3,3),(4,10));median=N['fit'](rows);upper=N['fit'](rows,F(3,4))
        self.assertEqual(median['beta'],(0,1));self.assertEqual(median['mean_loss'],F(3,5))
        self.assertEqual(upper['beta'],(0,F(5,2)));self.assertEqual(upper['mean_loss'],F(9,20))
        self.assertLess(N['predict'](upper,(-1,))[0],N['predict'](median,(-1,))[0])
        tiny=F(1,10**100);model=N['fit'](((0,10**100),(tiny,10**100+1)),F(1,10**100))
        self.assertEqual(model['beta'],(10**100,10**100));self.assertEqual(model['mean_loss'],0)
        self.assertEqual(N['predict'](model,()),())

    def test_rejected_inputs_and_bilingual_contract(self):
        for rows in (None,[],[(0,)],[(0,0,0)],[(0.,1),(1,2)],[(True,1),(1,2)],[(1,1),(1,2)]):
            with self.assertRaises(ValueError):N['fit'](rows)
        for tau in (0,1,-1,F(3,2),.5,True,None):
            with self.assertRaises(ValueError):N['fit'](((0,0),(1,1)),tau)
        model=N['fit'](((0,0),(1,1)))
        for xs in (None,[True],[.5],'1'):
            with self.assertRaises(ValueError):N['predict'](model,xs)
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        docs=[article_text(l) for l in ('en','zh')]
        for text in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',text,re.S)[1],CODE)
            self.assertEqual(re.search(r'```text\n(.*?)\n```',text,re.S)[1]+'\n',out.getvalue())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':unittest.main()
