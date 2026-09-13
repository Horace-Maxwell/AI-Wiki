"""Verify current MDX binding, physical axes, signed colors and known 011i results."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-speech-ssl-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class SpeechSSLFigureChecks(unittest.TestCase):
 production=False
 @classmethod
 def setUpClass(cls):
  cls.data={t:f.compute(t,cls.production) for t in f.TOPICS}
  cls.trees={(t,l,m):ET.parse(ROOT/f'public/examples/audio/{t}/{l}{"-mobile" if m else ""}.svg').getroot() for t in f.TOPICS for l in ('en','zh') for m in (False,True)}
 def test_exact_current_program_data_and_renderer(self):
  for t,d in self.data.items():self.assertTrue(f.audio.drawing.drawing.equivalent(d,json.loads((ROOT/f'public/examples/audio/{t}/data.json').read_text())))
  for (t,l,m),svg in self.trees.items():self.assertEqual((ROOT/f'public/examples/audio/{t}/{l}{"-mobile" if m else ""}.svg').read_text(),f.render(t,self.data[t],l=='zh',m))
 def test_accessible_svg_and_mode_has_no_fallback(self):
  for (t,l,m),svg in self.trees.items():
   self.assertEqual(svg.attrib['role'],'img');self.assertEqual(svg.attrib['aria-labelledby'],'title desc');self.assertEqual(float(svg.attrib['viewBox'].split()[2]),360 if m else 640)
   for tag in ('title','desc'):self.assertTrue(svg.find('s:'+tag,NS).text)
  from unittest.mock import patch
  with patch.object(Path,'read_text',side_effect=FileNotFoundError('requested input absent')):
   with self.assertRaises(FileNotFoundError):f.compute('wav2vec',production=True)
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
 def test_code_diagnostics_and_context_loss(self):
  d=self.data['wav2vec'];v=d['metrics'];self.assertAlmostEqual(v['uniform:probability'],6);self.assertAlmostEqual(v['uniform:code'],2)
  self.assertAlmostEqual(v['collapsed:probability'],2.00000765240558,places=10);self.assertEqual(d['numbers']['combinations'],9);self.assertEqual(d['numbers']['duplicate_loss'],0)
  losses=d['plots']['loss']['series'][0]['values'];self.assertAlmostEqual(losses[0],2.076874682252377);self.assertAlmostEqual(losses[-1],.46435581738626663);self.assertTrue((np.diff(losses)<0).all())
 def test_masks_geometry_and_class_membership(self):
  w=self.data['wav2vec'];h=self.data['hubert']
  np.testing.assert_array_equal(np.flatnonzero(w['grids']['mask']['values']),np.arange(2,8))
  self.assertEqual(w['numbers']['frames'],49);self.assertEqual(w['numbers']['stride'],320);self.assertEqual(w['numbers']['field'],400)
  a=np.array(h['grids']['teacher']['values']);np.testing.assert_array_equal(a.sum(axis=0),1);np.testing.assert_array_equal(a.argmax(axis=0),[0]*4+[1]*4+[2]*4)
  self.assertEqual(h['numbers']['masked'],6);self.assertEqual(h['numbers']['unchanged'],12)
 def test_cluster_fit_loss_and_entropy_are_distinct(self):
  h=self.data['hubert'];self.assertAlmostEqual(h['numbers']['initial_inertia'],.0408);self.assertAlmostEqual(h['numbers']['final_inertia'],.0168)
  losses=h['plots']['loss']['series'][0]['values'];self.assertAlmostEqual(losses[0],1.935602527659059);self.assertAlmostEqual(losses[-1],.7516308898154334);self.assertTrue((np.diff(losses)<0).all())
  self.assertEqual(h['metrics']['stable'],0);self.assertEqual(h['metrics']['global_relabel'],0);self.assertAlmostEqual(h['metrics']['inconsistent'],np.log(2))
if __name__=='__main__':unittest.main()
