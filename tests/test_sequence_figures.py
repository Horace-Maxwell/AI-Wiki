"""Current MDX numeric binding and encodings for the four 011c figures."""
from pathlib import Path
import importlib.util,json,math,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('figures',ROOT/'scripts/render-sequence-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f);NS={'s':'http://www.w3.org/2000/svg'}
class SequenceFigureChecks(unittest.TestCase):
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
 def test_every_trace_point_uses_the_current_program(self):
  for (t,l,m),svg in self.trees.items():
   for key,values in self.data[t]['traces'].items():
    node=svg.find(f'.//s:polyline[@data-trace="{key}"]',NS);a=node.attrib;points=[list(map(float,p.split(','))) for p in a['points'].split()];self.assertEqual(len(points),len(values));x=float(a['data-x']);y=float(a['data-y']);width=float(a['data-width']);height=float(a['data-height']);maximum=float(a['data-maximum'])
    for i,(px,py) in enumerate(points):self.assertAlmostEqual(px,x+i*width/(len(values)-1),places=7);self.assertAlmostEqual(py,y+height-height*values[i]/maximum,places=7);self.assertGreaterEqual(py,y);self.assertLessEqual(py,y+height)
 def test_alignment_positions_update_and_order_symmetry(self):
  d=self.data['machine-translation'];v=d['metrics'];np.testing.assert_allclose([v[f'hand:{i}'] for i in range(3)],[5/21,8/21,8/21])
  self.assertAlmostEqual(v['null_after'],3/10);self.assertAlmostEqual(v['word_after'],12/19)
  self.assertAlmostEqual(v['order:0'],.25);self.assertEqual(v['order:0'],v['order:1'])
  self.assertTrue((np.diff(d['traces']['training_negative_log_likelihood'])<=1e-12).all())
 def test_seq2seq_shows_actual_training_predictions_and_only_endpoints(self):
  d=self.data['seq2seq'];self.assertEqual(d['traces'],{});self.assertEqual(d['result']['training_pairs'],15);self.assertEqual(d['metrics']['training_exact'],1)
  for (t,l,m),svg in self.trees.items():
   if t!='seq2seq':continue
   for i,row in enumerate(d['shownPredictions']):
    self.assertIn(row,d['result']['predictions'])
    self.assertEqual(svg.find(f'.//s:text[@data-source="{i}"]',NS).text,('Source: ' if l=='en' else '源：')+f.tokens(row['source']))
    self.assertEqual(svg.find(f'.//s:text[@data-gold="{i}"]',NS).text,('Gold: ' if l=='en' else '目标：')+f.tokens(row['target']+[2]))
    self.assertEqual(svg.find(f'.//s:text[@data-greedy="{i}"]',NS).text,('Greedy: ' if l=='en' else '贪心：')+f.tokens(row['greedy']['tokens']))
    self.assertEqual(svg.find(f'.//s:text[@data-terminated="{i}"]',NS).text,('Terminated: ' if l=='en' else '已终止：')+str(row['greedy']['terminated']).lower())
 def test_teacher_shift_padding_and_gradient_scope(self):
  d=self.data['teacher-forcing'];a=d['paddingExample'];v=d['metrics'];self.assertEqual(a['inputs'],[[3,0,1],[3,4,4]]);self.assertEqual(a['targets'],[[0,1,2],[2,-1,-1]]);self.assertEqual(a['mask'],[[1,1,1],[1,0,0]]);self.assertEqual(a['validTokens'],4)
  self.assertEqual(v['short_loss'],v['padded_loss']);self.assertAlmostEqual(v['gradient_difference'],.018125263551190252)
  for (t,l,m),svg in self.trees.items():
   if t!='teacher-forcing':continue
   for i in range(2):
    for key,en,zh in [('inputs','Input: ','输入：'),('targets','Target: ','目标：'),('mask','Mask: ','掩码：')]:
     expected=' '.join(map(str,a[key][i])) if key=='mask' else f.tokens(a[key][i])
     self.assertEqual(svg.find(f'.//s:text[@data-padding="{key}:{i}"]',NS).text,(en if l=='en' else zh)+expected)
 def test_recovery_periodicity_and_sampled_target(self):
  d=self.data['exposure-bias'];v=d['metrics'];tr=d['traces'];self.assertEqual(tr['periodic'],[0,1,0,1,0,1,0])
  np.testing.assert_allclose(tr['no_recovery'],1-.9**np.arange(21),atol=1e-15);np.testing.assert_allclose(tr['recovery'],.2*(1-.5**np.arange(21)),atol=1e-15)
  for i,row in enumerate(d['result']['schedules']):self.assertAlmostEqual(v[f'gold_nll:{i}'],-math.log(1-row['model_prefix_probability']/2))
  self.assertEqual(v['gold_nll:0'],0);self.assertEqual(math.copysign(1,v['gold_nll:0']),1)
  self.assertAlmostEqual(v['data_error'],.1);self.assertAlmostEqual(v['model_error'],.26)
if __name__=='__main__':unittest.main()
