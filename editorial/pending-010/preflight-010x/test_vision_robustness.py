import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
import vision_robustness as m
from test_visual_augmentation import difference


class RobustnessChecks(unittest.TestCase):
    def test_full_330_parameter_classifier_and_mean_loss_input_gradients(self):
        x=np.random.default_rng(9).uniform(.2,.8,(2,8,8,1));y=np.array([0,1]);p=m.initialize()
        z,cache=m.forward(x,p);value,dz=m.cross_entropy(z,y);grad,dx=m.backward(dz,cache)
        self.assertEqual(sum(v.size for v in p.values()),330);self.assertGreater(np.min(np.abs(cache[0])),1e-6)
        objective=lambda:m.cross_entropy(m.forward(x,p)[0],y)[0]
        for key in p:assert_allclose(grad[key],difference(objective,p[key]),atol=2e-9,rtol=2e-5,err_msg=key)
        assert_allclose(dx,difference(objective,x),atol=2e-9,rtol=2e-5)
        losses,input_gradient,pred=m.per_image_loss_and_gradient(x,y,p);self.assertAlmostEqual(losses.mean(),value);assert_allclose(input_gradient,dx,atol=0,rtol=0)

    def test_synthetic_corruptions_replay_and_reflect_blur_preserves_constants(self):
        x,_=m.dataset(4,3)
        a=m.corruption(x,'noise',2,np.random.default_rng(8));b=m.corruption(x,'noise',2,np.random.default_rng(8));assert_array_equal(a,b)
        self.assertGreaterEqual(a.min(),0);self.assertLessEqual(a.max(),1)
        for level in [1,2,3]:assert_allclose(m.corruption(np.full_like(x,.7),'blur',level,np.random.default_rng(1)),.7,atol=1e-15)
        assert_allclose(m.corruption(x,'contrast',2,np.random.default_rng(1)),.5+(x-.5)/3,atol=1e-15)

    def test_blur_matches_an_independent_reflect_padded_sum(self):
        x=np.arange(64,dtype=float).reshape(1,8,8,1)/64;padded=np.pad(x,((0,0),(1,1),(1,1),(0,0)),mode='reflect');expected=np.empty_like(x)
        for i in range(8):
            for j in range(8):expected[0,i,j,0]=sum(padded[0,i+a,j+b,0] for a in range(3) for b in range(3))/9
        assert_allclose(m.corruption(x,'blur',3,np.random.default_rng(1)),expected,atol=1e-15)

    def test_ce_is_ratio_of_severity_sums_not_mean_of_ratios(self):
        errors=np.array([[.1,.2],[.4,.6]]);reference=np.array([[.2,.8],[.1,.2]])
        r=m.corruption_errors(errors,reference);assert_allclose(r['per_type_ce'],[.3,10/3]);self.assertAlmostEqual(r['mean_ce'],(.3+10/3)/2);self.assertAlmostEqual(r['raw_mean_error'],.325)
        self.assertGreater(abs(r['per_type_ce'][0]-np.mean(errors[0]/reference[0])),.07)
        assert_allclose(m.corruption_errors(reference,reference)['per_type_ce'],1)

    def test_literal_relative_convention_is_not_zero_at_no_degradation(self):
        r=m.corruption_errors(np.full((1,5),.2),np.full((1,5),.4),.2,.4)
        assert_allclose(r['paper_relative_ce'],[.5]);self.assertNotEqual(r['paper_relative_mean_ce'],0)
        r=m.corruption_errors(np.zeros((1,5)),np.full((1,5),.4),.2,.4);self.assertLess(r['paper_relative_mean_ce'],0)

    def test_ce_rejects_unidentified_reference_normalizers(self):
        for args in [(np.zeros((2,3)),np.zeros((2,3))),([[1.1]],[[.2]]),([[.2]],[[.3]],None,.2),([[.1]],[[.1]],.1,.2)]:
            with self.assertRaises(ValueError):m.corruption_errors(*args)

    def test_temporal_and_noise_reference_flip_probabilities_differ(self):
        predictions=np.array([[0,1,0,1],[1,1,1,1]])
        self.assertEqual(m.flip_probability(predictions),.5);self.assertAlmostEqual(m.flip_probability(predictions,'clean-reference'),1/3)
        wrong=np.ones((4,5),int);self.assertEqual(m.flip_probability(wrong),0);self.assertEqual(np.mean(wrong==0),0)

    def test_translation_sequences_keep_a_visible_bar(self):
        source,labels=m.dataset(80,47)
        for dx in [-2,-1,0,1,2]:
            frames=m.translate(source,0,dx)
            self.assertTrue(np.all((frames>.5).sum(axis=(1,2,3))>=3))
        self.assertEqual(source.shape,(80,8,8,1))

    def test_calibration_perfect_wrong_and_bin_edge_one(self):
        r=m.calibration([[1000.,-1000.]],np.array([1]),5)
        self.assertEqual(r['accuracy'],0);self.assertEqual(r['nll'],2000);self.assertEqual(r['brier_sum_over_classes'],2);self.assertEqual(r['ece'],1)
        self.assertEqual(r['nonempty_bins'][0]['bin'],4)
        good=m.calibration([[1000.,-1000.]],np.array([0]),5);self.assertEqual(good['ece'],0);self.assertEqual(good['brier_sum_over_classes'],0)

    def test_calibration_empty_bins_count_and_brier_definition(self):
        r=m.calibration(np.zeros((2,2)),np.array([0,1]),10)
        self.assertAlmostEqual(r['nll'],np.log(2));self.assertEqual(r['brier_sum_over_classes'],.5);self.assertEqual(r['ece'],0)
        self.assertEqual(sum(row['count'] for row in r['nonempty_bins']),2);self.assertEqual(len(r['nonempty_bins']),1)
        self.assertEqual(r['nonempty_bins'][0]['bin'],5)

    def test_projection_respects_original_budget_and_pixel_box(self):
        x=np.array([0.,.2,.8,1.]);candidate=np.array([-10.,3.,-2.,5.]);out=m.project(candidate,x,.1)
        assert_allclose(out,[0,.3,.7,1]);self.assertLessEqual(np.max(np.abs(out-x)),.1+1e-14);assert_array_equal(m.project(candidate,x,0),x)
        with self.assertRaises(ValueError):m.project(candidate,x,-.1)
        with self.assertRaises(ValueError):m.project(candidate,np.array([-1.,.2,.8,1.]),.1)
        with self.assertRaises(ValueError):m.project(candidate[:-1],x,.1)

    def test_fgsm_is_the_box_maximizer_of_a_linearized_loss(self):
        x=np.array([.4,.6,.5]);g=np.array([2.,-3.,.5]);epsilon=.1;fgsm=m.project(x+epsilon*np.sign(g),x,epsilon)
        import itertools
        scores=[float(g@(np.array(signs)*epsilon)) for signs in itertools.product([-1,1],repeat=3)]
        self.assertAlmostEqual(float(g@(fgsm-x)),max(scores))

    def test_attack_zero_budget_and_random_replay(self):
        x,y=m.dataset(4,2);p=m.initialize()
        out,r=m.attack_pool(x,y,p,epsilon=0,steps=2,restarts=2);assert_array_equal(out,x)
        self.assertEqual(r['candidate_pool_robust_accuracy'],m.evaluate(x,y,p)['accuracy']);self.assertEqual(r['max_linf'],0)
        a,ra=m.attack_pool(x,y,p,steps=2,restarts=2,seed=8);b,rb=m.attack_pool(x,y,p,steps=2,restarts=2,seed=8)
        assert_array_equal(a,b);self.assertEqual(ra,rb)

    def test_attack_retains_clean_and_fgsm_failures_and_best_loss(self):
        x,y=m.dataset(8,2,spread=2);p,_=m.train(steps=20);before={k:v.copy() for k,v in p.items()}
        out,r=m.attack_pool(x,y,p,steps=4,restarts=2)
        self.assertLessEqual(r['candidate_pool_robust_accuracy'],m.evaluate(x,y,p)['accuracy'])
        self.assertLessEqual(r['candidate_pool_robust_accuracy'],r['fgsm_accuracy']);self.assertLessEqual(r['max_linf'],.2+1e-14)
        self.assertTrue(np.all((out>=0)&(out<=1)));self.assertTrue(np.all(np.diff(r['best_loss_trace'])>=-1e-14))
        self.assertEqual(r['candidates_per_image'],2+2*5)
        for key in p:assert_array_equal(p[key],before[key])

    def test_complete_run_distinguishes_augmentation_and_threat_robustness(self):
        r=m.demo();base=r['results']['center_trained'];aug=r['results']['shift_trained']
        self.assertEqual(aug['clean_shifted_distribution']['accuracy'],1);self.assertLess(base['clean_shifted_distribution']['accuracy'],.6)
        self.assertLess(aug['reference_normalized']['mean_ce'],base['reference_normalized']['mean_ce'])
        self.assertGreater(aug['attack']['fgsm_accuracy'],aug['attack']['candidate_pool_robust_accuracy'])
        self.assertEqual(aug['attack']['candidate_pool_robust_accuracy'],0)
        self.assertEqual(r['sequence_source_seed'],47);self.assertTrue(r['sequence_sources_are_centered'])

    def test_invalid_evaluation_configuration(self):
        x,y=m.dataset(2,1)
        for level in [0,4]:
            with self.assertRaises(ValueError):m.corruption(x,'noise',level,np.random.default_rng(1))
        with self.assertRaises(ValueError):m.corruption(x,'unknown',1,np.random.default_rng(1))
        with self.assertRaises(ValueError):m.flip_probability([[0]])
        with self.assertRaises(ValueError):m.flip_probability([[0,1]],'unknown')
        with self.assertRaises(ValueError):m.calibration([[1,2]],np.array([0]),0)
        with self.assertRaises(ValueError):m.attack_pool(x,y,m.initialize(),step_size=0)
        with self.assertRaises(ValueError):m.attack_pool(x,y,m.initialize(),restarts=0)


if __name__=='__main__':unittest.main()
