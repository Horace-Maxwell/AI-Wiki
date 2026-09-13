import unittest
import asr as m

class ASRChecks(unittest.TestCase):
 def test_exact_transcript_has_no_errors(self):
  r=m.evaluate(['hello world'],['hello world']);self.assertEqual(r['micro_error_rate'],0);self.assertEqual(r['sentence_error_rate'],0)
 def test_each_edit_count_and_reconstructed_alignment(self):
  r=m.align(['a','b','c'],['a','X','c','d']);self.assertEqual(r['counts'],dict(C=2,S=1,D=0,I=1));self.assertEqual(r['error_rate'],2/3)
  self.assertEqual([s['reference'] for s in r['path'] if s['reference'] is not None],['a','b','c']);self.assertEqual([s['hypothesis'] for s in r['path'] if s['hypothesis'] is not None],['a','X','c','d'])
 def test_deletion_and_empty_hypothesis(self):
  r=m.align(['a','b'],[]);self.assertEqual(r['counts']['D'],2);self.assertEqual(r['error_rate'],1)
 def test_insertion_error_rate_exceeds_one(self):self.assertEqual(m.demo()['above_one']['micro_error_rate'],2)
 def test_empty_reference_is_not_silently_zero(self):
  r=m.demo()['empty'];self.assertIsNone(r['utterances'][0]['error_rate']);self.assertEqual(r['micro_error_rate'],2);self.assertEqual(r['macro_error_rate'],0);self.assertEqual(r['macro_defined'],1);self.assertEqual(r['empty_reference_insertions'],2)
 def test_all_empty_denominator_undefined(self):
  r=m.demo()['all_empty'];self.assertIsNone(r['micro_error_rate']);self.assertIsNone(r['macro_error_rate']);self.assertEqual(r['errors'],1)
 def test_micro_macro_rank_reversal(self):
  r=m.demo();self.assertAlmostEqual(r['A']['micro_error_rate'],1/11);self.assertAlmostEqual(r['B']['micro_error_rate'],2/11);self.assertEqual(r['A']['macro_error_rate'],.5);self.assertEqual(r['B']['macro_error_rate'],.1)
 def test_word_and_character_units_differ(self):
  r=m.demo()['units'];self.assertEqual(r['word']['micro_error_rate'],2);self.assertEqual(r['character']['micro_error_rate'],0)
 def test_explicit_normalization_and_nfc(self):
  r=m.demo()['normalization'];self.assertEqual(r['raw']['micro_error_rate'],1);self.assertEqual(r['normalized']['micro_error_rate'],0);self.assertEqual(m.tokens('e\u0301','character'),['é']);self.assertEqual(m.tokens("don't",normalize=True),["don't"])
 def test_sclite_costs_change_error_breakdown(self):
  r=m.demo()['cost_policy'];self.assertEqual(r['unit']['counts']['S'],2);self.assertEqual(r['sclite_weights']['counts']['S'],0);self.assertEqual(r['sclite_weights']['counts']['D'],1);self.assertEqual(r['sclite_weights']['counts']['I'],1);self.assertEqual(r['sclite_weights']['cost'],6)
 def test_small_error_can_reverse_instruction(self):self.assertEqual(m.demo()['semantic_counterexample']['micro_error_rate'],1/3)
 def test_reject_invalid_inputs(self):
  for refs,hyp in [([],[]),(['a'],[]),(['a']*17,['a']*17)]:
   with self.assertRaises(ValueError):m.evaluate(refs,hyp)
  for x in ['a '*129,7]:
   with self.assertRaises(ValueError):m.tokens(x)
  with self.assertRaises(ValueError):m.align(['a'],['b'],(0,1,1))
  with self.assertRaises(ValueError):m.tokens('a',unit='phoneme')
