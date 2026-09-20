"""Independent allocation, gradient, exhaustive MinHash and deduplication checks."""
import itertools
import math
import unittest
import numpy as np
import compute_budget as cb
import data_mixtures as mix
import data_dedup as dedup


class ComputeBudget(unittest.TestCase):
    def test_closed_form_hand_case(self):
        r=cb.training_optimum(60000)
        self.assertAlmostEqual(r['n'],400/9);self.assertAlmostEqual(r['d'],225)
        self.assertAlmostEqual(r['loss'],2.2)
        self.assertAlmostEqual(cb.A/r['n']**cb.ALPHA,cb.B/r['d']**cb.BETA)

    def test_stationary_and_dense_grid_minimum(self):
        r=cb.training_optimum(60000);z=math.log(r['n']);h=1e-5
        f=lambda x:cb.loss(math.exp(x),10000/math.exp(x))
        self.assertAlmostEqual((f(z+h)-f(z-h))/(2*h),0,places=8)
        self.assertGreater((f(z+h)-2*f(z)+f(z-h))/h**2,0)
        grid=np.exp(np.linspace(0,math.log(10000),2001))
        self.assertLessEqual(r['loss'],min(cb.loss(n,10000/n) for n in grid)+1e-12)

    def test_caps_and_unused_budget(self):
        self.assertEqual(cb.training_optimum(60000,nmax=20)['n'],20)
        self.assertEqual(cb.training_optimum(60000,dmax=100)['d'],100)
        r=cb.training_optimum(60000,20,100)
        self.assertEqual((r['n'],r['d'],r['used'],r['unspent']),(20,100,12000,48000))

    def test_budget_exponents(self):
        a,b=cb.training_optimum(60000),cb.training_optimum(240000)
        self.assertAlmostEqual(b['n']/a['n'],2);self.assertAlmostEqual(b['d']/a['d'],2)
        self.assertAlmostEqual((b['loss']-cb.E)/(a['loss']-cb.E),1/math.sqrt(2))

    def test_lifetime_budget_and_independent_grid(self):
        for demand in [0,100,500]:
            r=cb.lifetime_optimum(60000,demand)
            self.assertAlmostEqual(r['training']+r['inference'],60000,places=7)
            grid=np.geomspace(1,60000/(6+2*demand),3001)
            values=[cb.loss(n,(60000-2*n*demand)/(6*n)) for n in grid]
            self.assertLessEqual(r['loss'],min(values)+1e-10)
        self.assertAlmostEqual(cb.lifetime_optimum(60000,0)['n'],400/9,places=4)
        self.assertLess(cb.lifetime_optimum(60000,500)['n'],cb.training_optimum(60000)['n'])

    def test_boundaries_and_rejections(self):
        self.assertEqual(cb.training_optimum(6)['n'],1)
        self.assertEqual(cb.lifetime_optimum(206,100)['d'],1)
        for args in [(5,), (60000,0), (60000,math.nan)]:
            with self.assertRaises(ValueError):cb.training_optimum(*args)
        with self.assertRaises(ValueError):cb.lifetime_optimum(10,100)
        with self.assertRaises(ValueError):cb.loss(0,1)


