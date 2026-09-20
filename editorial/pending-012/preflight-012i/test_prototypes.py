"""Independent enumeration, information identities, gradients and edge cases."""
import itertools
import math
import unittest
import numpy as np
import encoder_decoder_llm as e
import bert_recipe as b
import gpt_transfer as g
import t5_spans as t
import pretraining_objectives as o
import next_token_prediction as n
import masked_language_modeling as m


class EncoderDecoder(unittest.TestCase):
    def test_three_parameter_gradient(self):
        x,y=e.dataset();theta=np.array([.8,-.3,.2]);_,grad=e.objective(theta,x,y)
        numeric=[]
        for k in range(3):
            delta=np.eye(3)[k]*1e-6
            numeric.append((e.objective(theta+delta,x,y)[0]-e.objective(theta-delta,x,y)[0])/2e-6)
        np.testing.assert_allclose(grad,numeric,atol=1e-9)
    def test_equal_keys_mean_baseline(self):
        p,_,h,a=e.forward([0,2,0],[[1,-1],[1,1]])
        np.testing.assert_allclose(a,.5);np.testing.assert_allclose(h,[[0,0],[1,1]])
        self.assertAlmostEqual(p[0,0],.5);self.assertAlmostEqual(p[1,0],1/(1+math.exp(-2)))
    def test_exact_identity_readout_limit(self):
        p,_,_,_=e.forward([100,math.log(9),0],[[-1,1],[1,-1]])
        np.testing.assert_allclose(p,[[.9,.1],[.1,.9]],atol=1e-14)
    def test_training_and_source_dependency(self):
        d=e.demo();self.assertLess(d['trace'][-1][1],.327);self.assertGreater(d['trace'][-1][1],d['entropy_floor'])
        self.assertGreater(d['source_change'],.7)
    def test_four_output_strings_normalize(self):
        probs=e.forward([1,2,.1],[[1,-1]])[0][0]
        total=sum(np.prod([probs[i] if bit else 1-probs[i] for i,bit in enumerate(bits)]) for bits in itertools.product([0,1],repeat=2))
        self.assertAlmostEqual(total,1)
    def test_invalid_shape_and_targets(self):
        with self.assertRaises(ValueError):e.forward([1,2,3],[1,2])
        with self.assertRaises(ValueError):e.objective([1,2,3],[[1,2]],[[np.nan,0]])


class BertRecipe(unittest.TestCase):
    def test_eligible_only_and_original_labels(self):
        tokens=np.arange(100)%10;eligible=np.arange(100)%3==0
        result,labels,selected=b.corrupt(tokens,eligible,np.random.default_rng(2),1)
        np.testing.assert_array_equal(selected,eligible)
        np.testing.assert_array_equal(result[~eligible],tokens[~eligible])
        np.testing.assert_array_equal(labels[eligible],tokens[eligible]);self.assertTrue((labels[~eligible]==-1).all())
    def test_zero_selection_and_empty_loss(self):
        z,y,s=b.corrupt([1,2],np.ones(2,bool),np.random.default_rng(1),0)
        np.testing.assert_array_equal(z,[1,2]);self.assertFalse(s.any())
        with self.assertRaises(ValueError):b.selected_loss(np.zeros((2,10)),y)
    def test_selected_loss_ignores_unselected(self):
        logits=np.array([[100,-100],[math.log(.2),math.log(.8)]])
        self.assertAlmostEqual(b.selected_loss(logits,[-1,1]),-math.log(.8))
    def test_corruption_rate_distribution(self):
        tokens=np.zeros(100000,dtype=int)
        result,_,s=b.corrupt(tokens,np.ones(len(tokens),bool),np.random.default_rng(11),1,10)
        self.assertAlmostEqual(float(np.mean(result==10)),.8,delta=.005)
        self.assertAlmostEqual(float(np.mean(result==0)),.11,delta=.005)
    def test_nsp_enumeration(self):
        j,p,acc,loss=b.nsp_distribution();self.assertAlmostEqual(j.sum(),1)
        np.testing.assert_allclose(p,[[2/3,0],[0,2/3]])
        self.assertAlmostEqual(acc,.75)
        self.assertAlmostEqual(loss,-.5*math.log(2/3)-.25*math.log(1/3))
    def test_bad_token_and_mask_rejected(self):
        with self.assertRaises(ValueError):b.corrupt([10],[True],np.random.default_rng(1))
        with self.assertRaises(ValueError):b.corrupt([1],[1],np.random.default_rng(1))


