from pathlib import Path
from decimal import Decimal as D, localcontext
from itertools import product
import contextlib,copy,io,math,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'gaussian-mixtures.mdx').read_text()


def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)


def namespace():
    result={'__name__':'article_test'};exec(program(),result);return result


def full_assignment_reference(xs,means,weights,variance,rounds):
    # Whole-sample latent assignments, with Decimal joint probabilities.
    # This does not normalize each row's log scores as the program does.
    with localcontext() as ctx:
        ctx.prec=70
        xs,means=tuple(map(lambda v:D(str(v)),xs)),tuple(map(lambda v:D(str(v)),means))
        weights=tuple(D(str(v))/sum(D(str(w)) for w in weights) for v in weights)
        variance=D(str(variance));n,k=len(xs),len(means)
        pi=D('3.141592653589793238462643383279502884197169399375105820974944592307816406')
        normal=1/(2*pi*variance).sqrt();trace=[]
        for t in range(rounds+1):
            worlds=[]
            for assignment in product(range(k),repeat=n):
                joint=D(1)
                for x,j in zip(xs,assignment):
                    joint*=weights[j]*normal*(-(x-means[j])**2/(2*variance)).exp()
                worlds.append((assignment,joint))
            total=sum(p for a,p in worlds)
            resp=tuple(tuple(sum(p for a,p in worlds if a[i]==j)/total for j in range(k)) for i in range(n))
            trace.append((means,weights,total.ln(),resp))
            if t<rounds:
                counts=tuple(sum(p*a.count(j) for a,p in worlds)/total for j in range(k))
                sums=tuple(sum(p*sum(x for x,label in zip(xs,a) if label==j) for a,p in worlds)/total for j in range(k))
                means=tuple(s/c for s,c in zip(sums,counts));weights=tuple(c/n for c in counts)
        return trace


