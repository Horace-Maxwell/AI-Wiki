"""Independent offline learning/OPE figure calculations and geometry."""
from pathlib import Path
import importlib.util,unittest
from computed_figure_checks import ComputedFigureChecks,NS
R=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('offline_figures',R/'scripts/render-offline-evaluation-examples.py');f=importlib.util.module_from_spec(s);s.loader.exec_module(f)
class OfflineEvaluationFigures(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_offline_counts_and_all_coverage_returns(self):
  d=self.data['offline-rl'];self.assertEqual(len(d['result']['runs']),24)
  self.assertEqual(d['grids']['counts']['values'],[[46,18],[17,1]])
  for seed,row in enumerate(d['grids']['fqi']['values']):self.assertEqual(row,[-1.8,-1.8 if seed in (4,6) else .9,.9])
  for row,first in zip(d['grids']['methods']['values'],[-1.8,.225,.9]):
   for a,b in zip(row,[first,.9,.4,.9,.4]):self.assertAlmostEqual(a,b)
  self.assertAlmostEqual(d['grids']['values']['values'][2][0],.61342500592268)
  self.assertEqual(d['grids']['values']['values'][2][1],.4)
  self.assertEqual(d['numbers'],dict(real_transitions=82,gradient_steps=1920,target_entries=1968))
 def test_ope_probabilities_and_large_weight(self):
  d=self.data['off-policy-evaluation'];g=d['grids']['probabilities']['values']
  self.assertEqual(g,[[.7,.2,.3,.8],[.95,.3,.05,.7]])
  self.assertAlmostEqual(d['numbers']['max_weight'],(.8/.3)*(.7/.05))
  self.assertAlmostEqual(d['numbers']['true_value'],.2*.4+.8*(-.05+.9*(.3-1.4)))
  self.assertAlmostEqual(d['numbers']['clipped_is'],-.015689614661654125)
  self.assertEqual((d['numbers']['fitting_trajectories'],d['numbers']['evaluation_trajectories']),(256,64))
 def test_all_estimates_and_unobserved_rare_actions(self):
  d=self.data['off-policy-evaluation'];rows=d['result']['runs'];self.assertEqual(len(rows),8)
  for i,r in enumerate(rows):
   e=r['estimates'];self.assertEqual(d['grids']['estimates']['values'][i],[e[k] for k in ('is_value','pdis','dr')])
   count,ess=d['grids']['coverage']['values'][i]
   self.assertEqual(count,r['evaluation_counts'][1][1]);self.assertEqual(ess,e['effective_sample_size'])
   if i in (2,4,6):self.assertEqual(count,0);self.assertGreater(ess,48)
 def test_every_matrix_cell_and_label(self):
  for (topic,lang,mobile),svg in self.trees.items():
   seen=set()
   for cell in svg.findall('.//s:rect[@data-kg-cell]',NS):
    key,i,j=cell.attrib['data-kg-cell'].split(':');i,j=int(i),int(j);seen.add((key,i,j))
    r=self.data[topic]['grids'][key];value=r['values'][i][j]
    self.assertEqual(float(cell.attrib['data-value']),value)
    self.assertGreaterEqual(value,r['domain'][0]);self.assertLessEqual(value,r['domain'][1])
    labels=svg.findall(f'.//s:text[@data-kg-cell-label="{key}:{i}:{j}"]',NS)
    self.assertEqual(' '.join(n.text for n in labels),f'{value:.3g}')
   self.assertEqual(seen,{(key,i,j) for key,r in self.data[topic]['grids'].items() for i,row in enumerate(r['values']) for j,_ in enumerate(row)})
if __name__=='__main__':unittest.main(verbosity=2)
