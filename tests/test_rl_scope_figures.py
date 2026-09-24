"""Independent temporal abstraction/constraint/evaluation figure calculations and geometry."""
from pathlib import Path
import importlib.util,unittest
from computed_figure_checks import ComputedFigureChecks,NS
R=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('rl_scope_figures',R/'scripts/render-rl-scope-examples.py');f=importlib.util.module_from_spec(s);s.loader.exec_module(f)
class RLScopeFigures(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_hierarchy_actual_time_and_values(self):
  d=self.data['hierarchical-rl'];v=d['grids']['value']['values'];times=d['grids']['time']['values']
  self.assertAlmostEqual(v[0][0],-.2+(4/3)*(.72/.82)**6)
  self.assertAlmostEqual(v[0][0],v[1][0]);self.assertLess(v[2][0],v[0][0])
  for row,expected in zip(times,[(7.5,7.5),(7.5,2),(15,1)]):
   for x,y in zip(row,expected):self.assertAlmostEqual(x,y)
 def test_hierarchy_duration_and_all_budgets(self):
  d=self.data['hierarchical-rl'];n=d['numbers'];self.assertEqual(len(d['result']['runs']),24)
  self.assertEqual((n['real_steps'],n['option_runs']),(875,576))
  self.assertAlmostEqual(n['duration'],3.75);self.assertAlmostEqual(n['expected_discount'],(.72/.82)**3)
  self.assertGreater(n['expected_discount'],n['mean_duration_discount'])
  for i,row in enumerate(d['grids']['predictions']['values']):
   for x,budget in zip(row,(8,32,128)):
    actual=next(r for r in d['result']['runs'] if r['seed']==i and r['samples_per_option_start']==budget)
    self.assertEqual(x,actual['learned']['predicted'])
 def test_safe_budget_incident_and_retained_violations(self):
  d=self.data['safe-rl'];n=d['numbers'];self.assertEqual(n['budget'],.5);self.assertEqual(n['optimal_reward'],3.5)
  self.assertAlmostEqual(n['incident'],.5*.1);self.assertEqual(n['queries'],192);self.assertEqual(n['violating_iterates'],126)
  self.assertEqual([i for i,row in enumerate(d['grids']['evaluation']['values']) if row[2]>0],[2,3,4,5,6])
  self.assertAlmostEqual(d['grids']['dual']['values'][1][1],.65)
 def test_evaluation_reversal_intervals_and_units(self):
  d=self.data['rl-evaluation'];g=d['grids'];a,b=g['metrics']['values']
  self.assertGreater(b[0],a[0]);self.assertGreater(a[1],b[1]);self.assertLess(a[3],b[3])
  self.assertLess(g['intervals']['values'][0][1],0);self.assertGreater(g['intervals']['values'][0][2],0)
  proper,naive=g['units']['values'];self.assertGreater(proper[1]-proper[0],naive[1]-naive[0])
  for column in range(2):self.assertEqual([row[column] for row in g['profiles']['values']],sorted([row[column] for row in g['profiles']['values']],reverse=True))
  self.assertEqual(d['numbers'],dict(training_runs=4,episodes=10,bootstrap=1000))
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
