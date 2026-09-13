"""Verify exact 012a MDX snapshots, plotted coordinates and synthesis counterexamples."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-variational-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class VariationalFigureChecks(unittest.TestCase):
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
   with self.assertRaises(FileNotFoundError):f.compute('pixelcnn',production=True)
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
 def test_grids_encode_row_column_value_and_sign(self):
  for (t,l,m),svg in self.trees.items():
   d=self.data[t];seen=set()
   for node in svg.findall('.//s:rect[@data-grid]',NS):
    a=node.attrib;k=a['data-grid'];i=int(a['data-row']);j=int(a['data-column']);seen.add((k,i,j));r=d['grids'][k];matrix=np.array(r['values']);nr,nc=matrix.shape;v=matrix[i,j];maximum=np.max(abs(matrix)) or 1
    self.assertEqual(float(a['data-value']),v);self.assertEqual(a['fill'],f.ORANGE if v<0 else f.BLUE);self.assertAlmostEqual(float(a['fill-opacity']),abs(v)/maximum,places=11)
    x,y,w,h=[float(a['data-'+n]) for n in ('left','top','total-width','total-height')];np.testing.assert_allclose([float(a[n]) for n in ('x','y','width','height')],[x+j*w/nc,y+(nr-1-i if r['flip'] else i)*h/nr,w/nc,h/nr],rtol=0,atol=6e-9)
    if nr<=4 and nc<=4:self.assertEqual(svg.find(f'.//s:text[@data-cell-label="{k}:{i}:{j}"]',NS).text,f'{v:.3f}')
   self.assertEqual(seen,{(k,i,j) for k,r in d['grids'].items() for i in range(len(r['rows'])) for j in range(len(r['columns']))})
 def test_pixel_masks_and_blind_spot(self):
  d=self.data['pixelcnn'];g=d['grids'];a=np.array(g['mask-a']['values']);b=np.array(g['mask-b']['values']);self.assertEqual(a.sum(),4);self.assertEqual(b.sum(),5)
  causal=np.array(g['causal']['values']);reachable=np.array(g['reachable']['values']);self.assertEqual(causal.sum(),21);self.assertEqual(reachable.sum(),18);self.assertTrue((reachable<=causal).all());self.assertEqual((causal[3,4],reachable[3,4]),(1,0));self.assertEqual(d['numbers']['missing'],3)
 def test_pixel_probabilities_and_entropy(self):
  d=self.data['pixelcnn'];joint=d['plots']['joint'];self.assertEqual(joint['x'],list(range(64)))
  for line in joint['series']:self.assertAlmostEqual(sum(line['values']),1)
  nll=d['plots']['loss']['series'][0]['values'];entropy=d['plots']['loss']['series'][1]['values'];self.assertTrue(np.all(np.diff(nll)<0));self.assertGreaterEqual(nll[-1],entropy[-1]);self.assertAlmostEqual(d['numbers']['bpp'],nll[-1]/(6*np.log(2)))
 def test_vae_trace_and_gap_identity(self):
  d=self.data['variational-autoencoders'];self.assertEqual([a['step'] for a in d['trace']],list(range(0,1201,100)))
  for a in d['trace']:
   self.assertAlmostEqual(a['negative_elbo']-a['marginal_nll'],a['posterior_kl']);self.assertAlmostEqual(a['reconstruction_nll']+a['kl_prior'],a['negative_elbo']);self.assertGreaterEqual(a['posterior_kl'],-1e-14)
  self.assertAlmostEqual(d['numbers']['gap'],.00034386554982475853);self.assertLess(d['bars']['estimates']['values'][2],d['bars']['estimates']['values'][1])
 def test_vae_density_and_variance(self):
  d=self.data['variational-autoencoders'];r=d['result'];a,c,w,b,rr,s=r['parameters'];pv=.25/(a*a+.25);pm=a*(1-c)/(a*a+.25)
  self.assertAlmostEqual(d['numbers']['posterior_variance'],pv)
  x=np.array(d['plots']['posterior']['x']); curves=d['plots']['posterior']['series']
  for line,mu,var in zip(curves,[0,pm,w+b],[1,pv,np.exp(rr+s)]):
   expected=np.exp(-.5*(x-mu)**2/var)/np.sqrt(2*np.pi*var);np.testing.assert_allclose(line['values'],expected);self.assertTrue((expected>=0).all())
 def test_elbo_discrete_bound_and_tightness(self):
  d=self.data['elbo'];cases=d['q_cases'];xs=d['plots']['bound']['x'];i=min(range(len(xs)),key=lambda k:abs(xs[k]-.2));self.assertAlmostEqual(xs[i],.2);self.assertAlmostEqual(cases[i]['gap'],0,places=13)
  for a in cases:self.assertAlmostEqual(a['log_evidence']-a['elbo'],a['gap']);self.assertLessEqual(a['elbo'],a['log_evidence']+1e-14)
  v=d['bars']['samples']['values'];self.assertGreater(v[1],v[3]);self.assertAlmostEqual((v[0]+v[1])/2,v[2]);self.assertAlmostEqual(d['numbers']['restricted_gap'],np.log(5))
 def test_elbo_gaussian_identity_and_infinite_support(self):
  d=self.data['elbo'];curves=d['plots']['gap']['series'];np.testing.assert_allclose(curves[0]['values'],curves[1]['values'],atol=2e-15)
  xs=np.array(d['plots']['gap']['x']);expected=(xs-.8)**2/(2*.2);np.testing.assert_allclose(curves[0]['values'],expected,atol=3e-15)
  self.assertIsNone(d['impossible']['elbo']);self.assertIsNone(d['impossible']['gap'])
  for (t,l,m),svg in self.trees.items():
   if t=='elbo':self.assertIn('ELBO = -infinity' if l=='en' else 'ELBO为负无穷',''.join(svg.itertext()))
 def test_reparameterization_moment_curves(self):
  d=self.data['reparameterization'];xs=np.array(d['plots']['mean']['x']);mu=d['plots']['mean']['series'];rho=d['plots']['log-scale']['series']
  for line,expected in zip(mu,[np.full_like(xs,4),xs**4+14*xs**2+15,8*xs**2+10]):np.testing.assert_allclose(line['values'],expected)
  for line,expected in zip(rho,[4*xs**2+8,2*xs**4+60*xs**2+74,40*xs**2+56]):np.testing.assert_allclose(line['values'],expected)
 def test_reparameterization_discrete_bias_and_parameter(self):
  d=self.data['reparameterization'];np.testing.assert_allclose(d['bars']['discrete']['values'],[1,0,1,1,.5]);self.assertAlmostEqual(d['numbers']['gradient_mu'],1.8);self.assertAlmostEqual(d['numbers']['gradient_rho'],2*np.exp(-.6))
 def test_accessibility_has_probability_description(self):
  for (t,l,m),svg in self.trees.items():
   desc=svg.find('s:desc',NS).text;self.assertIn('Probability' if l=='en' else '概率',desc);self.assertNotIn('audio',desc);self.assertNotIn('音频',desc)

if __name__=='__main__':unittest.main()
