from pathlib import Path
from decimal import Decimal as D, localcontext
from copy import deepcopy
import contextlib,io,math,re,unittest
def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'multinomial-logistic.mdx').read_text()


def fence(lang, kind):
    return re.findall(r'```' + kind + r'\n(.*?)\n```', article_text(lang), re.S)[0]


CODE = fence('en', 'python')
N = {'__name__': 'example'}
exec(CODE, N)


def decimal_objective(X,y,W,b,penalty):
    with localcontext() as c:
        c.prec=70
        loss=D(0)
        for row,label in zip(X,y):
            z=[sum(D(str(w))*D(str(x)) for w,x in zip(weights,row))+D(str(v)) for weights,v in zip(W,b)]
            # Decimal has ample exponent range; no shifted-logit implementation reuse.
            e=[v.exp() for v in z];loss-=(e[label]/sum(e)).ln()
        return loss/D(len(X))+D(str(penalty))*sum(D(str(v))**2 for row in W for v in row)/2


X=((-1,-1),(-.8,-1.2),(1,-1),(.8,-1.2),(0,1),(.2,.8));Y=(0,0,1,1,2,2)


class MultinomialLogisticTests(unittest.TestCase):
    def test_small_gradient_against_decimal_objective(self):
        rows=((-1,.5),(.25,1),(1,-.5));labels=(0,1,2)
        W=[[.2,-.1],[-.3,.4],[.1,.05]];b=[.15,-.2,.05];h=1e-6
        for penalty in (0,.3):
            value,gW,gb=N['loss_gradient'](rows,labels,W,b,penalty)
            self.assertAlmostEqual(value,float(decimal_objective(rows,labels,W,b,penalty)),12)
            for k in range(3):
                for j in range(3):
                    plus,minus=deepcopy(W),deepcopy(W);bp,bm=b[:],b[:]
                    if j<2:plus[k][j]+=h;minus[k][j]-=h
                    else:bp[k]+=h;bm[k]-=h
                    diff=float((decimal_objective(rows,labels,plus,bp,penalty)-decimal_objective(rows,labels,minus,bm,penalty))/D(str(2*h)))
                    self.assertAlmostEqual(diff,gW[k][j] if j<2 else gb[k],8)

    def test_extreme_logits_and_binary_link(self):
        p,loss=N['probabilities_loss']((1000,999,-1000),2)
        self.assertAlmostEqual(sum(p),1);self.assertEqual(p[2],0)
        self.assertAlmostEqual(loss,2000+math.log1p(math.exp(-1)),11)
        shifted,again=N['probabilities_loss']((0,-1,-2000),2)
        self.assertEqual(p,shifted);self.assertEqual(loss,again)
        for z in (-8,0,7):
            p,_=N['probabilities_loss']((0,z));self.assertAlmostEqual(p[1],1/(1+math.exp(-z)),14)

    def test_common_shift_and_symmetric_penalty(self):
        W=[[1,0],[-.5,1],[-.5,-1]];b=[-.2,0,.2];shift=[2,-1]
        moved=[[w[j]+shift[j] for j in range(2)] for w in W];bb=[v+7 for v in b]
        old=N['loss_gradient'](X,Y,W,b,0)[0];new=N['loss_gradient'](X,Y,moved,bb,0)[0]
        self.assertAlmostEqual(old,new,13)
        reg=.5;delta=N['loss_gradient'](X,Y,moved,bb,reg)[0]-N['loss_gradient'](X,Y,W,b,reg)[0]
        self.assertAlmostEqual(delta,reg*3*sum(x*x for x in shift)/2,12)
        # With two centered rows, ridge is lambda/4 times the squared log-odds slope.
        v=(.6,-.8);W=[[-x/2 for x in v],[x/2 for x in v]]
        self.assertAlmostEqual(sum(x*x for row in W for x in row)/2,sum(x*x for x in v)/4)

    def test_fit_and_class_permutation(self):
        before=deepcopy((X,Y));model=N['fit'](X,Y,3)
        self.assertEqual(tuple(k for k,p in N['predict'](model,X)),Y)
        self.assertLess(model['gradient_norm'],1e-4);self.assertEqual((X,Y),before)
        self.assertAlmostEqual(sum(model['bias']),0,12)
        for j in range(2):self.assertAlmostEqual(sum(w[j] for w in model['W']),0,12)
        perm=(2,0,1);other=N['fit'](X,tuple(perm[y] for y in Y),3)
        for (_,p),(_,q) in zip(N['predict'](model,X),N['predict'](other,X)):
            for k in range(3):self.assertAlmostEqual(p[k],q[perm[k]],12)
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),fence('en', 'text') + '\n')

    def test_intercept_only_and_zero_steps(self):
        model=N['fit'](((),)*6,(0,0,0,1,1,2),3,steps=1000,rate=.5,penalty=10)
        p=N['predict'](model,((),))[0][1]
        for a,b in zip(p,(.5,1/3,1/6)):self.assertAlmostEqual(a,b,12)
        zero=N['fit'](X,Y,3,steps=0)
        self.assertEqual(N['predict'](zero,((0,0),))[0][0],0)
        self.assertAlmostEqual(zero['loss'],math.log(3));self.assertEqual(N['predict'](zero,()),())

    def test_ovr_is_a_different_normalization(self):
        z=(2,0,-1);joint,_=N['probabilities_loss'](z)
        binary=[1/(1+math.exp(-x)) for x in z]
        self.assertGreater(sum(binary),1)
        normalized=[x/sum(binary) for x in binary]
        self.assertGreater(abs(joint[0]-normalized[0]),.3)

    def test_input_contract(self):
        for args in [((),(),3),(X,Y[:-1],3),(X,Y,True),(X,(0,0,0,1,1,1),3),(((True,0),)*3,(0,1,2),3),(((0,),(),(1,)),(0,1,2),3),(((float('nan'),),)*3,(0,1,2),3),(X,(0,0,1,1,2,False),3)]:
            with self.assertRaises(ValueError):N['fit'](*args)
        for key,val in [('steps',True),('steps',-1),('steps',1.0),('rate',0),('rate',float('inf')),('penalty',-.1)]:
            with self.assertRaises(ValueError):N['fit'](X,Y,3,**{key:val})
        model=N['fit'](X,Y,3,steps=0)
        for rows in (((0,),),((True,0),),((float('inf'),0),)):
            with self.assertRaises(ValueError):N['predict'](model,rows)

    def test_bilingual_content(self):
        docs=[article_text(lang) for lang in ('en','zh')]
        self.assertEqual(fence('en', 'text'), fence('zh', 'text'))
        for d in docs:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',d,re.S),[CODE])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',d)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))


if __name__=='__main__':unittest.main()
