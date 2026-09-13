import unittest
import numpy as np
import hubert as m


class HubertChecks(unittest.TestCase):
    def test_lloyd_centers_and_monotone_distortion(self):
        r=m.cluster([[-2.],[-1.],[1.],[2.]],[[-2.],[2.]])
        np.testing.assert_allclose(r['centers'],[[-1.5],[1.5]]);np.testing.assert_array_equal(r['labels'],[0,0,1,1]);self.assertTrue((np.diff(r['inertia'])<=1e-14).all());self.assertEqual(r['inertia'][-1],1)
    def test_empty_cluster_retains_center(self):
        r=m.cluster([[0.],[0.]],[[0.],[9.]])
        np.testing.assert_array_equal(r['centers'],[[0.],[9.]]);np.testing.assert_array_equal(r['labels'],[0,0])
    def test_center_permutation_only_renames_labels_without_ties(self):
        x=[[-2.],[-1.],[1.],[2.]];a=m.cluster(x,[[-2.],[2.]]);b=m.cluster(x,[[2.],[-2.]])
        np.testing.assert_array_equal(a['labels'],1-b['labels']);np.testing.assert_allclose(a['inertia'],b['inertia'])
    def test_masked_context_cannot_read_hidden_values(self):
        r=m.demo();x=np.array(r['features']);mask=np.array(r['mask']);changed=x.copy();changed[mask]+=5
        np.testing.assert_array_equal(m.masked_context(x,mask),m.masked_context(changed,mask));np.testing.assert_array_equal(m.masked_context(x,mask)[~mask],x[~mask])
    def test_no_visible_context_is_explicit_failure(self):
        with self.assertRaises(ValueError):m.masked_context([[1.],[2.],[3.]],[True,True,True])
    def test_uniform_head_and_separate_partition_means(self):
        r=m.prediction([[1.,0],[1.,0]],[0,1],[[0.,1],[0.,-1]],[True,False],weights=(1,1))
        self.assertAlmostEqual(r['masked_mean'],np.log(2));self.assertAlmostEqual(r['unmasked_mean'],np.log(2));self.assertAlmostEqual(r['loss'],2*np.log(2))
    def test_cosine_head_gradients_by_central_difference(self):
        x=np.array([[1.,.2],[.4,1.],[-.6,.8]]);e=np.array([[1.,.1],[-.2,1.],[-1.,-.2]]);y=[0,1,2];mask=[True,False,True];g=m.prediction(x,y,e,mask,weights=(.7,.3));eps=1e-5
        for key,v in [('feature_gradient',x),('embedding_gradient',e)]:
            for i in np.ndindex(v.shape):
                a=v.copy();b=v.copy();a[i]+=eps;b[i]-=eps
                f=lambda z:m.prediction(z if key=='feature_gradient' else x,y,z if key=='embedding_gradient' else e,mask,weights=(.7,.3))['loss']
                self.assertAlmostEqual(g[key][i],(f(a)-f(b))/(2*eps),delta=4e-9)
    def test_unweighted_frames_have_zero_feature_gradient(self):
        r=m.demo();mask=np.array(r['mask']);np.testing.assert_array_equal(np.array(r['initial']['feature_gradient'])[~mask],0);self.assertAlmostEqual(sum(r['initial']['row_weights']),1)
    def test_global_label_permutation_preserves_head_loss_and_gradient(self):
        r=m.demo();x=np.array(r['context']);e=np.array(r['teacher']['centers']);y=np.array(r['teacher']['labels']);mask=r['mask'];order=np.array([2,0,1]);inverse=np.argsort(order)
        a=m.prediction(x,y,e,mask);b=m.prediction(x,inverse[y],e[order],mask)
        self.assertAlmostEqual(a['loss'],b['loss']);np.testing.assert_allclose(a['feature_gradient'],b['feature_gradient'],atol=1e-14)
    def test_supplied_features_labels_and_centers_are_not_mutated(self):
        r=m.demo();x=np.array(r['features']);e=np.array(r['teacher']['centers']);y=np.array(r['teacher']['labels']);before=[v.copy() for v in (x,e,y)]
        m.cluster(x,e);m.prediction(x,y,e,r['mask'])
        for a,b in zip((x,e,y),before):np.testing.assert_array_equal(a,b)
    def test_consistency_bound_and_global_renaming(self):
        r=m.demo()['entropy'];self.assertEqual(r['stable'],0);self.assertEqual(r['global_relabel'],0);self.assertAlmostEqual(r['inconsistent'],np.log(2))
    def test_label_rates_and_short_target_trimming(self):
        a=m.align_labels([0,0,1,1,2,2],3,2);np.testing.assert_array_equal(a['labels'],[0,1,2]);np.testing.assert_array_equal(a['indices'],[0,2,4])
        self.assertEqual(m.align_labels([0,0,1,1,2],4,2)['retained_frames'],2);np.testing.assert_array_equal(m.align_labels([0,1,2],3,1)['indices'],[0,1,2])
    def test_training_and_an_offline_refresh_need_not_change_labels(self):
        r=m.demo();self.assertTrue((np.diff(r['training_losses'])<0).all());self.assertAlmostEqual(r['training_losses'][-1],.7516308898154334);np.testing.assert_array_equal(r['teacher']['labels'],r['next_teacher']['labels'])
    def test_collapsed_one_cluster_can_have_zero_loss_without_learning(self):
        r=m.prediction([[1.,.2],[.2,1.]],[0,0],[[1.,0]],[True,True])
        self.assertEqual(r['loss'],0);np.testing.assert_array_equal(r['feature_gradient'],0)
    def test_empty_weighted_partition_is_not_silently_zero(self):
        with self.assertRaises(ValueError):m.prediction([[1.,0]],[0],[[1.,0]],[False])
        a=m.prediction([[1.,0]],[0],[[1.,0]],[False],weights=(0,1));self.assertIsNone(a['masked_mean']);self.assertEqual(a['loss'],0)
    def test_reject_invalid_labels_masks_rates_and_temperatures(self):
        for tau in [0,True,float('nan'),'bad']:
            with self.assertRaises(ValueError):m.prediction([[1.,0]],[0],[[1.,0]],[True],tau=tau)
        with self.assertRaises(ValueError):m.prediction([[1.,0]],[True],[[1.,0]],[True])
        with self.assertRaises(ValueError):m.prediction([[1.,0]],[0],[[1.,0]],[1])
        with self.assertRaises(ValueError):m.prediction([[1.,0]],[0],[[1.,0]],[True],weights=(-1,1))
        with self.assertRaises(ValueError):m.align_labels([0],2,2)
        with self.assertRaises(ValueError):m.cluster([[1.]],[[1.]],iterations=True)
