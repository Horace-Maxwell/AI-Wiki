import unittest
import numpy as np
import context_window as cw
import long_context as lc
import kv_cache as kv
import multiquery as mq
import grouped_query as gq
import flash_blocks as fb

class ContextWindow(unittest.TestCase):
    def test_budget(self):
        a=cw.pack([('a','one two three'),('b','four five')],8,3,1)
        self.assertEqual(a,dict(selected=['a'],skipped=['b'],used=3,remaining=1,total_reserved=7))
    def test_exact_fit_and_zero(self):
        self.assertEqual(cw.pack([('a','one two')],3,1)['remaining'],0)
        self.assertEqual(cw.pack([],0,0)['total_reserved'],0)
    def test_invalid_budget(self):
        for args in [(1,2,0),(-1,0,0),(3,1.2,0),(True,0,0)]:
            with self.assertRaises(ValueError):cw.pack([], *args)
    def test_token_convention(self):
        self.assertEqual(cw.tokens('中 文\n one  two'),['中','文','one','two'])
        self.assertEqual(len(cw.tokens('中文没有空格')),1)
    def test_window_counts_and_causality(self):
        a=np.array(cw.visibility(6,3));self.assertEqual(a.sum(axis=1).tolist(),[1,2,3,3,3,3])
        self.assertTrue(np.all(a[np.triu_indices(6,1)]==0));self.assertEqual(a[5].tolist(),[0,0,0,1,1,1])
    def test_reorder_changes_evidence(self):
        d=[('intro','a b c d e'),('answer','code is seven here'),('other','two words')]
        self.assertNotIn('answer',cw.pack(d,14,4,2)['selected'])
        self.assertIn('answer',cw.pack([d[1],d[0],d[2]],14,4,2)['selected'])

class LongContext(unittest.TestCase):
    def test_oracle_control(self):
        for n in [1,4,8,12]:
            r=lc.evaluate(n);self.assertEqual(r['accuracy']['full'],1);self.assertEqual(r['accuracy']['exact_retrieval'],1)
    def test_edge_formula(self):
        for n in range(1,20):
            for e in range(4):self.assertEqual(lc.evaluate(n,e)['accuracy']['edges'],min(n,2*e)/n)
    def test_position_pattern(self):
        self.assertEqual([c['edges'] for c in lc.evaluate(8)['cases']],[1,1,0,0,0,0,1,1])
    def test_unambiguous_fixture(self):
        for p in range(9):
            a=lc.records(9,p);self.assertEqual(len(set(k for k,v in a)),9);self.assertEqual(a[p],('target','violet'))
    def test_missing_and_duplicate(self):
        self.assertIsNone(lc.lookup([], 'x'));self.assertIsNone(lc.lookup([('x','a'),('x','b')],'x'))
    def test_boundary(self):
        self.assertIsNone(lc.read([('x','a')],'x',0))
        with self.assertRaises(ValueError):lc.read([], 'x',-1)
        with self.assertRaises(ValueError):lc.records(0,0)

class KVCache(unittest.TestCase):
    def test_all_prefixes_equal(self):
        for seed in [0,17,44]:
            x,w=kv.setup(seed);y,cache=kv.incremental(x,w)
            for i in range(1,len(x)+1):np.testing.assert_allclose(y[i-1],kv.full(x[:i],w)[-1],atol=1e-13)
    def test_future_invariance(self):
        x,w=kv.setup();before=kv.full(x,w);x[4:]+=7
        np.testing.assert_allclose(before[:4],kv.full(x,w)[:4],atol=1e-14)
    def test_cache_contents(self):
        x,w=kv.setup();_,cache=kv.incremental(x,w)
        np.testing.assert_allclose(cache[0][0],x@w[0,1]);np.testing.assert_allclose(cache[0][1],x@w[0,2])
        self.assertEqual([k.shape for k,v in cache],[(6,4),(6,4)])
    def test_byte_arithmetic(self):
        self.assertEqual(kv.cache_bytes(1,32,4096,32,128,2),2147483648)
        self.assertEqual(kv.cache_bytes(1,32,4096,8,128,2),536870912)
        self.assertEqual(kv.cache_bytes(1,32,4096,1,128,2),67108864)
    def test_eviction_is_different(self):
        x,w=kv.setup();a=kv.full(x,w);b,c=kv.incremental(x,w,3)
        self.assertGreater(np.max(abs(a[-1]-b[-1])),1e-4)
        self.assertGreater(np.max(abs(b[-1]-kv.full(x[-3:],w)[-1])),1e-4)
        self.assertTrue(all(len(k)==3 for k,v in c))
    def test_invalid(self):
        x,w=kv.setup()
        with self.assertRaises(ValueError):kv.incremental(x,w,0)
        with self.assertRaises(ValueError):kv.cache_bytes(1,32,0,8,128,2)

class MultiQuery(unittest.TestCase):
    def test_independent_scalar_reference(self):
        q,k,v=mq.example();out,p=mq.attention(q,k,v)
        for h in range(4):
            for t in range(5):
                scores=np.array([sum(q[h,t,d]*k[j,d] for d in range(2))/np.sqrt(2) for j in range(t+1)])
                a=np.exp(scores-max(scores));a/=sum(a)
                for d in range(2):self.assertAlmostEqual(out[h,t,d],sum(a[j]*v[j,d] for j in range(t+1)),places=13)
    def test_weights(self):
        q,k,v=mq.example();out,p=mq.attention(q,k,v)
        np.testing.assert_allclose(p.sum(axis=-1),1);self.assertTrue((p[:,np.triu_indices(5,1)[0],np.triu_indices(5,1)[1]]==0).all())
        self.assertGreater(np.max(abs(p[0]-p[1])),.01)
    def test_identical_queries(self):
        q,k,v=mq.example();q[:]=q[0];out,p=mq.attention(q,k,v)
        for h in range(4):np.testing.assert_allclose(out[h],out[0])
    def test_first_token(self):
        q,k,v=mq.example();out,p=mq.attention(q,k,v)
        np.testing.assert_allclose(out[:,0],np.broadcast_to(v[0],(4,2)))
    def test_shared_equals_expanded_gqa(self):
        q,k,v=mq.example();out,_=mq.attention(q,k,v)
        expanded,_=gq.attention(q,np.repeat(k[None],4,axis=0),np.repeat(v[None],4,axis=0))
        np.testing.assert_allclose(out,expanded,atol=1e-14)
    def test_invalid_shapes(self):
        q,k,v=mq.example()
        with self.assertRaises(ValueError):mq.attention(q,k[:-1],v[:-1])

