"""Independent vector-index values and shared SVG geometry checks."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('vector_index_figures',R/'scripts/render-vector-index-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class VectorIndexFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_matching_and_mask(self):
  d=self.data['late-interaction'];np.testing.assert_allclose(d['bars']['maxsim']['values'],[2,np.sqrt(2),1]);self.assertEqual(d['numbers'],dict(masked=-1.,unsafe=0.))
 def test_ann_budget(self):
  d=self.data['ann-search'];np.testing.assert_allclose(d['plots']['recall']['series'][0]['values'],[.825,.95,1,1]);self.assertEqual(d['plots']['work']['series'][0]['values'][-1],168);self.assertEqual(d['numbers'],dict(filtered_before=5,filtered_after=0))
 def test_hnsw_layers_and_work(self):
  d=self.data['hnsw'];np.testing.assert_allclose(d['plots']['recall']['series'][0]['values'],[.94,.99,1,1]);self.assertEqual(d['plots']['work']['series'][0]['values'][-1],134.7);self.assertEqual(d['numbers'],dict(layers=4,build=21083))
 def test_pq_storage_and_recall(self):
  d=self.data['product-quantization'];self.assertEqual(d['bars']['memory']['values'],[8192,640,768,1024,1536]);np.testing.assert_allclose(d['plots']['recall']['series'][0]['values'],[.2,.36,.56,.77]);self.assertEqual(d['numbers']['codebook'],512)
if __name__=='__main__':unittest.main(verbosity=2)
