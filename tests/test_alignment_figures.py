"""Independent preference-figure semantics plus shared numeric SVG geometry."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('alignment_figures',R/'scripts/render-alignment-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class AlignmentFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_rlhf_optimum_and_residual(self):
  d=self.data['rlhf'];np.testing.assert_allclose(d['bars']['policy']['values'],np.array([96,12,1])/109,atol=3e-8);self.assertGreater(d['numbers']['beta05_error'],.0005);self.assertLess(d['numbers']['beta1_error'],3e-8)
  values=d['plots']['objective']['series'][0]['values'];self.assertTrue(np.all(np.diff(values)>=-1e-14));self.assertGreater(values[-1],1.)
 def test_proxy_and_separate_utility(self):
  d=self.data['reward-modeling'];self.assertTrue(np.all(np.diff(d['bars']['proxy']['values'])>0));self.assertLess(d['bars']['utility']['values'][-1],-.98);self.assertLess(d['numbers']['unseen_low'],.004);self.assertGreater(d['numbers']['unseen_high'],.9);self.assertAlmostEqual(d['numbers']['cycle_loss'],np.log(2))
 def test_dpo_unobserved_normalization(self):
  d=self.data['dpo'];self.assertEqual(d['numbers']['logit_change'],0);self.assertLess(d['numbers']['oracle_error'],1e-12);v=d['bars']['unseen']['values'];self.assertEqual(v[0],.2);self.assertAlmostEqual(v[1],.05936449,places=8)
 def test_rule_revision_and_mixture(self):
  d=self.data['constitutional-ai'];self.assertEqual(d['bars']['revisions']['values'],[0,0,12,0]);self.assertAlmostEqual(d['bars']['policy']['values'][0],13/16);self.assertGreater(d['numbers']['mixture_difference'],.06);self.assertGreater(d['numbers']['brevity_wrong'],.88)
 def test_order_symmetry_not_style_repair(self):
  d=self.data['rlai-feedback'];v=d['bars']['after']['values'];self.assertAlmostEqual(v[0]+v[1],1);self.assertEqual(v[2],.5);self.assertEqual(d['numbers']['agreements'],1);self.assertEqual(d['numbers']['comparisons'],3);self.assertEqual(d['numbers']['direct_A'],d['numbers']['direct_C'])
if __name__=='__main__':unittest.main(verbosity=2)