class DataMixtures(unittest.TestCase):
    def test_bernoulli_losses_and_gradients(self):
        for w in [-2.,0.,1.3]:
            q=1/(1+math.exp(-w))
            expected=-mix.TARGETS*np.log(q)-(1-mix.TARGETS)*np.log(1-q)
            np.testing.assert_allclose(mix.domain_losses(w),expected)
            h=1e-5;fd=(mix.domain_losses(w+h)-mix.domain_losses(w-h))/(2*h)
            np.testing.assert_allclose(fd,q-mix.TARGETS,atol=1e-10)

    def test_fixed_mixture_analytic_optimum(self):
        for weights in [[.5,.5],[.9,.1],[0,1]]:
            r=mix.fit_fixed(weights);self.assertAlmostEqual(r['q'],np.dot(weights,[.9,.5]),places=7)

    def test_clip_before_aggregation_changes_priority(self):
        w=math.log(.7/.3)
        per_token=np.array([[-math.log(.7)+math.log(.9),-math.log(.3)+math.log(.1)],[-math.log(.7)+math.log(.5),-math.log(.3)+math.log(.5)]])
        probs=np.column_stack([mix.TARGETS,1-mix.TARGETS])
        np.testing.assert_allclose(mix.clipped_excess(w),(probs*np.maximum(per_token,0)).sum(axis=1))
        mean=(probs*per_token).sum(axis=1)
        self.assertGreater(mean[0],mean[1]);self.assertLess(mix.clipped_excess(w)[0],mix.clipped_excess(w)[1])

    def test_exponential_update_and_smoothing_floor(self):
        weights=mix.update_weights([.5,.5],[1,0],eta=math.log(3),smoothing=0)
        np.testing.assert_allclose(weights,[.75,.25])
        np.testing.assert_allclose(mix.update_weights([1,0],[0,10000]),[.995,.005])
        for scores in [[0,10000],[10000,0],[0,0]]:
            w=mix.update_weights([.5,.5],scores,smoothing=.02)
            self.assertAlmostEqual(sum(w),1);self.assertTrue(np.all(w>=.01))

    def test_reweighting_is_not_a_free_improvement(self):
        raw,excess=mix.tune('raw'),mix.tune('excess')
        self.assertLess(raw['average'][0],.2);self.assertGreater(excess['average'][0],.45)
        self.assertLess(excess['fresh_model']['losses'][0],raw['fresh_model']['losses'][0])
        self.assertGreater(excess['fresh_model']['losses'][1],raw['fresh_model']['losses'][1])

    def test_document_and_token_mass_differ(self):
        np.testing.assert_allclose(mix.token_shares([.5,.5],[1,8]),[1/9,8/9])
        np.testing.assert_allclose(mix.token_shares([.8,.2],[1,4]),[.5,.5])

    def test_invalid_weights_and_lengths(self):
        for w in [[0,0],[-1,2],[1],[float('nan'),1]]:
            with self.assertRaises(ValueError):mix.normalized(w)
        with self.assertRaises(ValueError):mix.token_shares([1,1],[0,1])
        with self.assertRaises(ValueError):mix.tune('invented')


class DataDedup(unittest.TestCase):
    def test_hash_collision_does_not_merge_unequal_text(self):
        rows=dedup.exact_groups({'a':'one','b':'two','c':'one'},digest=lambda _:b'collision')
        self.assertEqual(rows,[['a','c'],['b']])

    def test_raw_vs_normalized_equality(self):
        docs={'a':'US','b':'us','c':' us '}
        self.assertEqual(len(dedup.exact_groups(docs)),3)
        self.assertEqual(dedup.exact_groups(docs,True),[['a','b','c']])
        self.assertEqual(dedup.canonical(dedup.canonical(' A  B ')),'a b')

    def test_jaccard_and_nontransitive_chain(self):
        a,b,c=map(set,['abc','abcd','bcd'])
        self.assertEqual([dedup.jaccard(a,b),dedup.jaccard(b,c),dedup.jaccard(a,c)],[.75,.75,.5])
        self.assertEqual(dedup.components(['a','b','c'],[('a','b'),('b','c')]),[['a','b','c']])

    def test_minhash_identity_by_all_permutations(self):
        a,b=set('abc'),set('bcd');matches=0
        for order in itertools.permutations('abcd'):
            rank={x:i for i,x in enumerate(order)}
            matches+=min(rank[x] for x in a)==min(rank[x] for x in b)
        self.assertEqual(matches,12);self.assertEqual(matches/math.factorial(4),dedup.jaccard(a,b))

    def test_candidate_filter_needs_verification(self):
        sig={'a':[0,0,1,1],'b':[0,0,2,2],'c':[3,3,2,2]}
        self.assertEqual(dedup.candidates(sig,bands=2),{('a','b'),('b','c')})
        a,b=set('ab'),set('ac')
        self.assertEqual(dedup.jaccard(a,b),1/3)
        self.assertLess(dedup.jaccard(a,b),.75)

    def test_full_tiny_pipeline_and_split_priority(self):
        r=dedup.demo();self.assertEqual(r['missed'],[]);self.assertEqual(r['kept'],['unique','valid'])
        self.assertEqual(r['removed']['c'],'valid')
        self.assertEqual(r['similarities']['c|valid'],.5)
        self.assertTrue(all(r['similarities']['|'.join(pair)]>=.75 for pair in r['verified']))
        self.assertTrue(set(map(tuple,r['verified']))<=set(map(tuple,r['candidates'])))

    def test_reproducible_signatures_and_guardrails(self):
        sets={'a':set('ab'),'b':set('bc')}
        self.assertEqual(dedup.signatures(sets),dedup.signatures(dict(reversed(list(sets.items())))))
        self.assertEqual(dedup.jaccard(set(),set()),1)
        self.assertEqual(dedup.shingles('a',2),set())
        with self.assertRaises(ValueError):dedup.signatures({'a':set()})
        with self.assertRaises(ValueError):dedup.candidates({'a':[1,2,3]},2)
        with self.assertRaises(ValueError):dedup.shingles('a',0)


if __name__=='__main__':unittest.main()