class GaussianMixtureArticles(unittest.TestCase):
    def setUp(self):self.api=namespace()
    def close(self,a,b):self.assertTrue(math.isclose(a,float(b),rel_tol=2e-12,abs_tol=2e-12),(a,b))

    def test_whole_latent_assignment_reference(self):
        cases=[((-2,0,3),(-1,2),(1,2),1),((-3,-2,2,3),(-1,1),(1,1),1),
               ((0,2,5),(-1,1,4),(1,2,1),2),((3,),(0,),(1,),1)]
        for xs,means,weights,var in cases:
            m=self.api['fit'](xs,means,var,3,weights)
            reference=full_assignment_reference(xs,means,weights,var,3)
            for got,(mu,pi,ll,resp) in zip(m['trace'],reference):
                for a,b in zip(got[0],mu):self.close(a,b)
                for a,b in zip(got[1],pi):self.close(a,b)
                self.close(got[2],ll)
            for row,want in zip(m['responsibilities'],reference[-1][3]):
                for a,b in zip(row,want):self.close(a,b)
            self.assertTrue(all(b[2]>=a[2]-1e-12 for a,b in zip(m['trace'],m['trace'][1:])))

    def test_auxiliary_bound_and_mstep_stationarity(self):
        xs=(-2,0,3);m=self.api['fit'](xs,(-1,2),rounds=1,initial_weights=(1,2))
        old=self.api['fit'](xs,(-1,2),rounds=0,initial_weights=(1,2))
        r=old['responsibilities'];v=m['variance']
        def lower_bound(means,weights):
            return math.fsum(q*(math.log(weights[j])-.5*math.log(2*math.pi*v)
                      -(x-means[j])**2/(2*v)-math.log(q))
                      for x,row in zip(xs,r) for j,q in enumerate(row) if q)
        self.close(lower_bound(old['means'],old['weights']),old['log_likelihood'])
        self.assertGreaterEqual(lower_bound(m['means'],m['weights']),lower_bound(old['means'],old['weights']))
        self.assertGreaterEqual(m['log_likelihood']+1e-12,lower_bound(m['means'],m['weights']))
        for j,mu in enumerate(m['means']):self.close(math.fsum(row[j]*(x-mu) for x,row in zip(xs,r)),0)

    def test_symmetric_initialization_is_not_global_guarantee(self):
        xs=(-3,-2,2,3)
        good=self.api['fit'](xs,(-1,1));stuck=self.api['fit'](xs,(0,0))
        self.assertEqual(stuck['means'],(0,0));self.assertEqual(stuck['weights'],(.5,.5))
        self.assertGreater(good['log_likelihood'],stuck['log_likelihood'])
        self.assertEqual(self.api['predict'](good,(0,))['responsibilities'],((.5,.5),))
        self.assertEqual(round(good['means'][1],6),2.499908)

    def test_one_component_and_density_not_probability(self):
        m=self.api['fit']((1,2,6),(-4,),rounds=1)
        self.close(m['means'][0],3);self.assertEqual(m['weights'],(1,))
        for value in (5e-324,-5e-324,0.0,3.0):
            for means in ((value,),(value,value)):
                constant=self.api['fit']((value,value),means,rounds=2)
                self.assertEqual(constant['means'],(value,)*len(means))
        narrow=self.api['fit']((0,),(0,),variance=.01,rounds=0)
        self.assertGreater(math.exp(narrow['log_densities'][0]),1)

    def test_stable_tails_and_numerical_stop(self):
        m=self.api['fit']((0,),(0,1),rounds=0)
        q=self.api['predict'](m,(1000,))
        self.assertTrue(math.isfinite(q['log_densities'][0]));self.close(sum(q['responsibilities'][0]),1)
        stop=self.api['fit']((0,),(0,1000),rounds=2)
        self.assertEqual((stop['status'],stop['rounds_completed']),('numerical-empty-component',0))
        self.assertEqual(stop['means'],(0,1000))
        near=self.api['fit']((0,1),(0,1+math.sqrt(1490)),rounds=0)
        count=sum(row[1] for row in near['responsibilities'])
        self.assertGreater(count,0);self.assertEqual(count/2,0)
        stopped=self.api['fit']((0,1),(0,1+math.sqrt(1490)),rounds=1)
        self.assertEqual((stopped['status'],stopped['rounds_completed']),('numerical-empty-component',0))

    def test_zero_round_permutation_and_preservation(self):
        xs=[-2,0,3];means=[-1,2];weights=[1,2];saved=copy.deepcopy((xs,means,weights))
        m=self.api['fit'](xs,means,rounds=3,initial_weights=weights);snapshot=copy.deepcopy(m)
        reversed_model=self.api['fit'](xs,list(reversed(means)),rounds=3,initial_weights=list(reversed(weights)))
        for a,b in zip(m['means'],reversed(reversed_model['means'])):self.close(a,b)
        self.close(m['log_likelihood'],reversed_model['log_likelihood'])
        self.assertEqual(self.api['predict'](m,[]) , {'responsibilities':(),'log_densities':()})
        self.assertEqual(m,snapshot);self.assertEqual((xs,means,weights),saved)
        zero=self.api['fit'](xs,means,rounds=0)
        self.assertEqual(zero['rounds_completed'],0);self.assertEqual(len(zero['trace']),1)

    def test_invalid_input_and_unrepresentable_arithmetic(self):
        for xs,mu in (([],[0]),([0],[]),([True],[0]),([float('nan')],[0]),([0],[float('inf')]),([0]*51,[0]),([0],[0]*6)):
            with self.assertRaises(ValueError):self.api['fit'](xs,mu)
        for kw in ({'variance':0},{'variance':-1},{'variance':True},{'rounds':True},{'rounds':-1},{'rounds':51},{'initial_weights':[0,1]},{'initial_weights':[1]},{'initial_weights':[1e-300,1e300]}):
            with self.assertRaises(ValueError):self.api['fit']([0],[0,1],**kw)
        for xs,mu in (([1e308],[-1e308]),([10**1000],[0])):
            with self.assertRaises(ValueError):self.api['fit'](xs,mu)
        model=self.api['fit']([0],[0])
        with self.assertRaises(ValueError):self.api['predict'](model,[False])

    def test_bilingual_code_and_stdout(self):
        code=program();self.assertEqual(code,re.search(r'```python\n(.*?)\n```',article_text('zh'),re.S).group(1))
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(code,{'__name__':'__main__'})
        for lang in ('en','zh'):
            self.assertEqual(out.getvalue().strip(),re.search(r'```text\n(.*?)\n```',article_text(lang),re.S).group(1))


if __name__=='__main__':unittest.main()
