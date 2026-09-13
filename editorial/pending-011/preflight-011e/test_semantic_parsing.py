import unittest
import numpy as np
import semantic_parsing as m


class SemanticParsingTests(unittest.TestCase):
    def setUp(self):self.a=m.demo()['world_a'];self.b=m.demo()['world_b']

    def test_composition_precedence_and_negation(self):
        p=m.programs('which pale or red and square objects?')[0]
        self.assertEqual(m.execute(p,self.a),frozenset(['a','b']))
        q=m.programs('which (pale or red) and square objects?')[0]
        self.assertEqual(m.execute(q,self.a),frozenset(['b']))
        self.assertEqual(m.execute(m.programs('which not pale objects?')[0],self.a),frozenset(['c']))

    def test_lexical_ambiguity_remains_explicit(self):
        forms=m.programs('how many light objects?');self.assertEqual(len(forms),2)
        self.assertEqual([m.execute(p,self.b) for p in forms],[1,2])

    def test_set_integer_and_boolean_are_different_types(self):
        self.assertEqual(m.result_type(m.programs('which pale objects?')[0]),'set')
        self.assertEqual(m.result_type(m.programs('how many pale objects?')[0]),'int')
        self.assertEqual(m.result_type(m.programs('are any pale objects?')[0]),'bool')
        self.assertFalse(m.equal(True,1))
        with self.assertRaises(ValueError):m.loss_grad(np.zeros(7),m.programs('are any pale objects?'),self.a,1)

    def test_denotation_gradient_by_all_parameter_differences(self):
        forms=m.programs('how many light objects?',True);theta=np.linspace(-.3,.4,7)
        for rows,y in [(self.a,2),(self.b,1),(self.b,2)]:
            gradient=m.loss_grad(theta,forms,rows,y)['gradient']
            for i in range(7):
                high=theta.copy();low=theta.copy();high[i]+=1e-6;low[i]-=1e-6
                numeric=(m.loss_grad(high,forms,rows,y)['loss']-m.loss_grad(low,forms,rows,y)['loss'])/2e-6
                self.assertAlmostEqual(gradient[i],numeric,places=8)

    def test_all_programs_agree_so_answer_supervision_has_zero_gradient(self):
        r=m.demo();self.assertAlmostEqual(r['initial_training_loss'],0)
        np.testing.assert_allclose(r['initial_training_gradient'],0,atol=1e-14)
        self.assertEqual(r['initial_on_a']['program_answer'],2);self.assertEqual(r['initial_on_b']['program_answer'],2)
        self.assertEqual(r['initial_on_b']['best_program'],('literal',2))

    def test_extra_world_disambiguates_training(self):
        r=m.demo();self.assertLess(r['training_loss'][-1],r['training_loss'][0]);self.assertTrue(np.all(np.diff(r['training_loss'])<=1e-12))
        self.assertEqual(r['trained_on_b']['program_answer'],1);self.assertEqual(r['trained_on_b']['marginal_answer'],1)

    def test_program_map_differs_from_answer_marginal_map(self):
        r=m.demo()['marginal_vs_program'];np.testing.assert_allclose(r['probabilities'],[3/7,2/7,2/7])
        self.assertEqual(r['program_answer'],1);self.assertEqual(r['marginal_answer'],2)

    def test_candidate_permutation_preserves_answer_probability(self):
        forms=m.programs('how many light objects?',True);theta=np.arange(7)/10
        a=m.predict(theta,forms,self.b);b=m.predict(theta,forms[::-1],self.b)
        left={x['answer']:x['probability'] for x in a['answer_distribution']};right={x['answer']:x['probability'] for x in b['answer_distribution']}
        self.assertEqual(left.keys(),right.keys())
        for key in left:self.assertAlmostEqual(left[key],right[key],delta=1e-15)

    def test_impossible_denotation_is_reported(self):
        with self.assertRaises(ValueError):m.loss_grad(np.zeros(7),m.programs('how many pale objects?'),self.a,20)

    def test_no_silent_token_dropping_or_ill_typed_execution(self):
        for q in ['which red objects? DROP','which 3 red objects?','which blue objects??','which (red objects?','which alien objects?','which red and objects?']:
            with self.assertRaises(ValueError):m.programs(q)
        for p in [('count',('literal',2)),('and',('literal',2),('eq','color','red')),('literal',True),('sql','DROP')]:
            with self.assertRaises(ValueError):m.execute(p,self.a)

    def test_world_validation_and_input_copy(self):
        copy=m.world(self.a);self.a[0]['color']='blue';self.assertEqual(copy[0]['color'],'pale')
        with self.assertRaises(ValueError):m.world([copy[0],copy[0]])
        with self.assertRaises(ValueError):m.world([])

    def test_score_and_candidate_bounds(self):
        with self.assertRaises(ValueError):m.distribution(np.full(7,np.nan),m.programs('which red objects?'))
        with self.assertRaises(ValueError):m.programs('which '+' and '.join(['light']*8)+' objects?')
        with self.assertRaises(ValueError):m.programs('which red objects?',True)


if __name__=='__main__':unittest.main()
