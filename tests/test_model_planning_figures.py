"""Independent values, maze geometry and SVG bindings for original 015d diagrams."""
from pathlib import Path
import importlib.util,unittest
from computed_figure_checks import ComputedFigureChecks,NS
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('model_planning_figures',R/'scripts/render-model-planning-examples.py')
f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class ModelPlanningFigures(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_model_value_and_error(self):
  d=self.data['model-based-rl'];self.assertAlmostEqual(d['numbers']['optimal_start'],79/91)
  self.assertAlmostEqual(d['numbers']['true_survival_value'],10000/199)
  self.assertAlmostEqual(d['numbers']['model_survival_value'],100)
  self.assertEqual(d['grids']['wrong']['values'],[[4,8],[2,40],[0,400]])
  expected=[.18092900288405178,.06070318781711527,.004156338825771336]
  for x,y in zip(d['bars']['prediction_error']['values'],expected):self.assertAlmostEqual(x,y,places=12)
  p=d['plots']['survival']
  for t,y in zip(p['x'],p['series'][0]['values']):self.assertAlmostEqual(y,.99**t,places=12)
  self.assertEqual(p['series'][1]['values'],[1]*21)
 def test_planning_budgets_and_all_seeds(self):
  d=self.data['dyna'];self.assertEqual(d['bars']['computation']['values'],[0,15000,60000])
  self.assertEqual(d['grids']['seeds']['values'][5],[175,217,213])
  for i,n in enumerate((0,5,20)):
   rows=[r for r in d['result'] if r['planning_steps']==n];self.assertEqual(len(rows),8)
   for j,x in enumerate(d['plots']['completions']['series'][i]['values']):
    self.assertEqual(x,sum(r['snapshots'][j]['successes'] for r in rows)/8)
  self.assertEqual(d['numbers'],dict(real_actions=3000,route_length=10))
 def test_maze_route_geometry(self):
  data=self.data['dyna']['maze'];route=data['route'];walls=data['walls']
  self.assertEqual(len(route)-1,10);self.assertEqual(route[0],[0,0]);self.assertEqual(route[-1],[4,0])
  for a,b in zip(route,route[1:]):self.assertEqual(abs(a[0]-b[0])+abs(a[1]-b[1]),1)
  self.assertFalse(any(p in walls for p in route))
  for (topic,lang,mobile),svg in self.trees.items():
   if topic!='dyna':continue
   cells={tuple(map(int,e.attrib['data-maze-cell'].split(':'))):e for e in svg.findall('.//s:rect[@data-maze-cell]',NS)}
   self.assertEqual(len(cells),20)
   for key,e in cells.items():self.assertEqual(e.attrib['data-wall'],str(list(key) in walls).lower())
   node=svg.find('.//s:polyline[@data-maze-route]',NS)
   points=[tuple(map(float,p.split(','))) for p in node.attrib['points'].split()]
   self.assertEqual(len(points),len(route))
   for pair,point in zip(route,points):
    cell=cells[tuple(pair)].attrib
    self.assertAlmostEqual(point[0],float(cell['x'])+float(cell['width'])/2)
    self.assertAlmostEqual(point[1],float(cell['y'])+float(cell['height'])/2)
 def test_grid_numeric_labels(self):
  for (topic,lang,mobile),svg in self.trees.items():
   seen=set()
   for cell in svg.findall('.//s:rect[@data-kg-cell]',NS):
    key,i,j=cell.attrib['data-kg-cell'].split(':');i,j=int(i),int(j);seen.add((key,i,j))
    v=self.data[topic]['grids'][key]['values'][i][j]
    self.assertEqual(float(cell.attrib['data-value']),v)
    labels=svg.findall(f'.//s:text[@data-kg-cell-label="{key}:{i}:{j}"]',NS)
    self.assertEqual(' '.join(e.text for e in labels),f'{v:.3g}')
   self.assertEqual(seen,{(key,i,j) for key,g in self.data[topic]['grids'].items() for i,row in enumerate(g['values']) for j,_ in enumerate(row)})
if __name__=='__main__':unittest.main(verbosity=2)
