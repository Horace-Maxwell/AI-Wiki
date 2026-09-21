"""Independent reliability values plus inherited SVG coordinate/accessibility checks."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('reliability_figures',R/'scripts/render-reliability-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class ReliabilityFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_factuality_signal(self):
  d=self.data['llm-hallucinations'];np.testing.assert_allclose(d['bars']['claims']['values'],[0,0,2/3,5/6,1]);self.assertAlmostEqual(d['numbers']['precision'],1/3)
 def test_calibration_transfer(self):
  d=self.data['llm-calibration'];v=d['bars']['nll']['values'];self.assertLess(v[1],v[0]);self.assertGreater(v[2],v[1]);self.assertAlmostEqual(d['numbers']['shift_ece'],.22919556849849498)
 def test_distillation_tradeoff(self):
  d=self.data['llm-distillation'];self.assertEqual(d['numbers']['forward_mismatch'],.5);self.assertLess(d['numbers']['reverse_mismatch'],.05)
 def test_merging_loss(self):
  d=self.data['model-merging'];self.assertAlmostEqual(d['numbers']['naive_mse'],5/3);a,b=d['bars']['loss']['values'];self.assertLess(a,b)
 def test_reasoning_slices(self):
  d=self.data['reasoning-evaluation'];self.assertEqual(d['bars']['accuracy']['values'],[1,.75,.75]);self.assertEqual(d['bars']['robust']['values'],[1,0,0])
 def test_information_bound(self):
  d=self.data['llm-limitations'];self.assertEqual(d['bars']['information']['values'],[.5,.5,1]);np.testing.assert_allclose(d['bars']['shift']['values'],[.9,.5,0])
if __name__=='__main__':unittest.main(verbosity=2)
