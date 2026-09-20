"""Independent adaptation figure semantics plus real SVG geometry."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('finetuning_figures',ROOT/'scripts/render-finetuning-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class FinetuningFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_task_condition_and_template_boundary(self):
  d=self.data['instruction-tuning'];np.testing.assert_allclose(d['bars']['accuracy']['values'],[1,1,.75,.75,.75]);self.assertEqual(d['numbers']['training_rows'],8);self.assertEqual(d['numbers']['coefficients'],9)
  y=d['plots']['loss']['series'][0]['values'];self.assertAlmostEqual(y[0],np.log(2));self.assertLess(y[-1],.011)
 def test_sft_weighting_and_eos(self):
  d=self.data['supervised-finetuning'];np.testing.assert_allclose(d['bars']['token_weights']['values'],[1/3,2/3]);np.testing.assert_allclose(d['bars']['sequence_weights']['values'],[.5,.5]);np.testing.assert_allclose(d['bars']['eos']['values'],[.5,.6],atol=.002);self.assertEqual(d['numbers']['supervised'],6)
 def test_rank_error_and_parameter_budget(self):
  d=self.data['lora'];np.testing.assert_allclose(d['bars']['loss']['values'],[1.25/8,.25/8,0],atol=1e-15);self.assertEqual(d['bars']['parameters']['values'],[8,16,24]);self.assertEqual(d['numbers']['zero_both'],5.25/8)
  for s in d['plots']['training']['series']:self.assertAlmostEqual(s['values'][0],5.25/8)
 def test_codes_scales_precision_and_loss(self):
  d=self.data['qlora'];np.testing.assert_allclose(d['bars']['bits']['values'],[4+32/64,4+8/64+32/16384]);self.assertEqual(d['numbers']['packed_bytes'],18);self.assertEqual(d['numbers']['scales'],5)
  self.assertGreater(d['bars']['rmse']['values'][1],d['bars']['rmse']['values'][0]);self.assertAlmostEqual(d['numbers']['final_loss'],d['numbers']['oracle'],places=9)
 def test_nonlinearity_and_affine_baseline(self):
  d=self.data['adapters'];v=d['bars']['baseline']['values'];self.assertGreater(v[0],.005);self.assertLess(v[1],1e-6);self.assertLess(v[2],1e-6);self.assertGreater(d['numbers']['nonaffinity'],.1);self.assertEqual(d['numbers']['large_module'],99136)
 def test_frozen_prompt_gradient_and_kl(self):
  d=self.data['prompt-tuning'];self.assertEqual(d['bars']['parameters']['values'],[6,33]);self.assertGreater(d['numbers']['initial_gradient'],.001);y=d['plots']['kl']['series'][0]['values'];self.assertLess(y[-1],y[0]/50);self.assertTrue(np.all(np.diff(y)<0));self.assertTrue(d['result']['weights_unchanged'])
if __name__=='__main__':unittest.main(verbosity=2)
