from pathlib import Path
from decimal import Decimal as D, localcontext
import contextlib,copy,io,math,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'generalized-linear-models.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'tested'};exec(CODE,N)
DATA=((0,2,1),(0,4,2),(1,3,1),(1,9,3))


def decimal_objective(data,beta):
    with localcontext() as ctx:
        ctx.prec=65
        total=D(0)
        for x,y,e in data:
            mu=D(str(e))*(D(str(beta[0]))+D(str(beta[1]))*D(str(x))).exp()
            # Direct Poisson probability in high precision, not a logit loss.
            pmf=(-mu).exp()*mu**y/D(math.factorial(y))
            total-=pmf.ln()
        return total/D(len(data))


class GLMTests(unittest.TestCase):
    def test_analytic_two_group_rates(self):
        for counts in ((2,4,3,9),(0,6,1,11),(1,2,2,6),(3,7,1,2)):
            data=tuple((x,y,e) for (x,_,e),y in zip(DATA,counts))
            model=N['fit'](data)
            rate0=sum(counts[:2])/3;rate1=sum(counts[2:])/4
            self.assertEqual(model['stop'],'gradient')
            self.assertAlmostEqual(model['beta'][0],math.log(rate0),7)
            self.assertAlmostEqual(model['beta'][1],math.log(rate1/rate0),7)
            for got,want in zip(N['predict'](model,((0,2),(1,2))),(2*rate0,2*rate1)):
                self.assertAlmostEqual(got,want,7)

    def test_gradient_hessian_against_decimal_probability(self):
        data=((-1,0,2),(0,2,1),(1.5,5,3));beta=(.2,-.3)
        actual=N['statistics'](N['prepare'](data),beta)
        self.assertAlmostEqual(actual[0],float(decimal_objective(data,beta)),12)
        h=1e-4;f=decimal_objective(data,beta)
        def at(a,b):return decimal_objective(data,(beta[0]+a*h,beta[1]+b*h))
        for k in range(2):
            plus,minus=at(1-k,k),at(k-1,-k)
            self.assertAlmostEqual(float((plus-minus)/D(str(2*h))),actual[1+k],7)
            self.assertAlmostEqual(float((plus+minus-2*f)/D(str(h*h))),actual[3 if k==0 else 5],6)
        cross=(at(1,1)-at(1,-1)-at(-1,1)+at(-1,-1))/D(str(4*h*h))
        self.assertAlmostEqual(float(cross),actual[4],6)

    def test_one_irls_step(self):
        # Work with working responses and weighted regression, not residual Newton RHS.
        start=math.log(18/7);prepared=[]
        for x,y,e in DATA:
            mu=e*math.exp(start);eta=start+math.log(e)
            z=eta+(y-mu)/mu-math.log(e)
            prepared.append((mu,x,z))
        sw=sum(w for w,x,z in prepared);sx=sum(w*x for w,x,z in prepared)
        sz=sum(w*z for w,x,z in prepared);sxx=sum(w*x*x for w,x,z in prepared)
        sxz=sum(w*x*z for w,x,z in prepared)
        slope=(sxz-sx*sz/sw)/(sxx-sx*sx/sw);intercept=(sz-slope*sx)/sw
        step=N['fit'](DATA,max_steps=1)
        self.assertEqual(step['steps'],1)
        for got,want in zip(step['beta'],(intercept,slope)):self.assertAlmostEqual(got,want,12)

    def test_offsets_scaling_and_preservation(self):
        original=copy.deepcopy(DATA);model=N['fit'](DATA)
        converted=N['fit'](tuple((x,y,60*e) for x,y,e in DATA))
        self.assertAlmostEqual(converted['beta'][0],model['beta'][0]-math.log(60),8)
        self.assertAlmostEqual(converted['beta'][1],model['beta'][1],8)
        for a,b in zip(N['predict'](model,((0,1),(1,2))),N['predict'](converted,((0,60),(1,120)))):
            self.assertAlmostEqual(a,b,8)
        repeated=N['fit'](DATA*3)
        for a,b in zip(model['beta'],repeated['beta']):self.assertAlmostEqual(a,b,8)
        self.assertEqual(DATA,original);self.assertEqual(N['predict'](model,()),())

    def test_stopping_and_monotone_accepted_losses(self):
        for budget in (0,1,2,40):
            fit=N['fit'](DATA,max_steps=budget)
            self.assertLessEqual(fit['steps'],budget)
            self.assertEqual(len(fit['losses']),fit['steps']+1)
            self.assertTrue(all(b<=a for a,b in zip(fit['losses'],fit['losses'][1:])))
        self.assertEqual(N['fit'](DATA,max_steps=0)['stop'],'steps')
        # An initially optimal constant rate can pass the criterion without updates.
        initial=N['fit'](((0,2,1),(1,4,2)),max_steps=0)
        self.assertEqual(initial['stop'],'gradient');self.assertEqual(initial['steps'],0)
        # A zero-count group has an unattained finite-parameter optimum. A finite
        # gradient tolerance must not be described as a certificate of MLE existence.
        boundary=N['fit'](((0,0,1),(1,1,1)),max_steps=1)
        self.assertEqual(boundary['stop'],'steps')
        self.assertGreater(N['predict'](boundary,((0,1),))[0],0)
        near=N['fit'](((1,1,1),(1+1e-9,2,1)),tolerance=1e-20)
        self.assertEqual(near['stop'],'curvature')
        backed=N['fit'](((0,0,1),)*10+((1,10,1),),max_steps=1)
        # The undamped slope step is 11; the accepted update is one quarter.
        self.assertAlmostEqual(backed['beta'][1],2.75,12)
        stalled=N['fit'](((0,1,1),(1,1,1e-12)),max_steps=1)
        self.assertEqual(stalled['stop'],'line-search');self.assertEqual(stalled['steps'],0)
        self.assertEqual(len(stalled['losses']),1)

    def test_input_rejections(self):
        bad=((),((0,1,1),),((0,0,1),(1,0,1)),((0,True,1),(1,1,1)),
             ((0,1.,1),(1,1,1)),((False,1,1),(1,1,1)),((0,-1,1),(1,1,1)),
             ((0,1,0),(1,1,1)),((0,1,float('inf')),(1,1,1)),((0,1),(1,1)),
             ((float('nan'),1,1),(1,1,1)))
        for data in bad:
            with self.assertRaises(ValueError):N['fit'](data)
        for key,value in [('max_steps',True),('max_steps',-1),('tolerance',0),('tolerance',float('nan'))]:
            with self.assertRaises(ValueError):N['fit'](DATA,**{key:value})
        model=N['fit'](DATA)
        for rows in (((0,0),),((True,1),),((0,1,2),)):
            with self.assertRaises(ValueError):N['predict'](model,rows)
        for eta in (1000,-1000,float('nan')):
            with self.assertRaises(ValueError):N['mean'](eta)

    def test_zeros_and_likelihood_are_not_log_count_regression(self):
        fit=N['fit'](((0,0,1),(0,6,2),(1,3,1),(1,9,3)))
        self.assertTrue(all(v>0 for v in N['predict'](fit,((0,1),(1,1)))))
        # A zero observed count is legal: it contributes mu, without log(0).
        self.assertAlmostEqual(N['statistics'](((0,0,0,0),),(0.,0.))[0],1)
        self.assertGreater(fit['loss'],0)

    def test_bilingual_article(self):
        docs=[article_text(lang) for lang in ('en','zh')]
        expected=re.search(r'```text\n(.*?)\n```',docs[0],re.S)[1]+'\n'
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),expected)
        for d in docs:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(re.search(r'```python\n(.*?)\n```',d,re.S)[1],CODE)
            self.assertEqual(re.search(r'```text\n(.*?)\n```',d,re.S)[1]+'\n',expected)
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',d)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':unittest.main()
