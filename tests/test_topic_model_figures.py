"""Current MDX numeric binding and encodings for the two 011b figures."""
from pathlib import Path
import importlib.util,json,math,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('figures',ROOT/'scripts/render-topic-model-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f);NS={'s':'http://www.w3.org/2000/svg'}
class TopicModelFigureChecks(unittest.TestCase):
 production=False
 @classmethod
 def setUpClass(cls):
  cls.data={t:f.compute(t,cls.production) for t in f.TOPICS};cls.trees={(t,l,m):ET.parse(ROOT/f'public/examples/nlp/{t}/{l}{"-mobile" if m else ""}.svg').getroot() for t in f.TOPICS for l in ['en','zh'] for m in [False,True]}
 def test_exact_current_bilingual_program_and_data(self):
  for t,d in self.data.items():self.assertTrue(f.drawing.drawing.equivalent(d,json.loads((ROOT/f'public/examples/nlp/{t}/data.json').read_text())))
 def test_renderer_and_accessible_dimensions(self):
  for (t,l,m),svg in self.trees.items():
   path=ROOT/f'public/examples/nlp/{t}/{l}{"-mobile" if m else ""}.svg';self.assertEqual(path.read_text(),f.render(t,json.loads((ROOT/f'public/examples/nlp/{t}/data.json').read_text()),l=='zh',m));self.assertEqual(svg.attrib['role'],'img');self.assertEqual(svg.attrib['aria-labelledby'],'title desc');self.assertEqual(float(svg.attrib['viewBox'].split()[2]),360 if m else 640)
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
 def test_topic_ranks_are_unrenormalized_probabilities(self):
  d=self.data['topic-models'];r=d['result']
  for k,indices in enumerate(d['topWords']):
   self.assertEqual(len(indices),3);self.assertAlmostEqual(sum(r['phi'][k]),1)
   for i in indices:self.assertEqual(d['metrics'][f'word:{k}:{i}'],r['phi'][k][i])
   self.assertEqual(indices,sorted(range(6),key=lambda j:(-r['phi'][k][j],j))[:3])
 def test_plsa_hand_update_and_evaluation_denominator(self):
  r=self.data['topic-models']['result'];np.testing.assert_allclose(r['hand']['theta_after'],[[109/156,47/156]]);self.assertAlmostEqual(r['hand']['responsibilities'][0][0][0],12/13);self.assertEqual(r['held_out']['tokens'],5);self.assertEqual(r['unigram']['tokens'],5);self.assertLess(r['held_out']['perplexity'],r['unigram']['perplexity'])
 def test_lda_removal_and_constructed_label_exchange(self):
  v=self.data['latent-dirichlet-allocation']['metrics'];self.assertAlmostEqual(v['removed'],9/11);self.assertAlmostEqual(v['not_removed'],25/28);self.assertAlmostEqual(v['prediction_mean'],.82);self.assertAlmostEqual(v['parameter_mean'],.5)
 def test_lda_predictive_vectors_and_nonsmooth_sample_trace(self):
  d=self.data['latent-dirichlet-allocation'];r=d['result'];self.assertEqual(r['exact']['states'],256);self.assertEqual(r['sample']['kept'],70)
  for name in ['exact','sample']:self.assertAlmostEqual(sum(d['metrics'][f'{name}:{i}'] for i in range(4)),1)
  self.assertTrue((np.diff(d['traces']['negative_log_joint'])>0).any());self.assertEqual(len(d['traces']['negative_log_joint']),401)
if __name__=='__main__':unittest.main()
