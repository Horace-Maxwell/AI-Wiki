"""Independent imitation/inverse-reward figure calculations and geometry."""
from pathlib import Path
import importlib.util,unittest
from computed_figure_checks import ComputedFigureChecks,NS
R=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('imitation_figures',R/'scripts/render-imitation-examples.py');f=importlib.util.module_from_spec(s);s.loader.exec_module(f)
class ImitationFigures(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_imitation_costs_and_accounting(self):
  d=self.data['imitation-learning'];self.assertEqual(len(d['result']['runs']),8)
  for seed,row in enumerate(d['grids']['costs']['values']):
   self.assertAlmostEqual(row[1],1.68 if seed in (0,3) else 1.6)
   self.assertAlmostEqual(row[3],16*.1)
  self.assertAlmostEqual(d['grids']['costs']['values'][0][0],6.0562949953421334)
  self.assertEqual(d['numbers'],dict(labels_per_arm=416,shared_labels=32,unique_queries=800,fitting_rows=1568))
 def test_training_and_own_distribution_errors(self):
  d=self.data['imitation-learning'];g=d['grids']['errors']['values']
  self.assertEqual(g[0][0],0);self.assertEqual(g[1][0],0)
  for i,cost in enumerate([6.0562949953421334,1.68]):self.assertAlmostEqual(1.6+.8*16*g[i][1],cost)
  self.assertEqual(len(d['grids']['rounds']['values']),6)
 def test_irl_constant_probabilities_and_transfer_failures(self):
  import math
  d=self.data['inverse-rl'];self.assertEqual(d['grids']['features']['values'],[[0,0,2],[0,1,2],[1,1,2],[2,0,2]])
  scores=[0,-.5,.2,1.4];z=sum(math.exp(x) for x in scores)
  for row,score in zip(d['grids']['probabilities']['values'],scores):self.assertAlmostEqual(row[0],math.exp(score)/z)
  for i,(weight_sum,regret) in enumerate(d['grids']['transfer']['values']):
   self.assertEqual(weight_sum<0,i in (1,5,7));self.assertAlmostEqual(regret,.2 if i in (1,5,7) else 0)
  self.assertEqual(d['numbers'],dict(demonstrations=128,heldout=512,gradient_steps=800,fixed_constant=0))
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
