"""Independent neural retrieval computations and shared SVG geometry checks."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('neural_retrieval_figures',R/'scripts/render-neural-retrieval-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class NeuralRetrievalFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_recall_distinction(self):
  d=self.data['dense-retrieval'];self.assertEqual(d['bars']['agreement']['values'],[.5,1.,1.]);self.assertEqual(d['bars']['relevance']['values'],[.5,.75,.75])
 def test_gradient_direction(self):
  d=self.data['bi-encoders'];np.testing.assert_allclose(d['bars']['gradient']['values'],[1/3,-1/6]);self.assertLess(d['numbers']['cache_error'],1e-12)
 def test_sparse_tradeoff(self):
  d=self.data['sparse-neural-retrieval'];self.assertEqual(d['bars']['products']['values'],[60,52,30]);self.assertLess(d['bars']['loss']['values'][0],d['bars']['loss']['values'][2]);self.assertEqual(d['numbers'],dict(proxy_a=4.,proxy_b=2.))
 def test_shared_error(self):
  d=self.data['hybrid-search'];self.assertEqual(d['bars']['precision']['values'],[.5,.5,.75]);self.assertEqual(d['bars']['ceiling']['values'],[1.,.75]);self.assertEqual(d['numbers']['pool_size'],5)
 def test_candidate_ceiling(self):
  d=self.data['cross-encoder-reranking'];np.testing.assert_allclose(d['bars']['accuracy']['values'],[4/6,1.,1.]);self.assertEqual(d['bars']['cost']['values'],[6,12,36]);self.assertLess(d['numbers']['final_loss'],.01)
if __name__=='__main__':unittest.main(verbosity=2)
