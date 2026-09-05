import contextlib,io,itertools,re,unittest
from fractions import Fraction
from pathlib import Path

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'machine-learning.mdx').read_text()

CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'tested'};exec(CODE,N)

class LearningFrameworkChecks(unittest.TestCase):
    def test_quadratic_identity_and_unique_minimum(self):
        count=0
        for residuals in itertools.product((-2,0,3),repeat=3):
            data=tuple((i,i+r) for i,r in enumerate(residuals));b=N['fit'](data)
            # Polynomial coefficient stationarity and loss difference, independently expanded.
            linear=2*sum(x-y for x,y in data);constant=sum((x-y)**2 for x,y in data)
            self.assertEqual(2*len(data)*b+linear,0)
            for candidate in (Fraction(-5),Fraction(1,7),Fraction(8)):
                expanded=(len(data)*candidate*candidate+linear*candidate+constant)/len(data)
                self.assertEqual(N['mse'](candidate,data),expanded)
                self.assertEqual(expanded-N['mse'](b,data),(candidate-b)**2);count+=1
        self.assertEqual(count,81)

    def test_full_example_and_frozen_parameter(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',article_text('en'),re.S)[1]+'\n')
        b=N['fit'](((0,1),(2,4),(4,7)));self.assertEqual(b,2)
        self.assertEqual(N['predict'](b,(10,20)),(12,22));self.assertEqual(b,2)
        shifted=((1,7),(3,9));self.assertEqual(N['mse'](b,shifted),16)
        self.assertEqual(N['fit'](shifted),6);self.assertEqual(b,2)

    def test_duplicates_units_input_preservation_and_large_integers(self):
        data=[[0,1],[2,4],[4,7]];before=[row[:] for row in data]
        b=N['fit'](data);self.assertEqual(N['fit'](data*10),b)
        self.assertEqual(N['mse'](b,data*10),N['mse'](b,data));self.assertEqual(data,before)
        shifted=[(x+100,y+100) for x,y in data];self.assertEqual(N['fit'](shifted),b)
        scaled=[(7*x,7*y) for x,y in data];self.assertEqual(N['fit'](scaled),7*b)
        self.assertEqual(N['mse'](7*b,scaled),49*N['mse'](b,data))
        self.assertEqual(N['predict'](b,()),())
        self.assertEqual(N['fit'](((10**200,10**200+1),)),1)
        self.assertEqual(N['fit'](((0,0),(1,2))),Fraction(1,2))

    def test_invalid_data_and_parameter_contracts(self):
        for data in ([],(),None,'data',[(1,)],[(1,2,3)],[(True,2)],[(1,2.0)],[(1,Fraction(2))],{(1,2)}):
            with self.assertRaises(ValueError):N['fit'](data)
            with self.assertRaises(ValueError):N['mse'](0,data)
        for b in (True,2.0,None,'2'):
            with self.assertRaises(ValueError):N['predict'](b,())
            with self.assertRaises(ValueError):N['mse'](b,((0,0),))
        for readings in (None,'x',[True],[1.0],{1}):
            with self.assertRaises(ValueError):N['predict'](0,readings)

    def test_bilingual_contract(self):
        docs=[article_text(l) for l in ('en','zh')]
        for d in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',d,re.S)[1],CODE)
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(d.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        self.assertEqual(re.findall(r'```text\n(.*?)\n```',docs[0],re.S),re.findall(r'```text\n(.*?)\n```',docs[1],re.S))

if __name__=='__main__':unittest.main()
