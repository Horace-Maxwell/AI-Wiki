import copy,itertools,math,unittest
import numpy as np
import topic_models as m


class TopicModelChecks(unittest.TestCase):
    def test_hand_responsibility_and_one_full_em_update(self):
        q,ll=m.expectation([[2,1]],[[.6,.4]],[[.8,.2],[.1,.9]])
        np.testing.assert_allclose(q,[[[12/13,1/4],[1/13,3/4]]],rtol=0,atol=1e-14)
        theta,phi,after=m.step([[2,1]],[[.6,.4]],[[.8,.2],[.1,.9]])
        np.testing.assert_allclose(theta,[[109/156,47/156]],rtol=0,atol=1e-14)
        np.testing.assert_allclose(phi,[[96/109,13/109],[8/47,39/47]],rtol=0,atol=1e-14)
        self.assertAlmostEqual(ll,math.log(.52*.52*.48));self.assertAlmostEqual(after,2*math.log(2/3)+math.log(1/3))
    def test_token_assignment_enumeration_matches_evidence_and_posteriors(self):
        theta=np.array([[.6,.4]]);phi=np.array([[.8,.2],[.1,.9]]);words=[0,0,1]
        states=list(itertools.product(range(2),repeat=3));masses=[math.prod(theta[0,z]*phi[z,w] for z,w in zip(state,words)) for state in states];total=sum(masses)
        q,ll=m.expectation([[2,1]],theta,phi);self.assertAlmostEqual(math.exp(ll),total)
        for i,w in enumerate(words):
            for k in range(2):self.assertAlmostEqual(q[0,k,w],sum(p for z,p in zip(states,masses) if z[i]==k)/total)
    def test_expected_counts_and_empty_rows(self):
        x=np.array([[2,1],[0,0],[1,3]]);theta=np.array([[.3,.7],[.2,.8],[.9,.1]]);phi=np.array([[.8,.2],[.4,.6]])
        q,_=m.expectation(x,theta,phi);t,p,_=m.step(x,theta,phi);expected=np.zeros((3,2,2))
        for d in range(3):
            for k in range(2):
                for w in range(2):expected[d,k,w]=x[d,w]*q[d,k,w]
        np.testing.assert_allclose(expected.sum((1,2)),x.sum(1));np.testing.assert_allclose(t[1],theta[1]);np.testing.assert_allclose(t[[0,2]],expected.sum(2)[[0,2]]/x.sum(1)[[0,2],None]);np.testing.assert_allclose(p,expected.sum(0)/expected.sum((0,2))[:,None])
    def test_unused_topic_keeps_its_distribution(self):
        phi=np.array([[.6,.4],[.3,.7]]);t,p,_=m.step([[2,1],[0,2]],[[1,0],[1,0]],phi)
        np.testing.assert_array_equal(p[1],phi[1]);np.testing.assert_array_equal(t,[[1,0],[1,0]])
    def test_em_and_fixed_phi_fold_in_improve_only_their_observed_objective(self):
        x=np.array([[3,1,0],[0,1,3],[1,1,1]]);model=m.fit(x,steps=40);self.assertTrue(np.all(np.diff(model['log_likelihood'])>=-1e-10))
        phi=model['phi'].copy();folded=m.fold_in([[2,0,0],[0,0,2]],phi,steps=30);np.testing.assert_array_equal(phi,model['phi']);self.assertTrue(np.all(np.diff(folded['log_likelihood'])>=-1e-10))
        for row in [model['theta'],phi,folded['theta']]:np.testing.assert_allclose(row.sum(1),1)
        ll=sum(x[d,w]*math.log(sum(model['theta'][d,k]*phi[k,w] for k in range(2))) for d in range(3) for w in range(3) if x[d,w])
        self.assertAlmostEqual(ll,model['log_likelihood'][-1])
    def test_one_topic_is_empirical_corpus_unigram(self):
        x=np.array([[3,1],[1,0]]);r=m.fit(x,k=1,steps=1)
        np.testing.assert_allclose(r['phi'],[[4/5,1/5]]);np.testing.assert_array_equal(r['theta'],[[1],[1]])
    def test_topic_permutation_changes_names_not_probabilities(self):
        r=m.fit([[2,1,0],[0,1,2]],steps=20);x=[[2,1,0],[0,1,2]];q,ll=m.expectation(x,r['theta'],r['phi']);other,l2=m.expectation(x,r['theta'][:,::-1],r['phi'][::-1]);self.assertAlmostEqual(ll,l2);np.testing.assert_allclose(q[:,::-1],other)
    def test_word_permutation_preserves_likelihood(self):
        x=np.array([[3,1,0],[0,1,3]]);r=m.fit(x,steps=10);perm=[2,0,1]
        self.assertAlmostEqual(m.expectation(x,r['theta'],r['phi'])[1],m.expectation(x[:,perm],r['theta'],r['phi'][:,perm])[1])
    def test_vocabulary_ignores_only_reported_unseen_tokens(self):
        docs=[['x','x','y'],['y']];v=m.vocabulary(docs);self.assertEqual(v,['x','y']);x,ignored=m.vectorize([['new','x','new'],[]],v);np.testing.assert_array_equal(x,[[1,0],[0,0]]);self.assertEqual(ignored,[['new','new'],[]]);self.assertNotIn('new',v)
    def test_no_observed_tokens_keep_explicit_uniform_fold_in(self):
        r=m.fold_in([[0,0]],[[.9,.1],[.2,.8]]);np.testing.assert_array_equal(r['theta'],[[.5,.5]]);self.assertEqual(set(r['log_likelihood']),{0})
    def test_zero_probabilities_are_not_silently_clipped(self):
        with self.assertRaises(ValueError):m.expectation([[0,1]],[[1]],[[1,0]])
        q,ll=m.expectation([[1,0]],[[1]],[[1,0]]);self.assertEqual(ll,0);np.testing.assert_array_equal(q,[[[1,0]]])
    def test_perplexity_empty_and_floating_point_overflow_are_explicit(self):
        r=m.score([[0,0]],[[1]],[[.5,.5]]);self.assertIsNone(r['perplexity']);self.assertIsNone(r['log_perplexity']);self.assertEqual(r['perplexity_status'],'empty_target')
        r=m.score([[1,0]],[[1]],[[np.nextafter(0.,1.),1.]]);self.assertIsNone(r['perplexity']);self.assertEqual(r['perplexity_status'],'overflow');self.assertGreater(r['log_perplexity'],740)
    def test_counts_and_states_reject_invalid_values(self):
        for x in ([[1,-1]],[[.5,1]],[[float('nan')]],[[True]],[],[1,2],[[1e8]]):
            with self.subTest(x=x),self.assertRaises((ValueError,TypeError)):m.counts(x)
        for theta,phi in [([[.5]],[[.5,.5]]),([[1]],[[1.1,-.1]]),([[1,0]],[[.5,.5]]),([[float('inf')]],[[.5,.5]])]:
            with self.assertRaises(ValueError):m.expectation([[1,1]],theta,phi)
    def test_empty_training_and_invalid_controls(self):
        with self.assertRaises(ValueError):m.fit([[0,0]])
        for k in [True,0,17,1.5]:
            with self.assertRaises(ValueError):m.fit([[1,1]],k=k)
        for steps in [-1,True,1.5,2001]:
            with self.assertRaises(ValueError):m.fit([[1,1]],steps=steps)
    def test_inputs_unchanged_and_seed_repeatable(self):
        x=np.array([[3,1],[1,3]]);before=x.copy();a=m.fit(x,steps=5,seed=10);b=m.fit(x,steps=5,seed=10);np.testing.assert_array_equal(a['theta'],b['theta']);np.testing.assert_array_equal(x,before)
        theta=a['theta'].copy();phi=a['phi'].copy();m.step(x,theta,phi);np.testing.assert_array_equal(theta,a['theta']);np.testing.assert_array_equal(phi,a['phi'])
    def test_count_kl_and_token_likelihood_differ_by_constant(self):
        x=np.array([[2,1],[1,2]],float);r=m.fit(x,steps=3);p=r['theta']@r['phi'];prediction=x.sum(1,keepdims=True)*p
        kl=float(np.sum(x*np.log(x/prediction)-x+prediction));constant=float(np.sum(x*np.log(x))-np.sum(x.sum(1)*np.log(x.sum(1))))
        self.assertAlmostEqual(kl,constant-m.expectation(x,r['theta'],r['phi'])[1])
    def test_demo_scores_only_five_target_tokens(self):
        r=m.demo();self.assertEqual(r['held_out']['tokens'],5);self.assertEqual(r['unigram']['tokens'],5);self.assertEqual(r['ignored_observed'],[[],[],[],['unseen']]);self.assertEqual(len(r['log_likelihood']),81)
        self.assertAlmostEqual(r['held_out']['perplexity'],5.0178731454033);self.assertAlmostEqual(r['unigram']['perplexity'],6.62112331061452)
if __name__=='__main__':unittest.main()
