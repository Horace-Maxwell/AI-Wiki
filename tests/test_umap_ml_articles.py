from pathlib import Path
from decimal import Decimal as D,localcontext
from itertools import product
import contextlib,copy,io,math,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'umap.mdx').read_text()
def code():return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
def api():
    ns={'__name__':'article_test'};exec(code(),ns);return ns


def joint_graph_expectation(y,graph,a):
    # Enumerate whole Bernoulli graphs and their log likelihoods; not a sum of
    # pairwise cross-entropies or the program's analytic force formula.
    ys=tuple(D(str(v)) for v in y);a=D(str(a));edges=[]
    for i in range(len(y)):
        for j in range(i):edges.append((D(str(graph[i][j])),1/(1+a*(ys[i]-ys[j])**2)))
    total=D(0)
    for bits in product((0,1),repeat=len(edges)):
        prob=D(1);likelihood=D(1)
        for bit,(mu,q) in zip(bits,edges):
            prob*=mu if bit else 1-mu;likelihood*=q if bit else 1-q
        if prob:
            if likelihood==0:return None
            total-=prob*likelihood.ln()
    return total


class UmapArticles(unittest.TestCase):
    def setUp(self):self.a=api();self.x=((0,0),(1,0),(3,1),(9,4),(11,4),(14,6))
    def close(self,x,y,tol=2e-9):self.assertTrue(math.isclose(x,float(y),rel_tol=tol,abs_tol=tol),(x,y))

    def test_closed_scale_equation(self):
        w,rho,sigma=self.a['memberships']((1,2,3))
        t=math.log2(3);u=(math.sqrt(4*t-3)-1)/2
        self.assertEqual(rho,1);self.close(sigma,-1/math.log(u))
        for x,y in zip(w,(1,u,u*u)):self.close(x,y)

    def test_graph_rank_union_and_local_scales(self):
        for xs,k in [(self.x,3),(self.x,4),(((0,),(1,),(3,),(7,)),3)]:
            n=len(xs);r=self.a['fit_umap'](xs,tuple(range(n)),k=k,steps=0)
            sq=lambda i,j:sum((a-b)**2 for a,b in zip(xs[i],xs[j]))
            for i in range(n):
                candidates=[j for j in range(n) if j!=i]
                ranks={j:sum((sq(i,h),h)<(sq(i,j),j) for h in candidates) for j in candidates}
                want=tuple(next(j for j in candidates if ranks[j]==rank) for rank in range(k))
                self.assertEqual(r['neighbors'][i],want)
                self.close(r['rhos'][i],min(math.sqrt(sq(i,j)) for j in candidates))
                self.close(sum(r['directed'][i]),math.log2(k))
                self.assertEqual(r['directed'][i][i],0)
                for j in candidates:
                    expected=math.exp(-(math.sqrt(sq(i,j))-r['rhos'][i])/r['sigmas'][i]) if ranks[j]<k else 0
                    self.close(r['directed'][i][j],expected)
                    u,v=r['directed'][i][j],r['directed'][j][i]
                    union=sum((u if b else 1-u)*(v if c else 1-v) for b,c in ((1,0),(0,1),(1,1)))
                    self.close(r['graph'][i][j],union)
            self.assertGreater(sum(map(sum,r['graph'])),1)

    def test_whole_graph_expectation_and_decimal_derivatives(self):
        fixtures=[((-1,.5,2),((0,.25,.75),(.25,0,1),(.75,1,0)),1),
                  ((-2,0,1,3),((0,1,.25,0),(1,0,.5,.75),(.25,.5,0,1),(0,.75,1,0)),2)]
        with localcontext() as ctx:
            ctx.prec=70;eps=D('1e-16')
            for y,g,a in fixtures:
                loss,grad,q=self.a['objective'](y,g,a);ref=joint_graph_expectation(y,g,a)
                self.close(loss,ref)
                for i in range(len(y)):
                    yp=list(map(lambda v:D(str(v)),y));ym=yp[:];yp[i]+=eps;ym[i]-=eps
                    derivative=(joint_graph_expectation(yp,g,a)-joint_graph_expectation(ym,g,a))/(2*eps)
                    self.close(grad[i],derivative)
                self.close(sum(grad),0)

    def test_single_edge_optimum_and_collision_domain(self):
        g=((0,.25),(.25,0));delta=math.sqrt(3)
        loss,grad,q=self.a['objective']((-delta/2,delta/2),g,1)
        self.close(q[0][1],.25);self.close(grad[0],0)
        for v in (.5,1,3):self.assertGreater(self.a['objective']((-v/2,v/2),g,1)[0],loss)
        self.assertIsNone(self.a['objective']((0,0),g,1))
        exact=self.a['objective']((0,0),((0,1),(1,0)),1)
        self.assertEqual(exact,(0.0,(0.0,0.0),((0.0,1.0),(1.0,0.0))))
        self.assertIsNone(self.a['objective']((0,5e-324),g,1))

    def test_real_updates_armijo_and_symmetries(self):
        r=self.a['fit_umap'](self.x,(-3,-2,-1,1,2,3))
        self.assertEqual((r['steps_completed'],r['status']),(100,'step-limit'))
        self.assertLess(r['loss'],3.21);self.assertNotEqual(r['embedding'],r['trace'][0][0])
        for (y,old,_),(z,new,eta) in zip(r['trace'],r['trace'][1:]):
            grad=self.a['objective'](y,r['graph'],1)[1]
            self.assertLessEqual(new,old-1e-4*eta*sum(g*g for g in grad)+1e-14)
            self.close(sum(z),0)
        for init in [(v+10 for v in (-3,-2,-1,1,2,3)),(3,2,1,-1,-2,-3)]:
            q=self.a['fit_umap'](self.x,tuple(init))
            self.close(q['loss'],r['loss'])
        larger=self.a['fit_umap'](self.x,(-3,-2,-1,1,2,3),a=4,steps=0)
        self.assertEqual(larger['graph'],r['graph'])
        self.assertNotEqual(larger['q'],self.a['objective'](r['trace'][0][0],r['graph'],1)[2])

    def test_contracts_and_preservation(self):
        xs=[list(row) for row in self.x];initial=[-3,-2,-1,1,2,3];saved=copy.deepcopy((xs,initial))
        self.a['fit_umap'](xs,initial,steps=0);self.assertEqual((xs,initial),saved)
        for x,y,kw in [((),(),{}),(((0,),(1,),(2,)),(0,1,2),{}),(((0,),(0,),(1,),(3,)),(0,1,2,3),{}),
            (((0,),(1,),(2,),(3,)),(0,1,2,3),{}),(self.x,(0,)*6,{}),(self.x,(0,)*5,{}),
            (self.x,(float('nan'),)*6,{}),(self.x,initial,{'k':True}),(self.x,initial,{'k':2}),
            (self.x,initial,{'a':0}),(self.x,initial,{'rate':float('inf')}),(self.x,initial,{'steps':True})]:
            with self.assertRaises(ValueError):self.a['fit_umap'](x,y,**kw)

    def test_failure_states_keep_accepted_coordinates(self):
        real=self.a['objective'];calls=[0]
        def rejected(y,g,a):
            calls[0]+=1
            return real(y,g,a) if calls[0]==1 else None
        self.a['objective']=rejected
        r=self.a['fit_umap'](self.x,(-3,-2,-1,1,2,3),steps=2)
        self.assertEqual((r['status'],r['steps_completed'],calls[0]),('line-search-failed',0,41))
        self.assertEqual(r['embedding'],r['trace'][0][0])
        self.a['objective']=lambda y,g,a:(1.0,(1e200,)*len(y),())
        r=self.a['fit_umap'](self.x,(-3,-2,-1,1,2,3),steps=2)
        self.assertEqual((r['status'],r['steps_completed']),('numerical-gradient',0))

    def test_bilingual_program_stdout_and_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(code(),re.search(r'```python\n(.*?)\n```',docs[1],re.S).group(1))
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(code(),{'__name__':'__main__'})
        for doc in docs:
            self.assertEqual(out.getvalue().rstrip(),re.search(r'```text\n(.*?)\n```',doc,re.S).group(1))
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',doc),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(doc.count('<details>'),4)
        self.assertEqual(*[re.findall(r'\$\$\n(.*?)\n\$\$',d,re.S) for d in docs])


if __name__=='__main__':unittest.main()
