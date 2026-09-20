"""Actual token counts, probability semantics and synthetic fit geometry."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks,NS
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('token_figures',ROOT/'scripts/render-tokenization-scaling-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)


class TokenizationScalingFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_bpe_counts_and_overlap(self):
  d=self.data['tokenizer-bpe'];lengths=d['plots']['length']['series'][0]['values']
  self.assertEqual((lengths[0],lengths[-1]),(95,36));self.assertTrue(np.all(np.diff(lengths)<0))
  self.assertEqual(d['bars']['overlap']['values'],[2,1]);self.assertEqual(''.join(d['tokens']['heldout']),'lowest</w>')
 def test_real_tokenizer_lengths_and_distinct_information(self):
  d=self.data['sentencepiece'];r=d['result'];models=r['models']
  self.assertEqual(r['version'],'0.2.1');self.assertEqual(d['bars']['length']['values'],[2,5,2]);self.assertEqual(d['bars']['vocab']['values'],[28,29,48])
  self.assertEqual(d['tokens']['raw'].count('SPACE'),2);self.assertEqual(d['tokens']['normalized'].count('SPACE'),1)
  self.assertEqual(models['identity']['decoded'],models['identity']['text']);self.assertNotEqual(models['unigram']['decoded'],models['unigram']['text'])
  self.assertEqual(d['numbers']['unknown'],1);self.assertTrue(all(m['reloaded_ids_equal'] for m in models.values()))
 def test_unigram_marginal_and_expected_length(self):
  d=self.data['tokenizer-unigram'];scores=d['bars']['scores']['values'];counts=d['bars']['expected']['values']
  self.assertAlmostEqual(sum(scores),.42);self.assertAlmostEqual(d['numbers']['posterior'],5/7)
  np.testing.assert_allclose(counts,[2/7,2/7,5/7]);self.assertAlmostEqual(counts[0]+counts[1]+2*counts[2],2)
  self.assertTrue(np.all(np.diff(d['plots']['em']['series'][0]['values'])<=1e-12))
 def test_scaling_holdout_and_constructed_shift(self):
  d=self.data['scaling-laws'];r=d['result'];self.assertEqual(d['plots']['fit']['x'],list(range(8)))
  self.assertEqual(d['plots']['shift']['x'],[6,7]);np.testing.assert_allclose(r['changed_regime'],np.array(r['synthetic_loss'][6:])+.3)
  for i,target in enumerate([r['synthetic_loss'][6:],r['changed_regime']]):
   self.assertAlmostEqual(d['bars']['error']['values'][i],np.sqrt(np.mean((np.array(r['fitted'][6:])-target)**2)))
  self.assertAlmostEqual(d['numbers']['alpha'],.502);self.assertLess(d['bars']['error']['values'][0],.004);self.assertGreater(d['bars']['error']['values'][1],.29)
 def test_tokens_preserve_order_and_never_overlap(self):
  for (topic,lang,mobile),svg in self.trees.items():
   for key,expected in self.data[topic]['tokens'].items():
    nodes=[n for n in svg.findall('.//s:text',NS) if n.attrib.get('data-token','').startswith(key+':')]
    self.assertEqual([n.text for n in nodes],expected);boxes=[]
    for i,n in enumerate(nodes):
     box=svg.find(f'.//s:rect[@data-token-box="{key}:{i}"]',NS);self.assertIsNotNone(box)
     x,y,w,h=[float(box.attrib[k]) for k in ['x','y','width','height']]
     self.assertGreaterEqual(x,20);self.assertLessEqual(x+w,(360 if mobile else 640)-20)
     self.assertAlmostEqual(float(n.attrib['x']),x+w/2)
     for bx,by,bw,bh in boxes:self.assertTrue(x>=bx+bw or bx>=x+w or y>=by+bh or by>=y+h)
     boxes.append((x,y,w,h))


if __name__=='__main__':unittest.main(verbosity=2)
