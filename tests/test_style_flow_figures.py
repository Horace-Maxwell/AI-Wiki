"""Verify exact 012c MDX snapshots, plotted coordinates and synthesis counterexamples."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-style-flow-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class StyleFlowFigureChecks(unittest.TestCase):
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
   with self.assertRaises(FileNotFoundError):f.compute('stylegan',production=True)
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
 def test_flow_density_at_known_points(self):
  d=self.data['normalizing-flows'];r=d['plots']['density'];x=np.array(r['x']);z=(np.arcsinh(x)-.45)*np.exp(.2)
  np.testing.assert_allclose(r['series'][1]['values'],np.exp(-z*z/2+.2)/np.sqrt(2*np.pi*(1+x*x)))
  np.testing.assert_allclose(r['series'][0]['values'],np.exp(-x*x/2)/np.sqrt(2*np.pi))
 def test_generating_jacobian(self):
  d=self.data['normalizing-flows'];r=d['plots']['stretch'];z=np.array(r['x']);h=1e-6
  numerical=(np.sinh(np.exp(-.2)*(z+h)+.45)-np.sinh(np.exp(-.2)*(z-h)+.45))/(2*h)
  np.testing.assert_allclose(r['series'][0]['values'],numerical,rtol=1e-9)
 def test_two_preimages(self):
  values=self.data['normalizing-flows']['bars']['branches']['values'];expected=np.exp(-.5)/np.sqrt(2*np.pi)
  np.testing.assert_allclose(values,[expected/2,expected]);self.assertEqual(values[1],2*values[0])
 def test_teacher_coupling_lines(self):
  d=self.data['realnvp'];r=d['plots']['coupling'];v=np.array(r['x'])
  for u,line in zip([-1,0,1],r['series']):np.testing.assert_allclose(line['values'],v*np.exp(.8*np.tanh(.35*u-.1))+.32*u*u+.05)
 def test_losses_retain_failure(self):
  d=self.data['realnvp'];a,b,c,e=d['bars']['generalization']['values'];self.assertLess(b,a);self.assertGreater(e,c)
  self.assertAlmostEqual(e-c,d['numbers']['heldout_delta']);self.assertEqual(d['plots']['training']['series'][0]['values'],d['result']['training_nll'])
 def test_inverse_evidence_not_zeroed(self):
  d=self.data['realnvp']['numbers'];self.assertGreater(d['roundtrip'],0);self.assertLess(d['roundtrip'],1e-12);self.assertGreater(d['cancellation'],0);self.assertLess(d['cancellation'],1e-12)
 def test_style_route_and_noise(self):
  d=self.data['stylegan'];self.assertEqual(d['numbers']['first_stage_error'],0)
  for k in ['mix','noise']:
   curves=d['plots'][k]['series'];self.assertGreater(np.linalg.norm(np.array(curves[0]['values'])-curves[1]['values']),1e-5)
 def test_demodulation_correlation(self):
  np.testing.assert_allclose(self.data['stylegan']['bars']['variance']['values'],[6/(6+1e-5),36/(6+1e-5)])
 def test_supervised_fit_not_used_for_intervention_curves(self):
  d=self.data['stylegan'];self.assertLess(d['numbers']['mse_final'],d['numbers']['mse_initial']/10)
  for k in ['mix','noise']:self.assertIn('initial parameters',d['plots'][k]['ylabel']['en'])
if __name__=='__main__':unittest.main(verbosity=2)
