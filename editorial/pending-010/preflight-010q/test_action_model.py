import itertools
import unittest
import numpy as np
import action_model as m


class ActionModelChecks(unittest.TestCase):
    def test_conv_scalar_reference(self):
        rng=np.random.default_rng(3);x=rng.normal(size=(3,3,3,2));k=rng.normal(size=(2,2,2,2,3));b=rng.normal(size=3)
        y,_=m.conv3d(x,k,b)
        for t,h,w,o in np.ndindex(y.shape):
            expected=b[o]+sum(x[t+a,h+c,w+d,i]*k[a,c,d,i,o] for a,c,d,i in np.ndindex(k.shape[:-1]))
            self.assertAlmostEqual(y[t,h,w,o],expected,places=12)

    def test_conv_adjoint_and_bias(self):
        rng=np.random.default_rng(4);x=rng.normal(size=(3,3,4,1));k=rng.normal(size=(2,2,2,1,2));b=np.zeros(2)
        y,cache=m.conv3d(x,k,b);g=rng.normal(size=y.shape);dx,dk,db=m.conv3d_backward(cache,g)
        self.assertAlmostEqual(float(np.sum(y*g)),float(np.sum(x*dx)),places=11)
        self.assertAlmostEqual(float(np.sum(y*g)),float(np.sum(k*dk)),places=11)
        np.testing.assert_allclose(db,g.sum(axis=(0,1,2)))

    def test_all_24_classifier_parameters_and_60_inputs(self):
        x=m.moving_dot();parameters=m.initial_parameters();loss,prob,dx,dp=m.loss_and_gradients(x,1,parameters);h=1e-5
        for index in np.ndindex(x.shape):
            a=x.copy();b=x.copy();a[index]+=h;b[index]-=h
            numeric=(m.loss_and_gradients(a,1,parameters)[0]-m.loss_and_gradients(b,1,parameters)[0])/(2*h)
            self.assertAlmostEqual(numeric,dx[index],places=8)
        for group,p in enumerate(parameters):
            for index in np.ndindex(p.shape):
                a=[v.copy() for v in parameters];b=[v.copy() for v in parameters];a[group][index]+=h;b[group][index]-=h
                numeric=(m.loss_and_gradients(x,1,a)[0]-m.loss_and_gradients(x,1,b)[0])/(2*h)
                self.assertAlmostEqual(numeric,dp[group][index],places=8)
        self.assertAlmostEqual(sum(prob),1.)

    def test_tiou_known_values_symmetry_and_translation(self):
        self.assertEqual(m.temporal_iou((0,2),(1,3)),1/3)
        self.assertEqual(m.temporal_iou((0,2),(2,4)),0)
        self.assertEqual(m.temporal_iou((0,2),(0,2)),1)
        for a,b,c,d in itertools.product(range(4),repeat=4):
            if b<=a or d<=c:continue
            left={i for i in range(a,b)};right={i for i in range(c,d)}
            expected=len(left&right)/len(left|right)
            self.assertEqual(m.temporal_iou((a,b),(c,d)),expected)
            self.assertEqual(m.temporal_iou((a+7,b+7),(c+7,d+7)),expected)

    def test_duplicate_cannot_claim_same_event(self):
        result=m.temporal_ap([('v',0,2),('v',4,6)],[('v',0,2,.9),('v',0,2,.8),('v',4,6,.7)])
        self.assertEqual(result['tp'],[1,0,1]);self.assertAlmostEqual(result['ap'],5/6)

    def test_second_eligible_unmatched_ground_truth(self):
        result=m.temporal_ap([('v',0,2),('v',.2,2.2)],[('v',0,2,.9),('v',0,2,.8)])
        self.assertEqual(result['matched'],[0,1]);self.assertEqual(result['ap'],1)

    def test_video_id_threshold_and_stable_ties(self):
        gt=[('a',0,2)];pred=[('b',0,2,.9),('a',0,1,.9)]
        self.assertEqual(m.temporal_ap(gt,pred,.5)['tp'],[0,1])
        self.assertEqual(m.temporal_ap(gt,pred,np.nextafter(.5,1.))['tp'],[0,0])
        self.assertEqual(m.temporal_ap(gt,pred,.5)['ap'],.5)

    def test_empty_predictions_and_absent_class(self):
        self.assertEqual(m.temporal_ap([('v',0,1)],[])['ap'],0)
        self.assertIsNone(m.temporal_ap([],[])['ap'])
        self.assertEqual(m.temporal_ap([],[('v',0,1,.9)])['tp'],[0])

    def test_ap_envelope_all_binary_rankings(self):
        for size in range(1,7):
            for bits in itertools.product([0,1],repeat=size):
                if not sum(bits):continue
                gt=[(str(i),0,1) for i,v in enumerate(bits) if v]
                pred=[(str(i),0,1,float(size-i)) for i in range(size)]
                result=m.temporal_ap(gt,pred)
                tp=np.cumsum(bits);precision=tp/np.arange(1,size+1)
                expected=sum(max([float(precision[i]) for i in range(size) if tp[i]>=j],default=0) for j in range(1,sum(bits)+1))/sum(bits)
                self.assertAlmostEqual(result['ap'],expected)
                self.assertEqual(result['tp'],list(bits))

    def test_multilabel_bce_gradient_and_extremes(self):
        z=np.array([-.7,.3,2.]);y=np.array([1.,0.,1.]);loss,g=m.multilabel_bce(z,y);h=1e-6
        for i in range(3):
            a=z.copy();b=z.copy();a[i]+=h;b[i]-=h
            self.assertAlmostEqual((m.multilabel_bce(a,y)[0]-m.multilabel_bce(b,y)[0])/(2*h),g[i],places=8)
        self.assertEqual(m.multilabel_bce([1000.,-1000.],[1.,0.])[0],0)
        self.assertAlmostEqual(m.multilabel_bce([0.,0.],[1.,1.])[0],np.log(2))

    def test_consensus_order_of_operations_changes_class(self):
        z=np.array([[10.,0.],[-4.,0.],[-4.,0.]])
        self.assertEqual(int(m.softmax(z.mean(axis=0)).argmax()),0)
        self.assertEqual(int(m.softmax(z).mean(axis=0).argmax()),1)
        np.testing.assert_allclose(m.softmax(z.mean(axis=0)),m.softmax(z[::-1].mean(axis=0)))

    def test_inflation_boundary_and_actual_training(self):
        d=m.demo();self.assertEqual(d['mean_frame_difference'],0)
        self.assertLess(d['inflation']['valid_max_difference'],1e-10)
        self.assertAlmostEqual(d['inflation']['zero_padded_first_ratio'],2/3)
        t=d['training'];self.assertEqual(t['parameters'],24);self.assertLess(t['loss_after'],t['loss_before'])
        self.assertEqual(t['after_predicted_classes'],[0,0]);self.assertEqual(t['true_classes'],[1,0])
        self.assertEqual(d['long_interval_tiou'],.2)

    def test_rejected_inputs(self):
        p=m.initial_parameters();x=m.moving_dot()
        calls=[lambda:m.temporal_iou((1,1),(0,1)),lambda:m.temporal_iou((1,0),(0,1)),
               lambda:m.temporal_ap([],[],0),lambda:m.temporal_ap([],[('a',0,1,float('nan'))]),
               lambda:m.loss_and_gradients(x,2,p),lambda:m.loss_and_gradients(x,True,p),
               lambda:m.conv3d(x[:1],p[0],p[1]),lambda:m.softmax([float('nan')]),
               lambda:m.multilabel_bce([0.],[2.]),lambda:m.multilabel_bce([],[])]
        for call in calls:
            with self.assertRaises(ValueError):call()


if __name__ == '__main__':
    unittest.main()
