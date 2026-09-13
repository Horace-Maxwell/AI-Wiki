"""Current MDX numeric binding and encodings for the four 011d figures."""
from pathlib import Path
import importlib.util,json,math,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('figures',ROOT/'scripts/render-nlp-task-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f);NS={'s':'http://www.w3.org/2000/svg'}
class NLPTaskFigureChecks(unittest.TestCase):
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
   with self.assertRaises(FileNotFoundError):f.compute('text-summarization',production=True)
 def visible(self,svg,attribute,value):
  return ' '.join(n.text or '' for n in svg.findall(f'.//s:text[@{attribute}="{value}"]',NS))
 def test_summary_selection_budget_and_negation(self):
  d=self.data['text-summarization'];r=d['result'];v=d['metrics'];self.assertEqual(r['summary']['source_order'],[0,2]);self.assertAlmostEqual(sum(v[f'centrality:{i}'] for i in range(5)),1)
  self.assertEqual(v['budget_fraction'],2/3);self.assertEqual(v['negation_f1'],12/13);self.assertEqual(v['summary_f1'],7/12)
  for (t,l,m),svg in self.trees.items():
   if t!= 'text-summarization':continue
   for key in ['reference','candidate']:self.assertEqual(self.visible(svg,'data-negation',key),r['negation_example'][key])
   for i in range(5):self.assertEqual(svg.find(f'.//s:rect[@data-metric="centrality:{i}"]',NS).attrib['fill'],f.BLUE if i in [0,2] else f.GRAY)
 def test_qa_metrics_and_exact_source(self):
  d=self.data['question-answering'];v=d['metrics'];e=d['evidence']
  self.assertEqual(v['depth1:support_recall'],.5);self.assertEqual(v['depth2:support_recall'],1)
  self.assertEqual(v['depth1:accuracy_when_answered'],v['depth2:accuracy_when_answered']);self.assertGreater(v['retrieval:0'],v['retrieval:1'])
  original=next(x['text'] for x in d['result']['documents'] if x['id']==e['document_id']);self.assertTrue(0<=e['start']<e['end']<=len(original));self.assertEqual(original[e['start']:e['end']],e['quote'])
  for (t,l,m),svg in self.trees.items():
   if t=='question-answering':self.assertEqual(self.visible(svg,'data-evidence','quote'),e['quote']);self.assertEqual(self.visible(svg,'data-evidence','location'),f"{e['document_id']}: [{e['start']},{e['end']})")
 def test_reading_normalization_offsets_and_decision(self):
  d=self.data['reading-comprehension'];v=d['metrics'];np.testing.assert_allclose([v[f'legal:{i}'] for i in range(6)],np.array([2,4,1,4,4,1])/16)
  self.assertAlmostEqual(v['illegal_mass'],11/18);self.assertEqual(d['result']['answer']['character_span'],[23,28])
  self.assertAlmostEqual(v['combined_span_probability'],3/(3+math.e));self.assertAlmostEqual(v['decision_null_probability'],math.e/(3+math.e));self.assertEqual(d['decisionExample']['decoder'],'abstained')
  for (t,l,m),svg in self.trees.items():
   if t=='reading-comprehension':self.assertEqual(self.visible(svg,'data-answer','evidence'),'Cedar: [23,28)')
 def test_nli_counts_and_bidirectional_countermodels(self):
  d=self.data['natural-language-inference'];r=d['result'];v=d['metrics'];self.assertEqual(v['rule_and_fact'],1);self.assertEqual(v['converse'],.5);self.assertEqual(v['role_reversal'],.5);self.assertAlmostEqual(v['no_existential_import'],5/9)
  self.assertEqual(r['cases']['inconsistent_premise']['premise_worlds'],0);self.assertEqual(r['role_reversal_text']['shortcut'],'entailment')
  for (t,l,m),svg in self.trees.items():
   if t!='natural-language-inference':continue
   for key in ['premise','hypothesis']:self.assertEqual(self.visible(svg,'data-role',key),r['role_reversal_text'][key])
   for key in v:
    row=r['cases'][key];text=self.visible(svg,'data-case',key)
    for count in ['supporting_worlds','premise_worlds','refuting_worlds']:self.assertIn(str(row[count]),text)
if __name__=='__main__':unittest.main()
