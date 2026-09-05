from pathlib import Path
import contextlib,copy,io,math,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'tsne.mdx').read_text()


def code():return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
def api():
    ns={'__name__':'article_test'};exec(code(),ns);return ns


class Dual:
    def __init__(self,v,g):self.v,self.g=v,tuple(g)
    def other(self,b):return b if isinstance(b,Dual) else Dual(b,(0,)*len(self.g))
    def __add__(self,b):
        b=self.other(b);return Dual(self.v+b.v,(x+y for x,y in zip(self.g,b.g)))
    __radd__=__add__
    def __neg__(self):return Dual(-self.v,(-x for x in self.g))
    def __sub__(self,b):return self+-self.other(b)
    def __rsub__(self,b):return self.other(b)+-self
    def __mul__(self,b):
        b=self.other(b);return Dual(self.v*b.v,(x*b.v+y*self.v for x,y in zip(self.g,b.g)))
    __rmul__=__mul__
    def __truediv__(self,b):
        b=self.other(b);return Dual(self.v/b.v,((x*b.v-y*self.v)/(b.v*b.v) for x,y in zip(self.g,b.g)))
    def __rtruediv__(self,b):return self.other(b)/self
    def log(self):return Dual(math.log(self.v),(x/self.v for x in self.g))


def dual_kl(y,p):
    # Differentiate an unordered-edge objective through the global normalizer.
    n=len(y);ys=[Dual(v,(int(i==j) for j in range(n))) for i,v in enumerate(y)]
    edges=[]
    for i in range(n):
        for j in range(i):
            d=ys[i]-ys[j];edges.append((i,j,1/(1+d*d)))
    z=2*sum(w for i,j,w in edges);loss=Dual(0,(0,)*n)
    for i,j,w in edges:
        if p[i][j]:loss+=2*p[i][j]*(math.log(p[i][j])-(w/z).log())
    return loss


class TsneArticles(unittest.TestCase):
    def setUp(self):self.a=api();self.x=((0,0),(1,0),(0,1),(8,8),(9,8),(8,9))
    def close(self,x,y,tol=2e-10):self.assertTrue(math.isclose(x,y,abs_tol=tol,rel_tol=tol),(x,y))

    def test_closed_conditional_and_probability_audit(self):
        target=math.exp(-.8*math.log(.4)-.2*math.log(.2))
        r=self.a['fit_tsne'](((0,0),(1,0),(-1,0),(0,2)),(-1,0,1,2),target,0)
        self.close(r['betas'][0],math.log(2)/3,tol=1e-9)
        for x,y in zip(r['conditionals'][0],(0,.4,.4,.2)):self.close(x,y)
        for xs,init,perp in [(self.x,(-.3,-.2,-.1,.1,.2,.3),2.5),(((0,),(1,),(4,)),(-1,0,1),1.7)]:
            r=self.a['fit_tsne'](xs,init,perp,0);n=len(xs)
            self.close(sum(map(sum,r['p'])),1)
            for i,row in enumerate(r['conditionals']):
                self.assertEqual(row[i],0);self.close(sum(row),1)
                h=-sum(p*math.log(p) for p in row if p)
                self.close(h,math.log(perp))
                for j in range(n):self.assertEqual(r['p'][i][j],r['p'][j][i])

    def test_dual_number_objective_and_gradient(self):
        p=self.a['fit_tsne'](self.x,(0,)*6,steps=0)['p']
        for y in [(-.3,-.2,-.1,.1,.2,.3),(-3,-1,2,4,6,9),(0,)*6,(100,-100,1,2,-4,8)]:
            ref=dual_kl(y,p);loss,g,q=self.a['objective'](y,p)
            self.close(loss,ref.v)
            for x,z in zip(g,ref.g):self.close(x,z)
            self.close(sum(g),0);self.close(sum(map(sum,q)),1)

    def test_updates_are_real_and_armijo(self):
        r=self.a['fit_tsne'](self.x,(-.3,-.2,-.1,.1,.2,.3))
        self.assertEqual((r['steps_completed'],r['status']),(100,'step-limit'))
        self.assertLess(r['loss'],.001);self.assertLess(r['loss'],r['trace'][0][1]/100)
        self.assertNotEqual(r['embedding'],r['trace'][0][0])
        for (y,old,_),(next_y,new,eta) in zip(r['trace'],r['trace'][1:]):
            ref=dual_kl(y,r['p']);norm=sum(g*g for g in ref.g)
            self.assertLessEqual(new,old-1e-4*eta*norm+2e-14)
            expected=[x-eta*g for x,g in zip(y,ref.g)];center=sum(expected)/len(y)
            for x,v in zip(next_y,expected):self.close(x,v-center)

    def test_coincident_stationary_is_not_best(self):
        stuck=self.a['fit_tsne'](self.x,(0,)*6)
        self.assertEqual((stuck['steps_completed'],stuck['status']),(0,'stationary'))
        self.assertEqual(stuck['gradient'],(0,)*6)
        good=self.a['fit_tsne'](self.x,(-.3,-.2,-.1,.1,.2,.3),steps=20)
        self.assertLess(good['loss'],stuck['loss'])

    def test_translation_reflection_and_input_preservation(self):
        xs=[list(row) for row in self.x];init=[-.3,-.2,-.1,.1,.2,.3];snap=copy.deepcopy((xs,init))
        r=self.a['fit_tsne'](xs,init,steps=5)
        for changed in ([x+3 for x in init],[-x for x in init]):
            q=self.a['fit_tsne'](xs,changed,steps=5)
            self.close(q['loss'],r['loss'])
        self.assertEqual((xs,init),snap)
        zero=self.a['fit_tsne'](xs,init,steps=0)
        self.assertEqual((zero['status'],zero['steps_completed'],len(zero['trace'])),('step-limit',0,1))

    def test_tie_and_invalid_contracts(self):
        for xs,init,kw in [((),(),{}),(((0,),(1,)),(0,1),{}),(((0,),(1,2),(3,)),(0,1,2),{}),
            (((0,),(True,),(3,)),(0,1,2),{}),(self.x,(0,)*5,{}),(self.x,(float('nan'),)*6,{}),
            (self.x,(0,)*6,{'perplexity':True}),(self.x,(0,)*6,{'perplexity':5}),
            (self.x,(0,)*6,{'steps':True}),(self.x,(0,)*6,{'rate':float('inf')}),
            (((0,),(0,),(0,),(0,)),(0,)*4,{'perplexity':2}),
            (self.x,(0,)*6,{'perplexity':2})]:
            with self.assertRaises(ValueError):self.a['fit_tsne'](xs,init,**kw)

    def test_line_search_failure_preserves_last_model(self):
        real=self.a['objective'];calls=[0]
        def fail_candidate(y,p):
            calls[0]+=1
            loss,g,q=real(y,p)
            return (loss if calls[0]==1 else float('inf')),g,q
        self.a['objective']=fail_candidate
        r=self.a['fit_tsne'](self.x,(-.3,-.2,-.1,.1,.2,.3),steps=2)
        self.assertEqual((r['status'],r['steps_completed'],calls[0]),('line-search-failed',0,31))
        self.assertEqual(r['embedding'],r['trace'][0][0])

    def test_bilingual_code_stdout_and_anchors(self):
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
