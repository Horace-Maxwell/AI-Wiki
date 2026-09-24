"""Independent values and SVG geometry for the four original 015c figures."""
from pathlib import Path
import importlib.util,math,unittest
from computed_figure_checks import ComputedFigureChecks,NS
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('control_figures',R/'scripts/render-continuous-control-examples.py')
f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)


class ContinuousControlFigures(ComputedFigureChecks,unittest.TestCase):
 renderer=f

 def test_optimal_q_and_gradient_counterexample(self):
  d=self.data['ddpg'];p=d['plots']['critic']
  for x,y in zip(p['x'],p['series'][1]['values']):self.assertAlmostEqual(y,1.9-(x-.4)**2)
  ripple=d['plots']['ripple']
  for x,y in zip(ripple['x'],ripple['series'][0]['values']):self.assertAlmostEqual(y,.01*math.sin(1000*x))
  self.assertEqual(d['numbers']['derivative_at_zero'],10)
  e=1e-7;self.assertAlmostEqual((.01*math.sin(1000*e)-.01*math.sin(-1000*e))/(2*e),10,places=6)
  self.assertAlmostEqual(d['numbers']['optimal_action'],.4)

 def test_noise_clips_and_persistent_clock(self):
  d=self.data['td3']
  for x,y in zip(d['bars']['clips']['values'],[.8,.2,1.15,1]):self.assertAlmostEqual(x,y)
  self.assertEqual(d['grids']['clock']['values'],[[1,0,0],[1,1,1]]*3)
  self.assertEqual(d['bars']['counts']['values'],[5800,2900])
  self.assertGreater(d['numbers']['biased_minimum'],d['numbers']['true_value'])

 def test_soft_values_and_policy_normalization(self):
  d=self.data['maximum-entropy-rl'];p=d['plots']['policy']
  for stay,go in zip(p['series'][0]['values'],p['series'][1]['values']):self.assertAlmostEqual(stay+go,1,places=11)
  self.assertGreater(p['series'][0]['values'][0],p['series'][0]['values'][-1])
  for result in d['result']:
   alpha=result['alpha'];v0,v1=result['value'];p0=result['policy'][0]
   q0,q1=.2+.9*v0,.9*v1
   self.assertAlmostEqual(p0[0]/p0[1],math.exp((q0-q1)/alpha),places=8)
   self.assertAlmostEqual(v1,.4+.9*v0+alpha*math.log(2),places=9)
  self.assertAlmostEqual(d['numbers']['zero_scores_value'],.5*math.log(2),places=12)
  self.assertLess(d['numbers']['max_residual'],9e-12)

 def test_squashed_density_independent_formula(self):
  d=self.data['sac'];p=d['plots']['density'];sd=math.exp(-.5)
  for a,correct,latent in zip(p['x'],*(s['values'] for s in p['series'])):
   u=math.atanh(a);raw=math.exp(-.5*((u-.6)/sd)**2)/(sd*math.sqrt(2*math.pi))
   self.assertAlmostEqual(latent,raw,places=9)
   self.assertAlmostEqual(correct,raw/(1-a*a),places=8)
  for x,y in zip(d['bars']['temperature']['values'],[-.06,0,.06]):self.assertAlmostEqual(x,y)
  self.assertLess(d['numbers']['seed_zero_entropy'],0)
  self.assertEqual(d['numbers']['fixed_alpha'],.1)

 def test_all_seeds_and_grid_cells(self):
  d=self.data['sac'];rows=d['grids']['seeds']['values']
  self.assertEqual(len(rows),8)
  for row,run in zip(rows,d['result']['runs']):
   self.assertEqual(row,[run[k] for k in ('deterministic_final','stochastic_reward','stochastic_soft_return')])
  for (topic,lang,mobile),svg in self.trees.items():
   seen=set()
   for cell in svg.findall('.//s:rect[@data-kg-cell]',NS):
    key,i,j=cell.attrib['data-kg-cell'].split(':');i,j=int(i),int(j);seen.add((key,i,j))
    expected=self.data[topic]['grids'][key]['values'][i][j]
    self.assertAlmostEqual(float(cell.attrib['data-value']),expected)
    labels=svg.findall(f'.//s:text[@data-kg-cell-label="{key}:{i}:{j}"]',NS)
    self.assertEqual(' '.join(n.text for n in labels),f'{expected:.3g}')
   self.assertEqual(seen,{(k,i,j) for k,r in self.data[topic]['grids'].items() for i,row in enumerate(r['values']) for j,_ in enumerate(row)})


if __name__=='__main__':unittest.main(verbosity=2)
