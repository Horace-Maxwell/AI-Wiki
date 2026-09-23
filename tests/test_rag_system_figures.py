"""Independent RAG teaching values and shared geometry checks."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('rag_system_figures',R/'scripts/render-rag-systems-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class RAGSystemFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_store_lifecycle(self):
  d=self.data['vector-databases'];self.assertEqual(d['bars']['rows']['values'],[2,2,1,2]);self.assertEqual(d['bars']['distance']['values'],[.25,1])
 def test_chunk_budget(self):
  d=self.data['chunking'];self.assertEqual(d['bars']['full']['values'],[0,1,1]);self.assertEqual(d['bars']['budget']['values'],[0,.5,1]);self.assertEqual(d['numbers'],dict(original=16,overlap=60))
 def test_expansion_drift(self):
  d=self.data['query-expansion'];self.assertEqual(d['bars']['recall']['values'],[.5,1,0]);np.testing.assert_allclose(d['bars']['scores']['values'],[5,3,2,0]/np.sqrt(28))
 def test_rag_marginalization(self):
  d=self.data['rag'];np.testing.assert_allclose(d['bars']['token']['values'],[.25]*4);self.assertLess(d['bars']['sequence']['values'][1],.005);self.assertLess(d['numbers']['trained'],.12)
 def test_evaluation_dimensions(self):
  d=self.data['rag-evaluation'];self.assertEqual(d['bars']['faithful']['values'],[1,1,0,.5]);self.assertEqual(d['bars']['correct']['values'],[1,0,1,.5]);self.assertAlmostEqual(d['numbers']['low'],.4901568,places=6)
 def test_graph_bridge(self):
  d=self.data['graph-rag'];self.assertEqual(d['bars']['sources']['values'],[3,3,1]);self.assertEqual(d['numbers']['partitions'],203);self.assertAlmostEqual(d['numbers']['modularity'],17/38)
 def test_feedback_weights(self):
  d=self.data['retrieval-feedback'];self.assertEqual(d['bars']['explicit']['values'],[1.5,.75,0]);self.assertEqual(d['bars']['wrong']['values'],[3,0,2]);self.assertLess(d['numbers']['background_after'],.005)
if __name__=='__main__':unittest.main(verbosity=2)
