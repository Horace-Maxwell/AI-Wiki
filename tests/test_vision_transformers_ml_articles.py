from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'vision-transformers.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
from types import SimpleNamespace
namespace={"__name__":"article_example"};exec(program(),namespace);d=SimpleNamespace(**namespace)
class ViTPreflight(unittest.TestCase):
    def test_patch_order_and_literal_projection(self):
        x=np.arange(16.).reshape(4,4,1)
        expected=np.array([[0,1,4,5],[2,3,6,7],[8,9,12,13],[10,11,14,15]])
        np.testing.assert_array_equal(d.patchify(x,2),expected)
        weight=np.arange(8.).reshape(4,2)/8;out=[]
        for row in (0,2):
            for col in (0,2):
                v=np.zeros(2)
                for a in range(2):
                    for b in range(2):v+=x[row+a,col+b,0]*weight[a*2+b]
                out.append(v)
        np.testing.assert_allclose(d.patchify(x,2)@weight,out)

    def test_attention_against_headwise_scalar_reference(self):
        rng=np.random.default_rng(6);x=rng.normal(size=(3,4));block=d.make_block(4,2,8,rng)
        y,a=d.attention(x,block);qkv=x@block['qkv']+block['qkv_bias'];expected=np.zeros((3,4))
        for h in range(2):
            for i in range(3):
                scores=[]
                for j in range(3):
                    scores.append(sum(qkv[i,h*2+k]*qkv[j,4+h*2+k] for k in range(2))/np.sqrt(2))
                weights=np.exp(np.array(scores)-max(scores));weights/=weights.sum()
                for k in range(2):expected[i,h*2+k]=sum(weights[j]*qkv[j,8+h*2+k] for j in range(3))
        expected=expected@block['projection']+block['projection_bias']
        np.testing.assert_allclose(y,expected,atol=1e-12);np.testing.assert_allclose(a.sum(axis=-1),1)

    def test_token_permutation_without_positions(self):
        rng=np.random.default_rng(3);model=d.make_model();patches=rng.normal(size=(16,12));order=rng.permutation(16);zero=np.zeros_like(model['positions'])
        a=d.encode_patches(patches,model,zero);b=d.encode_patches(patches[order],model,zero)
        np.testing.assert_allclose(a['logits'],b['logits'],atol=1e-12)
        np.testing.assert_allclose(a['tokens'][1:][order],b['tokens'][1:],atol=1e-12)

    def test_permuting_positions_together_and_holding_them_fixed(self):
        rng=np.random.default_rng(3);model=d.make_model();patches=rng.normal(size=(16,12));order=rng.permutation(16)
        a=d.encode_patches(patches,model);pos=np.concatenate((model['positions'][:1],model['positions'][1:][order]))
        b=d.encode_patches(patches[order],model,pos)
        np.testing.assert_allclose(a['logits'],b['logits'],atol=1e-12)
        c=d.encode_patches(patches[order],model)
        self.assertGreater(np.max(np.abs(a['logits']-c['logits'])),1e-7)

    def test_pre_norm_residual_then_final_norm(self):
        rng=np.random.default_rng(2);x=rng.normal(size=(4,4));block=d.make_block(4,2,8,rng)
        block['projection'].fill(0);block['second'].fill(0)
        y,_=d.encoder(x,[block],d.norm_params(4))
        np.testing.assert_allclose(y,d.layer_norm(x,d.norm_params(4)))

    def test_layer_norm_axis_and_gelu_identity(self):
        x=np.array([[1.,3.],[5.,7.]])
        expected=np.array([[-1.,1.],[-1.,1.]])/np.sqrt(1+1e-5)
        np.testing.assert_allclose(d.layer_norm(x,d.norm_params(2)),expected)
        z=np.array([-3.,-1.,0.,1.,3.]);np.testing.assert_allclose(d.gelu(z)-d.gelu(-z),z)

    def test_full_forward_shapes_and_normalization(self):
        model=d.make_model();x=np.arange(192.).reshape(8,8,3)/192;r=d.forward(x,model)
        self.assertEqual(r['tokens'].shape,(17,8));self.assertEqual(len(r['attention']),2)
        self.assertEqual(r['attention'][0].shape,(2,17,17));self.assertAlmostEqual(r['probabilities'].sum(),1)
        np.testing.assert_array_equal(r['logits'],d.forward(x,model)['logits'])
        self.assertEqual(((224//16)**2+1)**2,38809);self.assertEqual(((448//16)**2+1)**2,616225)

    def test_invalid_shapes_and_counts(self):
        with self.assertRaises(ValueError):d.patchify(np.ones((5,4,3)),2)
        with self.assertRaises(ValueError):d.make_model(width=7,heads=2)
        with self.assertRaises(ValueError):d.make_model(depth=0)
        with self.assertRaises(ValueError):d.forward(np.zeros((4,4,3)),d.make_model())
        with self.assertRaises(ValueError):d.encode_patches(np.ones((16,12)),d.make_model(),np.zeros((16,8)))
        with self.assertRaises(ValueError):d.patchify(np.full((4,4,1),np.nan),2)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
