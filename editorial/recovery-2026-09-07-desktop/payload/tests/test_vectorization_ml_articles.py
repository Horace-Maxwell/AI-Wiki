import contextlib,io,re,unittest
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch
import numpy as np


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'vectorization.mdx').read_text()


def exact_reference(X,C):
    # Exact Voronoi half-space comparisons, not the broadcasted difference tensor.
    xs=[[F(float(t)) for t in row] for row in X]
    cs=[[F(float(t)) for t in row] for row in C]
    dot=lambda a,b:sum(x*y for x,y in zip(a,b))
    norms=[dot(c,c) for c in cs];labels=[];distances=[]
    for x in xs:
        for j,c in enumerate(cs):
            if all((2*dot(x,[v-u for u,v in zip(c,other)]) < norms[k]-norms[j]) or
                   (2*dot(x,[v-u for u,v in zip(c,other)]) == norms[k]-norms[j] and j<=k)
                   for k,other in enumerate(cs)):
                labels.append(j);distances.append(float(dot(x,x)+norms[j]-2*dot(x,c)));break
        else:raise AssertionError('no exact winner')
    return labels,distances


class VectorizationArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code=re.findall(r'```python\n(.*?)\n```',article_text('en'),re.S)[0]
        cls.ns={'__name__':'article'};exec(cls.code,cls.ns);cls.fit=staticmethod(cls.ns['nearest_blocks'])

    def test_bilingual_code_output(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(self.code,{'__name__':'__main__'})
        for lang in ('en','zh'):
            s=article_text(lang);self.assertEqual(self.code,re.findall(r'```python\n(.*?)\n```',s,re.S)[0])
            self.assertEqual(out.getvalue().strip(),re.findall(r'```text\n(.*?)\n```',s,re.S)[0])
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research'])

    def test_exact_halfspace_reference_and_blocks(self):
        cases=[(np.array([[0,0],[2,0],[5,2],[9,3],[4,4]]),np.array([[0,0],[4,0],[8,4]])),
               (np.array([[-120],[120]],dtype=np.int8),np.array([[-110],[110]],dtype=np.int8)),
               (np.array([[0.,1.],[1.,2.],[2.,3.]]),np.array([[0.,0.],[0.,0.],[3.,3.]])),
               (np.arange(24).reshape(4,6)[:,::-2],np.arange(18).reshape(3,6)[:,::-2]),
               (np.array([[1e6]]),np.array([[1e6-2e-6],[1e6-1e-6]])),
               (np.array([[7.]]),np.array([[3.]]))]
        for x,c in cases:
            expected_labels,expected_dist=exact_reference(x,c)
            before=x.copy(),c.copy()
            for block in (1,2,len(x),len(x)+3):
                a=self.fit(x,c,block);b=min(block,len(x));n,d=x.shape;k=len(c)
                self.assertEqual(a['labels'].tolist(),expected_labels)
                np.testing.assert_allclose(a['squared_distances'],expected_dist,rtol=2e-15,atol=0)
                self.assertEqual(a['blocks'],(n+block-1)//block)
                self.assertEqual(a['distance_buffer_bytes'],8*b*k*(d+1))
                self.assertEqual(a['full_distance_buffer_bytes'],8*n*k*(d+1))
                self.assertFalse(np.shares_memory(a['squared_distances'],x))
            np.testing.assert_array_equal(x,before[0]);np.testing.assert_array_equal(c,before[1])

    def test_reused_named_buffer_allocations_and_last_partial_block(self):
        empty=np.empty;subtract=np.subtract;einsum=np.einsum;allocated=[];sizes=[]
        def capture_empty(shape,*a,**kw):
            result=empty(shape,*a,**kw);allocated.append(result);return result
        def capture_subtract(*a,**kw):
            target=kw['out'];sizes.append(target.shape)
            self.assertTrue(any(np.shares_memory(target,x) and x.ndim==3 for x in allocated))
            return subtract(*a,**kw)
        def capture_einsum(*a,**kw):
            self.assertEqual(a[0],'bkd,bkd->bk');self.assertIs(a[1],a[2])
            self.assertTrue(any(np.shares_memory(kw['out'],x) and x.ndim==2 for x in allocated))
            return einsum(*a,**kw)
        with patch.object(np,'empty',capture_empty),patch.object(np,'subtract',capture_subtract),patch.object(np,'einsum',capture_einsum):
            a=self.fit(np.zeros((5,2)),np.ones((3,2)),2)
        self.assertEqual(sizes,[(2,3,2),(2,3,2),(1,3,2)])
        self.assertEqual([x.shape for x in allocated if x.ndim>=2],[(2,3,2),(2,3)])
        self.assertEqual(a['distance_buffer_bytes'],144)

    def test_cancellation_counterexample(self):
        x=np.array([[1e6]]);c=np.array([[1e6-2e-6],[1e6-1e-6]])
        direct=self.fit(x,c)
        expanded=(x*x).sum(1)[:,None]+(c*c).sum(1)[None,:]-2*x@c.T
        self.assertEqual(direct['labels'].tolist(),[1]);self.assertEqual(expanded.tolist(),[[0.,0.]])
        self.assertEqual(np.maximum(expanded,0).argmin(1).tolist(),[0])

    def test_empty_ties_and_underflow_limit(self):
        a=self.fit(np.empty((0,2)),np.zeros((1,2)),10)
        self.assertEqual(a['labels'].shape,(0,));self.assertEqual(a['squared_distances'].shape,(0,))
        self.assertEqual((a['blocks'],a['distance_buffer_bytes'],a['full_distance_buffer_bytes']),(0,0,0))
        self.assertEqual(self.fit(np.zeros((1,2)),np.zeros((3,2)))['labels'].tolist(),[0])
        x=np.array([[0.]]);c=np.array([[2e-200],[1e-200]])
        with np.errstate(under='ignore'):a=self.fit(x,c)
        self.assertEqual(a['labels'].tolist(),[0]);self.assertEqual(a['squared_distances'].tolist(),[0.])
        self.assertEqual(exact_reference(x,c)[0],[1])

    def test_invalid_shapes_types_and_domains(self):
        valid=np.zeros((1,2))
        invalid=[[[0,0]],np.zeros(2),np.zeros((1,0)),np.zeros((1,2),dtype=bool),
                 np.zeros((1,2),dtype=complex),np.array([['0','0']]),np.array([[np.nan,0]]),
                 np.array([[np.inf,0]]),np.array([[1e6+1,0]])]
        for x in invalid:
            with self.assertRaises(ValueError):self.fit(x,valid)
        for c in (np.empty((0,2)),np.empty((1,3))):
            with self.assertRaises(ValueError):self.fit(valid,c)
        for b in (0,-1,True,1.0,np.int64(2)):
            with self.assertRaises(ValueError):self.fit(valid,valid,b)


if __name__=='__main__':unittest.main()