class GptTransfer(unittest.TestCase):
    def test_scalar_gradient(self):
        for inverse in (False,True):
            loss,grad=g.loss_grad(.7,inverse)
            numeric=(g.loss_grad(.700001,inverse)[0]-g.loss_grad(.699999,inverse)[0])/2e-6
            self.assertAlmostEqual(grad,numeric,places=9)
    def test_training_optimum(self):
        weight,_=g.train(0);self.assertAlmostEqual(weight,math.log(9),places=5)
        inverted,_=g.train(weight,True);self.assertAlmostEqual(inverted,-math.log(9),places=5)
    def test_empty_and_two_demonstrations(self):
        self.assertEqual(g.condition([],0)[0],.5)
        prediction,post=g.condition([(0,1),(1,0)],0)
        self.assertAlmostEqual(post[1],81/82);self.assertAlmostEqual(prediction,.1+.8*81/82)
    def test_conditioning_order_and_conflict(self):
        a=[(0,1),(1,0)];np.testing.assert_allclose(g.condition(a,0)[1],g.condition(a[::-1],0)[1])
        np.testing.assert_allclose(g.condition([(0,1),(0,0)],1)[1],[.5,.5])
    def test_input_immutable_and_stable_long_prompt(self):
        a=[(0,1)]*10000;before=list(a);p,posterior=g.condition(a,0)
        self.assertEqual(a,before);self.assertAlmostEqual(p,.9);self.assertAlmostEqual(posterior.sum(),1)
    def test_invalid_data(self):
        with self.assertRaises(ValueError):g.condition([(0,2)],0)
        with self.assertRaises(ValueError):g.condition([],0,0)


class T5Spans(unittest.TestCase):
    def test_hand_sequence(self):
        src,tgt=t.encode(list('abcdef'),[(1,3),(4,5)])
        self.assertEqual(src,['a','<extra_id_0>','d','<extra_id_1>','f'])
        self.assertEqual(tgt,['<extra_id_0>','b','c','<extra_id_1>','e','<extra_id_2>'])
        self.assertEqual(t.decode(src,tgt),list('abcdef'))
    def test_roundtrip_every_subset(self):
        tokens=list('abcde')
        for flags in itertools.product([False,True],repeat=5):
            spans=[];i=0
            while i<5:
                if not flags[i]:i+=1;continue
                a=i
                while i<5 and flags[i]:i+=1
                spans.append((a,i))
            src,tgt=t.encode(tokens,spans)
            self.assertEqual(t.decode(src,tgt),tokens)
            budget=t.length_budget(5,sum(flags),len(spans))
            self.assertEqual((len(src),len(tgt)),(budget['source'],budget['target']))
    def test_paper_arithmetic(self):
        self.assertEqual(t.length_budget(500,75,25),dict(source=450,target=101,total=551))
    def test_span_boundaries_rejected(self):
        for spans in [[(0,2),(2,3)],[(1,4)],[(2,1)],[(1,2),(0,1)]]:
            with self.assertRaises(ValueError):t.encode(list('abc'),spans)
    def test_reserved_tokens_and_impossible_budget(self):
        with self.assertRaises(ValueError):t.encode(['<extra_id_0>'],[])
        with self.assertRaises(ValueError):t.length_budget(3,3,2)
    def test_malformed_target_rejected(self):
        src,tgt=t.encode(list('abc'),[(1,2)])
        for bad in [tgt[:-1],[tgt[0],tgt[-1]],['b']+tgt,tgt+['c']]:
            with self.assertRaises(ValueError):t.decode(src,bad)


class Objectives(unittest.TestCase):
    def test_distribution_and_uniform_marginals(self):
        rows,p=o.distribution();self.assertAlmostEqual(p.sum(),1)
        for i in range(3):self.assertAlmostEqual(float(p[rows[:,i]==1].sum()),.5)
    def test_chain_rule_entropy(self):
        d=o.demo();h=-.1*math.log(.1)-.9*math.log(.9)
        np.testing.assert_allclose(d['autoregressive_terms'],[math.log(2),math.log(2),h])
        self.assertAlmostEqual(sum(d['autoregressive_terms']),d['joint_entropy'])
    def test_single_mask_conditional_entropy(self):
        d=o.demo();h=-.1*math.log(.1)-.9*math.log(.9)
        np.testing.assert_allclose(d['single_mask_terms'],[h]*3)
    def test_independent_missing_loses_correlation(self):
        d=o.demo();h=-.1*math.log(.1)-.9*math.log(.9)
        self.assertAlmostEqual(d['two_missing_independent_total'],2*math.log(2))
        self.assertAlmostEqual(d['two_missing_joint_total'],math.log(2)+h)
        self.assertAlmostEqual(d['independent_extra_nats'],math.log(2)-h)
    def test_uniform_noise_removes_advantage(self):
        rows,p=o.distribution(.5)
        self.assertAlmostEqual(o.entropy(rows,p,[1],[0,2]),math.log(2))
        self.assertAlmostEqual(o.entropy(rows,p,[1,2],[0]),2*math.log(2))
    def test_invalid_noise_and_information_overlap(self):
        with self.assertRaises(ValueError):o.distribution(0)
        rows,p=o.distribution()
        with self.assertRaises(ValueError):o.conditional(rows,p,[1],[1])