class GroupedQuery(unittest.TestCase):
    def test_endpoints(self):
        x,wq,wk,wv=gq.example();q=np.einsum('td,hdk->htk',x,wq)
        k=x@gq.pool(wk,1)[0];v=x@gq.pool(wv,1)[0]
        np.testing.assert_allclose(gq.converted(x,wq,wk,wv,1)[0],mq.attention(q,k,v)[0],atol=1e-14)
        np.testing.assert_array_equal(gq.pool(wk,4),wk)
    def test_group_assignments(self):
        q=np.zeros((4,1,1));k=np.zeros((2,1,1));v=np.array([[[3.]],[[8.]]])
        out,_=gq.attention(q,k,v);self.assertEqual(out[:,0,0].tolist(),[3,3,8,8])
    def test_pool_stationary_and_minimum(self):
        x,wq,wk,wv=gq.example();p=gq.pool(wk,2)
        for i in range(2):
            sub=wk[2*i:2*i+2];np.testing.assert_allclose((sub-p[i]).sum(axis=0),0,atol=1e-15)
            self.assertLess(np.sum((sub-p[i])**2),np.sum((sub-(p[i]+.2))**2))
    def test_identical_groups_preserved(self):
        x,wq,wk,wv=gq.example();wk[1]=wk[0];wk[3]=wk[2];wv[1]=wv[0];wv[3]=wv[2]
        np.testing.assert_allclose(gq.converted(x,wq,wk,wv,2)[0],gq.converted(x,wq,wk,wv,4)[0],atol=1e-14)
    def test_arbitrary_pool_changes_outputs(self):
        args=gq.example();self.assertGreater(np.max(abs(gq.converted(*args,2)[0]-gq.converted(*args,4)[0])),.01)
    def test_invalid_groups(self):
        _,_,wk,_=gq.example()
        for n in [0,3,5,1.5]:
            with self.assertRaises(ValueError):gq.pool(wk,n)

class FlashBlocks(unittest.TestCase):
    def test_partitions_masks_and_shapes(self):
        rng=np.random.default_rng(8)
        for t,s,d,v in [(7,7,3,2),(3,8,2,4),(1,1,1,1)]:
            q=rng.normal(size=(t,d));k=rng.normal(size=(s,d));values=rng.normal(size=(s,v))
            for mask in [np.ones((t,s),bool),rng.random((t,s))>.5]:
                for b in [1,2,3,20]:np.testing.assert_allclose(fb.blocked(q,k,values,mask,b)[0],fb.dense(q,k,values,mask),atol=1e-13)
    def test_extreme_stable(self):
        q=np.array([[1.]]);k=np.array([[1000.],[999.],[-1000.]]);v=np.array([[3.],[7.],[9.]])
        out,info=fb.blocked(q,k,v,np.ones((1,3),bool),1)
        self.assertAlmostEqual(out[0,0],(3+7/np.e)/(1+1/np.e),places=13)
        self.assertTrue(np.isfinite(out).all())
    def test_masked_tiles_and_rows(self):
        q=np.ones((2,2));k=np.ones((4,2));v=np.arange(8.).reshape(4,2);mask=np.array([[0,0,1,0],[0,0,0,0]],bool)
        out,info=fb.blocked(q,k,v,mask,2);np.testing.assert_array_equal(out[0],v[2]);np.testing.assert_array_equal(out[1],[0,0])
        self.assertEqual(info['traces'][1],[])
    def test_online_trace(self):
        q=np.array([[1.]]);k=np.array([[0.],[np.log(2)],[np.log(4)]]);v=np.array([[1.],[3.],[8.]])
        out,info=fb.blocked(q,k,v,np.ones((1,3),bool),1)
        self.assertAlmostEqual(out[0,0],39/7)
        trace=info['traces'][0];self.assertAlmostEqual(trace[-1]['normalizer'],7/4)
        self.assertAlmostEqual(trace[1]['output'][0],7/3)
    def test_permutation_invariance(self):
        rng=np.random.default_rng(7);q=rng.normal(size=(2,3));k=rng.normal(size=(5,3));v=rng.normal(size=(5,2));mask=np.ones((2,5),bool);perm=[3,1,4,0,2]
        np.testing.assert_allclose(fb.blocked(q,k,v,mask,2)[0],fb.blocked(q,k[perm],v[perm],mask,2)[0],atol=1e-14)
    def test_live_scores_and_invalid(self):
        q=np.ones((3,2));k=np.ones((9,2));v=k.copy();mask=np.ones((3,9),bool)
        self.assertEqual(fb.blocked(q,k,v,mask,2)[1]['peak_score_elements'],2)
        with self.assertRaises(ValueError):fb.blocked(q,k,v,mask,0)
        q[0,0]=np.nan
        with self.assertRaises(ValueError):fb.blocked(q,k,v,mask,2)

if __name__=='__main__':unittest.main()
