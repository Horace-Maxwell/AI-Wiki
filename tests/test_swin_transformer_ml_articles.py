from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'swin-transformer.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
from types import SimpleNamespace
namespace={"__name__":"article_example"};exec(program(),namespace);d=SimpleNamespace(**namespace)
class SwinPreflight(unittest.TestCase):
    def test_window_partition_reverse_and_order(self):
        x=np.arange(48.).reshape(4,6,2);win=d.partition(x,2)
        np.testing.assert_array_equal(win[0],x[:2,:2].reshape(4,2))
        np.testing.assert_array_equal(win[1],x[:2,2:4].reshape(4,2))
        np.testing.assert_array_equal(d.reverse(win,4,6,2),x)

    def test_mask_against_independent_nine_region_construction(self):
        for h,w,m,s in [(8,8,4,2),(6,6,3,1),(8,12,4,2)]:
            labels=np.zeros((h,w),int)
            # Published implementation partitions nine terminal regions in packed coordinates.
            for i in range(h):
                row=0 if i<h-m else (1 if i<h-s else 2)
                for j in range(w):
                    col=0 if j<w-m else (1 if j<w-s else 2);labels[i,j]=3*row+col
            rows=[]
            for i in range(0,h,m):
                for j in range(0,w,m):
                    v=labels[i:i+m,j:j+m].reshape(-1);rows.append(v[:,None]==v[None,:])
            np.testing.assert_array_equal(d.shifted_mask(h,w,m,s),rows)
        self.assertEqual(d.shifted_mask(8,8,4,2).sum(),576)

    def test_relative_bias_offsets(self):
        index=d.relative_index(2)
        self.assertEqual(index[0,0],4);self.assertEqual(index[0,3],0);self.assertEqual(index[3,0],8)
        self.assertTrue((np.diag(index)==4).all());self.assertEqual(len(np.unique(index)),9)

    def test_shifted_attention_against_unrolled_global_reference(self):
        rng=np.random.default_rng(5);x=rng.normal(size=(8,8,4));block=d.make_window_block(4,2,8,4,rng)
        actual,a=d.window_attention(x,block,2);flat=x.reshape(-1,4);qkv=flat@block['qkv']+block['qkv_bias'];result=np.zeros_like(flat)
        groups={}
        for i in range(8):
            for j in range(8):groups.setdefault(((i-2)//4,(j-2)//4),[]).append((i,j))
        for coords in groups.values():
            for ri,ci in coords:
                i=ri*8+ci
                for head in range(2):
                    logits=[]
                    for rj,cj in coords:
                        j=rj*8+cj;idx=(ri-rj+3)*7+(ci-cj+3)
                        logits.append(np.dot(qkv[i,head*2:head*2+2],qkv[j,4+head*2:6+head*2])/np.sqrt(2)+block['relative_bias'][idx,head])
                    probs=np.exp(np.array(logits)-max(logits));probs/=probs.sum()
                    for prob,(rj,cj) in zip(probs,coords):result[i,head*2:head*2+2]+=prob*qkv[rj*8+cj,8+head*2:10+head*2]
        result=result@block['projection']+block['projection_bias']
        np.testing.assert_allclose(actual,result.reshape(8,8,4),atol=1e-12)
        forbidden=~np.broadcast_to(d.shifted_mask(8,8,4,2)[:,None],a.shape)
        self.assertTrue((a[forbidden]==0).all());np.testing.assert_allclose(a.sum(axis=-1),1)

    def test_cross_window_neighbors_but_no_toroidal_wrap(self):
        rng=np.random.default_rng(3);block=d.make_window_block(2,1,4,4,rng)
        block['qkv'].fill(0);block['qkv'][:,4:]=np.eye(2);block['projection'][:]=np.eye(2);block['relative_bias'].fill(0)
        x=np.zeros((8,8,2));x[4,4,0]=1
        regular,_=d.window_attention(x,block,0);shifted,_=d.window_attention(x,block,2)
        self.assertEqual(regular[3,3,0],0);self.assertAlmostEqual(shifted[3,3,0],1/16)
        x.fill(0);x[7,7,0]=1;shifted,_=d.window_attention(x,block,2)
        self.assertEqual(shifted[0,0,0],0);self.assertAlmostEqual(shifted[7,7,0],1/4)

    def test_patch_merge_order_and_normalization(self):
        x=np.array([[[1.,2.],[5.,6.]],[[3.,4.],[7.,8.]]])
        projection=np.eye(8)[:,:4]
        expected=(np.arange(1.,9)-4.5)/np.sqrt(5.25+1e-5)
        np.testing.assert_allclose(d.merge(x,projection,d.norm_params(8)),expected[:4].reshape(1,1,4))

    def test_zero_branches_preserve_signed_state(self):
        rng=np.random.default_rng(7);x=rng.normal(size=(8,8,4));block=d.make_window_block(4,2,8,4,rng)
        block['projection'].fill(0);block['second'].fill(0)
        actual,_=d.swin_block(x,block,2);np.testing.assert_array_equal(actual,x)

    def test_single_window_disables_shift_and_full_forward(self):
        rng=np.random.default_rng(4);x=rng.normal(size=(4,4,4));block=d.make_window_block(4,2,8,4,rng)
        np.testing.assert_allclose(d.window_attention(x,block,2)[0],d.window_attention(x,block,0)[0])
        shapes,p=d.tiny_swin(np.arange(768.).reshape(16,16,3)/768)
        self.assertEqual(shapes,[(8,8,4),(4,4,8)]);self.assertEqual(p.shape,(3,));self.assertAlmostEqual(p.sum(),1)

    def test_invalid_boundaries(self):
        with self.assertRaises(ValueError):d.partition(np.ones((7,8,4)),4)
        with self.assertRaises(ValueError):d.shifted_mask(8,8,4,4)
        with self.assertRaises(ValueError):d.merge(np.ones((3,4,2)),np.ones((8,4)),d.norm_params(8))
        with self.assertRaises(ValueError):d.masked_softmax(np.zeros((2,2)),np.zeros((2,2),bool))
        with self.assertRaises(ValueError):d.tiny_swin(np.ones((8,8,3)))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
