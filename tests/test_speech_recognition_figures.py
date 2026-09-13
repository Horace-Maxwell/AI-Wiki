"""Verify current MDX binding, physical axes, signed colors and known 011h results."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-speech-recognition-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class SpeechRecognitionFigureChecks(unittest.TestCase):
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
   with self.assertRaises(FileNotFoundError):f.compute('speech-recognition',production=True)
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
 def test_asr_reversal_and_empty_denominators(self):
  d=self.data['speech-recognition'];v=d['metrics'];self.assertLess(v['A:micro'],v['B:micro']);self.assertGreater(v['A:macro'],v['B:macro']);self.assertEqual(d['numbers']['empty_micro'],2);self.assertEqual(d['numbers']['empty_macro'],0);self.assertAlmostEqual(d['numbers']['negation'],1/3)
 def test_hmm_posterior_duration_and_log_density(self):
  d=self.data['hmm-speech'];np.testing.assert_allclose(np.sum(d['grids']['posterior']['values'],axis=0),1,atol=1e-14);self.assertEqual(d['numbers']['paths'],10);self.assertGreater(d['numbers']['log_total'],d['numbers']['log_best']);self.assertAlmostEqual(sum(d['plots']['duration']['series'][0]['values'])+d['numbers']['tail'],1);self.assertTrue((np.diff(d['plots']['training']['series'][0]['values'])>0).all())
 def test_ctc_sum_paths_and_conditional_posterior(self):
  d=self.data['ctc'];v=d['metrics'];self.assertAlmostEqual(v['aa']+v['a_blank']+v['blank_a'],v['a_total']);self.assertAlmostEqual(v['a_total'],.4025);self.assertAlmostEqual(v['empty'],.16,places=14);g=np.array(d['grids']['posterior']['values']);np.testing.assert_allclose(g.sum(axis=1),1,atol=1e-14);np.testing.assert_allclose(g[:,2],0);self.assertEqual(d['numbers']['minimum'],3)
 def test_rnnt_edge_counts_and_terminal_blank(self):
  d=self.data['rnnt'];self.assertAlmostEqual(sum(d['metrics'].values()),d['numbers']['total']);self.assertAlmostEqual(d['numbers']['blank_sum'],2);self.assertAlmostEqual(d['numbers']['label_sum'],2);self.assertAlmostEqual(d['numbers']['visits'],4);np.testing.assert_allclose(np.array(d['grids']['blank']['values'])[-1,:-1],0);self.assertAlmostEqual(d['numbers']['uniform'],1/27);self.assertAlmostEqual(d['numbers']['single'],1/16)
 def test_whisper_given_features_and_strict_decisions(self):
  d=self.data['whisper'];np.testing.assert_allclose(d['plots']['normalized']['series'][0]['values'],[-.5,0,1,1.5]);self.assertEqual(d['numbers']['silence'],-1.5);np.testing.assert_equal(d['grids']['decisions']['values'],[[0,1,0],[0,1,0],[1,0,1]]);self.assertEqual(d['numbers']['samples'],480000);self.assertEqual(d['numbers']['tick'],.02)
if __name__=='__main__':unittest.main()
