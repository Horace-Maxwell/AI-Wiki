"""Independent original 015e diagram calculations and geometry."""
from pathlib import Path
import importlib.util,math,unittest
from computed_figure_checks import ComputedFigureChecks,NS
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('tree_figures',R/'scripts/render-tree-planning-examples.py')
f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class TreePlanningFigures(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_uct_scores_and_all_search_cases(self):
  d=self.data['mcts'];rows=d['grids']['uct']['values']
  for row in rows:self.assertAlmostEqual(row[2],row[1]+math.sqrt(math.log(10)/row[0]))
  self.assertGreater(rows[1][2],rows[0][2]);self.assertGreater(rows[0][0],rows[1][0])
  self.assertEqual(d['numbers'],dict(simulate_action=2,final_action=1,chosen=1,optimal=2))
  self.assertEqual(d['grids']['errors']['values'],[[2,1,1],[1,1,0],[1,1,0],[1,1,0],[1,1,0],[2,0,0],[0,1,0],[4,1,0]])
  self.assertEqual(sum(row[0] for row in d['grids']['root']['values']),128)
  self.assertEqual(sum(len(r['cases']) for r in d['result']),288)
 def test_alphazero_targets_gradients_and_training(self):
  d=self.data['alphazero'];self.assertEqual(d['grids']['targets']['values'],[[.5,.5],[.75,.25],[.9,.1]])
  self.assertEqual(d['numbers']['first_logit_gradient'],-.25)
  for row,r in zip(d['grids']['errors']['values'],d['result']['runs']):
   self.assertEqual(row,[len(r[t][k]) for t,k in [('before','raw_wrong'),('before','search_wrong'),('after','raw_wrong'),('after','search_wrong')]])
   self.assertEqual(row[2:],[0,0])
  self.assertEqual([d['numbers'][k] for k in ('games','gradient_steps','min_real_moves','max_real_moves')],[240,480,1003,1085])
 def test_muzero_model_ranking_and_budgets(self):
  d=self.data['muzero'];rows=d['grids']['ranking']['values']
  for row,true in zip(rows,[.9,-.9,-.8,.82]):self.assertAlmostEqual(row[0],true)
  self.assertGreater(rows[0][0],rows[3][0]);self.assertLess(rows[0][1],rows[3][1])
  self.assertAlmostEqual(rows[0][1],.7458930065213462);self.assertAlmostEqual(rows[3][1],.8870803499622296)
  self.assertEqual(d['bars']['root_counts']['values'],[1,15])
  self.assertEqual(d['numbers'],dict(real_moves=264,simulations=3200,gradient_steps=1056,best_real_return=.9))
  for i,(before,after) in enumerate(d['grids']['returns']['values']):self.assertAlmostEqual(after,.82 if i==1 else .9)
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
