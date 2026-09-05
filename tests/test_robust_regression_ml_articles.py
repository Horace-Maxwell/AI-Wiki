from pathlib import Path
from fractions import Fraction as F
from itertools import product
import contextlib,copy,io,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'robust-regression.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'tested'};exec(CODE,N)


def primal(rows,beta,c):
    # Positive-part identity, independent of the implementation's rho branch.
    return sum((F(a)*beta-y)**2-max(F(0),abs(F(a)*beta-y)-c)**2
               for a,y in rows)/(2*len(rows))


def dual_certificate(rows,beta,c):
    # Fenchel dual: |u_i|<=c and sum a_i*u_i=0 yields a global lower bound.
    u=tuple(min(c,max(-c,F(a)*beta-y)) for a,y in rows)
    assert sum(F(a)*v for (a,y),v in zip(rows,u))==0
    dual=sum(-v*y-v*v/2 for (a,y),v in zip(rows,u))/len(rows)
    assert dual==primal(rows,beta,c)
    return dual


class RobustRegressionTests(unittest.TestCase):
    def test_exact_examples_and_tail_magnitude(self):
        for extreme in (100,10000,10**100):
            rows=tuple((1,y) for y in (0,1,1,2,extreme));got=N['fit'](rows)
            self.assertEqual(got['coefficient'],F(4,3))
            self.assertEqual(got['minimizers'],(F(4,3),F(4,3)))
            self.assertEqual(N['least_squares'](rows),F(extreme+4,5))
        lever=((1,1),(2,2),(100,1000));got=N['fit'](lever)
        self.assertEqual(got['coefficient'],F(99997,10000));self.assertEqual(got['score'],0)
        self.assertEqual(N['least_squares'](lever),F(6667,667))

    def test_global_dual_certificates(self):
        count=0
        for responses in product((-2,0,3),repeat=3):
            rows=tuple(zip((-1,0,2),responses))
            for c in (F(1,2),F(2)):
                model=N['fit'](rows,c);lo,hi=model['minimizers']
                for beta in (lo,(lo+hi)/2,hi):
                    self.assertEqual(dual_certificate(rows,beta,c),model['loss']);count+=1
                self.assertGreater(primal(rows,lo-1,c),model['loss'])
                self.assertGreater(primal(rows,hi+1,c),model['loss'])
        self.assertEqual(count,162)

    def test_flat_and_singleton_solutions(self):
        flat=N['fit'](((1,-10),(1,10)))
        self.assertEqual(flat['minimizers'],(F(-9),F(9)))
        for beta in (F(-9),F(-3),F(0),F(8),F(9)):
            self.assertEqual(primal(((1,-10),(1,10)),beta,F(1)),flat['loss'])
        self.assertEqual(N['fit'](((-2,3),))['minimizers'],(F(-3,2),F(-3,2)))
        constant=N['fit'](((0,100),(1,2)))
        self.assertEqual(constant['coefficient'],2)
        self.assertEqual(constant['loss'],F(199,4))

    def test_units_and_parameter_transformations(self):
        rows=((-2,1),(1,3),(3,-1));base=N['fit'](rows,F(2))
        shifted=N['fit'](tuple((a,y+7*a) for a,y in rows),F(2))
        self.assertEqual(shifted['minimizers'],tuple(b+7 for b in base['minimizers']))
        units=N['fit'](tuple((a,10*y) for a,y in rows),F(20))
        self.assertEqual(units['coefficient'],10*base['coefficient'])
        self.assertEqual(units['loss'],100*base['loss'])
        rescaled=N['fit'](tuple((-3*a,y) for a,y in rows),F(2))
        self.assertEqual(rescaled['minimizers'],tuple(sorted(b/F(-3) for b in base['minimizers'])))
        self.assertEqual(N['fit'](rows*3,F(2)),base)

    def test_loss_join_and_large_cutoff(self):
        c=F(3,2);h=F(1,10**6)
        self.assertEqual(N['rho'](c,c),c*c/2)
        self.assertEqual((N['rho'](c+h,c)-N['rho'](c,c))/h,c)
        self.assertEqual((N['rho'](c,c)-N['rho'](c-h,c))/h,c-h/2)
        rows=((1,-2),(1,1),(1,4))
        self.assertEqual(N['fit'](rows,100)['coefficient'],N['least_squares'](rows))
        tiny=N['fit'](((1,F(1,10**90)),),F(1,10**100))
        self.assertEqual(tiny['coefficient'],F(1,10**90))

    def test_no_mutation_and_prediction(self):
        rows=[[1,0],[1,1],[1,1],[1,2],[1,100]];before=copy.deepcopy(rows)
        model=N['fit'](rows);self.assertEqual(rows,before)
        rows[0][1]=999;self.assertEqual(model['coefficient'],F(4,3))
        self.assertEqual(N['predict'](model,(0,1,-2)),(0,F(4,3),F(-8,3)))
        self.assertEqual(N['predict'](model,()),())
        self.assertEqual(N['fit'](before[::-1]),model)

    def test_invalid_inputs(self):
        for rows in ((),((0,2),),((1,),),((1,2,3),),((True,1),),((1,1.),),'bad'):
            with self.assertRaises(ValueError):N['fit'](rows)
            with self.assertRaises(ValueError):N['least_squares'](rows)
        for c in (0,-1,True,1.,'1'):
            with self.assertRaises(ValueError):N['fit'](((1,1),),c)
        model=N['fit'](((1,1),))
        for q in ((True,),(1.,),'bad'):
            with self.assertRaises(ValueError):N['predict'](model,q)

    def test_bilingual_code_math_and_output(self):
        docs=[article_text(lang) for lang in ('en','zh')]
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        for d in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',d,re.S)[1],CODE)
            self.assertEqual(re.search(r'```text\n(.*?)\n```',d,re.S)[1]+'\n',out.getvalue())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',d)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':unittest.main()
