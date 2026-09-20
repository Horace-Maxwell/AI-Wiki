"""Independent semantics and geometry for the six context/attention figures."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks,NS
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('context_figures',ROOT/'scripts/render-context-attention-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class ContextAttentionFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_budget_and_direct_mask(self):
  d=self.data['context-windows'];self.assertEqual(d['bars']['budget']['values'],[8,7,6]);self.assertEqual(d['numbers']['original_evidence'],0);self.assertEqual(d['numbers']['ranked_evidence'],1)
  a=np.array(d['grids']['visible']['values']);np.testing.assert_array_equal(a.sum(axis=1),[1,2,3,3,3,3]);self.assertEqual(a.sum(),15)
 def test_position_audit_not_model_curve(self):
  d=self.data['long-context'];p=d['plots']['accuracy'];np.testing.assert_allclose(p['series'][1]['values'],[1,.5,1/3]);self.assertEqual(p['series'][0]['values'],[1,1,1]);self.assertEqual(p['series'][2]['values'],[1,1,1])
  self.assertEqual(d['grids']['positions']['values'],[[1,1,0,0,0,0,1,1]]);self.assertEqual(d['numbers']['longest_tested'],4)
 def test_kv_counts_and_eviction(self):
  d=self.data['kv-cache'];self.assertEqual(d['bars']['bytes']['values'],[2048,512,64]);self.assertEqual(d['bars']['work']['values'],[42,12]);self.assertLess(d['numbers']['full_cache_error'],1e-13)
  self.assertTrue(all(v>.1 for v in d['bars']['error']['values']))
 def test_mqa_normalization_and_memory(self):
  d=self.data['multiquery-attention'];a=np.array(d['grids']['weights']['values']);np.testing.assert_allclose(a.sum(axis=1),1);self.assertGreater(np.max(abs(a[0]-a[1])),.1)
  self.assertEqual(d['bars']['storage']['values'],[20,80]);self.assertEqual(d['numbers']['query_heads'],4);self.assertEqual(d['numbers']['kv_heads'],1);self.assertEqual(d['numbers']['dense_scores'],100)
 def test_gqa_conversion_and_mapping(self):
  d=self.data['grouped-query-attention'];self.assertEqual(d['bars']['storage']['values'],[20,40,80]);self.assertEqual(d['grids']['groups']['values'],[[1,0],[1,0],[0,1],[0,1]])
  self.assertGreater(d['bars']['error']['values'][0],.4);self.assertGreater(d['bars']['error']['values'][1],.3);self.assertEqual(d['bars']['error']['values'][2],0);self.assertEqual(d['numbers']['uptraining_steps'],0)
 def test_flash_scale_and_hand_example(self):
  d=self.data['flash-attention'];self.assertEqual(d['bars']['scores']['values'],[1,2,3,7,49]);self.assertAlmostEqual(d['numbers']['exact_hand_answer'],39/7);self.assertEqual(d['numbers']['final_hand_normalizer'],1.75)
  np.testing.assert_allclose(d['plots']['error']['series'][0]['values'],np.array([v['error'] for v in d['result']['results']])*1e16);self.assertLess(d['numbers']['max_error'],1e-13)
 def test_matrix_cells_and_labels(self):
  for (topic,lang,mobile),svg in self.trees.items():
   expected={(k,i,j) for k,g in self.data[topic]['grids'].items() for i,row in enumerate(g['values']) for j in range(len(row))};seen=set()
   for node in svg.findall('.//s:rect[@data-matrix]',NS):
    a=node.attrib;k=a['data-matrix'];i,j=int(a['data-row']),int(a['data-column']);seen.add((k,i,j));record=self.data[topic]['grids'][k];value=record['values'][i][j];cw=((360 if mobile else 640)-90)/len(record['columns']);top=float(a['data-top'])
    self.assertEqual(float(a['data-value']),value);self.assertAlmostEqual(float(a['x']),64+j*cw,places=7);self.assertAlmostEqual(float(a['y']),top+i*40,places=7);self.assertAlmostEqual(float(a['width']),cw,places=7);self.assertEqual(float(a['height']),40)
    self.assertEqual(a['fill'],'#ffffff' if value==0 else f.BLUE);self.assertAlmostEqual(float(a['fill-opacity']),1 if value==0 else value,places=11)
    label=svg.find(f'.//s:text[@data-matrix-label="{k}:{i}:{j}"]',NS);self.assertIsNotNone(label);self.assertEqual(label.text,f'{value:.3g}')
   self.assertEqual(seen,expected)
if __name__=='__main__':unittest.main(verbosity=2)
