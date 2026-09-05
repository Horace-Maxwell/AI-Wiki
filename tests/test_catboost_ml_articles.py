from pathlib import Path
from fractions import Fraction as F
from math import comb
from itertools import permutations
import contextlib,copy,io,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'catboost.mdx').read_text()


def fence(lang,kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python');N={'__name__':'article'};exec(CODE,N)


def matvec(A,y):
    return tuple(sum((a*b for a,b in zip(row,y)),F()) for row in A)


def constant_closed_form(y,T,rate):
    # A is strictly lower triangular, so its powers vanish after n factors.
    # Sum the binomial expansion of (I-rate*A)^t, without replaying time steps.
    n=len(y)
    B=[[F(int(j<=i),i+1) for j in range(n)] for i in range(n)]
    A=[[F(int(j<i),i+1) for j in range(n)] for i in range(n)]
    power=matvec(B,y);answer=[F() for _ in y]
    for k in range(min(T,n)):
        coefficient=rate*(-rate)**k*comb(T,k+1)
        answer=[a+coefficient*b for a,b in zip(answer,power)]
        power=matvec(A,power)
    return (F(),*answer)


class CatBoostTests(unittest.TestCase):
    def test_encoder_by_quadratic_stationarity_and_dependency_matrix(self):
        cats=('a','b','a','a');y=(1,0,0,1)
        for order in list(permutations(range(4)))[:6]:
            rank={i:p for p,i in enumerate(order)}
            for prior,a in [(F(1,2),F(1)),(F(1,3),F(5,2))]:
                got=N['ordered_stats'](cats,y,order,prior,a)
                for i in range(4):
                    mask=[int(cats[j]==cats[i] and rank[j]<rank[i]) for j in range(4)]
                    quadratic=a+sum(mask);linear=-2*(a*prior+sum(v*z for v,z in zip(mask,y)))
                    z=-linear/(2*quadratic)
                    self.assertEqual(got['scores'][i],z)
                    self.assertEqual(a*(z-prior)+sum(m*(z-v) for m,v in zip(mask,y)),0)
                    self.assertEqual(mask[i],0)
                for i,m,total,z in got['audit']:
                    self.assertEqual(m,sum(cats[j]==cats[i] and rank[j]<rank[i] for j in range(4)))
                    self.assertEqual(total,sum(y[j] for j in range(4) if cats[j]==cats[i] and rank[j]<rank[i]))

    def test_residual_families_against_nilpotent_binomial_formula(self):
        for labels in [(1,),(0,1),(1,0,1,0),(1,1,0,1,0)]:
            order=tuple(reversed(range(len(labels))));y=tuple(F(labels[i]) for i in order)
            for rate in (F(1,2),F(1)):
                for T in (0,1,2,4):
                    got=N['ordered_constants'](labels,order,T,rate)
                    self.assertEqual(got['models'],constant_closed_form(y,T,rate))
                    self.assertEqual(got['prediction'],got['models'][-1])
                    for t,(residuals,models) in enumerate(got['trace'],1):
                        old=constant_closed_form(y,t-1,rate)
                        self.assertEqual(residuals,tuple(v-old[j] for j,v in enumerate(y)))
                        self.assertEqual(models,constant_closed_form(y,t,rate))

    def test_own_and_future_label_exclusion(self):
        cats=('a','b','a','b','a');labels=(1,0,0,1,1);order=(2,0,4,1,3)
        base=N['ordered_stats'](cats,labels,order)
        boosts=N['ordered_constants'](labels,order,3)
        for pos,i in enumerate(order):
            changed=list(labels);changed[i]=1-changed[i]
            updated=N['ordered_stats'](cats,changed,order)
            for j in order[:pos+1]:self.assertEqual(base['scores'][j],updated['scores'][j])
            alt=N['ordered_constants'](changed,order,3)
            for (rs,ms),(rr,mm) in zip(boosts['trace'],alt['trace']):
                self.assertEqual(ms[:pos+1],mm[:pos+1])
                self.assertEqual(rs[:pos],rr[:pos])

    def test_deployment_dictionary_full_counts_and_no_updates(self):
        cats=['a','b','a'];labels=[1,0,0];order=[2,1,0]
        inputs=copy.deepcopy((cats,labels,order));got=N['ordered_stats'](cats,labels,order)
        self.assertEqual((cats,labels,order),inputs)
        model=got['model'];saved=copy.deepcopy(model)
        self.assertEqual(model['stats'],{'a':(2,1),'b':(1,0)})
        self.assertEqual(N['encode'](model,['a','b','unseen']), (F(1,2),F(1,4),F(1,2)))
        self.assertEqual(N['encode'](model,[]),())
        self.assertEqual(model,saved)
        labels[0]=0;cats[0]='new';self.assertEqual(model,saved)

    def test_visible_example_and_smoothing_limits(self):
        cats=('red','blue','red','green','blue','red');y=(1,0,0,1,1,1);order=tuple(range(6))
        self.assertEqual(N['ordered_stats'](cats,y,order)['scores'],(F(1,2),F(1,2),F(3,4),F(1,2),F(1,4),F(1,2)))
        self.assertEqual(N['ordered_constants']((1,0,1,0),(0,1,2,3))['prediction'],F(11,24))
        self.assertEqual(N['ordered_constants']((1,),(0,),4)['prediction'],4)
        for p in (0,F(1,2),1):
            for a in (F(1,100),100):
                got=N['ordered_stats'](('a','a'),(1,0),(0,1),p,a)
                self.assertEqual(got['scores'][0],p)
                self.assertTrue(all(0<=v<=1 for v in got['scores']))
        self.assertNotEqual(N['ordered_stats'](('a','a'),(1,0),(0,1))['scores'],N['ordered_stats'](('a','a'),(1,0),(1,0))['scores'])

    def test_global_mean_prior_reintroduces_own_label(self):
        cats=('a','b','a');y=(0,1,0);order=(0,1,2)
        old=N['ordered_stats'](cats,y,order,F(sum(y),3))['scores'][0]
        changed=(1,1,0)
        new=N['ordered_stats'](cats,changed,order,F(sum(changed),3))['scores'][0]
        self.assertEqual(new-old,F(1,3))

    def test_invalid_contracts(self):
        for args in [((),(),()),(('a',),(0,),()),(('a',),(0,),(True,)),(('a','b'),(0,1),(0,0)),
                     (('a',),(True,),(0,)),(('a',),(2,),(0,)),((None,),(0,),(0,)),(('',),(0,),(0,)),
                     (('a',),(F(1),),(0,)),(('a',),(0,),(1,)),('a',(0,),(0,))]:
            with self.assertRaises(ValueError):N['ordered_stats'](*args)
        for p,a in [(True,1),(0.5,1),(-1,1),(2,1),(0,0),(0,-1),(0,True)]:
            with self.assertRaises(ValueError):N['ordered_stats'](('a',),(0,),(0,),p,a)
        for T,eta in [(True,1),(-1,1),(1,0),(1,2),(1,0.5),(1,True)]:
            with self.assertRaises(ValueError):N['ordered_constants']((1,),(0,),T,eta)
        model=N['ordered_stats'](('a',),(0,),(0,))['model']
        for q in ['a',[None],[''],[1]]:
            with self.assertRaises(ValueError):N['encode'](model,q)
        with self.assertRaises(ValueError):N['ordered_constants']((),())

    def test_bilingual_code_output_and_structure(self):
        self.assertEqual(CODE,fence('zh','python'))
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue().strip(),fence('en','text'))
        self.assertEqual(fence('en','text'),fence('zh','text'))
        for lang in ('en','zh'):
            text=article_text(lang)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$\n(.*?)\n\$\$',article_text('en'),re.S),re.findall(r'\$\$\n(.*?)\n\$\$',article_text('zh'),re.S))


if __name__=='__main__':unittest.main()
