from pathlib import Path
from fractions import Fraction as F
import contextlib,copy,io,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'support-vector-regression.mdx').read_text()

CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
A={'__name__':'article'};exec(CODE,A)


def check_certificate(x,y,C,eps,model):
    # Independently reconstruct the original two-slack primal and two-multiplier
    # dual. Do not call any author loss, bias or certificate helper.
    w,b=model['slope'],model['bias'];beta=model['beta']
    positive=[max(F(0),v) for v in beta];negative=[max(F(0),-v) for v in beta]
    assert len(beta)==len(x)
    assert all(0<=v<=C for v in positive+negative)
    assert sum(positive)==sum(negative)
    assert sum((p-q)*u for p,q,u in zip(positive,negative,x))==w
    slack,star=[],[]
    for u,v,p,q in zip(x,y,positive,negative):
        r=v-w*u-b;s=max(F(0),r-eps);t=max(F(0),-r-eps)
        slack.append(s);star.append(t)
        assert p*(eps+s-r)==0 and q*(eps+t+r)==0
        assert (C-p)*s==0 and (C-q)*t==0
    primal=w*w/2+C*(sum(slack)+sum(star))
    norm=sum(beta[i]*beta[j]*x[i]*x[j] for i in range(len(x)) for j in range(len(x)))
    dual=sum(t*v for t,v in zip(y,beta))-eps*(sum(positive)+sum(negative))-norm/2
    assert primal==dual==model['primal']==model['dual']
    assert model['gap']==0
    assert model['support']==tuple(i for i,v in enumerate(beta) if v)
    assert model['residuals']==tuple(v-w*u-b for u,v in zip(x,y))


class SVRTests(unittest.TestCase):
    def test_independent_primal_dual_and_complementarity(self):
        cases=[([0],[3]),([0,0],[0,2]),([0,1,2],[0,1,4]),
               ([-2,1,3],[3,-1,2]),([0,0,1,2],[2,-1,0,3]),
               ([-2,-1,0,1,2,3],[1,-2,1,0,5,4])]
        for x,y in cases:
            for C,eps in ((F(1,4),F(0)),(F(1,4),F(1,2)),(F(2),F(0)),(F(2),F(1,2))):
                model=A['fit'](x,y,C,eps)
                check_certificate(x,y,C,eps,model)
                self.assertEqual(A['predict'](model,x),tuple(v-r for v,r in zip(y,model['residuals'])))
                lo,hi=model['bias_interval'];self.assertLessEqual(lo,hi)
                for bias in (lo,hi,(lo+hi)/2):
                    alt=dict(model,bias=bias,residuals=tuple(v-model['slope']*u-bias for u,v in zip(x,y)))
                    check_certificate(x,y,C,eps,alt)

    def test_two_point_analytic_solution_including_interior_cell(self):
        for x,y in (([0,3],[0,2]),([0,3],[2,0]),([-1,2],[0,0])):
            for C,eps in ((F(1,7),F(1,3)),(F(2),F(1,3)),(F(1),F(3))):
                dx=F(x[1]-x[0]);dy=F(y[1]-y[0])
                expected=min(max(abs(dy)-2*eps,F(0))/abs(dx),C*abs(dx))
                if dy*dx<0:expected=-expected
                model=A['fit'](x,y,C,eps)
                self.assertEqual(model['slope'],expected)
                check_certificate(x,y,C,eps,model)
        self.assertEqual(A['fit']([0,3],[0,2],F(1,7),F(1,3))['slope'],F(3,7))

    def test_bias_plateau_and_no_free_support(self):
        model=A['fit']([0,0],[0,2],epsilon=2)
        self.assertEqual(model['bias_interval'],(0,2));self.assertEqual(model['support'],())
        self.assertEqual(model['primal'],0)
        for b in (-1,3):
            penalty=sum(max(F(0),abs(v-b)-2) for v in (0,2))
            self.assertGreater(penalty,0)
        main=A['fit']([0,1,2],[0,1,4],C=2)
        self.assertEqual(main['beta'],(0,-2,2))
        self.assertTrue(all(abs(v)==2 for v in main['beta'] if v))
        self.assertEqual(main['bias'],F(-1,2))

    def test_certificate_rejects_false_results(self):
        x,y=[0,1,2],[0,1,4];C,eps=F(1,4),F(1,2);m=A['fit'](x,y,C,eps)
        mutants=[dict(m,beta=tuple(-v for v in m['beta'])),dict(m,bias=m['bias']+1),
                 dict(m,primal=m['slope']**2/2),dict(m,gap=1)]
        for wrong in mutants:
            with self.assertRaises(AssertionError):check_certificate(x,y,C,eps,wrong)

    def test_translation_reflection_contracts_and_preservation(self):
        x,y=[0,1,2],[0,1,4];saved=copy.deepcopy((x,y));m=A['fit'](x,y)
        translated=A['fit']([u+7 for u in x],[v+5 for v in y])
        self.assertEqual(translated['slope'],m['slope'])
        self.assertEqual(translated['bias'],m['bias']+5-7*m['slope'])
        reflected=A['fit'](x,[-v for v in y])
        self.assertEqual((reflected['slope'],reflected['bias']),(-m['slope'],-m['bias']))
        self.assertEqual(A['predict'](m,[]),());self.assertEqual((x,y),saved)
        for xx,yy in (([],[]),([0],[]),([0.0],[1]),([0],[True]),(list(range(7)),list(range(7)))):
            with self.assertRaises(ValueError):A['fit'](xx,yy)
        for kw in ({'C':0},{'C':True},{'epsilon':-1},{'epsilon':0.5}):
            with self.assertRaises(ValueError):A['fit'](x,y,**kw)
        with self.assertRaises(ValueError):A['predict'](m,[0,False])

    def test_complete_bilingual_program(self):
        texts=[article_text(l) for l in ('en','zh')]
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',texts[1],re.S)[1])
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        for text in texts:
            self.assertEqual(out.getvalue().strip(),re.search(r'```text\n(.*?)\n```',text,re.S)[1])
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',text)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',texts[0],re.S),re.findall(r'\$\$(.*?)\$\$',texts[1],re.S))

if __name__=='__main__':unittest.main()
