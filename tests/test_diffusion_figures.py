"""Verify exact 012d MDX snapshots, plotted coordinates and synthesis counterexamples."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-diffusion-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class DiffusionFigureChecks(unittest.TestCase):
 production=False
 @classmethod
 def setUpClass(cls):
  cls.computed={t:f.compute(t,cls.production) for t in f.TOPICS}
  cls.data={t:json.loads((ROOT/f'public/examples/generative/{t}/data.json').read_text()) for t in f.TOPICS}
  cls.trees={(t,l,m):ET.parse(ROOT/f'public/examples/generative/{t}/{l}{"-mobile" if m else ""}.svg').getroot() for t in f.TOPICS for l in ('en','zh') for m in (False,True)}
 def test_exact_current_program_data_and_renderer(self):
  for t,d in self.data.items():self.assertTrue(f.audio.drawing.drawing.equivalent(self.computed[t],d))
  for (t,l,m),svg in self.trees.items():self.assertEqual((ROOT/f'public/examples/generative/{t}/{l}{"-mobile" if m else ""}.svg').read_text(),f.render(t,self.data[t],l=='zh',m))
 def test_accessible_svg_and_mode_has_no_fallback(self):
  for (t,l,m),svg in self.trees.items():
   self.assertEqual(svg.attrib['role'],'img');self.assertEqual(svg.attrib['aria-labelledby'],'title desc');self.assertEqual(float(svg.attrib['viewBox'].split()[2]),360 if m else 640)
   for tag in ('title','desc'):self.assertTrue(svg.find('s:'+tag,NS).text)
  from unittest.mock import patch
  with patch.object(Path,'read_text',side_effect=FileNotFoundError('requested input absent')):
   with self.assertRaises(FileNotFoundError):f.compute('ddpm',production=True)
 def test_signed_bars_geometry_and_labels(self):
  for (t,l,m),svg in self.trees.items():
   seen=set()
   for node in svg.findall('.//s:rect[@data-bar]',NS):
    a=node.attrib;k=a['data-bar'];i=int(a['data-index']);seen.add((k,i));r=self.data[t]['bars'][k];v=r['values'][i];lo,hi=r['domain'];left=float(a['data-left']);width=float(a['data-width']);zero=left-lo/(hi-lo)*width;end=left+(v-lo)/(hi-lo)*width
    self.assertEqual(float(a['data-value']),v);self.assertEqual(a['fill'],r['colors'][i]);self.assertAlmostEqual(float(a['x']),min(zero,end),places=7);self.assertAlmostEqual(float(a['width']),abs(end-zero),places=7)
    labels=svg.findall(f'.//s:text[@data-bar-label="{k}:{i}"]',NS);self.assertTrue(' '.join(n.text or '' for n in labels).endswith(f'{v:.6g}'))
   self.assertEqual(seen,{(k,i) for k,r in self.data[t]['bars'].items() for i in range(len(r['values']))})
 def test_signed_small_numbers_visible_without_fake_zero(self):
  for (t,l,m),svg in self.trees.items():
   nodes=svg.findall('.//s:text[@data-number]',NS);self.assertEqual({n.attrib['data-number'] for n in nodes},set(self.data[t]['numbers']))
   for k,v in self.data[t]['numbers'].items():
    s=' '.join(n.text or '' for n in nodes if n.attrib['data-number']==k);self.assertTrue(s.endswith(f'{v:.8g}'),(t,k,s))
 def test_every_curve_uses_real_coordinates_and_signed_range(self):
  for (t,l,m),svg in self.trees.items():
   d=self.data[t];lines=svg.findall('.//s:polyline[@data-plot]',NS);seen=set()
   for node in lines:
    a=node.attrib;k=a['data-plot'];record=d['plots'][k];line=next(s for s in record['series'] if s['key']==a['data-series']);seen.add((k,line['key']))
    points=np.array([[float(v) for v in p.split(',')] for p in a['points'].split()]);x,y,w,h=[float(a['data-'+n]) for n in ('x','y','width','height')];xmin,xmax,ymin,ymax=record['domain']
    expected=np.column_stack([x+(np.array(record['x'])-xmin)/(xmax-xmin)*w,y+h-(np.array(line['values'])-ymin)/(ymax-ymin)*h]);np.testing.assert_allclose(points,expected,rtol=0,atol=6e-9)
    self.assertEqual(node.attrib['stroke'],line['color']);self.assertTrue((points[:,0]>=x-1e-8).all() and (points[:,0]<=x+w+1e-8).all());self.assertTrue((points[:,1]>=y-1e-8).all() and (points[:,1]<=y+h+1e-8).all())
    circles=svg.findall(f'.//s:circle[@data-point="{k}:{line["key"]}"]',NS)
    self.assertEqual(len(circles),len(points) if len(points)<=65 else 0)
    for i,circle in enumerate(circles):np.testing.assert_allclose([float(circle.attrib['cx']),float(circle.attrib['cy'])],expected[i],rtol=0,atol=6e-9)
   self.assertEqual(seen,{(k,s['key']) for k,r in d['plots'].items() for s in r['series']})
 def test_ddpm_conditioning_variances_independent_formula(self):
  r=self.data['ddpm']['plots']['conditional-variance'];beta=np.linspace(.02,.25,24);alpha=1-beta;abar=np.cumprod(alpha);prev=np.r_[1,abar[:-1]];v=.36*abar+1-abar;vp=.36*prev+1-prev
  np.testing.assert_allclose(r['series'][0]['values'],beta*(1-prev)/(1-abar))
  np.testing.assert_allclose(r['series'][1]['values'],beta*vp/v)
  self.assertEqual(r['series'][0]['values'][0],0);self.assertGreater(r['series'][1]['values'][0],0)
 def test_ddpm_final_variances_retain_mismatch(self):
  v=self.data['ddpm']['bars']['final-variance']['values'];np.testing.assert_allclose(v,[.36,.2785386372991948,.36098205618234586,.36],atol=1e-12)
  self.assertLess(v[1],v[0]-.05);self.assertGreater(v[2],v[0])
 def test_ddpm_training_uncertainty_not_zero(self):
  d=self.data['ddpm'];curve=d['plots']['training'];self.assertEqual(curve['series'][0]['values'],d['result']['training_mse']);self.assertGreater(curve['series'][0]['values'][-1],.29);self.assertLess(d['numbers']['coefficient_error'],1e-12)
 def test_ddim_one_jump_total_variance(self):
  a=np.exp(-5);v=a*.36+1-a;bars=self.data['ddim']['bars']['total-variance']['values'];np.testing.assert_allclose(bars,[a*.36**2/v,.36*(1-a)/v,.36]);self.assertAlmostEqual(bars[0]+bars[1],bars[2]);self.assertLess(bars[0],.001)
 def test_ddim_step_axis_and_randomness(self):
  d=self.data['ddim'];r=d['plots']['step-variance'];np.testing.assert_array_equal(2**np.array(r['x']),[1,4,16,64,256])
  for index,key in enumerate(['eta0','eta1']):np.testing.assert_allclose(r['series'][index]['values'],[d['result']['steps'][str(k)][key][1] for k in [1,4,16,64,256]])
  self.assertEqual(d['numbers']['seed_difference'],0);self.assertGreater(d['numbers']['output_variance'],.16)
 def test_score_curves_are_energy_derivatives(self):
  d=self.data['score-matching'];r=d['plots']['scores'];x=np.array(r['x']);h=1e-6
  for line,theta in zip(r['series'],[d['result']['parameters'],d['result']['blurred_optimum']]):
   a,b,c=theta;energy=lambda x:a*x**4/4+b*x*x/2-c*x
   np.testing.assert_allclose(line['values'],-(energy(x+h)-energy(x-h))/(2*h),atol=3e-9,rtol=1e-7)
 def test_score_boundary_minima(self):
  r=self.data['score-matching']['plots']['boundary'];a=np.array(r['x']);actual,naive=[np.array(s['values']) for s in r['series']];np.testing.assert_allclose(actual,a*a/6);np.testing.assert_allclose(naive-actual,a,atol=1e-15)
  self.assertEqual(a[np.argmin(actual)],0);self.assertEqual(a[np.argmin(naive)],-3)
 def test_score_constant_and_negative_objective(self):
  n=self.data['score-matching']['numbers'];self.assertAlmostEqual(n['dsm_gap'],1/(2*.4**2));self.assertLess(n['objective'],0);self.assertLess(n['coefficient_error'],1e-12)
 def test_sde_error_axes_and_nonzero_values(self):
  d=self.data['score-sde'];r=d['plots']['ode-errors'];np.testing.assert_array_equal(2**np.array(r['x']),[8,32,128,512])
  for line,key in zip(r['series'],['ode_max_error','log_density_error']):
   raw=[d['result']['convergence'][str(k)][key] for k in [8,32,128,512]];np.testing.assert_allclose(10**np.array(line['values']),raw,atol=1e-18);self.assertTrue(np.all(np.diff(raw)<0));self.assertTrue(min(raw)>0)
 def test_sde_wrong_drift_and_exact_jacobian(self):
  d=self.data['score-sde'];v=d['bars']['variance']['values'];self.assertGreater(v[1],v[2]);self.assertGreater(v[2],v[0]);self.assertLess(v[3],.003)
  self.assertAlmostEqual(d['numbers']['flow_jacobian'],np.sqrt(.36/(1-.64*np.exp(-4))))
if __name__=='__main__':unittest.main(verbosity=2)
