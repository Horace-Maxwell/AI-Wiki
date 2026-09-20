"""Independent budget, weighting and deduplication semantics plus SVG geometry."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks,NS
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('training_figures',ROOT/'scripts/render-training-data-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class TrainingDataFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_budget_constraints_and_cost_conservation(self):
  d=self.data['compute-optimal-training'];r=d['result'];curve=d['plots']['budget'];n=2**np.array(curve['x'])
  np.testing.assert_allclose(curve['series'][0]['values'],1+4/n**.5+9/(10000/n)**.5)
  np.testing.assert_allclose(d['bars']['models']['values'],[400/9,20,100,20]);self.assertAlmostEqual(sum(d['bars']['lifetime']['values']),60000)
  self.assertEqual(d['numbers']['unused'],48000);self.assertLess(d['numbers']['lifetime_n'],d['numbers']['optimal_n'])
 def test_clipping_changes_domain_order_not_capacity(self):
  d=self.data['data-mixtures'];mean=d['bars']['mean'];clipped=d['bars']['clipped']
  self.assertEqual(mean['domain'],clipped['domain']);self.assertGreater(mean['values'][0],mean['values'][1]);self.assertLess(clipped['values'][0],clipped['values'][1])
  n=d['numbers'];self.assertLess(n['excess_domain1'],n['raw_domain1']);self.assertGreater(n['excess_domain2'],n['raw_domain2'])
  self.assertAlmostEqual(d['plots']['prediction']['series'][2]['values'][0],.7)
 def test_dedup_chain_and_candidate_probability(self):
  d=self.data['data-deduplication'];a=np.array(d['grids']['similarity']['values'])
  np.testing.assert_allclose(a,[[1,.75,.5],[.75,1,.75],[.5,.75,1]])
  self.assertEqual(d['bars']['groups']['values'],[5,4,2]);self.assertEqual(d['numbers']['survivor_similarity'],.5)
  self.assertEqual(d['numbers']['proposed'],11);self.assertEqual(d['numbers']['verified'],11);self.assertEqual(d['numbers']['missed'],0)
  x=np.array(d['plots']['candidates']['x']);np.testing.assert_allclose(d['plots']['candidates']['series'][0]['values'],1-(1-x**6)**20)
 def test_matrix_cells_and_labels(self):
  for (topic,lang,mobile),svg in self.trees.items():
   expected={(k,i,j) for k,g in self.data[topic]['grids'].items() for i,row in enumerate(g['values']) for j in range(len(row))};seen=set()
   for node in svg.findall('.//s:rect[@data-matrix]',NS):
    a=node.attrib;k=a['data-matrix'];i,j=int(a['data-row']),int(a['data-column']);seen.add((k,i,j));record=self.data[topic]['grids'][k];value=record['values'][i][j];cw=((360 if mobile else 640)-90)/len(record['columns']);top=float(a['data-top'])
    self.assertEqual(float(a['data-value']),value);self.assertAlmostEqual(float(a['x']),64+j*cw,places=7);self.assertAlmostEqual(float(a['y']),top+i*40,places=7);self.assertAlmostEqual(float(a['width']),cw,places=7);self.assertEqual(float(a['height']),40)
    self.assertEqual(a['fill'],f.BLUE);self.assertAlmostEqual(float(a['fill-opacity']),value,places=11)
    label=svg.find(f'.//s:text[@data-matrix-label="{k}:{i}:{j}"]',NS);self.assertIsNotNone(label);self.assertEqual(label.text,f'{value:.3g}')
   self.assertEqual(seen,expected)
if __name__=='__main__':unittest.main(verbosity=2)
