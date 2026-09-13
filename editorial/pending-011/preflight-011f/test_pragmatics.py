import unittest
import numpy as np
import pragmatics as m


class PragmaticTests(unittest.TestCase):
    def test_literal_bayes_by_hand(self):
        d=m.demo()['base'];np.testing.assert_allclose(d['literal'][0],[.5,.5,0]);self.assertAlmostEqual(d['evidence'][0],5/18)
    def test_speaker_specificity_by_hand(self):
        s=np.array(m.demo()['base']['speaker']);np.testing.assert_allclose(s[:,0],[1/3,2/3,0,0]);np.testing.assert_allclose(s[:,1],[.5,0,.5,0])
    def test_pragmatic_listener_by_hand(self):np.testing.assert_allclose(m.demo()['base']['listener'][0],[2/5,3/5,0])
    def test_probability_axes_and_false_meanings(self):
        d=m.demo();r=d['base'];truth=np.array(d['meaning'],bool)
        for key,axis in [('literal',1),('speaker',0),('listener',1)]:
            a=np.array(r[key]);np.testing.assert_allclose(a.sum(axis=axis),1);self.assertTrue((a[~truth]==0).all())
        self.assertAlmostEqual(sum(r['evidence']),1)
    def test_zero_alpha_is_truth_preserving_limit(self):
        r=m.infer([[1,1],[1,0]],alpha=0);np.testing.assert_allclose(r['speaker'],[[.5,1],[.5,0]])
    def test_strong_speaker_changes_implicature(self):self.assertAlmostEqual(m.demo()['strong']['listener'][0][1],33/35)
    def test_cost_can_reverse_the_preference(self):
        d=m.demo();self.assertGreater(d['base']['listener'][0][1],.5);self.assertLess(d['costly_square']['listener'][0][1],.5)
        self.assertAlmostEqual(m.infer(d['meaning'],costs=[0,np.log(2),0,0])['listener'][0][1],.5)
    def test_common_cost_shift_cancels(self):
        d=m.demo();a=m.infer(d['meaning'],costs=[1,2,3,4]);b=m.infer(d['meaning'],costs=[2,3,4,5]);np.testing.assert_allclose(a['speaker'],b['speaker'])
    def test_prior_and_alternatives_matter(self):
        d=m.demo();np.testing.assert_allclose(d['only_red']['listener'],[[.5,.5]]);self.assertGreater(d['biased']['listener'][0][0],.5)
    def test_empty_meaning_reports_impossible(self):
        d=m.infer([[1,1],[0,0]]);self.assertEqual(d['status'][1],'impossible_utterance');self.assertEqual(d['listener'][1],[0,0])
    def test_extreme_admitted_parameters_remain_finite(self):
        d=m.infer([[1,1],[1,0]],prior=[1e-9,1-1e-9],costs=[20,0],alpha=10)
        self.assertTrue(np.isfinite(d['listener']).all());self.assertTrue(all(x=='ok' for x in d['status']))
    def test_invalid_inputs(self):
        cases=[dict(meaning=[[1,0]]),dict(meaning=[[2]]),dict(meaning=[1,1]),dict(meaning=[[1]],prior=[0]),dict(meaning=[[1]],prior=[.5]),dict(meaning=[[1]],costs=[-1]),dict(meaning=[[1]],costs=[21]),dict(meaning=[[1]],alpha=True),dict(meaning=[[1]],alpha=11),dict(meaning=[[1]],alpha=float('nan'))]
        for case in cases:
            with self.assertRaises(ValueError):m.infer(**case)


if __name__=='__main__':unittest.main()
