"""Verify exact 012b MDX snapshots, plotted coordinates and synthesis counterexamples."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-vqgan-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class VQGANFigureChecks(unittest.TestCase):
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
   with self.assertRaises(FileNotFoundError):f.compute('vqvae',production=True)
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
 def test_vq_forward_hand_values(self):
  d=self.data['vqvae']; curves=d['plots']['codes']['series']
  np.testing.assert_allclose(curves[0]['values'],[-.94,-.78,-.62,.66,.82,.98])
  np.testing.assert_allclose(curves[1]['values'],[-1,-1,-1,1,1,1])
 def test_vq_gradient_and_prior(self):
  d=self.data['vqvae']; x=np.array([-1.3,-1.1,-.9,.7,.9,1.1]);z=np.array([-1,-1,-1,1,1,1])
  np.testing.assert_allclose(d['bars']['gradient']['values'],[0,np.mean((z-x)*x)],atol=1e-14)
  np.testing.assert_allclose(d['bars']['prior']['values'],[.5,0,.5,1/3]);self.assertEqual(d['numbers']['perplexity'],2.)
 def test_gan_optimal_discriminator(self):
  d=self.data['gans'];q=np.array(d['plots']['optimal-d']['x']);lines=d['plots']['optimal-d']['series']
  np.testing.assert_allclose(lines[0]['values'],.5/(.5+q));np.testing.assert_allclose(lines[1]['values'],.5/(1.5-q))
  self.assertAlmostEqual(d['bars']['js']['values'][0],0.);self.assertAlmostEqual(d['bars']['js']['values'][2],np.log(2))
 def test_gan_distribution_moments(self):
  d=self.data['gans'];a,b=d['result']['generator']
  self.assertAlmostEqual(d['numbers']['final_mean'],b);self.assertAlmostEqual(d['numbers']['final_variance'],a*a/3)
  np.testing.assert_allclose([d['plots']['mean']['series'][0]['values'][0],d['plots']['variance']['series'][0]['values'][0]],[-.4,.16/3])
 def test_training_exact_dynamics(self):
  d=self.data['gan-training']; curves=d['plots']['radius']['series'];steps=np.array(d['plots']['radius']['x'])
  np.testing.assert_allclose(curves[0]['values'],1.01**(steps/2),atol=1e-14)
  phase=d['plots']['phase'];x=np.array(phase['x']);y=np.array(phase['series'][0]['values'])
  np.testing.assert_allclose(x*x+y*y-.1*x*y,1.,atol=1e-14)
  self.assertAlmostEqual(d['numbers']['damped_radius'],np.sqrt(.91))
 def test_phase_axes_have_equal_units(self):
  domain=self.data['gan-training']['plots']['phase']['domain'];xmin,xmax,ymin,ymax=domain
  for (topic,lang,mobile),svg in self.trees.items():
   if topic=='gan-training':
    a=svg.find('.//s:polyline[@data-plot="phase"]',NS).attrib
    self.assertAlmostEqual(float(a['data-width'])/(xmax-xmin),float(a['data-height'])/(ymax-ymin))
 def test_training_logits_and_coverage(self):
  d=self.data['gan-training'];r=d['plots']['gradient'];x=np.array(r['x'])
  np.testing.assert_allclose(r['series'][0]['values'],1/(1+np.exp(-x)))
  np.testing.assert_allclose(r['series'][1]['values'],1/(1+np.exp(x)))
  np.testing.assert_allclose(d['bars']['coverage']['values'],[1,.5,1,1-(.01**16+.99**16)/2]);self.assertAlmostEqual(d['numbers']['miss'],.99**16)
 def test_wgan_primal_dual_certificate(self):
  d=self.data['wgan'];coupling=np.array(d['grids']['coupling']['values']);np.testing.assert_allclose(coupling,[[.5],[.5]])
  f=np.array(d['plots']['certificate']['series'][0]['values']);np.testing.assert_allclose(f,[0,-1,0]);self.assertAlmostEqual(np.dot([.5,-1,.5],f),1.)
  self.assertEqual(d['numbers']['w1'],1.);self.assertEqual(d['numbers']['linear_gap'],0.)
 def test_wgan_soft_constraint_and_lag(self):
  d=self.data['wgan'];np.testing.assert_allclose(d['bars']['soft']['values'],[2,2.2,2.1]);self.assertEqual(d['numbers']['slope'],-1.1)
  h=d['plots']['lag']['series'];self.assertGreaterEqual(min(h[0]['values']),0.);self.assertLess(min(h[1]['values']),0.)
  self.assertAlmostEqual(min(h[1]['values']),d['numbers']['negative_gap'])
 def test_accessibility_and_scope(self):
  for (t,l,m),svg in self.trees.items():
   desc=svg.find('s:desc',NS).text
   self.assertIn('generative-model' if l=='en' else '生成模型',desc)
   self.assertNotIn('audio',desc);self.assertNotIn('音频',desc)

if __name__=='__main__':unittest.main()
