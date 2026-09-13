import math
import unittest
import numpy as np
import reading_comprehension as m


class ReadingTests(unittest.TestCase):
    def test_hand_partition_and_probabilities(self):
        d=m.distribution(np.log([1.,4.,1.]),np.log([4.,1.,1.]),math.log(2),2)
        self.assertEqual(d['spans'],[None,(0,0),(0,1),(1,1),(1,2),(2,2)])
        np.testing.assert_allclose(d['probabilities'],np.array([2,4,1,4,4,1])/16)
        self.assertAlmostEqual(math.exp(d['log_partition']),16)

    def test_independent_argmax_can_be_illegal(self):
        r=m.demo()['hand'];self.assertEqual(r['independent_argmax'],[1,0]);self.assertAlmostEqual(r['independent_illegal_mass'],11/18)

    def test_all_loss_gradients_by_central_differences(self):
        a=np.array([.2,-.3,.7]);b=np.array([-.1,.5,.2]);null=.4;eps=1e-6
        for gold in [[(1,1)],[(0,0),(2,2)],[None]]:
            g=m.loss_grad(a,b,null,gold,2)
            for which,values in [('start',a),('end',b)]:
                for i in range(3):
                    hi=values.copy();lo=values.copy();hi[i]+=eps;lo[i]-=eps
                    plus=m.loss_grad(hi,b,null,gold,2) if which=='start' else m.loss_grad(a,hi,null,gold,2)
                    minus=m.loss_grad(lo,b,null,gold,2) if which=='start' else m.loss_grad(a,lo,null,gold,2)
                    self.assertAlmostEqual(g[which+'_gradient'][i],(plus['loss']-minus['loss'])/(2*eps),places=8)
            numeric=(m.loss_grad(a,b,null+eps,gold,2)['loss']-m.loss_grad(a,b,null-eps,gold,2)['loss'])/(2*eps)
            self.assertAlmostEqual(g['null_gradient'],numeric,places=8)

    def test_alternative_spans_use_probability_sum_not_average(self):
        g=m.loss_grad([0,0],[0,0],0,[(0,0),(1,1)],1)
        self.assertAlmostEqual(g['loss'],-math.log(2/3))
        duplicate=m.loss_grad([0,0],[0,0],0,[(0,0),(1,1),(1,1)],1)
        self.assertEqual(g['loss'],duplicate['loss'])

    def test_shift_invariance_including_null(self):
        a=np.array([.2,.5]);b=np.array([.1,.3]);x=m.distribution(a,b,.7,2);y=m.distribution(a+3,b,3.7,2)
        np.testing.assert_allclose(x['probabilities'],y['probabilities'])
        g=m.loss_grad(a,b,.7,[(0,0)],2);self.assertAlmostEqual(g['start_gradient'].sum()+g['null_gradient'],0)

    def test_character_offsets_and_unicode(self):
        passage='  Ada moved to Café.';tok=m.tokenize(passage);a=np.zeros(len(tok));b=a.copy();a[3]=b[3]=3
        r=m.decode(passage,a,b);left,right=r['character_span'];self.assertEqual(passage[left:right],r['answer']);self.assertEqual(r['answer'],'Café')

    def test_null_ties_and_policy_margin(self):
        self.assertEqual(m.decode('red',[0],[0],0)['status'],'abstained')
        self.assertEqual(m.decode('red',[1],[1],1,threshold=2)['status'],'abstained')
        self.assertEqual(m.decode('red',[1],[1],1)['status'],'answered')

    def test_empty_passage_null_distribution(self):
        self.assertEqual(m.decode('',[],[])['status'],'empty_passage')
        d=m.distribution([],[],2);np.testing.assert_array_equal(d['probabilities'],[1])
        g=m.loss_grad([],[],2,[None]);self.assertEqual(g['loss'],0);self.assertEqual(g['null_gradient'],0)

    def test_numerically_extreme_valid_scores(self):
        d=m.distribution([100,-100],[-100,100],-100,2)
        self.assertTrue(np.isfinite(d['log_probabilities']).all());self.assertAlmostEqual(d['probabilities'].sum(),1)

    def test_rejects_illegal_gold_mixed_null_and_bad_inputs(self):
        for gold in ([],[(1,0)],[(0,2)],[None,(0,0)],[(True,0)]):
            with self.assertRaises(ValueError):m.loss_grad([0,0],[0,0],0,gold,1)
        with self.assertRaises(ValueError):m.decode('two words',[0],[0])
        with self.assertRaises(ValueError):m.distribution([np.nan],[0])
        with self.assertRaises(ValueError):m.distribution([0],[0],max_length=True)


if __name__=='__main__':unittest.main()
