import copy
import itertools
import unittest
import numpy as np
import seq2seq as m


class Seq2seqTests(unittest.TestCase):
    def test_full_encoder_and_decoder_gradients(self):
        p=m.initialize(hidden=2);pairs=[([0,1],[1,0]),([1],[0]),([],[])]
        _,g=m.loss_grad(p,pairs);eps=1e-6
        for key,value in p.items():
            for index in np.ndindex(value.shape):
                high=copy.deepcopy(p);low=copy.deepcopy(p)
                high[key][index]+=eps;low[key][index]-=eps
                numeric=(m.loss_grad(high,pairs)[0]-m.loss_grad(low,pairs)[0])/(2*eps)
                self.assertAlmostEqual(g[key][index],numeric,places=8,msg=str((key,index)))

    def test_uniform_loss_and_empty_encoding(self):
        p={k:np.zeros_like(v) for k,v in m.initialize().items()}
        loss,_=m.loss_grad(p,[([0],[1]),([],[])])
        self.assertAlmostEqual(loss,np.log(3))
        np.testing.assert_array_equal(m.encode(p,[]),[np.zeros(8)])
        self.assertAlmostEqual(m.sequence_log_probability(p,[0],[1]),-2*np.log(3))

    def test_token_weighting_and_sequence_product(self):
        p=m.initialize();pairs=[([0,1],[1,0]),([],[])]
        loss,g=m.loss_grad(p,pairs)
        self.assertAlmostEqual(loss,-sum(m.sequence_log_probability(p,x,y) for x,y in pairs)/4)
        a,ga=m.loss_grad(p,pairs[:1]);b,gb=m.loss_grad(p,pairs[1:])
        self.assertAlmostEqual(loss,(3*a+b)/4)
        for key in g:np.testing.assert_allclose(g[key],(3*ga[key]+gb[key])/4,atol=1e-15)

    def test_empty_source_has_no_encoder_parameter_gradient(self):
        _,g=m.loss_grad(m.initialize(),[([],[1,0])])
        for key in ('Es','A','a'):np.testing.assert_array_equal(g[key],0)

    def test_encoder_affects_first_prediction(self):
        p=m.initialize();a=m.encode(p,[0,1])[-1];b=m.encode(p,[1,0])[-1]
        self.assertGreater(np.linalg.norm(a-b),.01)
        self.assertGreater(np.linalg.norm(m.step(p,a,m.BOS)[1]-m.step(p,b,m.BOS)[1]),.001)

    def test_beam_with_enough_capacity_matches_finite_exhaustion(self):
        p=m.initialize(hidden=2);source=[1,0];horizon=3
        candidates=[]
        for length in range(horizon):
            for content in itertools.product((0,1),repeat=length):
                candidates.append((content+(m.EOS,),m.sequence_log_probability(p,source,content),True))
        for content in itertools.product((0,1),repeat=horizon):
            h=m.encode(p,source)[-1];prev=m.BOS;score=0.
            for token in content:
                h,lp=m.step(p,h,prev);score+=float(lp[token]);prev=token
            candidates.append((content,score,False))
        expected=sorted(candidates,key=lambda a:(-a[1],a[0]))[0]
        actual=m.decode(p,source,width=64,max_steps=horizon)
        self.assertEqual(actual['tokens'],list(expected[0]));self.assertEqual(actual['terminated'],expected[2])
        self.assertAlmostEqual(actual['log_probability'],expected[1])

    def test_greedy_termination_cap_and_tie_rule(self):
        p={k:np.zeros_like(v) for k,v in m.initialize().items()}
        out=m.decode(p,[0],max_steps=3)
        self.assertEqual(out['tokens'],[0,0,0]);self.assertFalse(out['terminated'])
        p['c'][2]=1
        out=m.decode(p,[0],max_steps=3)
        self.assertEqual(out['tokens'],[2]);self.assertTrue(out['terminated'])

    def test_training_reduces_nll_and_fits_toy_reversal(self):
        result=m.demo()
        self.assertLess(result['final_token_nll'],.2)
        self.assertEqual(result['training_exact_matches'],15)

    def test_deterministic_initialization(self):
        a=m.initialize();b=m.initialize()
        for k in a:np.testing.assert_array_equal(a[k],b[k])

    def test_invalid_inputs_and_bounds(self):
        p=m.initialize()
        for bad in ([2],[True],[.5],[0]*33):
            with self.assertRaises(ValueError):m.encode(p,bad)
        with self.assertRaises(ValueError):m.loss_grad(p,[])
        for width in (0,True,65):
            with self.assertRaises(ValueError):m.decode(p,[0],width=width)
        p['W'][0,0]=np.nan
        with self.assertRaises(ValueError):m.decode(p,[])


if __name__=='__main__':unittest.main()
