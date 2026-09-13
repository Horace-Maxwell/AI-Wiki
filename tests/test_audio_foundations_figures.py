"""Verify current MDX binding, physical axes, signed colors and known 011g results."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('audio_figures',ROOT/'scripts/render-audio-foundations-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class AudioFoundationsFigureChecks(unittest.TestCase):
 production=False
 @classmethod
 def setUpClass(cls):
  cls.data={t:f.compute(t,cls.production) for t in f.TOPICS}
  cls.trees={(t,l,m):ET.parse(ROOT/f'public/examples/audio/{t}/{l}{"-mobile" if m else ""}.svg').getroot() for t in f.TOPICS for l in ('en','zh') for m in (False,True)}
 def test_exact_current_program_data_and_renderer(self):
  for t,d in self.data.items():self.assertTrue(f.drawing.drawing.equivalent(d,json.loads((ROOT/f'public/examples/audio/{t}/data.json').read_text())))
  for (t,l,m),svg in self.trees.items():self.assertEqual((ROOT/f'public/examples/audio/{t}/{l}{"-mobile" if m else ""}.svg').read_text(),f.render(t,self.data[t],l=='zh',m))
 def test_accessible_svg_and_mode_has_no_fallback(self):
  for (t,l,m),svg in self.trees.items():
   self.assertEqual(svg.attrib['role'],'img');self.assertEqual(svg.attrib['aria-labelledby'],'title desc');self.assertEqual(float(svg.attrib['viewBox'].split()[2]),360 if m else 640)
   for tag in ('title','desc'):self.assertTrue(svg.find('s:'+tag,NS).text)
  from unittest.mock import patch
  with patch.object(Path,'read_text',side_effect=FileNotFoundError('requested input absent')):
   with self.assertRaises(FileNotFoundError):f.compute('audio-signals',production=True)
 def test_positive_bars_and_exact_labels(self):
  for (t,l,m),svg in self.trees.items():
   d=self.data[t];seen=set()
   for bar in svg.findall('.//s:rect[@data-metric]',NS):
    a=bar.attrib;k=a['data-metric'];seen.add(k);v=d['metrics'][k];maximum=float(a['data-maximum'])
    self.assertGreaterEqual(v,0);self.assertLessEqual(v,maximum);self.assertEqual(float(a['data-value']),v);self.assertAlmostEqual(float(a['width']),float(a['data-track-width'])*v/maximum,places=7)
    self.assertEqual(svg.find(f'.//s:text[@data-label="{k}"]',NS).text,f'{v:.6f}')
   self.assertEqual(seen,set(d['metrics']))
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
 def test_audio_cancellation_rms_and_wav_size(self):
  d=self.data['audio-signals'];np.testing.assert_allclose([d['metrics'][k] for k in ('tone','offset','mono_average')],[.5/np.sqrt(2),np.sqrt(.165),0]);self.assertEqual(d['numbers']['bytes'],300);self.assertEqual(d['numbers']['endpoint_error'],1/32768)
  p=d['plots']['channels'];np.testing.assert_allclose(p['x'],np.arange(64)/8);np.testing.assert_allclose(np.array(p['series'][0]['values'])+p['series'][1]['values'],0)
 def test_alias_and_filter_attenuation_have_correct_time_units(self):
  d=self.data['sampling-aliasing'];p=d['plots']['alias'];np.testing.assert_allclose(p['series'][0]['values'],p['series'][1]['values'],atol=1e-12);np.testing.assert_allclose(p['x'],np.arange(24)/8)
  np.testing.assert_allclose(d['plots']['decimated']['x'],np.arange(32)/4);self.assertEqual(d['numbers']['delay_ms'],3.875);self.assertAlmostEqual(d['metrics']['raw:1000'],.6);self.assertAlmostEqual(d['metrics']['filtered:1000'],.0003999919696,delta=1e-13)
 def test_stft_true_time_frequency_grid_and_original_fft_bins(self):
  d=self.data['stft'];g=d['grids']['spectrum'];np.testing.assert_allclose(g['rows'],np.arange(17)*250);np.testing.assert_allclose(np.diff(g['columns']),1);self.assertTrue(g['flip']);self.assertAlmostEqual(d['numbers']['lost_first'],.8,places=14)
  old=d['padding_old_points'];dense=d['plots']['padding'];np.testing.assert_allclose(old['x'],np.arange(17)*250);np.testing.assert_allclose(dense['x'],np.arange(65)*62.5);np.testing.assert_allclose(old['values'],np.array(dense['series'][0]['values'])[::4],atol=1e-12)
  for (t,l,m),svg in self.trees.items():
   if t!='stft':continue
   line=svg.find('.//s:polyline[@data-plot="padding"]',NS);a=line.attrib;x,y,w,h=[float(a['data-'+n]) for n in ('x','y','width','height')];circles=svg.findall('.//s:circle[@data-old-bin]',NS);self.assertEqual(len(circles),17)
   for i,c in enumerate(circles):np.testing.assert_allclose([float(c.attrib['cx']),float(c.attrib['cy'])],[x+old['x'][i]/4000*w,y+h-old['values'][i]/9*h],rtol=0,atol=6e-9)
 def test_mel_nonuniform_edges_and_supported_collision(self):
  d=self.data['mel-spectrograms'];p=d['plots']['edges'];self.assertFalse(np.allclose(np.diff(p['series'][0]['values']),np.diff(p['series'][1]['values'])));self.assertEqual(len(d['plots']['filters']['series']),6)
  self.assertEqual(d['numbers']['spectral_difference'],.25);self.assertLess(d['numbers']['feature_difference'],1e-12);self.assertAlmostEqual(d['numbers']['energy'],20);self.assertEqual(d['numbers']['silence'],-120)
  r=d['result'];diff=np.array(r['collision']['second'])-r['collision']['first'];indices=np.flatnonzero(diff);self.assertTrue(set(indices)<=set(r['collision']['active_bins']));np.testing.assert_allclose(np.array(r['filters'])@diff,0,atol=1e-12)
 def test_mfcc_signed_basis_projection_gain_and_floor(self):
  d=self.data['mfcc'];c=np.array(d['grids']['basis']['values']);np.testing.assert_allclose(c@c.T,np.eye(4),atol=1e-14);self.assertTrue((c<0).any());self.assertFalse(d['grids']['basis']['flip'])
  self.assertAlmostEqual(d['metrics']['error'],d['metrics']['discarded']);np.testing.assert_allclose(d['plots']['gain']['series'][0]['values'],[2*np.log(4),0,0,0],atol=1e-14)
  np.testing.assert_allclose(d['plots']['lifter']['series'][0]['values'],[2,1,0,1],atol=1e-14);self.assertAlmostEqual(d['numbers']['higher_floor'],-np.log(4)/np.sqrt(2));self.assertGreater(d['numbers']['offdiag'],.5)
if __name__=='__main__':unittest.main()
