"""Independent recommendation values plus shared rendered geometry checks."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('recommendation_figures',R/'scripts/render-recommendation-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class RecommendationFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_candidate_ceiling(self):
  d=self.data['recommendation-systems'];self.assertEqual(d['bars']['candidate']['values'],[1,0,1]);self.assertEqual(d['bars']['ranked']['values'],[0,0,1]);self.assertEqual(d['numbers'],dict(past=2,leaky=14))
 def test_shared_raters(self):
  d=self.data['collaborative-filtering'];np.testing.assert_allclose(d['bars']['shrunk']['values'],np.array(d['bars']['raw']['values'])*2/3);self.assertAlmostEqual(d['numbers']['prediction'],4.595238021463788);self.assertAlmostEqual(d['numbers']['fallback'],10/3)
 def test_factorization_holdout(self):
  d=self.data['matrix-factorization-recsys'];self.assertEqual(d['numbers'],dict(train=164,test=88));a,b,c=d['bars']['rmse']['values'];self.assertGreater(b,a);self.assertLess(c,a);self.assertLess(c,.12)
 def test_preference_not_count(self):
  d=self.data['implicit-feedback'];self.assertEqual(d['bars']['preference']['values'],[0,1,1]);self.assertEqual(d['bars']['confidence']['values'],[1,5,21]);self.assertEqual(d['numbers']['low'],.5);self.assertAlmostEqual(d['numbers']['high'],5/6)
 def test_indistinguishable_features(self):
  d=self.data['content-based-recommendation'];a,b,c=d['bars']['scores']['values'];self.assertEqual(a,b);self.assertLess(c,-1);self.assertAlmostEqual(d['numbers']['intercept'],-.33673394572413246)
 def test_fm_training(self):
  d=self.data['factorization-machines'];self.assertEqual(d['numbers'],dict(train=32,test=8));a,b=d['bars']['rmse']['values'];self.assertLess(b,a);self.assertLess(d['bars']['loss']['values'][1],.005)
if __name__=='__main__':unittest.main(verbosity=2)
