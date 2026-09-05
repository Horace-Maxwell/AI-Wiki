import json
import contextlib
import io
import math
from pathlib import Path
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'ica.mdx').read_text()


def example():
    code = re.search(r'```python\n(.*?)\n```', article_text('en'), re.S).group(1)
    ns = {'__name__': 'article_example'}
    exec(compile(code, 'ica-article', 'exec'), ns)
    return ns, code


SOURCES = tuple((a, b) for a in (-1, 1) for b in (-2, -1, 1, 2))


def mixed(matrix, shift=(7, -4)):
    a, b, c, d = matrix
    return tuple((shift[0]+a*u+b*v, shift[1]+c*u+d*v) for u, v in SOURCES)


def source_coordinate_oracle(matrix, initial, budget, tol):
    # Direct Cholesky-whitened mixing from the first sensor's source direction.
    # No estimated covariance or observation-wise fourth-moment update.
    a, b, c, d = matrix
    h = math.hypot(a, b*math.sqrt(2.5))
    sign = 1 if a*d-b*c > 0 else -1
    B = ((a/h, b*math.sqrt(2.5)/h),
         (-sign*b*math.sqrt(2.5)/h, sign*a/h))
    w0 = tuple(v/math.hypot(*initial) for v in initial)
    t0 = tuple(sum(B[j][k]*w0[j] for j in range(2)) for k in range(2))

    def direction(k):
        if t0[0] == 0:
            t = (0, 1)
        elif t0[1] == 0:
            t = (1, 0)
        else:
            # r_k = (kappa2/kappa1)^((3^k-1)/2) * r_0^(3^k).
            q = 3**k
            log_ratio = q*math.log(abs(t0[1]/t0[0])) + (q-1)/2*math.log(41/50)
            ratio_sign = 1 if t0[0]*t0[1] > 0 else -1
            if log_ratio >= 0:
                small = math.exp(-log_ratio)
                t = (small/math.hypot(1, small), ratio_sign/math.hypot(1, small))
            else:
                small = math.exp(log_ratio)
                t = (1/math.hypot(1, small), ratio_sign*small/math.hypot(1, small))
        return tuple(sum(B[j][k]*t[k] for k in range(2)) for j in range(2))

    previous, status, iterations = direction(0), 'iteration-limit', 0
    for iterations in range(1, budget+1):
        current = direction(iterations)
        gap = min(math.dist(current, previous), math.dist(current, tuple(-v for v in previous)))
        previous = current
        if gap <= tol:
            status = 'converged'
            break
    return previous, status, iterations


class ICAArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns, cls.code = example()

    def test_main_and_bilingual_structure(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.ns['main']()
        expected = re.search(r'```text\n(.*?)\n```', article_text('en'), re.S).group(1)+'\n'
        self.assertEqual(output.getvalue(), expected)
        en, zh = article_text('en'), article_text('zh')
        self.assertEqual(self.code, re.search(r'```python\n(.*?)\n```', zh, re.S).group(1))
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$', en, re.S), re.findall(r'\$\$(.*?)\$\$', zh, re.S))
        for text in (en, zh):
            self.assertEqual(re.findall(r'<h2 id="(.*?)">', text),
                ['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'), 4)
            self.assertEqual(json.loads(text.split('---',2)[1])['review'],'checked')

    def test_closed_form_cumulant_dynamics(self):
        cases = 0
        for matrix in ((2,1,1,3),(1,2,3,1),(3,-1,2,2),(-2,1,1,2)):
            for initial in ((1,0),(0,1),(1,2)):
                for budget in (0,1,2,10):
                    model = self.ns['fit_ica'](mixed(matrix), initial, budget, 1e-9)
                    axis, status, iterations = source_coordinate_oracle(matrix, initial, budget, 1e-9)
                    self.assertLess(min(math.dist(axis, model['axes'][0]),
                        math.dist(axis, tuple(-v for v in model['axes'][0]))), 2e-8)
                    self.assertEqual((model['status'],model['iterations']), (status,iterations))
                    cases += 1
        self.assertEqual(cases, 48)

    def test_known_inverse_and_reconstruction(self):
        data = mixed((2,1,1,3))
        model = self.ns['fit_ica'](data)
        values = self.ns['transform'](model, data)
        # A^{-1}=(1/5)[[3,-1],[-1,2]] independent ground truth.
        for (x,y), output in zip(data, values):
            truth = ((3*(x-7)-(y+4))/5, (-(x-7)+2*(y+4))/5/math.sqrt(2.5))
            for u,v in zip(output, truth):
                self.assertAlmostEqual(abs(u),abs(v),places=8)
            w1,w2 = model['axes']
            z = tuple(output[0]*w1[j]+output[1]*w2[j] for j in range(2))
            l00,l10,l11 = model['cholesky']
            self.assertAlmostEqual(7+l00*z[0],x,places=10)
            self.assertAlmostEqual(-4+l10*z[0]+l11*z[1],y,places=10)
        for got,want in zip(model['cumulants'],(-2,-41/25)):
            self.assertAlmostEqual(got,want,places=10)

    def test_whitening_new_rows_and_input_lifetime(self):
        data = list(mixed((2,1,1,3)))
        before = data[:]
        model = self.ns['fit_ica'](iter(data))
        self.assertEqual(data,before)
        self.assertEqual(model,self.ns['fit_ica'](data))
        mean,chol,z = self.ns['whiten'](data)
        for j in range(2):
            self.assertAlmostEqual(sum(row[j] for row in z)/len(z),0,places=12)
            for k in range(2):
                self.assertAlmostEqual(sum(row[j]*row[k] for row in z)/len(z),float(j==k),places=12)
        center = self.ns['transform'](model,(mean,))[0]
        self.assertEqual(center,(0.0,0.0))
        self.assertEqual(self.ns['transform'](model,()),())
        for row in ((10,12),(-5,2)):
            u=self.ns['transform'](model,(row,))[0]
            v=self.ns['transform'](model,(row,mean))[0]
            self.assertEqual(u,v)

    def test_dependent_stationary_diagonal(self):
        data=tuple((a,b) for a in (-1,1) for b in (-1,1))
        model=self.ns['fit_ica'](data,initial=(1,1))
        self.assertEqual((model['status'],model['iterations']),('converged',1))
        values=self.ns['transform'](model,data)
        self.assertAlmostEqual(sum(u*v for u,v in values)/4,0)
        self.assertAlmostEqual(sum(u*u*v*v for u,v in values)/4,0)
        self.assertAlmostEqual(sum(u*u for u,v in values)*sum(v*v for u,v in values)/16,1)
        self.assertAlmostEqual(model['cumulants'][0],-1)

    def test_zero_cumulant_degenerate_and_budget(self):
        values=(-2,-1,-1,0,0,0,0,0,0,1,1,2)
        data=tuple((u,v) for u in values for v in values)
        model=self.ns['fit_ica'](data)
        self.assertEqual((model['status'],model['iterations']),('degenerate-update',1))
        self.assertEqual(model['cumulants'],(0.0,0.0))
        model=self.ns['fit_ica'](data,max_iter=0)
        self.assertEqual((model['status'],model['iterations']),('iteration-limit',0))
        self.assertEqual(model['axes'][0],(1.0,0.0))

    def test_sign_translation_and_row_order(self):
        data=mixed((2,1,1,3))
        pos=self.ns['fit_ica'](data,(1,2))
        neg=self.ns['fit_ica'](data,(-1,-2))
        self.assertEqual(pos,neg)
        reversed_model=self.ns['fit_ica'](data[::-1],(1,2))
        self.assertEqual(pos,reversed_model)
        translated=self.ns['fit_ica'](mixed((2,1,1,3),(15,9)),(1,2))
        for key in ('axes','cholesky','status','iterations','cumulants'):
            self.assertEqual(pos[key],translated[key])

    def test_invalid_inputs(self):
        good=mixed((2,1,1,3))
        bad_data=((),((1,2),(3,4)),((0,0),(1,1),(2,2)),
            ((0,0),(1e-8,0),(0,1e-8)),((0,0),(1,2),(3,4,5)),
            ((0,0),(1,2),(True,3)),((0,0),(1,2),(math.nan,3)),
            ((0,0),(1,2),(10**400,3)),((0,0),(1,2),(1e308,3)),None)
        for data in bad_data:
            with self.assertRaises(ValueError):self.ns['fit_ica'](data)
        for args in ({'max_iter':-1},{'max_iter':True},{'tol':0},{'tol':1},
                     {'tol':math.inf},{'initial':(0,0)},{'initial':(1,)},
                     {'initial':(False,1)}):
            with self.assertRaises(ValueError):self.ns['fit_ica'](good,**args)
        model=self.ns['fit_ica'](good)
        with self.assertRaises(ValueError):self.ns['transform'](model,[(7,-4),(8,False)])


if __name__ == '__main__':
    unittest.main()
