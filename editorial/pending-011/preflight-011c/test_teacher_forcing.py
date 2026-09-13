import copy
import unittest
import numpy as np
import teacher_forcing as m


class TeacherForcingTests(unittest.TestCase):
    def test_shift_and_empty_sequence(self):
        x,y,mask=m.pack([[0,1],[]])
        np.testing.assert_array_equal(x,[[3,0,1],[3,4,4]])
        np.testing.assert_array_equal(y,[[0,1,2],[2,-1,-1]])
        np.testing.assert_array_equal(mask,[[1,1,1],[1,0,0]])

    def test_uniform_model_hand_loss(self):
        p={k:np.zeros_like(v) for k,v in m.initialize().items()}
        loss,g,probs=m.loss_grad(p,*m.pack([[0,1],[]]))
        self.assertAlmostEqual(loss,np.log(3))
        np.testing.assert_allclose(g['c'],np.array([1/3,1/3,1/3])-[1/4,1/4,2/4],atol=1e-15)
        np.testing.assert_allclose(probs[0],np.ones((3,3))/3)

    def test_all_parameter_derivatives(self):
        p=m.initialize(hidden=2); data=m.pack([[0,1],[1],[]])
        _,grad,_=m.loss_grad(p,*data); eps=1e-6
        for key,value in p.items():
            for index in np.ndindex(value.shape):
                high=copy.deepcopy(p); low=copy.deepcopy(p)
                high[key][index]+=eps; low[key][index]-=eps
                numeric=(m.loss_grad(high,*data)[0]-m.loss_grad(low,*data)[0])/(2*eps)
                self.assertAlmostEqual(grad[key][index],numeric,places=8,msg=str((key,index)))

    def test_padding_does_not_change_loss_or_gradients(self):
        p=m.initialize(); a=m.loss_grad(p,*m.pack([[0,1],[]])); b=m.loss_grad(p,*m.pack([[0,1],[]],pad_to=16))
        self.assertEqual(a[0],b[0])
        for key in a[1]:np.testing.assert_array_equal(a[1][key],b[1][key])
        np.testing.assert_array_equal(b[2][:,3:],0)
        np.testing.assert_array_equal(a[1]['E'][m.PAD],0)

    def test_batch_uses_token_weighting(self):
        p=m.initialize(); first=m.loss_grad(p,*m.pack([[0,1]])); second=m.loss_grad(p,*m.pack([[]]))
        together=m.loss_grad(p,*m.pack([[0,1],[]]))
        self.assertAlmostEqual(together[0],(3*first[0]+second[0])/4)
        for key in together[1]:np.testing.assert_allclose(together[1][key],(3*first[1][key]+second[1][key])/4,atol=1e-15)

    def test_future_targets_do_not_change_earlier_predictions(self):
        p=m.initialize()
        a=m.loss_grad(p,*m.pack([[0,1,0]]))[2]
        b=m.loss_grad(p,*m.pack([[0,0,1]]))[2]
        np.testing.assert_array_equal(a[:,:2],b[:,:2])
        self.assertGreater(np.max(abs(a[:,2]-b[:,2])),1e-5)

    def test_full_gradient_differs_from_detached_control(self):
        p=m.initialize(); data=m.pack([[0,1,0],[1,0,1]])
        full=m.loss_grad(p,*data); detached=m.loss_grad(p,*data,detach_history=True)
        self.assertEqual(full[0],detached[0])
        np.testing.assert_array_equal(full[2],detached[2])
        self.assertGreater(np.linalg.norm(full[1]['E']-detached[1]['E']),1e-4)

    def test_sequence_probability_product(self):
        p=m.initialize(); x,y,mask=m.pack([[0,1]])
        loss,_,probs=m.loss_grad(p,x,y,mask)
        product=np.prod([probs[0,t,token] for t,token in enumerate(y[0])])
        self.assertAlmostEqual(np.exp(-3*loss),product)

    def test_greedy_prefix_cap_and_eos(self):
        p={k:np.zeros_like(v) for k,v in m.initialize().items()}
        p['c'][0]=2
        out=m.generate(p,3)
        self.assertEqual(out['tokens'],[0,0,0]); self.assertFalse(out['terminated'])
        self.assertAlmostEqual(out['log_probability'],3*np.log(np.exp(2)/(np.exp(2)+2)))
        p['c'][2]=3
        out=m.generate(p,3)
        self.assertEqual(out['tokens'],[2]); self.assertTrue(out['terminated'])

    def test_repeatable_training_reduces_loss(self):
        a=m.demo(); b=m.demo()
        self.assertEqual(a,b); self.assertLess(a['final_token_nll'],a['initial_token_nll']*.6)

    def test_invalid_tokens_masks_and_shift(self):
        for sequences in ([], [[True]],[[2]],[[.5]],[[0]*64]):
            with self.assertRaises(ValueError):m.pack(sequences)
        x,y,mask=m.pack([[0,1]],pad_to=4); p=m.initialize()
        for bad_x,bad_y,bad_m in ((y,y,mask),(x,y,~mask),(x.astype(float),y,mask)):
            with self.assertRaises(ValueError):m.loss_grad(p,bad_x,bad_y,bad_m)
        y[0,-1]=1
        with self.assertRaises(ValueError):m.loss_grad(p,x,y,mask)

    def test_parameter_bounds_and_stable_logsoftmax(self):
        p=m.initialize(); p['c']=np.array([100.,-100.,0.])
        loss,g,_=m.loss_grad(p,*m.pack([[0,1]]))
        self.assertTrue(np.isfinite(loss)); self.assertTrue(all(np.isfinite(v).all() for v in g.values()))
        for v in (np.nan,np.inf,101):
            p['c'][0]=v
            with self.assertRaises(ValueError):m.generate(p)
        with self.assertRaises(ValueError):m.initialize(hidden=True)
        with self.assertRaises(ValueError):m.generate(m.initialize(),0)


if __name__=='__main__':unittest.main()
