"""Independent advanced-recommendation numbers plus shared figure geometry."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('advanced_rec_figures',R/'scripts/render-recommendation-advanced-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class AdvancedRecommendationFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_two_towers_and_separate_expectation(self):
  d=self.data['two-tower-models'];self.assertEqual(d['bars']['sampling']['values'],[1.3,7,7]);self.assertLess(d['bars']['training']['values'][1],.21);self.assertEqual(d['numbers'],dict(stale_id=0,fresh_id=1))
 def test_sequential_order(self):
  d=self.data['sequential-recommendation'];self.assertEqual(d['bars']['hit']['values'],[0,.5,1]);self.assertTrue(np.all(np.diff(d['bars']['nll']['values'])<0));self.assertEqual(d['numbers'],dict(transitions=66,sessions=30))
 def test_loss_shift(self):
  d=self.data['ranking-objectives'];self.assertEqual(d['bars']['ndcg']['values'][1:],[1,1]);self.assertAlmostEqual(d['bars']['shift']['values'][0],.515);self.assertAlmostEqual(d['numbers']['pair_before'],d['numbers']['pair_after'])
 def test_cold_groups_and_missing_attributes(self):
  d=self.data['cold-start'];self.assertEqual((d['numbers']['training'],d['numbers']['testing']),(27,37));self.assertTrue(np.all(np.array(d['bars']['metadata']['values'])<np.array(d['bars']['identity']['values'])));self.assertGreater(d['numbers']['missing'],.3)
 def test_diversity_tradeoff(self):
  d=self.data['recommendation-diversity'];self.assertTrue(np.all(np.diff(d['bars']['relevance']['values'])<0));self.assertTrue(np.all(np.diff(d['bars']['diversity']['values'])>0));self.assertEqual(d['numbers'],dict(coverage_middle=.75,coverage_low=.75))
if __name__=='__main__':unittest.main(verbosity=2)
