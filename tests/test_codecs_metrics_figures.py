"""Verify exact 011m MDX snapshots, plotted coordinates and synthesis counterexamples."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-codecs-metrics-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class CodecsMetricsFigureChecks(unittest.TestCase):
 production=False
 @classmethod
 def setUpClass(cls):
  cls.computed={t:f.compute(t,cls.production) for t in f.TOPICS}
  cls.data={t:json.loads((ROOT/f'public/examples/audio/{t}/data.json').read_text()) for t in f.TOPICS}
  cls.trees={(t,l,m):ET.parse(ROOT/f'public/examples/audio/{t}/{l}{"-mobile" if m else ""}.svg').getroot() for t in f.TOPICS for l in ('en','zh') for m in (False,True)}
 def test_exact_current_program_data_and_renderer(self):
  for t,d in self.data.items():self.assertTrue(f.audio.drawing.drawing.equivalent(self.computed[t],d))
  for (t,l,m),svg in self.trees.items():self.assertEqual((ROOT/f'public/examples/audio/{t}/{l}{"-mobile" if m else ""}.svg').read_text(),f.render(t,self.data[t],l=='zh',m))
 def test_accessible_svg_and_mode_has_no_fallback(self):
  for (t,l,m),svg in self.trees.items():
   self.assertEqual(svg.attrib['role'],'img');self.assertEqual(svg.attrib['aria-labelledby'],'title desc');self.assertEqual(float(svg.attrib['viewBox'].split()[2]),360 if m else 640)
   for tag in ('title','desc'):self.assertTrue(svg.find('s:'+tag,NS).text)
  from unittest.mock import patch
  with patch.object(Path,'read_text',side_effect=FileNotFoundError('requested input absent')):
   with self.assertRaises(FileNotFoundError):f.compute('neural-audio-codecs',production=True)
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
 def test_codec_rates_and_wave(self):
  d=self.data['neural-audio-codecs'];r=d['result'];self.assertEqual(d['numbers']['model_bytes'],192)
  np.testing.assert_allclose(d['bars']['packet']['values'],[8,16,12]);np.testing.assert_allclose(d['bars']['rates']['values'],[4,10,8,14])
  self.assertEqual(d['plots']['wave']['series'][1]['values'],r['rates']['2']['waveform'][:64]);np.testing.assert_array_equal(d['grids']['codes']['values'],r['rates']['2']['codes'][:8])
 def test_codec_loss_and_counterexample(self):
  d=self.data['neural-audio-codecs'];loss=d['plots']['loss'];self.assertEqual(loss['x'],list(range(0,251,10)));self.assertGreater(loss['series'][0]['values'][1],loss['series'][0]['values'][0]);self.assertAlmostEqual(loss['series'][0]['values'][-1],.0465890376549014)
  np.testing.assert_allclose(d['bars']['latent']['values'],[.5,.145]);np.testing.assert_allclose(d['bars']['decoded']['values'],[.5,12.52]);self.assertNotEqual(d['bars']['latent']['domain'],d['bars']['decoded']['domain'])
 def test_metrics_ranking_and_paired_draws(self):
  d=self.data['speech-metrics'];np.testing.assert_allclose(d['bars']['ranking']['values'],[.1,.3,.5,1/6]);np.testing.assert_allclose(d['bars']['bootstrap']['values'],[1,-.2,-.2,-1/3]);self.assertAlmostEqual(d['numbers']['ci_low'],-.3233333333333333);self.assertAlmostEqual(d['numbers']['ci_high'],.91);self.assertEqual(d['numbers']['speaker_replicates'],4)
 def test_metrics_envelopes_and_invented_dimensions(self):
  d=self.data['speech-metrics'];np.testing.assert_allclose(d['bars']['correlation']['values'],[1,1,-1]);np.testing.assert_allclose(d['bars']['ratings']['values'],[-2/3,1,-2/3]);self.assertEqual(d['numbers']['listener_replicates'],27)
  self.assertIsNone(d['result']['envelope_cases']['silent']['score']);self.assertIsNone(d['result']['envelope_cases']['constant']['score']);self.assertEqual(d['plots']['envelope']['series'][1]['values'],[2,4,6,8])
if __name__=='__main__':unittest.main()
