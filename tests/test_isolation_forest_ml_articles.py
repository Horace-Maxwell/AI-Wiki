from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D,localcontext
import contextlib,copy,io,math,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'isolation-forest.mdx').read_text()


def fence(lang,kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python');N={'__name__':'article'};exec(CODE,N)


def reference_c(n):
    # Expected external path under uniform rank split sizes, not a harmonic sum.
    c=[F(),F()]
    for m in range(2,n+1):
        c.append(1+sum((F(k,m)*c[k]+F(m-k,m)*c[m-k] for k in range(1,m)),F())/(m-1))
    return tuple(c[:n+1])


def leaf_boxes(root,d):
    # Enumerate every terminal orthotope independently of a query's traversal.
    todo=[(root,(None,)*d,(None,)*d,0)];out=[]
    while todo:
        node,lo,hi,depth=todo.pop()
        if node.feature is None:
            out.append((lo,hi,depth,node.size));continue
        j=node.feature;left_hi=list(hi);right_lo=list(lo)
        left_hi[j]=node.threshold if hi[j] is None else min(hi[j],node.threshold)
        right_lo[j]=node.threshold if lo[j] is None else max(lo[j],node.threshold)
        todo.extend([(node.left,lo,tuple(left_hi),depth+1),(node.right,tuple(right_lo),hi,depth+1)])
    return out


def inside(row,lo,hi):
    return all((a is None or a<x) and (b is None or x<=b) for x,a,b in zip(row,lo,hi))


class IsolationTests(unittest.TestCase):
    def test_corrections_against_random_rank_tree_recurrence(self):
        self.assertEqual(N['corrections'](10),reference_c(10))
        self.assertEqual(N['corrections'](0),(0,))
        self.assertEqual(N['corrections'](4),(0,0,1,F(5,3),F(13,6)))
        for bad in [-1,True,F(2),2.0]:
            with self.assertRaises(ValueError):N['corrections'](bad)

    def test_forest_paths_against_terminal_orthotopes(self):
        examples=[((0,0),(0,1),(1,0),(1,1),(1,2),(2,1),(2,2),(9,9)),
                  ((0,),(0,),(F(1,3),),(F(7,3),),(4,),(5,)),
                  ((1,0,4),(1,2,4),(1,3,4),(1,2,4))]
        for X in examples:
            for depth in [2,None]:
                model=N['fit'](X,trees=4,sample_size=min(6,len(X)),max_depth=depth,grid=7,seed=31)
                c=reference_c(model['sample_size'])
                queries=X+(tuple(F(100) for _ in X[0]),tuple(F(-100) for _ in X[0]))
                reports=N['score'](model,queries)
                expected=[[] for _ in queries]
                for root,bag in zip(model['roots'],model['bags']):
                    boxes=leaf_boxes(root,len(X[0]));self.assertLessEqual(len(boxes),model['sample_size'])
                    self.assertEqual(sum(size for lo,hi,d,size in boxes),model['sample_size'])
                    for lo,hi,d,size in boxes:
                        self.assertEqual(sum(inside(X[i],lo,hi) for i in bag),size)
                        self.assertLessEqual(d,model['max_depth'])
                    for i,row in enumerate(queries):
                        hits=[d+c[size] for lo,hi,d,size in boxes if inside(row,lo,hi)]
                        self.assertEqual(len(hits),1);expected[i].append(hits[0])
                for lengths,report in zip(expected,reports):
                    self.assertEqual(report['paths'],tuple(lengths))
                    self.assertEqual(report['mean_path'],sum(lengths)/4)
                    self.assertEqual(report['log2_score'],-sum(lengths)/(4*c[-1]))

    def test_visible_scores_and_independent_decimal_exponential(self):
        X=((0,0),(0,1),(1,0),(1,1),(1,2),(2,1),(2,2),(9,9));model=N['fit'](X)
        a,b,c=N['score'](model,((1,1),(9,9),(90,90)))
        self.assertEqual(a['mean_path'],F(88,21));self.assertEqual(b['mean_path'],F(9,7));self.assertEqual(b,c)
        self.assertGreater(b['score'],a['score'])
        with localcontext() as ctx:
            ctx.prec=70
            for result in [a,b]:
                e=result['log2_score'];expected=(D(2).ln()*D(e.numerator)/D(e.denominator)).exp()
                self.assertLess(abs(D.from_float(result['score'])-expected),D('1e-15'))
        arithmetic=sum(2**(-float(h/model['correction'][-1])) for h in a['paths'])/7
        self.assertNotAlmostEqual(arithmetic,a['score'],places=8)

    def test_depth_correction_duplicates_and_no_split(self):
        X=((0,),(1,),(2,),(20,))
        stopped=N['fit'](X,trees=2,sample_size=4,max_depth=0)
        for r in N['score'](stopped,((-50,),(1,),(90,))):
            self.assertEqual(r['paths'],(F(13,6),)*2);self.assertEqual(r['score'],0.5)
        constant=N['fit'](((4,),)*6)
        for r in N['score'](constant,((4,),(400,))):self.assertEqual(r['score'],0.5)
        model=N['fit'](X,trees=3,sample_size=4,max_depth=1,grid=7)
        for root in model['roots']:
            self.assertIsNotNone(root.feature)
            left=N['path'](root,(root.threshold,),model['correction'])
            self.assertEqual(left,1+reference_c(4)[root.left.size])

    def test_samples_streams_copying_and_reproducibility(self):
        X=[[i,i%2] for i in range(8)];saved=copy.deepcopy(X)
        a=N['fit'](X,trees=5,sample_size=4,max_depth=1,seed=21)
        b=N['fit'](X,trees=5,sample_size=4,max_depth=3,seed=21)
        self.assertEqual(a['bags'],b['bags']);self.assertEqual(X,saved)
        self.assertEqual(a,N['fit'](X,trees=5,sample_size=4,max_depth=1,seed=21))
        for bag in a['bags']:
            self.assertEqual(len(set(bag)),4);self.assertTrue(set(bag)<=set(range(8)))
        model=copy.deepcopy(a);N['score'](a,((1,0),));self.assertEqual(a,model)
        X[0][0]=999;self.assertEqual(a,model)
        self.assertEqual(N['score'](a,()),())
        for psi in [2,3,4,5,8]:
            self.assertEqual(N['fit'](saved,sample_size=psi)['max_depth'],math.ceil(math.log2(psi)))

    def test_positive_affine_invariance_exactly(self):
        X=((0,0),(1,2),(1,3),(2,1),(4,4),(8,3));Q=((-1,4),(0,2),(7,2))
        def transform(row):return (F(3,7)*row[0]-4,5*row[1]+2)
        a=N['fit'](X,trees=4,sample_size=5,seed=8,grid=7)
        b=N['fit'](tuple(map(transform,X)),trees=4,sample_size=5,seed=8,grid=7)
        self.assertEqual(a['bags'],b['bags'])
        self.assertEqual(N['score'](a,Q),N['score'](b,tuple(map(transform,Q))))

    def test_invalid_contracts(self):
        for X in [[],[[]],[[0],[0,1]],[[None],[1]],[[True],[1]],[[0.0],[1]],'bad']:
            with self.assertRaises(ValueError):N['fit'](X,sample_size=2)
        X=((0,),(1,),(2,))
        for kwargs in [{'sample_size':1},{'sample_size':4},{'sample_size':True},{'trees':0},
                       {'trees':True},{'grid':0},{'grid':1.0},{'max_depth':-1},{'max_depth':False},
                       {'seed':True},{'seed':1.0}]:
            params={'sample_size':2};params.update(kwargs)
            with self.assertRaises(ValueError):N['fit'](X,**params)
        model=N['fit'](X,sample_size=2)
        for Q in ['bad',[(0,1)],[()],[None],[(False,)]]:
            with self.assertRaises(ValueError):N['score'](model,Q)

    def test_bilingual_code_output_and_structure(self):
        self.assertEqual(CODE,fence('zh','python'));out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue().strip(),fence('en','text'));self.assertEqual(fence('en','text'),fence('zh','text'))
        for lang in ['en','zh']:
            s=article_text(lang)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(s.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$\n(.*?)\n\$\$',article_text('en'),re.S),re.findall(r'\$\$\n(.*?)\n\$\$',article_text('zh'),re.S))


if __name__=='__main__':unittest.main()
