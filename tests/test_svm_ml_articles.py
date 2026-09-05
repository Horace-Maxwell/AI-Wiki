from pathlib import Path
from fractions import Fraction as Q
from itertools import product
import contextlib,copy,io,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'svm.mdx').read_text()


def authored():
    code=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
    ns={'__name__':'article'};exec(compile(code,'svm-article','exec'),ns)
    return ns,code


def dual_box_reference(a,C):
    # With a fixed a·alpha, maximize sum(alpha) on a box slice. A vertex
    # has at most one coordinate off a bound. Search those one-free faces.
    candidates=[]
    for vertex in product((Q(0),C),repeat=len(a)):
        candidates.append(vertex)
        for j in range(len(a)):
            if a[j]==0:continue
            rest=sum(a[i]*vertex[i] for i in range(len(a)) if i!=j)
            free=max(Q(0),min(C,(1/a[j]-rest)/a[j]))
            alpha=list(vertex);alpha[j]=free;candidates.append(tuple(alpha))
    value=lambda alpha:sum(alpha)-sum(x*t for x,t in zip(a,alpha))**2/2
    best=max(candidates,key=value)
    return value(best),sum(x*t for x,t in zip(a,best))


def certify(test,rows,fit,C):
    a=tuple(Q(x)*y for x,y in rows)
    test.assertEqual(fit['fixed_bias'],0)
    test.assertEqual(fit['C'],C)
    if fit['status']=='infeasible':
        test.assertIsNone(C)
        ids=fit['infeasible_witness']
        if len(ids)==1:
            test.assertEqual(a[ids[0]],0)
            multipliers=(Q(1),)
        else:
            test.assertEqual(len(ids),2)
            test.assertGreater(a[ids[0]],0);test.assertLess(a[ids[1]],0)
            multipliers=(-a[ids[1]],a[ids[0]])
        # Nonnegative combination of hard constraints would require 0 > 0.
        test.assertEqual(sum(a[i]*v for i,v in zip(ids,multipliers)),0)
        test.assertGreater(sum(multipliers),0)
        for key in ('w','slack','alpha','primal','dual','gap'):test.assertIsNone(fit[key])
        return
    test.assertEqual(fit['status'],'optimal')
    test.assertEqual(fit['infeasible_witness'],())
    w,alpha=fit['w'],fit['alpha']
    test.assertEqual(len(alpha),len(a))
    test.assertTrue(all(t>=0 for t in alpha))
    if C is not None:test.assertTrue(all(t<=C for t in alpha))
    slack=tuple(max(Q(0),1-v*w) for v in a)
    test.assertEqual(fit['slack'],slack)
    test.assertTrue(all(v*w+s>=1 for v,s in zip(a,slack)))
    if C is None:test.assertTrue(all(s==0 for s in slack))
    v=sum(t*x for t,x in zip(alpha,a))
    test.assertEqual(v,w)
    if C is None:
        terms=tuple(t*(x*w-1) for t,x in zip(alpha,a))
    else:
        terms=tuple(C*s-t*(1-x*w) for t,x,s in zip(alpha,a,slack))
        test.assertTrue(all((C-t)*s==0 for t,s in zip(alpha,slack)))
    test.assertTrue(all(t==0 for t in terms))
    primal=w*w/2+(C*sum(slack) if C is not None else 0)
    dual=sum(alpha)-v*v/2
    test.assertEqual(primal-dual,(w-v)**2/2+sum(terms))
    test.assertEqual((fit['primal'],fit['dual'],fit['gap']),(primal,dual,Q(0)))
    test.assertEqual(primal,dual)


class SVMArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.api,cls.code=authored()

    def test_dual_face_optimum_and_certificates(self):
        products=list(product((-2,0,1),repeat=3))+[(2,1,1,2),(-1,2),(Q(1,3),Q(-2,5),Q(7,4))]
        for a in products:
            rows=tuple((v*(-1 if i%2==0 else 1),-1 if i%2==0 else 1) for i,v in enumerate(a))
            for C in (Q(1,20),Q(1,3),Q(2)):
                fit=self.api['solve_origin_svm'](rows,C)
                certify(self,rows,fit,C)
                value,w=dual_box_reference(tuple(map(Q,a)),C)
                self.assertEqual((fit['primal'],fit['w']),(value,w))
            certify(self,rows,self.api['solve_origin_svm'](rows),None)

    def test_main_exact_boundaries(self):
        rows=((-2,-1),(-1,-1),(1,1),(2,1))
        for C,w,obj in ((Q(1,20),Q(3,10),Q(31,200)),(Q(1,10),Q(1,2),Q(9,40)),(Q(2),Q(1),Q(1,2))):
            m=self.api['solve_origin_svm'](rows,C)
            self.assertEqual((m['w'],m['primal']),(w,obj));certify(self,rows,m,C)
        hard=self.api['solve_origin_svm'](rows)
        self.assertEqual(hard['alpha'],(Q(0),Q(1),Q(0),Q(0)))
        self.assertNotEqual(sum(t*y for t,(x,y) in zip(hard['alpha'],rows)),0)
        certify(self,rows,hard,None)

    def test_conflicts_zero_features_and_single_class(self):
        for rows in (((1,-1),(1,1)),((0,-1),(0,1)),((2,1),)):
            for C in (Q(1,7),Q(1)):
                m=self.api['solve_origin_svm'](rows,C);certify(self,rows,m,C)
            certify(self,rows,self.api['solve_origin_svm'](rows),None)
        m=self.api['solve_origin_svm'](((1,-1),(1,1)),Q(1))
        self.assertEqual((m['w'],m['slack'],m['primal']),(Q(0),(Q(1),Q(1)),Q(2)))
        self.assertEqual(self.api['predict'](m,(-1,0,1)),(-1,-1,-1))

    def test_fixed_bias_restriction_and_hard_signs(self):
        rows=((1,-1),(2,1))
        fixed=self.api['solve_origin_svm'](rows)
        self.assertEqual(fixed['status'],'infeasible');certify(self,rows,fixed,None)
        # A free intercept admits the exact feasible solution w=2, b=-3.
        self.assertTrue(all(y*(2*x-3)>=1 for x,y in rows))
        reverse=((2,-1),(1,-1),(-1,1),(-2,1))
        negative=self.api['solve_origin_svm'](reverse)
        self.assertEqual(negative['w'],-1);certify(self,reverse,negative,None)
        with self.assertRaises(ValueError):self.api['predict'](fixed,(1,2))

    def test_C_sum_scaling_and_feature_scaling(self):
        rows=((-2,-1),(-1,-1),(1,1),(2,1));C=Q(1,20)
        duplicated=self.api['solve_origin_svm'](rows*3,C)
        equivalent=self.api['solve_origin_svm'](rows,3*C)
        self.assertEqual(duplicated['w'],equivalent['w'])
        self.assertEqual(duplicated['primal'],equivalent['primal'])
        base=self.api['solve_origin_svm'](rows,C)
        scaled=self.api['solve_origin_svm'](tuple((3*x,y) for x,y in rows),C/9)
        self.assertEqual(scaled['w'],base['w']/3)
        self.assertEqual(scaled['primal'],base['primal']/9)

    def test_permutations_and_repeated_boundary_mass(self):
        rows=[[-2,-1],[-1,-1],[1,1],[2,1]];saved=copy.deepcopy(rows)
        for C in (Q(1,10),Q(2),None):
            base=self.api['solve_origin_svm'](rows,C)
            reverse=self.api['solve_origin_svm'](list(reversed(rows)),C)
            self.assertEqual((base['w'],base['primal']),(reverse['w'],reverse['primal']))
            certify(self,list(reversed(rows)),reverse,C)
            self.assertEqual(self.api['decision_function'](base,(-2,0,2)),
                             self.api['decision_function'](reverse,(-2,0,2)))
        self.assertEqual(rows,saved)
        self.assertEqual(self.api['predict'](base,()),())

    def test_invalid_inputs(self):
        for rows in ([],None,[(1,)],[(1,True)],[(1,Q(1))],[(1,0)],[(1,2)],
                     [(False,1)],[(1.0,1)],[(0,1),(1,'-1')]):
            with self.assertRaises(ValueError):self.api['solve_origin_svm'](rows,Q(1))
        for C in (0,-1,True,0.5,'1'):
            with self.assertRaises(ValueError):self.api['solve_origin_svm'](((1,1),),C)
        model=self.api['solve_origin_svm'](((1,1),))
        for query in (None,'1',[True],[1,2.0],[1,object()]):
            with self.assertRaises(ValueError):self.api['predict'](model,query)

    def test_tiny_and_large_exact_values(self):
        a=Q(1,10**60)
        rows=((-a,-1),(a,1))
        hard=self.api['solve_origin_svm'](rows)
        self.assertEqual(hard['w'],1/a);certify(self,rows,hard,None)
        soft=self.api['solve_origin_svm'](rows,Q(10**130))
        self.assertEqual(soft['w'],hard['w']);certify(self,rows,soft,Q(10**130))
        tiny=self.api['solve_origin_svm'](rows,Q(1,10**80))
        self.assertGreater(tiny['w'],0);certify(self,rows,tiny,Q(1,10**80))

    def test_bilingual_code_and_stdout(self):
        texts=[article_text(lang) for lang in ('en','zh')]
        self.assertEqual(self.code,re.search(r'```python\n(.*?)\n```',texts[1],re.S).group(1))
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(self.code,{'__name__':'__main__'})
        for text in texts:
            self.assertEqual(out.getvalue().strip(),re.search(r'```text\n(.*?)\n```',text,re.S).group(1))
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),
                             ['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'\$\$([\s\S]*?)\$\$',texts[0]),re.findall(r'\$\$([\s\S]*?)\$\$',texts[1]))


if __name__=='__main__':unittest.main()
