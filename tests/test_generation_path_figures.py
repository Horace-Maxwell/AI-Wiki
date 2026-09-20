"""Verify 012e MDX snapshots, plotted coordinates and generation counterexamples."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-generation-paths-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class GenerationPathFigureChecks(unittest.TestCase):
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
   with self.assertRaises(FileNotFoundError):f.compute('classifier-free-guidance',production=True)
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
 def test_cfg_density_normalized_and_moments(self):
  d=self.data['classifier-free-guidance'];p=d['plots']['density'];x=np.array(p['x']);v=.625;mu=np.sqrt(.5)
  logp=-(x-mu)**2/(2*v)-np.log(2*np.pi*v)/2
  logn=-(x+mu)**2/(2*v)-np.log(2*np.pi*v)/2
  logmix=np.logaddexp(logp,logn)-np.log(2)
  for line in p['series']:
   scale=int(line['key']);expected=np.exp(scale*logp+(1-scale)*logmix-d['result'][str(scale)]['log_normalizer'])
   np.testing.assert_allclose(line['values'],expected,atol=1e-14)
  np.testing.assert_allclose(d['bars']['variance']['values'][:2],[1.125,.625]);self.assertLess(d['bars']['variance']['values'][-1],.32)
 def test_pca_discarded_spectrum_and_scalar_scaling(self):
  d=self.data['latent-diffusion'];eigen=np.array([4,1,.09,.01]);np.testing.assert_allclose(d['bars']['reconstruction']['values'],[sum(eigen[k:]) for k in range(1,5)])
  np.testing.assert_allclose(d['bars']['scaling']['values'],eigen[:2]/2.5);self.assertAlmostEqual(d['numbers']['wrong_covariance'],1/2.5)
 def test_dit_cost_not_linear_in_tokens(self):
  d=self.data['diffusion-transformers'];np.testing.assert_allclose(d['plots']['cost']['x'],np.log2(32/np.array([8,4,2])));np.testing.assert_allclose(d['plots']['cost']['series'][0]['values'],[8,12,16]);self.assertEqual(d['numbers']['identity_error'],0)
  loss=d['plots']['training']['series'][0]['values'];self.assertGreater(loss[0],loss[-1]);self.assertGreater(loss[-1],.3)
 def test_flow_matching_solver_and_interpolation_errors(self):
  d=self.data['flow-matching'];oracle=10**np.array(d['plots']['oracle']['series'][0]['values']);fitted=np.array(d['plots']['fitted']['series'][0]['values'])/1000
  self.assertTrue(np.all(np.diff(oracle)<0));self.assertLess(oracle[-1],1e-9);self.assertTrue(np.all(fitted>.00246));self.assertAlmostEqual(d['numbers']['terminal_variance'],.49+.1**2)
  self.assertAlmostEqual(d['numbers']['irreducible_gap'],d['result']['training_mse'][-1]);self.assertLess(d['numbers']['coefficient_error'],1e-12)
 def test_rectification_cost_and_collapse(self):
  d=self.data['rectified-flow'];np.testing.assert_allclose(d['bars']['variance']['values'],[.36,0,.36]);self.assertAlmostEqual(d['numbers']['original_cost'],2**2+1+.36);self.assertAlmostEqual(d['numbers']['rectified_cost'],2**2+(1-.6)**2)
  self.assertLess(max(d['plots']['errors']['series'][1]['values']),1e-13)
 def test_consistency_low_loss_does_not_prove_variance(self):
  d=self.data['consistency-models'];v=d['bars']['variance']['values'];np.testing.assert_allclose(v[:3],[.36,.37,.37],atol=1e-12);self.assertLess(v[3],.30)
  for k in ['exact_loss','euler_loss']:self.assertLess(d['numbers'][k],1e-28);self.assertGreater(d['numbers'][k],0)
  means=d['bars']['prior']['values'];self.assertAlmostEqual(means[0],.7);self.assertLess(means[1],.5);self.assertAlmostEqual(d['numbers']['wrong_noise_variance'],.3737)
if __name__=='__main__':unittest.main(verbosity=2)
