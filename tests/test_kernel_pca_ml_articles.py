import contextlib
from fractions import Fraction as F
import io
from math import sqrt
from pathlib import Path
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'kernel-pca.mdx').read_text()


class KernelPCAArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code=re.findall(r'```python\n(.*?)\n```',article_text('en'),re.S)[0]
        ns={'__name__':'article_example'};exec(cls.code,ns)
        cls.fit=staticmethod(ns['kernel_pca']);cls.project=staticmethod(ns['project'])

    def test_bilingual_code_and_stdout(self):
        self.assertEqual(self.code,re.findall(r'```python\n(.*?)\n```',article_text('zh'),re.S)[0])
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(self.code,{'__name__':'__main__'})
        for lang in ('en','zh'):
            self.assertEqual(out.getvalue().strip(),re.findall(r'```text\n(.*?)\n```',article_text(lang),re.S)[0].strip())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',article_text(lang)),
                             ['intuition','theory','implementation','limitations','exercises','research'])

    def test_explicit_features_and_optimal_variance_certificate(self):
        cases=[[-2,-1,0,1,2],[0,1,2,4],[1,1,2,2],[-2,0,0,2],[3,3,3],
               [F(-1,2),0,F(3,2),2],[-3,-2,1,5],[0,2]]
        for data in cases:
            x=tuple(map(F,data));n=len(x);mx=sum(x)/n;mx2=sum(t*t for t in x)/n
            a=self.fit(data);directions=[]
            feature_gram=tuple(tuple(2*(u-mx)*(v-mx)+(u*u-mx2)*(v*v-mx2) for v in x) for u in x)
            self.assertEqual(a['centered_gram'],feature_gram)
            aa=2*sum((t-mx)**2 for t in x)/n
            bb=sum((t*t-mx2)**2 for t in x)/n
            cross=sum((t-mx)*(t*t-mx2) for t in x)/n
            C=[[float(aa),sqrt(2)*float(cross)],[sqrt(2)*float(cross),float(bb)]]
            self.assertEqual(a['total_variance'],aa+bb)
            for alpha,var in zip(a['alphas'],a['variances']):
                u=(sqrt(2)*sum(float(t-mx)*c for t,c in zip(x,alpha)),
                   sum(float(t*t-mx2)*c for t,c in zip(x,alpha)))
                directions.append(u)
                self.assertAlmostEqual(sum(t*t for t in u),1,places=8)
                for i in range(2):self.assertAlmostEqual(sum(C[i][j]*u[j] for j in range(2)),var*u[i],places=7)
            if directions:
                top=a['variances'][0]
                # PSD of top*I-C certifies no unit direction has larger variance.
                self.assertGreaterEqual(top-C[0][0],-1e-8)
                self.assertGreaterEqual(top-C[1][1],-1e-8)
                self.assertGreaterEqual((top-C[0][0])*(top-C[1][1])-C[0][1]**2,-1e-7)
            if len(directions)==2:self.assertAlmostEqual(sum(u*v for u,v in zip(*directions)),0,places=8)
            queries=[F(-3,2),F(0),F(3)]
            coordinates=self.project(a,queries)
            for z,row in zip(queries,coordinates):
                for got,u in zip(row,directions):
                    want=sqrt(2)*float(z-mx)*u[0]+float(z*z-mx2)*u[1]
                    self.assertAlmostEqual(got,want,places=8)
            for i,row in enumerate(a['coordinates']):
                for j,col in enumerate(a['coordinates']):
                    self.assertAlmostEqual(sum(u*v for u,v in zip(row,col)),float(feature_gram[i][j]),places=7)
            for j,var in enumerate(a['variances']):
                self.assertAlmostEqual(sum(row[j] for row in a['coordinates'])/n,0,places=9)
                self.assertAlmostEqual(sum(row[j]**2 for row in a['coordinates'])/n,var,places=8)

    def test_mode_normalization_rank_and_truncation(self):
        full=self.fit([-2,-1,0,1,2]);one=self.fit([-2,-1,0,1,2],1)
        self.assertEqual(full['rank'],2);self.assertEqual(one['rank'],2)
        for actual,expected in zip(full['eigenvalues'],(20,14)):self.assertAlmostEqual(actual,expected,places=9)
        self.assertAlmostEqual(one['ratios'][0],10/17,places=10)
        for got,row in zip(one['coordinates'],full['coordinates']):self.assertAlmostEqual(got[0],row[0],places=10)
        self.assertEqual(len(self.fit([1,1,2,2],2)['eigenvalues']),1)
        zero=self.fit([1,1,1]);self.assertEqual(zero['rank'],0)
        self.assertEqual(zero['coordinates'],((),(),()));self.assertEqual(self.project(zero,[0,2]),((),()))

    def test_training_center_is_not_query_center_or_input_center(self):
        a=self.fit([0,1,2]);snapshot=repr(a)
        self.assertEqual(self.project(a,[]),())
        alone=self.project(a,[3])[0];batch=self.project(a,[3,-2,1])[0]
        self.assertEqual(alone,batch)
        self.assertEqual(repr(a),snapshot)
        shifted=self.fit([-1,0,1])
        self.assertNotEqual(a['centered_gram'],shifted['centered_gram'])
        # Even zero-mean raw inputs have a nonzero mean square feature.
        a=self.fit([-2,-1,0,1,2]);z=self.project(a,[0])[0]
        self.assertAlmostEqual(z[0],0,places=10);self.assertAlmostEqual(z[1],-2,places=10)

    def test_all_training_modes_do_not_span_every_new_point(self):
        a=self.fit([0,1]);z=self.project(a,[2])[0]
        feature_norm=F(67,4)
        self.assertAlmostEqual(float(feature_norm)-sum(v*v for v in z),8/3,places=9)

    def test_repeated_eigenspace_and_row_order(self):
        data=[-2,0,0,2];a=self.fit(data)
        for value in a['eigenvalues']:self.assertAlmostEqual(value,16,places=9)
        with self.assertRaises(ArithmeticError):self.fit(data,1)
        order=[2,3,0,1];b=self.fit([data[i] for i in order])
        pa=self.project(a,[-1,1,3]);pb=self.project(b,[-1,1,3])
        for i in range(3):
            for j in range(3):self.assertAlmostEqual(sum(u*v for u,v in zip(pa[i],pa[j])),sum(u*v for u,v in zip(pb[i],pb[j])),places=8)

    def test_input_contract_and_precision_failures(self):
        original=[0,1,2];snapshot=original[:];a=self.fit(original);self.assertEqual(original,snapshot)
        for data in ([],[1],list(range(21)),[0,True],[0,1.0],[0,'1'],[0,101],{0,1}):
            with self.assertRaises(ValueError):self.fit(data)
        for count in (0,3,True,F(1)):
            with self.assertRaises(ValueError):self.fit([0,1,2],count)
        for data in ([True],[1.0],[101],{1}):
            with self.assertRaises(ValueError):self.project(a,data)
        with self.assertRaises(ArithmeticError):self.fit([0,F(1,10**10)])
        with self.assertRaises(ArithmeticError):self.fit([0,F(1,10**6),F(2,10**6)])


if __name__=='__main__':unittest.main()
