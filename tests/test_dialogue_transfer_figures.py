"""Current MDX numeric binding and encodings for the four 011e figures."""
from pathlib import Path
import importlib.util,json,math,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('figures',ROOT/'scripts/render-dialogue-transfer-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f);NS={'s':'http://www.w3.org/2000/svg'}
class DialogueTransferFigureChecks(unittest.TestCase):
 production=False
 @classmethod
 def setUpClass(cls):
  cls.data={t:f.compute(t,cls.production) for t in f.TOPICS};cls.trees={(t,l,m):ET.parse(ROOT/f'public/examples/nlp/{t}/{l}{"-mobile" if m else ""}.svg').getroot() for t in f.TOPICS for l in ['en','zh'] for m in [False,True]}
 def test_exact_current_bilingual_program_and_data(self):
  for t,d in self.data.items():self.assertTrue(f.drawing.drawing.equivalent(d,json.loads((ROOT/f'public/examples/nlp/{t}/data.json').read_text())))
 def test_renderer_and_accessible_dimensions(self):
  for (t,l,m),svg in self.trees.items():
   path=ROOT/f'public/examples/nlp/{t}/{l}{"-mobile" if m else ""}.svg';self.assertEqual(path.read_text(),f.render(t,self.data[t],l=='zh',m));self.assertEqual(svg.attrib['role'],'img');self.assertEqual(svg.attrib['aria-labelledby'],'title desc');self.assertEqual(float(svg.attrib['viewBox'].split()[2]),360 if m else 640)
   for tag in ['title','desc']:self.assertTrue(svg.find('s:'+tag,NS).text)
 def test_all_numeric_bars_have_correct_length_and_label(self):
  for (t,l,m),svg in self.trees.items():
   seen=set()
   for bar in svg.findall('.//s:rect[@data-metric]',NS):
    a=bar.attrib;key=a['data-metric'];seen.add(key);value=self.data[t]['metrics'][key];maximum=float(a['data-maximum']);self.assertGreaterEqual(value,0);self.assertLessEqual(value,maximum);self.assertAlmostEqual(float(a['data-value']),value,places=13);self.assertAlmostEqual(float(a['width']),float(a['data-track-width'])*value/maximum,places=7);self.assertEqual(svg.find(f'.//s:text[@data-label="{key}"]',NS).text,f'{value:.6f}')
   self.assertEqual(seen,set(self.data[t]['metrics']))
 def test_only_current_input_mode_is_used(self):
  from unittest.mock import patch
  with patch.object(Path,'read_text',side_effect=FileNotFoundError('missing requested article')):
   with self.assertRaises(FileNotFoundError):f.compute('dialogue-systems',production=True)
 def visible(self,svg,attribute,value):
  return ' '.join(n.text or '' for n in svg.findall(f'.//s:text[@{attribute}="{value}"]',NS))
 def test_signed_numbers_and_trace_encodings(self):
  for (t,l,mobile),svg in self.trees.items():
   d=self.data[t];numbers=svg.findall('.//s:text[@data-number]',NS)
   self.assertEqual({n.attrib['data-number'] for n in numbers},set(d['numbers']))
   for key,value in d['numbers'].items():self.assertTrue(self.visible(svg,'data-number',key).endswith(f'{value:.6f}'))
   traces=svg.findall('.//s:polyline[@data-trace]',NS);self.assertEqual({n.attrib['data-trace'] for n in traces},set(d['traces']))
   for line in traces:
    a=line.attrib;values=d['traces'][a['data-trace']];points=[[float(z) for z in pair.split(',')] for pair in a['points'].split()];self.assertEqual(len(values),len(points))
    x,y,w,h,maximum=[float(a['data-'+k]) for k in ('x','y','width','height','maximum')]
    for i,(value,point) in enumerate(zip(values,points)):
     self.assertTrue(0<=value<=maximum);np.testing.assert_allclose(point,[x+i*w/(len(values)-1),y+h-h*value/maximum],rtol=0,atol=6e-9)
 def test_dialogue_query_and_conflict(self):
  d=self.data['dialogue-systems'];v=d['numbers'];np.testing.assert_allclose(d['traces']['north_belief'],[.5,.9,.5,.9])
  for key,value in [('half:handoff',-.2),('half:offer:0',-1),('half:offer:1',-1),('half:ask',.5),('north:offer:0',.6),('north:ask',-.1+.82*(39/41)-.18*.2)]:self.assertAlmostEqual(v[key],value)
  self.assertEqual(d['metrics'],dict(joint=0,slot=.5))
 def test_semantic_spurious_program_and_answer_marginal(self):
  d=self.data['semantic-parsing'];v=d['metrics'];np.testing.assert_allclose([v[f'initial:{i}'] for i in range(3)],np.exp([0,1,2])/np.exp([0,1,2]).sum());self.assertAlmostEqual(d['numbers']['world_a_loss'],0,delta=1e-14)
  loss=d['traces']['both_worlds_loss'];self.assertEqual(len(loss),101);self.assertTrue(all(a>=b for a,b in zip(loss,loss[1:])));self.assertAlmostEqual(loss[0],1.2038029822221903);self.assertAlmostEqual(loss[-1],.019388898120161487)
  self.assertAlmostEqual(v['answer:1'],3/7);self.assertAlmostEqual(v['answer:2'],4/7);self.assertEqual(d['result']['marginal_vs_program']['program_answer'],1);self.assertEqual(d['result']['marginal_vs_program']['marginal_answer'],2)
 def test_multilingual_identifiability_sampling_and_aggregation(self):
  d=self.data['multilingual-nlp'];v=d['metrics'];self.assertEqual(v['raw'],0);self.assertEqual(v['aligned'],1);self.assertEqual(d['numbers']['rank'],1);self.assertGreater(d['numbers']['distorted_error'],0);self.assertFalse(d['result']['nonidentifiable']['unique'])
  np.testing.assert_allclose([v[f'sampling:{i}'] for i in range(3)],[1/101,1/(1+100**.3),.5]);self.assertAlmostEqual(v['micro'],91/110);self.assertEqual(v['macro'],.5)
  seed=np.array([[1,0]]);other=np.array([[0,1]]);identity=np.eye(2);reflection=np.diag([1,-1]);np.testing.assert_array_equal(seed@identity,seed@reflection);np.testing.assert_array_equal(other@identity,[[0,1]]);np.testing.assert_array_equal(other@reflection,[[0,-1]])
  for (t,l,m),svg in self.trees.items():
   if t=='multilingual-nlp':
    self.assertIn('[0,1] → [0,1]',self.visible(svg,'data-map','identity'));self.assertIn('[0,1] → [0,−1]',self.visible(svg,'data-map','reflection'))
 def test_low_resource_negative_transfer_and_variance(self):
  d=self.data['low-resource-languages'];v=d['metrics'];n=d['numbers']
  for key,value in [('scratch:micro',.65),('scratch:macro',.625),('transfer:micro',.8),('transfer:macro',.5)]:self.assertAlmostEqual(v[key],value)
  np.testing.assert_allclose([v[f'posterior:{i}'] for i in range(3)],[.9,.6,.45]);np.testing.assert_allclose([n[f'variance:{i}'] for i in range(3)],[.03,.06,.0495]);self.assertEqual(n['strong_common'],1);self.assertEqual(n['strong_rare'],0)
if __name__=='__main__':unittest.main()
