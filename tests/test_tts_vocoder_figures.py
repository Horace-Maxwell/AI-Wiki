"""Verify exact 011l MDX snapshots, plotted coordinates and synthesis counterexamples."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-tts-vocoders-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class TTSVocoderFigureChecks(unittest.TestCase):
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
   with self.assertRaises(FileNotFoundError):f.compute('text-to-speech',production=True)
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
 def test_tts_duration_training_and_rounding(self):
  d=self.data['text-to-speech'];n=d['numbers'];p=d['plots'];self.assertEqual(p['loss']['x'],list(range(0,151,15)))
  self.assertAlmostEqual(p['loss']['series'][0]['values'][-1],.023389798587038442);self.assertEqual(n['normal_frames'],25);self.assertEqual(n['fast_frames'],12)
  self.assertEqual(n['half_up_frames'],5);self.assertEqual(n['deleted_phone_count'],0)
  np.testing.assert_array_equal(p['durations']['series'][0]['values'],d['result']['normal']['counts']);np.testing.assert_array_equal(p['durations']['series'][1]['values'],d['result']['fast']['counts'])
 def test_tts_focus_does_not_establish_order(self):
  d=self.data['text-to-speech'];a=np.array(d['grids']['forward']['values']);b=np.array(d['grids']['reverse']['values'])
  np.testing.assert_array_equal(a.sum(axis=0),[2,1,2,1]);np.testing.assert_array_equal(a.sum(axis=0),b.sum(axis=0))
  np.testing.assert_array_equal(a.argmax(axis=1),[0,0,1,2,2,3]);np.testing.assert_array_equal(b.argmax(axis=1),[3,2,2,1,0,0])
  self.assertEqual(d['metrics'],dict(forward=1.,reverse=1.));self.assertEqual(d['numbers']['backward_steps'],3)
 def test_vocoder_poles_and_squared_window_coverage(self):
  d=self.data['vocoder'];p=d['plots'];n=d['numbers'];self.assertLess(n['max_pole'],1);self.assertAlmostEqual(n['max_pole'],np.exp(-np.pi*100/8000))
  np.testing.assert_allclose(p['coverage']['series'][0]['values'],2,atol=1e-14,rtol=0);self.assertLess(n['roundtrip'],1e-14)
  self.assertEqual(p['wave']['series'][0]['values'],d['result']['source_filter']['low'][:128]);self.assertEqual(p['wave']['series'][1]['values'],d['result']['source_filter']['high'][:128]);self.assertEqual(p['wave']['domain'],[0,127,-1,1])
 def test_vocoder_phase_and_magnitude_are_different_targets(self):
  d=self.data['vocoder'];n=d['numbers'];trace=d['plots']['loss']['series'][0]['values'];self.assertTrue((np.diff(trace)<=1e-12).all())
  self.assertAlmostEqual(trace[0],.4042606117556792);self.assertAlmostEqual(trace[-1],.0013044958214814607)
  self.assertAlmostEqual(n['waveform_mse'],.15784431507935248);self.assertLess(n['sign_error'],1e-14)
  np.testing.assert_allclose(d['plots']['sign']['series'][0]['values'],-np.array(d['plots']['sign']['series'][1]['values']),atol=0)
  self.assertAlmostEqual(n['sign_wave_mse'],4*np.mean(np.array(d['result']['source_filter']['low'])**2));self.assertGreater(n['sign_wave_mse'],0)
 def test_wavenet_quantization_and_sample_values(self):
  d=self.data['wavenet'];n=d['numbers'];p=d['plots'];self.assertEqual(n['zero_code'],8);self.assertAlmostEqual(n['grid_zero'],1/15)
  self.assertAlmostEqual(n['decoded_zero'],(256**(1/15)-1)/255)
  self.assertAlmostEqual(p['companding']['series'][0]['values'][32],0);self.assertAlmostEqual(p['companding']['series'][1]['values'][32],1/15)
  self.assertEqual(p['sample']['series'][0]['values'],d['result']['sampled_wave']);self.assertEqual(p['sample']['x'],list(range(48)))
  np.testing.assert_allclose(p['loss']['series'][1]['values'],np.log(16));self.assertAlmostEqual(n['final'],1.0954977058289028)
 def test_wavenet_actual_perturbation_matrix_matches_strict_past(self):
  d=self.data['wavenet'];g=d['grids']['dependency'];inputs=np.array(g['columns']);outputs=np.array(g['rows']);delta=outputs[:,None]-inputs[None,:]
  expected=((delta>=1)&(delta<=8)).astype(float);np.testing.assert_array_equal(g['values'],expected)
  self.assertEqual(g['columns'],list(range(48,56)));self.assertEqual(g['rows'],list(range(48,64)))
  self.assertEqual(d['numbers']['past_change'],0);self.assertEqual(d['numbers']['affected'],8)
 def test_tacotron_targets_alignment_and_padding(self):
  d=self.data['tacotron'];n=d['numbers'];g=d['grids'];self.assertEqual((n['original_frames'],n['padded_frames'],n['groups'],n['padding']),(7,8,4,1))
  np.testing.assert_array_equal(g['targets']['values'][-1],[0,0]);np.testing.assert_array_equal(g['targets']['values'][:-1],d['result']['mel_target'])
  np.testing.assert_allclose(np.array(g['attention']['values']).sum(axis=1),1);self.assertEqual(g['attention']['values'],d['result']['teacher']['attention'])
 def test_tacotron_feedback_is_previous_group_end(self):
  d=self.data['tacotron'];r=d['result'];p=d['plots'];teacher=np.array(r['teacher']['feedback']);inference=np.array(r['inference']['feedback'])
  np.testing.assert_array_equal(teacher[1:],np.array(r['mel_target'])[[1,3,5]]);np.testing.assert_array_equal(inference[1:],np.array(r['inference']['mel'])[[1,3,5]])
  np.testing.assert_allclose(r['teacher']['mel'][:2],r['inference']['mel'][:2],atol=1e-14,rtol=0)
  self.assertFalse(np.allclose(r['teacher']['mel'][2:],r['inference']['mel'][2:]));self.assertEqual(d['numbers']['future_weight'],.1)
  self.assertAlmostEqual(p['loss']['series'][0]['values'][-1],.3617740649488814);self.assertEqual(p['feedback']['series'][0]['values'],teacher[:,0].tolist())
if __name__=='__main__':unittest.main()
