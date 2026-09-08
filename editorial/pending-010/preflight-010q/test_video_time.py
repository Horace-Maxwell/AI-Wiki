import unittest
import numpy as np
import video_time as m


class VideoTimeChecks(unittest.TestCase):
    def fixture(self):
        rng=np.random.default_rng(12)
        return rng.normal(size=(3,2,3)),[rng.normal(0,.2,(3,3)) for _ in range(4)],[rng.normal(0,.2,(3,3)) for _ in range(4)]

    def test_timestamp_nearest_and_tie(self):
        np.testing.assert_array_equal(m.sample_timestamps([0.,.25,.5],[.125,.5,.26]),[0,2,1])
        np.testing.assert_array_equal(m.sample_timestamps([.2],[.2,.2]),[0,0])

    def test_irregular_timestamps_against_exhaustive_distance(self):
        rng=np.random.default_rng(9);pts=np.cumsum(rng.uniform(.01,.1,20));query=rng.uniform(pts[0],pts[-1],100)
        np.testing.assert_array_equal(m.sample_timestamps(pts,query),np.abs(pts[:,None]-query).argmin(axis=0))

    def test_single_head_scalar_reference(self):
        x,wt,_=self.fixture();a=x[:,0];actual,_=m.attention(a,wt)
        q,k,v=[a@w for w in wt[:3]];context=np.zeros_like(a)
        for i in range(len(a)):
            score=np.array([sum(q[i,c]*k[j,c] for c in range(3))/np.sqrt(3) for j in range(len(a))])
            prob=np.exp(score-score.max());prob/=sum(prob)
            for j in range(len(a)):context[i]+=prob[j]*v[j]
        np.testing.assert_allclose(actual,a+context@wt[3],atol=1e-13)

    def test_zero_output_projection_gives_residual(self):
        x,wt,_=self.fixture();wt[-1][:]=0
        np.testing.assert_allclose(m.attention(x[:,0],wt)[0],x[:,0])

    def test_divided_all_72_parameters_and_18_inputs(self):
        x,wt,ws=self.fixture();g=np.arange(x.size).reshape(x.shape)/x.size
        _,cache=m.divided_attention(x,wt,ws);dx,dt,ds=m.divided_backward(cache,g);h=1e-6
        args=[x]+wt+ws;grads=[dx]+dt+ds
        for group,value in enumerate(args):
            for index in np.ndindex(value.shape):
                plus=[v.copy() for v in args];minus=[v.copy() for v in args]
                plus[group][index]+=h;minus[group][index]-=h
                y1=m.divided_attention(plus[0],plus[1:5],plus[5:])[0]
                y0=m.divided_attention(minus[0],minus[1:5],minus[5:])[0]
                self.assertAlmostEqual(float(np.sum((y1-y0)*g)/(2*h)),grads[group][index],places=7)

    def test_causal_gradients(self):
        x,wt,_=self.fixture();x=x[:,0];g=np.ones_like(x)
        _,cache=m.attention(x,wt,True);dx,dw=m.attention_backward(cache,g);h=1e-6
        for i,j in np.ndindex(x.shape):
            plus=x.copy();minus=x.copy();plus[i,j]+=h;minus[i,j]-=h
            numeric=np.sum((m.attention(plus,wt,True)[0]-m.attention(minus,wt,True)[0])*g)/(2*h)
            self.assertAlmostEqual(numeric,dx[i,j],places=7)
        self.assertTrue(np.all(np.triu(cache[5],1)==0))

    def test_causal_core_cannot_see_future(self):
        x,wt,ws=self.fixture();changed=x.copy();changed[-1]+=10
        a=m.divided_attention(x,wt,ws,True)[0];b=m.divided_attention(changed,wt,ws,True)[0]
        np.testing.assert_allclose(a[:-1],b[:-1],atol=1e-13)
        offline=m.divided_attention(x,wt,ws)[0]
        changed_offline=m.divided_attention(changed,wt,ws)[0]
        self.assertGreater(np.max(np.abs(offline[0]-changed_offline[0])),1e-5)

    def test_permutation_equivariance_without_position(self):
        x,wt,ws=self.fixture();order=[2,0,1]
        y=m.divided_attention(x,wt,ws)[0];shuffled=m.divided_attention(x[order],wt,ws)[0]
        np.testing.assert_allclose(shuffled,y[order],atol=1e-13)
        np.testing.assert_allclose(shuffled.mean(axis=(0,1)),y.mean(axis=(0,1)),atol=1e-13)

    def test_divided_not_equal_to_joint_attention(self):
        x,wt,ws=self.fixture()
        divided=m.divided_attention(x,wt,ws)[0]
        joint=m.attention(x.reshape(-1,3),wt)[0].reshape(x.shape)
        self.assertGreater(np.max(np.abs(divided-joint)),1e-4)

    def test_score_entry_counts(self):
        self.assertEqual(m.attention_pair_counts(8,196),{'joint':2458624,'divided':319872})
        self.assertEqual(m.attention_pair_counts(1,1),{'joint':1,'divided':2})

    def test_tube_mask_fixed_across_time(self):
        mask=m.tube_mask(5,10,9,seed=3)
        np.testing.assert_array_equal(mask.sum(axis=1),[9]*5)
        for row in mask:np.testing.assert_array_equal(row,mask[0])
        np.testing.assert_array_equal(mask,m.tube_mask(5,10,9,seed=3))

    def test_masked_loss_and_gradient(self):
        p=np.arange(12,dtype=float).reshape(2,3,2);target=np.ones_like(p);mask=np.array([[1,0,1],[1,0,1]],bool)
        loss,gradient=m.masked_mse(p,target,mask)
        expected=sum((p[t,s,c]-1)**2 for t in range(2) for s in [0,2] for c in range(2))/8
        self.assertEqual(loss,expected)
        np.testing.assert_array_equal(gradient[:,1],0)
        h=1e-5
        for index in np.ndindex(p.shape):
            a=p.copy();b=p.copy();a[index]+=h;b[index]-=h
            numeric=(m.masked_mse(a,target,mask)[0]-m.masked_mse(b,target,mask)[0])/(2*h)
            self.assertAlmostEqual(numeric,gradient[index],places=7)

    def test_actual_sampling_order_training_and_camera_counterexamples(self):
        d=m.demo();self.assertFalse(d['sampling']['sampled_event']);self.assertEqual(d['sampling']['event_frames'],[2])
        self.assertLess(d['without_position_reversal_mean_difference'],1e-12)
        self.assertGreater(d['with_position_reversal_mean_difference'],1e-7)
        self.assertEqual(d['training']['parameters'],72)
        self.assertLess(d['training']['loss_after'],d['training']['loss_before'])
        self.assertEqual(d['static_frame_copy_mse'],0)
        self.assertEqual(d['camera_ambiguity']['moving_object'],d['camera_ambiguity']['moving_camera'])

    def test_rejected_invalid_inputs(self):
        x,wt,ws=self.fixture()
        bad=[lambda:m.sample_timestamps([0,0],[0]),lambda:m.sample_timestamps([0,1],[2]),lambda:m.sample_timestamps([],[]),
             lambda:m.sample_timestamps([0,float('nan')],[0]),lambda:m.divided_attention(np.zeros((0,2,3)),wt,ws),
             lambda:m.attention(x[:,0],wt[:3]),lambda:m.attention_pair_counts(0,3),
             lambda:m.tube_mask(2,3,3),lambda:m.tube_mask(2,3,0),lambda:m.masked_mse(x,x,np.zeros((3,2),bool)),
             lambda:m.masked_mse(np.zeros((1,1,0)),np.zeros((1,1,0)),np.ones((1,1),bool))]
        for call in bad:
            with self.assertRaises(ValueError):call()


if __name__ == '__main__':
    unittest.main()