class NextToken(unittest.TestCase):
    def test_teacher_forcing_boundary(self):
        x,y,s,mask=n.pack([[0],[1,0]])
        np.testing.assert_array_equal(x,[2,0,2,1,0]);np.testing.assert_array_equal(y,[0,3,1,0,3])
        np.testing.assert_array_equal(mask[2],[0,0,1,0,0]);self.assertEqual(int(mask.sum()),9)
    def test_known_counts_and_no_bos_output(self):
        p=n.fit_bigram([[0,1]])
        np.testing.assert_allclose(p,[[.25,.5,.25],[.25,.25,.5],[.5,.25,.25]])
    def test_aggregation_differs(self):
        p=np.array([[.2,.2,.6],[.4,.4,.2],[.25,.5,.25]])
        d=n.evaluate(p,[[0],[1,1]])
        a=(-math.log(.25)-math.log(.6))/2
        b=(-math.log(.5)-math.log(.4)-math.log(.2))/3
        self.assertAlmostEqual(d['token_mean'],(2*a+3*b)/5)
        self.assertAlmostEqual(d['document_mean'],(a+b)/2);self.assertNotAlmostEqual(d['token_mean'],d['document_mean'])
    def test_termination_geometric_oracle(self):
        p=np.tile([.25,.25,.5],(3,1))
        for k in range(6):self.assertAlmostEqual(n.completed_mass(p,k),1-.5**(k+1))
    def test_boundary_mask_blocks_other_document(self):
        _,_,s,mask=n.pack([[0,1],[1,0]])
        self.assertFalse((mask & (s[:,None]!=s[None,:])).any());self.assertFalse(np.triu(mask,1).any())
    def test_invalid_examples_and_probabilities(self):
        for docs in [[],[[]],[[2]],[[0,3]]]:
            with self.assertRaises(ValueError):n.pack(docs)
        with self.assertRaises(ValueError):n.fit_bigram([[0]],0)
        with self.assertRaises(ValueError):n.evaluate(np.ones((3,3)),[[0]])


class MaskedLM(unittest.TestCase):
    def test_hand_conditionals(self):
        s=m.scores([[.45,.05],[.1,.4]])
        self.assertAlmostEqual(s['conditional_first'][0,0],9/11)
        self.assertAlmostEqual(s['conditional_second'][0,0],.9)
        self.assertAlmostEqual(s['pll'][0,0],math.log(81/110))
    def test_independence_makes_pll_joint(self):
        p=np.outer([.3,.7],[.2,.8]);s=m.scores(p)
        np.testing.assert_allclose(s['pll'],np.log(p));np.testing.assert_allclose(s['whole'],np.log(p))
    def test_correlated_pseudomass_and_renormalization(self):
        p=np.array([[.45,.05],[.1,.4]]);s=m.scores(p)
        self.assertGreater(np.exp(s['pll']).sum(),1.4)
        self.assertFalse(np.allclose(s['normalized_pll'],p))
    def test_unit_conversion_and_hidden_information(self):
        d=m.demo();self.assertAlmostEqual(d['word_pseudo_perplexity'],d['token_pseudo_perplexity']**2)
        self.assertGreater(d['whole_mask_token_pseudo_perplexity'],d['token_pseudo_perplexity'])
    def test_rescoring_candidates_not_new_search(self):
        d=m.demo();self.assertEqual(d['before_winner'],1);self.assertEqual(d['after_winner'],0)
        winner,_=m.rescore([0,-2],[-100,0],0);self.assertEqual(winner,0)
    def test_invalid_joint_and_weights(self):
        with self.assertRaises(ValueError):m.scores([[.5,0],[0,.5]])
        with self.assertRaises(ValueError):m.rescore([0],[0],-1)


if __name__=='__main__':
    unittest.main()
