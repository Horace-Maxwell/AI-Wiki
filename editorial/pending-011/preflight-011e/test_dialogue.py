import itertools
import unittest
import numpy as np
import dialogue as m


class DialogueTests(unittest.TestCase):
    def test_bayes_update_and_evidence_by_hand(self):
        out=m.update(m.model(),[.5,.5],0)
        self.assertAlmostEqual(out['evidence'],.5);np.testing.assert_allclose(out['posterior'],[.9,.1])

    def test_transition_before_observation(self):
        model=m.model(transition=[[.8,.2],[.3,.7]])
        r=m.update(model,[1.,0.],0);self.assertAlmostEqual(r['evidence'],.74)
        np.testing.assert_allclose(r['posterior'],[36/37,1/37])

    def test_repeated_evidence_and_cancellation(self):
        trace=m.demo()['trace'];np.testing.assert_allclose([r['posterior'] for r in trace],[[.9,.1],[.5,.5],[.9,.1]])

    def test_observation_evidence_sums_to_one(self):
        model=m.model()
        for b in [[0,1],[.2,.8],[1,0]]:self.assertAlmostEqual(sum(m.update(model,b,s)['evidence'] for s in range(2)),1)

    def test_impossible_signal_does_not_fabricate_posterior(self):
        r=m.update(m.model(observation=[[1,0],[1,0]]),[.4,.6],1)
        self.assertEqual(r['status'],'impossible_observation');self.assertIsNone(r['posterior'])

    def test_clarification_value_and_action_by_hand(self):
        r=m.demo();self.assertEqual(r['no_query']['action'],'handoff');self.assertAlmostEqual(r['no_query']['value'],-.2)
        self.assertEqual(r['one_query']['action'],'ask');self.assertAlmostEqual(r['one_query']['value'],.5)
        self.assertEqual(r['after_north']['action'],'ask');self.assertAlmostEqual(r['after_north']['value'],.644)
        self.assertAlmostEqual(r['after_north']['action_values']['offer:0'],.6)
        self.assertEqual(m.plan(m.model(),[.99,.01],1)['action'],'offer:0')

    def test_one_query_matches_enumerated_response_policies(self):
        model=m.model(transition=[[.9,.1],[.2,.8]]);b=np.array([.35,.65]);best=-float('inf')
        for actions in itertools.product([-1,0,1],repeat=2):
            value=-model['ask_cost']
            for s0,s1,o in itertools.product(range(2),repeat=3):
                reward=model['handoff'] if actions[o]<0 else model['utility'][s1,actions[o]]
                value+=b[s0]*model['transition'][s0,s1]*model['observation'][s1,o]*reward
            best=max(best,value)
        self.assertAlmostEqual(m.plan(model,b,1)['action_values']['ask'],best)

    def test_zero_information_and_high_cost_do_not_help(self):
        for model in [m.model(observation=[[.5,.5],[.5,.5]]),m.model(ask_cost=2.)]:
            self.assertEqual(m.plan(model,[.5,.5],2)['action'],'handoff')

    def test_more_optional_queries_cannot_lower_optimum(self):
        model=m.model();values=[m.plan(model,[.6,.4],h)['value'] for h in range(5)]
        self.assertTrue(np.all(np.diff(values)>=-1e-12))

    def test_zero_discount_and_deterministic_ties(self):
        model=m.model(discount=0);self.assertEqual(m.plan(model,[.5,.5],3)['action'],'ask')
        # Ask has immediate utility -.1, better than handing off at -.2 when future is ignored.
        model=m.model(utility=[[0,0],[0,0]],handoff=0,ask_cost=0)
        self.assertEqual(m.plan(model,[.5,.5],1)['action'],'handoff')

    def test_joint_metric_is_not_slot_metric(self):
        r=m.demo()['metrics'];self.assertEqual(r['joint_goal_accuracy'],0);self.assertEqual(r['slot_accuracy'],.5)

    def test_invalid_probabilities_shapes_and_bounds(self):
        for b in [[.4,.4],[-.1,1.1],[np.nan,0],[1,0,0]]:
            with self.assertRaises(ValueError):m.update(m.model(),b,0)
        for h in [-1,6,True]:
            with self.assertRaises(ValueError):m.plan(m.model(),[.5,.5],h)
        with self.assertRaises(ValueError):m.model(transition=[[1,0,0],[0,1,0]])
        with self.assertRaises(ValueError):m.model(ask_cost=-1)
        with self.assertRaises(ValueError):m.update(m.model(),[1,0],True)


if __name__=='__main__':unittest.main()
