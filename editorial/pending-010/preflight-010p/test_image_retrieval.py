"""Independent arithmetic, gradient and counterexample checks."""
import itertools
import unittest
import numpy as np
import image_retrieval as m


class RetrievalChecks(unittest.TestCase):
    def test_bow_counts_and_ties(self):
        np.testing.assert_array_equal(m.bow([[0.], [1.], [2.]], [[0.], [2.]]), [2,1])

    def test_vlad_hand_computation(self):
        # Residuals .2+.3 and 1.7-2, then global normalization.
        np.testing.assert_allclose(m.vlad([[.2],[.3],[1.7]], [[0.],[2.]]), m.unit([.5,-.3]))

    def test_orderless_invariance(self):
        x = np.array([[.1,.4],[.6,.2],[.8,.9]])
        c = np.array([[0.,0.],[1.,1.]])
        for perm in itertools.permutations(range(3)):
            np.testing.assert_allclose(m.vlad(x[list(perm)],c),m.vlad(x,c))
            np.testing.assert_allclose(m.gem(x[list(perm)])[0],m.gem(x)[0])

    def test_gem_means_monotonicity_and_large_values(self):
        x = np.array([[1.,3.],[4.,8.]])
        np.testing.assert_allclose(m.gem(x,1)[0],x.mean(axis=0))
        means = np.array([m.gem(x,p)[0] for p in [1.,2.,4.,1000.]])
        self.assertTrue((np.diff(means,axis=0)>=0).all())
        self.assertTrue((means<=x.max(axis=0)+1e-12).all())
        np.testing.assert_allclose(m.gem(x*1e180,60)[0]/1e180,m.gem(x,60)[0],rtol=1e-12)

    def test_gem_all_input_and_p_derivatives(self):
        x = np.array([[.2,1.1],[.7,2.],[1.5,.5]])
        for p in [.5,1.,3.,7.]:
            y,dx,dp=m.gem(x,p);h=1e-5
            for i,j in np.ndindex(x.shape):
                a,b=x.copy(),x.copy();a[i,j]+=h;b[i,j]-=h
                numeric=(m.gem(a,p)[0][j]-m.gem(b,p)[0][j])/(2*h)
                self.assertAlmostEqual(numeric,dx[i,j],places=7)
            np.testing.assert_allclose((m.gem(x,p+h)[0]-m.gem(x,p-h)[0])/(2*h),dp,rtol=1e-6,atol=1e-9)

    def fixture(self):
        rng=np.random.default_rng(7)
        return [rng.normal(size=s) for s in [(4,3),(2,3),(2,),(2,3)]]

    def test_netvlad_matches_explicit_scalar_sums(self):
        x,w,b,c=self.fixture();actual,cache=m.netvlad(x,w,b,c)
        residual=np.zeros_like(c)
        for i in range(len(x)):
            score=np.array([sum(x[i,j]*w[k,j] for j in range(3))+b[k] for k in range(2)])
            prob=np.exp(score-score.max());prob/=sum(prob)
            for k in range(2):
                for j in range(3):residual[k,j]+=prob[k]*(x[i,j]-c[k,j])
        expected=m.unit(np.concatenate([m.unit(row) for row in residual]))
        np.testing.assert_allclose(actual,expected,atol=1e-13)
        np.testing.assert_allclose(cache[3].sum(axis=1),1)

    def test_netvlad_all_parameters_and_inputs(self):
        args=self.fixture();y,cache=m.netvlad(*args)
        g=np.arange(6,dtype=float)/6
        grads=m.netvlad_backward(cache,g);h=1e-6
        # 12 input entries + 14 learned parameters.
        for group,a in enumerate(args):
            for index in np.ndindex(a.shape):
                plus=[z.copy() for z in args];minus=[z.copy() for z in args]
                plus[group][index]+=h;minus[group][index]-=h
                numeric=(m.netvlad(*plus)[0]@g-m.netvlad(*minus)[0]@g)/(2*h)
                self.assertAlmostEqual(numeric,grads[group][index],places=7)

    def test_netvlad_shift_invariance_and_unit_norm(self):
        x,w,b,c=self.fixture();y,cache=m.netvlad(x,w,b,c)
        np.testing.assert_allclose(m.netvlad(x,w,b+10000,c)[0],y,atol=1e-11)
        np.testing.assert_allclose(m.netvlad(x[::-1],w,b,c)[0],y,atol=1e-12)
        self.assertAlmostEqual(np.linalg.norm(y),1)

    def test_two_ap_conventions(self):
        r=m.ranking_metrics(['n','p'],{'p'})
        self.assertEqual(r['ap'],.5);self.assertEqual(r['oxford_ap'],.25)
        self.assertEqual(m.ranking_metrics(['p','n'],{'p'})['oxford_ap'],1.)

    def test_ap_exhaustive_binary_rankings(self):
        for size in range(1,7):
            for bits in itertools.product([0,1],repeat=size):
                positives={i for i,v in enumerate(bits) if v}
                r=m.ranking_metrics(range(size),positives,k=2)
                if not positives:
                    self.assertIsNone(r['ap']);continue
                hits=0;ap=0.;area=0.;old_recall=0.
                for rank,v in enumerate(bits,1):
                    if v:
                        left=1. if rank==1 else hits/(rank-1)
                        hits+=1;right=hits/rank;recall=hits/len(positives)
                        ap+=right/len(positives)
                        area+=(recall-old_recall)*(left+right)/2;old_recall=recall
                self.assertAlmostEqual(r['ap'],ap)
                self.assertAlmostEqual(r['oxford_ap'],area)
                self.assertEqual(r['precision'],sum(bits[:2])/2)
                self.assertEqual(r['recall'],sum(bits[:2])/sum(bits))

    def test_ignored_items_and_empty_query(self):
        a=m.ranking_metrics(['junk','n','p'],{'p'},{'junk'})
        b=m.ranking_metrics(['n','p'],{'p'})
        self.assertEqual(a,b)
        self.assertIsNone(m.ranking_metrics(['n'],set())['recall'])
        # Missing ranks count as failures for this explicit fixed-k convention.
        self.assertEqual(m.ranking_metrics(['p'],{'p'},k=5)['precision'],.2)

    def test_protocols_change_relevance_without_changing_ranking(self):
        ranking=['u','h','n','e'];values={}
        for mode in ['easy','medium','hard']:
            pos,ignore=m.protocol({'e'},{'h'},{'u'},mode)
            values[mode]=m.ranking_metrics(ranking,pos,ignore)['ap']
        self.assertEqual(values,{'easy':.5,'medium':(1+2/3)/2,'hard':1.})

    def test_cosine_equals_squared_distance_only_after_normalization(self):
        rng=np.random.default_rng(3);q=m.unit(rng.normal(size=4))
        x=np.stack([m.unit(v) for v in rng.normal(size=(9,4))])
        np.testing.assert_allclose(((x-q)**2).sum(axis=1),2-2*x@q)
        self.assertEqual(m.exact_search(q,x,9),np.argsort(-x@q,kind='stable').tolist())
        raw=np.array([[2.,0.],[1.,.1]])
        self.assertNotEqual(m.exact_search(np.array([1.,0.]),raw,1)[0],int(np.argmax(raw@np.array([1.,0.]))))

    def test_coarse_candidate_miss_and_full_probe(self):
        q=np.array([.99]);x=np.array([[0.],[1.01]]);c=np.array([[0.],[2.]])
        self.assertEqual(m.exact_search(q,x,1),[1])
        self.assertEqual(m.coarse_search(q,m.build_coarse_index(x,c),1),([0],[0]))
        self.assertEqual(m.coarse_search(q,m.build_coarse_index(x,c),2)[0],[1])
        self.assertEqual(m.coarse_search(np.array([9.]),m.build_coarse_index(x,[[0.],[10.]]),1),([],[]))

    def test_all_probes_match_exact_random_search(self):
        rng=np.random.default_rng(5)
        for _ in range(20):
            x=rng.normal(size=(20,3));c=rng.normal(size=(4,3));q=rng.normal(size=3)
            self.assertEqual(m.coarse_search(q,m.build_coarse_index(x,c),4,5)[0],m.exact_search(q,x,5))

    def test_pixel_geometry_and_honest_training_example(self):
        d=m.demo()
        np.testing.assert_allclose(d['global_scores'],[1.,1.],atol=1e-12)
        self.assertEqual(d['initial_order'],[0,1]);self.assertEqual(d['reranked_order'],[1,0])
        self.assertEqual(d['geometry'][1]['inliers'],6)
        self.assertEqual(d['geometry'][1]['translation'],[2,2])
        self.assertLess(d['geometry'][0]['inliers'],6)
        self.assertEqual(d['before']['ap'],.5);self.assertEqual(d['after']['ap'],1.)
        t=d['aggregation_training'];self.assertEqual(t['parameters'],14)
        self.assertLess(t['loss_after'],t['loss_before']);self.assertGreater(t['input_gradient_norm'],0)

    def test_geometry_rejects_incompatible_tiles(self):
        a=np.ones((2,2));b=np.full((2,2),2.)
        self.assertEqual(m.translation_consensus(a,b),{'inliers':0,'matches':0,'translation':None})
        self.assertEqual(m.translation_consensus(a,b,descriptor_tolerance=2.)['inliers'],1)

    def test_rejections(self):
        calls=[lambda:m.unit([0.,0.]),lambda:m.gem([[0.]]),lambda:m.gem([[1.]],0),
               lambda:m.gem([[float('nan')]]),lambda:m.vlad([[1.]],[[1.]]),
               lambda:m.ranking_metrics(['p','p'],{'p'}),lambda:m.ranking_metrics(['p'],{'p'},{'p'}),
               lambda:m.ranking_metrics([],{'p'}),lambda:m.ranking_metrics(['p'],{'p'},k=0),
               lambda:m.protocol({'p'},{'p'},set(),'easy'),lambda:m.protocol(set(),set(),set(),'unknown'),
               lambda:m.patches(np.zeros((2,2))),lambda:m.patches(np.ones((3,2))),
               lambda:m.coarse_search([0.],m.build_coarse_index([[0.]],[[0.]]),0),lambda:m.exact_search([0.,1.],[[0.]],1),
               lambda:m.netvlad([[1.]],[[0.]],[0.],[[1.]]),
               lambda:m.translation_consensus(np.ones((2,2)),np.ones((2,2)),-1)]
        for call in calls:
            with self.assertRaises(ValueError):call()


if __name__ == '__main__':
    unittest.main()
