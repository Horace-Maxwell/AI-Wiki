"""Independent probability, mass, entropy and beam semantics plus SVG geometry."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('decoding_figures',ROOT/'scripts/render-decoding-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class DecodingFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_repaired_mass_and_separate_cost_model(self):
  d=self.data['speculative-decoding'];np.testing.assert_allclose(d['bars']['accepted']['values'],[.2,.3,.2]);np.testing.assert_allclose(d['bars']['repaired']['values'],[.5,.3,.2])
  x=np.array(d['plots']['gain']['x']);y=d['plots']['gain']['series'][0]['values'];np.testing.assert_allclose(y,[(1-.7**(g+1))/(.3*(1+.1*g)) for g in x]);self.assertEqual(x[np.argmax(y)],4)
  self.assertAlmostEqual(d['numbers']['mean_iterations'],2.112)
 def test_temperature_probabilities_entropy_and_ties(self):
  d=self.data['sampling-temperature'];p=d['plots']['probabilities'];actual=np.array([s['values'] for s in p['series']]).T
  expected=np.array([np.array([6,3,1],dtype=float)**(1/t) for t in p['x']]);expected/=expected.sum(axis=1,keepdims=True);np.testing.assert_allclose(actual,expected)
  entropy=d['plots']['entropy']['series'][0]['values'];np.testing.assert_allclose(entropy,-(expected*np.log(expected)).sum(axis=1));self.assertTrue(np.all(np.diff(entropy)>0))
  self.assertLess(d['numbers']['correct_at_half'],d['numbers']['correct_at_one']);np.testing.assert_allclose(d['bars']['ties']['values'],[.5,.5,0])
 def test_truncation_counts_boundary_and_order(self):
  d=self.data['top-k-top-p'];self.assertEqual(d['bars']['counts']['values'],[2,4,2,1]);np.testing.assert_allclose(d['bars']['temperature_first']['values'],[1,0,0]);np.testing.assert_allclose(d['bars']['nucleus_first']['values'],[25/34,9/34,0])
  self.assertAlmostEqual(d['numbers']['crossing_first'],12/17);self.assertAlmostEqual(d['numbers']['crossing_second'],5/17);self.assertEqual(d['numbers']['tie_second'],1)
 def test_valid_mass_search_failure_and_conditioning(self):
  d=self.data['decoding-constraints'];np.testing.assert_allclose(d['bars']['sequences']['values'],[.224,.072,.028,.028,.014,.004]);self.assertAlmostEqual(sum(d['bars']['sequences']['values']),.37)
  np.testing.assert_allclose(d['bars']['local']['values'],[.35,.05,.6]);np.testing.assert_allclose(d['bars']['conditional']['values'],np.array([.294,.004,.072])/.37)
  self.assertLess(d['numbers']['global_beam'],d['numbers']['banked_beam']);self.assertAlmostEqual(d['numbers']['banked_beam'],.224)
if __name__=='__main__':unittest.main(verbosity=2)
