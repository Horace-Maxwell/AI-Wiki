"""Original prompting figure values plus common SVG geometry checks."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('prompting_figures',R/'scripts/render-prompting-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class PromptingFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_context_support_and_query_variance(self):
  d=self.data['in-context-learning'];self.assertEqual(d['bars']['support']['values'],[15,5,5,1]);np.testing.assert_allclose(d['plots']['variance']['series'][0]['values'],[8,2,0,2,8],rtol=1e-14,atol=1e-14);self.assertEqual(d['numbers']['identified_mean'],5)
 def test_selection_bias_and_denominators(self):
  d=self.data['prompt-engineering'];rows={r['key']:r['values'] for r in d['plots']['selection']['series']};self.assertGreater(rows['exact_validation'][-1],.89);self.assertTrue(np.all(np.abs(np.array(rows['simulated_test'])-.5)<.01));np.testing.assert_allclose(d['bars']['metrics']['values'],[.75,2/3,.5])
 def test_order_and_label_scope(self):
  d=self.data['few-shot-prompting'];self.assertEqual(d['bars']['labels']['values'],[1,.5,0]);self.assertEqual(d['numbers']['orders'],24);self.assertEqual(d['numbers']['lowest_corrected'],.75);self.assertEqual(d['plots']['orders']['series'][0]['values'],[.5,.5,1])
 def test_four_distinct_validation_layers(self):
  d=self.data['structured-output'];self.assertEqual(d['bars']['layers']['values'],[11,6,5,2]);self.assertEqual(d['numbers']['retry_limit'],2);r=d['result']['results'];self.assertTrue(r['wrong_price']['arithmetic']);self.assertFalse(r['wrong_price']['evidence']);self.assertTrue(r['exact_decimal']['evidence'])
if __name__=='__main__':unittest.main(verbosity=2)
