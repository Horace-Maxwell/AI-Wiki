"""Independent classic retrieval figures plus common geometry/accessibility checks."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('classic_retrieval_figures',R/'scripts/render-classic-retrieval-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class ClassicRetrievalFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_need_specific_recall(self):
  d=self.data['information-retrieval'];self.assertEqual(d['bars']['repair']['values'],[.25,.75,1]);self.assertEqual(d['bars']['cycle']['values'],[1,0]);self.assertEqual(d['numbers']['ceiling'],.75)
 def test_posting_units(self):
  d=self.data['inverted-index'];self.assertEqual(d['bars']['counts']['values'],[4,6]);self.assertEqual(d['bars']['bytes']['values'],[16,4]);self.assertEqual(d['numbers']['phrase_starts'],2)
 def test_logic_and_cost(self):
  d=self.data['boolean-retrieval'];self.assertEqual(d['bars']['parentheses']['values'],[6,4]);self.assertEqual(d['bars']['plans']['values'],[4,8]);self.assertEqual(d['numbers']['result_count'],1)
 def test_bm25_curves(self):
  d=self.data['bm25'];rows={s['key']:s['values'] for s in d['plots']['saturation']['series']};self.assertEqual(rows['0'],[0]+[1]*20);self.assertLess(rows['1.2'][-1],2.2);self.assertEqual(d['numbers']['average'],4.25)
 def test_geometry_and_collision(self):
  d=self.data['vector-space-retrieval'];v=d['bars']['ranking']['values'];self.assertEqual(v[0],v[2]);self.assertEqual(v[3],0);rows={s['key']:s['values'] for s in d['plots']['geometry']['series']};np.testing.assert_allclose(rows['cosine'],np.repeat(1/np.sqrt(2),4));self.assertEqual(rows['dot'],[.5,1,2,4])
if __name__=='__main__':unittest.main(verbosity=2)
