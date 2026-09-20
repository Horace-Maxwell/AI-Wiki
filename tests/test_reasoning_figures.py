"""Independent reasoning figure semantics and shared real SVG geometry."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('reasoning_figures',R/'scripts/render-reasoning-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class ReasoningFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_chain_joint_and_validity(self):
  d=self.data['chain-of-thought'];np.testing.assert_allclose(d['bars']['joint']['values'],[.33,.22,.045,.405]);np.testing.assert_allclose(d['bars']['validity']['values'],[.375,.33]);self.assertEqual(d['numbers']['modal_answer'],16)
 def test_plurality_correlation_and_simulation(self):
  d=self.data['self-consistency'];rows=d['plots']['vote']['series'];a,b=map(lambda r:np.array(r['values']),rows);np.testing.assert_allclose(b,.16+.6*a);self.assertEqual(d['numbers']['limit'],.76);self.assertLess(d['numbers']['wrong_mode'],.02);self.assertLess(abs(np.diff(d['bars']['simulation']['values'])[0]),.015)
 def test_search_budget_and_success(self):
  d=self.data['tree-of-thoughts'];self.assertEqual([r['success'] for r in d['result']['runs']],[False,False,False,True,True]);self.assertEqual(d['bars']['cost']['values'],[52,136,448,1078,1806]);self.assertEqual(d['numbers']['dfs_visited'],517)
 def test_costed_allocation_and_damage(self):
  d=self.data['test-time-compute'];np.testing.assert_allclose(d['bars']['allocation']['values'],[2.558625,2.683856,2.381404,2.338]);series={r['key']:r['values'] for r in d['plots']['revision']['series']};self.assertTrue(np.all(np.diff(series['damaging'])<0));self.assertTrue(np.all(np.diff(series['repairing'])>0));self.assertEqual(d['numbers']['budget'],12)
 def test_step_outcome_distinction(self):
  d=self.data['process-supervision'];out=d['bars']['outcome']['values'];self.assertEqual(out[0],out[1]);pro=d['bars']['process']['values'];self.assertGreater(pro[0],.65);self.assertLess(pro[1],.001);self.assertEqual(d['numbers']['retained'],108);self.assertEqual(d['numbers']['total'],144)
 def test_verifier_scope_changes_policy(self):
  d=self.data['verifiable-rewards'];self.assertEqual(d['bars']['accepted']['values'],[3,1]);p=d['bars']['valid']['values'];self.assertLess(p[0],.34);self.assertGreater(p[1],.97);self.assertGreater(d['numbers']['weak_error'],0);self.assertLess(d['numbers']['strict_error'],1e-5)
if __name__=='__main__':unittest.main(verbosity=2)
