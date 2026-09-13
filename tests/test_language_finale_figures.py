"""Current MDX numeric binding and encodings for the three 011f figures."""
from pathlib import Path
import importlib.util,json,math,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('figures',ROOT/'scripts/render-language-finale-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f);NS={'s':'http://www.w3.org/2000/svg'}
class LanguageFinaleFigureChecks(unittest.TestCase):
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
   with self.assertRaises(FileNotFoundError):f.compute('chinese-nlp',production=True)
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
 def test_chinese_policy_closure_and_expected_counts(self):
  d=self.data['chinese-nlp'];r=d['result'];v=d['metrics'];self.assertEqual(v['word:f1'],2/5);self.assertAlmostEqual(v['boundary:f1'],2/3)
  np.testing.assert_allclose([v[k] for k in ('seeds','coarse','fine')],[1.05,3.0696,2.267625]);self.assertAlmostEqual(d['numbers']['partial'],.8599875);self.assertEqual(d['numbers']['points'],3);self.assertEqual(d['numbers']['utf16'],4)
  for (t,l,m),svg in self.trees.items():
   if t!='chinese-nlp':continue
   self.assertEqual(self.visible(svg,'data-example','text'),r['text']);self.assertEqual(self.visible(svg,'data-example','unicode'),r['code_points']['text'])
   for key in ('coarse','fine'):
    self.assertTrue(self.visible(svg,'data-policy',key).endswith(' / '.join(r['policies'][key])));self.assertTrue(self.visible(svg,'data-closure',key).endswith(', '.join(map(str,r['single_seed'][key]))))
 def test_evaluation_rankings_and_paired_signed_differences(self):
  d=self.data['language-evaluation'];v=d['metrics'];n=d['numbers']
  np.testing.assert_allclose([v[k] for k in ('A:macro','B:macro','A:score','B:score')],[.5,.7,10/12,.5]);np.testing.assert_allclose([n['delta:'+k] for k in ('00','01','10','11')],[.6,1/3,1/3,-1]);self.assertAlmostEqual(n['mean'],1/15);self.assertEqual(n['positive'],.75)
  np.testing.assert_allclose([v['setting:'+str(i)] for i in range(3)],[0,1,5/11]);self.assertAlmostEqual(v['negation'],.775790,delta=5e-7)
  for (t,l,m),svg in self.trees.items():
   if t=='language-evaluation':
    for key in ('reference','candidate'):self.assertEqual(self.visible(svg,'data-negation',key),d['result']['negation'][key])
 def test_pragmatic_cost_and_normalization(self):
  d=self.data['computational-pragmatics'];v=d['metrics'];n=d['numbers'];np.testing.assert_allclose([v[k] for k in ('literal:0','literal:1','listener:0','listener:1')],[.5,.5,.4,.6]);np.testing.assert_allclose([n[k] for k in ('speaker_square','speaker_circle','evidence')],[1/3,.5,5/18])
  for i,cost in enumerate([0,.5,1,2,4]):self.assertAlmostEqual(v['cost:'+str(i)],.5/(.5+1/(1+2*math.exp(-cost))))
  self.assertEqual(v['only_red'],.5);self.assertAlmostEqual(v['strong'],33/35)
if __name__=='__main__':unittest.main()
