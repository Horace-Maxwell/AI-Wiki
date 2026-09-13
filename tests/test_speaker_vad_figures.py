"""Verify current MDX binding, physical axes, signed colors and known 011j results."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-speaker-vad-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class SpeakerVADFigureChecks(unittest.TestCase):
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
   with self.assertRaises(FileNotFoundError):f.compute('speaker-recognition',production=True)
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
 def test_timeline_rectangles_have_physical_duration(self):
  for (topic,lang,mobile),svg in self.trees.items():
   d=self.data[topic];seen=set()
   for node in svg.findall('.//s:rect[@data-timeline]',NS):
    a=node.attrib;k=a['data-timeline'];i=int(a['data-row']);j=int(a['data-segment']);seen.add((k,i,j));record=d['timelines'][k];row=record['rows'][i];start,end=row['segments'][j]
    self.assertEqual(float(a['data-start']),start);self.assertEqual(float(a['data-end']),end)
    left=float(a['data-left']);width=float(a['data-width']);top=float(a['data-top']);step=float(a['data-row-height']);duration=record['end']-record['start']
    np.testing.assert_allclose([float(a['x']),float(a['y']),float(a['width'])],[left+(start-record['start'])/duration*width,top+i*step,(end-start)/duration*width],rtol=0,atol=6e-9)
    self.assertEqual(a['fill'],row['color']);self.assertGreater(float(a['width']),0)
   self.assertEqual(seen,{(k,i,j) for k,v in d['timelines'].items() for i,row in enumerate(v['rows']) for j in range(len(row['segments']))})
 def test_speaker_cost_and_statistics_are_distinct(self):
  d=self.data['speaker-recognition'];n=d['numbers'];self.assertEqual(n['eer'],.25);self.assertEqual(n['eer_threshold'],.5);self.assertEqual(n['cost_threshold'],.9);self.assertAlmostEqual(n['min_dcf'],.75)
  self.assertAlmostEqual(d['metrics']['cost_miss'],.75);self.assertEqual(d['metrics']['cost_false'],0)
  np.testing.assert_allclose(np.sum(d['grids']['attention']['values'],axis=0),1,atol=1e-14);self.assertEqual(n['uniform_mean'],2);self.assertGreater(n['attentive_mean'],2)
  self.assertAlmostEqual(n['gaussian_same'],.5*np.log(4/3)+1/6);self.assertAlmostEqual(n['gaussian_opposite'],.5*np.log(4/3)-.5)
 def test_diarization_protocols_and_overlap_seconds(self):
  d=self.data['speaker-diarization'];v=d['metrics'];self.assertAlmostEqual(v['strict'],1.4/6);self.assertAlmostEqual(v['collar'],.6/4.4);self.assertAlmostEqual(v['without_overlap'],.1)
  self.assertEqual(d['numbers']['reference'],6);np.testing.assert_allclose(d['grids']['mapping']['values'],[[2.8,1],[0,2]])
  rows=d['timelines']['conversation']['rows'];self.assertEqual(rows[2]['segments'],[[.2,3]]);self.assertEqual(rows[3]['segments'],[[3,5.2]])
 def test_vad_end_is_not_decision_time(self):
  for (topic,lang,mobile),svg in self.trees.items():
   if topic=='voice-activity-detection':
    texts=[n.text for n in svg.findall('.//s:text',NS)];self.assertIn('-120',texts);self.assertNotIn('-1.2e+02',texts)
  d=self.data['voice-activity-detection'];n=d['numbers'];self.assertEqual(n['end_frame'],6);self.assertEqual(n['decision_frame'],8);self.assertEqual(n['wait_frames'],2);self.assertAlmostEqual(n['last_duration'],.01)
  self.assertEqual(d['timelines']['intervals']['rows'][0]['segments'],[[1,6]]);self.assertEqual(d['timelines']['intervals']['rows'][1]['segments'],[[0,7]])
  self.assertAlmostEqual(d['metrics']['miss'],.5);self.assertAlmostEqual(d['metrics']['false_alarm'],.4);self.assertEqual(d['plots']['energy']['series'][0]['values'][0],-120)
if __name__=='__main__':unittest.main()
