"""Independent world-model figure numbers, budgets and geometry."""
from pathlib import Path
import importlib.util,unittest
from computed_figure_checks import ComputedFigureChecks,NS
R=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('world_figures',R/'scripts/render-world-models-examples.py');f=importlib.util.module_from_spec(s);s.loader.exec_module(f)
class WorldModelsFigures(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_aliasing_independent_future(self):
  self.assertEqual(self.data['world-models']['grids']['aliasing']['values'],[[-.5,0.,.4],[.5,0.,-.4]])
 def test_all_seed_values_and_exact_budgets(self):
  d=self.data['world-models'];rows=d['result']['runs'];self.assertEqual(len(rows),8)
  for i,r in enumerate(rows):
   a,b=r['variants'];self.assertEqual(d['grids']['returns']['values'][i],[a['evaluation_real_mean'],b['evaluation_real_mean'],a['zero_action_real_mean']])
   self.assertLess(b['transfer_mae'],1e-9)
  self.assertEqual(d['numbers'],dict(training_queries=256,heldout_queries=128,model_steps=184640,eval_model_steps=640,eval_real_steps=1280))
  self.assertAlmostEqual(d['grids']['transfer']['values'][0][0],-5.481058678784623)
  self.assertAlmostEqual(d['grids']['transfer']['values'][0][1],-3.584740525251131)
  for i,v in enumerate(rows[0]['variants']):
   self.assertEqual(d['grids']['errors']['values'][i],[v['heldout'][k] for k in ('reconstruction_rmse','next_observation_rmse','reward_rmse')])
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
