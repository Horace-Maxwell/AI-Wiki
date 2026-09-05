from pathlib import Path
from fractions import Fraction as F
import contextlib,io,math,random,re,unittest
import numpy as np


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'numpy-arrays.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
NS={'__name__':'article'};exec(CODE,NS)


def scalar_statistics(data):
    # Exact raw moments, not NumPy centered variance/reduction/broadcasting.
    columns=list(zip(*data.tolist()));means=[];scales=[];constant=[]
    for values in columns:
        values=[F(float(v)) for v in values];mean=sum(values)/len(values)
        var=sum(v*v for v in values)/len(values)-mean*mean
        means.append(float(mean));scales.append(1.0 if var==0 else math.sqrt(float(var)))
        constant.append(var==0)
    return means,scales,constant


class NumPyArraysArticles(unittest.TestCase):
    def test_exact_scalar_reference(self):
        rng=random.Random(638);fits=0;query_values=0
        for rows,features in ((1,1),(3,2),(5,4)):
            for dtype in (np.int16,np.float32,np.float64):
                data=np.array([[rng.randrange(-8,9) for _ in range(features)] for _ in range(rows)],dtype=dtype)
                if features>1:data[:,-1]=7
                query=np.array([[rng.randrange(-8,9) for _ in range(features)] for _ in range(3)])
                means,scales,constant=scalar_statistics(data)
                model=NS['fit_standardizer'](data);values=NS['transform'](model,query)
                np.testing.assert_allclose(model['mean'],[means],rtol=1e-14,atol=1e-14)
                np.testing.assert_allclose(model['scale'],[scales],rtol=1e-14,atol=1e-14)
                np.testing.assert_array_equal(model['constant'],[constant])
                expected=[[(float(value)-means[j])/scales[j] for j,value in enumerate(row)] for row in query]
                np.testing.assert_allclose(values,expected,rtol=1e-13,atol=1e-13)
                self.assertEqual(model['features'],features);fits+=1;query_values+=query.size
        self.assertEqual(fits,9);self.assertEqual(query_values,63)

    def test_training_conventions_and_constant_policy(self):
        train=np.array([[2,10,5],[4,14,5],[6,18,5]],dtype=np.int8)
        model=NS['fit_standardizer'](train);z=NS['transform'](model,train)
        np.testing.assert_allclose(z.mean(axis=0),[0,0,0],atol=1e-15)
        np.testing.assert_allclose(z.var(axis=0,ddof=0),[1,1,0],atol=1e-15)
        expected=[[math.sqrt(6),math.sqrt(6),2]]
        np.testing.assert_allclose(NS['transform'](model,np.array([[8,22,7]])),expected)
        self.assertFalse(np.allclose(train.std(axis=0,ddof=1)[:2],model['scale'][0,:2]))
        constant=NS['fit_standardizer'](np.full((3,1),0.1))
        np.testing.assert_array_equal(constant['mean'],[[0.1]])
        np.testing.assert_array_equal(NS['transform'](constant,np.full((3,1),0.1)),np.zeros((3,1)))

    def test_input_ownership_strides_and_new_batches(self):
        original=np.arange(12,dtype=np.float64).reshape(3,4).T
        snapshot=original.copy();model=NS['fit_standardizer'](original)
        output=NS['transform'](model,original)
        np.testing.assert_array_equal(original,snapshot)
        self.assertFalse(np.shares_memory(original,output))
        for key in ('mean','scale','constant'):self.assertFalse(np.shares_memory(original,model[key]))
        query=np.array([[2,5,8],[1,4,7]],dtype=np.int16)
        alone=NS['transform'](model,query[:1])
        np.testing.assert_array_equal(alone,NS['transform'](model,query)[:1])
        self.assertEqual(NS['transform'](model,np.empty((0,3))).shape,(0,3))
        before=model['mean'].copy();original[:]=0;np.testing.assert_array_equal(model['mean'],before)
        reverse=snapshot[::-1,::-1];means,scales,_=scalar_statistics(reverse)
        other=NS['fit_standardizer'](reverse)
        np.testing.assert_allclose(other['mean'],[means]);np.testing.assert_allclose(other['scale'],[scales])

    def test_broadcasting_axes_and_products(self):
        a=np.array([[1],[2],[3]]);b=np.array([10,20,30])
        self.assertEqual((a+b).tolist(),[[11,21,31],[12,22,32],[13,23,33]])
        self.assertEqual((a+b[:,None]).tolist(),[[11],[22],[33]])
        x=np.arange(8).reshape(2,4)
        self.assertEqual(x.mean(axis=0,keepdims=True).shape,(1,4))
        self.assertEqual(x.mean(axis=1,keepdims=True).shape,(2,1))
        self.assertEqual((x*x).shape,(2,4));self.assertEqual((x@x.T).shape,(2,2))
        with self.assertRaises(ValueError):_ = np.zeros((2,3))+np.zeros((4,))

    def test_views_fancy_reads_and_fancy_assignment(self):
        a=np.arange(6).reshape(2,3);view=a[:,1:];copy=a[:,[0,2]]
        self.assertTrue(np.shares_memory(a,view));self.assertFalse(np.shares_memory(a,copy))
        view[0,0]=99;copy[0,0]=-7
        self.assertEqual(a.tolist(),[[0,99,2],[3,4,5]])
        a[:,[0,2]]=20
        self.assertEqual(a.tolist(),[[20,99,20],[20,4,20]])
        self.assertEqual(copy[0,0],-7)

    def test_promotion_must_precede_overflow(self):
        small=np.array([100,110],dtype=np.int8)
        expected=[((2*int(v)+128)%256)-128 for v in small]
        self.assertEqual((small+small).tolist(),expected)
        self.assertEqual((small+small).astype(np.int64).tolist(),expected)
        wide=small.astype(np.int64)
        self.assertEqual((wide+wide).tolist(),[200,220])
        model=NS['fit_standardizer'](np.array([[100],[110]],dtype=np.int8))
        self.assertEqual(model['mean'].item(),105)
        self.assertEqual(model['scale'].item(),5)

    def test_input_contract_and_small_variance(self):
        bad=[[[1,2]],np.array([1,2]),np.empty((0,2)),np.empty((2,0)),
             np.ones((2,2),dtype=bool),np.array([[1]],dtype=object),
             np.array([['1']]),np.array([[1j]]),np.array([[np.nan]]),
             np.array([[np.inf]]),np.array([[1000001]]),np.array([[0.0],[1e-14]])]
        for array in bad:
            with self.assertRaises(ValueError):NS['fit_standardizer'](array)
        model=NS['fit_standardizer'](np.ones((2,2)))
        for array in (np.ones((2,3)),np.array([[0,np.nan]]),np.ones((2,2),dtype=bool)):
            with self.assertRaises(ValueError):NS['transform'](model,array)

    def test_bilingual_program_output(self):
        en,zh=article_text('en'),article_text('zh')
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',zh,re.S).group(1))
        out=io.StringIO()
        with contextlib.redirect_stdout(out):NS['main']()
        for text in (en,zh):
            self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',text,re.S).group(1)+'\n')
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',text),
                ['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',en,re.S),re.findall(r'\$\$(.*?)\$\$',zh,re.S))


if __name__=='__main__':unittest.main()
