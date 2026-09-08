import itertools
import math
import unittest
import tokenization as m


class TokenizationChecks(unittest.TestCase):
    def test_every_policy_preserves_the_original_with_gaps(self):
        for text in ['', '  a\t b\n', 'Café 研究', 'e\u0301', '👩\u200d💻', "Mina's café—AI"]:
            for policy in ['codepoint','whitespace','regex']:
                trace=m.tokenize(text,policy)
                self.assertEqual(m.reconstruct(trace),text)
                for row in trace['tokens']:
                    a,b=row['codepoint_span'];c,d=row['utf8_span']
                    self.assertEqual(text[a:b],row['text'])
                    self.assertEqual(text.encode('utf-8')[c:d].decode('utf-8'),row['text'])

    def test_utf8_and_codepoint_offsets_have_independent_known_values(self):
        rows=m.tokenize('Café 研究','whitespace')['tokens']
        self.assertEqual([r['codepoint_span'] for r in rows],[[0,4],[5,7]])
        self.assertEqual([r['utf8_span'] for r in rows],[[0,5],[6,12]])
        emoji=m.tokenize('👩\u200d💻','codepoint')['tokens']
        self.assertEqual([r['utf8_span'] for r in emoji],[[0,4],[4,7],[7,11]])

    def test_whitespace_and_regex_policies_make_different_decisions(self):
        text="Mina's café—AI 3.50 研究生命"
        self.assertEqual([r['text'] for r in m.tokenize(text,'whitespace')['tokens']], ["Mina's",'café—AI','3.50','研究生命'])
        self.assertEqual([r['text'] for r in m.tokenize(text,'regex')['tokens']], ["Mina's",'café','—','AI','3','.','50','研究生命'])

    def test_combining_marks_are_not_silently_normalized_or_called_graphemes(self):
        trace=m.tokenize('e\u0301','regex')
        self.assertEqual([r['text'] for r in trace['tokens']],['e','\u0301'])
        self.assertEqual(m.reconstruct(trace),'e\u0301');self.assertNotEqual(m.reconstruct(trace),'é')
        self.assertEqual(len(m.tokenize('👩\u200d💻','codepoint')['tokens']),3)

    def test_reconstruction_depends_on_preserved_gaps(self):
        trace=m.tokenize('  a\t b\n','whitespace')
        self.assertEqual([r['gap'] for r in trace['tokens']],['  ','\t ']);self.assertEqual(trace['tail'],'\n')
        self.assertNotEqual(''.join(r['text'] for r in trace['tokens']),trace['raw'])
        trace['tokens'][0]['text']='x';self.assertEqual(m.reconstruct(trace),'  x\t b\n')

    def test_invalid_spans_strings_and_modes_are_rejected(self):
        for spans in [[(-1,1)],[(0,0)],[(0,4)],[(1,2),(0,1)],[(0,2),(1,3)],[(True,2)],[(0,1.5)],['ab']]:
            with self.assertRaises(ValueError):m.trace_spans('abc',spans)
        for text in [None,13,'\ud800']:
            with self.assertRaises(ValueError):m.tokenize(text,'regex')
        with self.assertRaises(ValueError):m.tokenize('abc','unknown')

    def test_longest_match_can_lose_to_global_additive_cost(self):
        lexicon={'研究':1.,'研究生':.5,'生命':1.,'命':4.}
        greedy=m.segment('研究生命',lexicon,method='longest');best=m.segment('研究生命',lexicon)
        self.assertEqual([r['text'] for r in greedy['tokens']],['研究生','命'])
        self.assertEqual([r['text'] for r in best['tokens']],['研究','生命'])
        self.assertEqual(greedy['total_cost'],4.5);self.assertEqual(best['total_cost'],2.)

    def test_optimal_cost_matches_exhaustive_cut_patterns(self):
        lexicon={'a':1.,'ab':.5,'ba':.75,'aba':.25};fallback=2.
        for size in range(1,7):
            for letters in itertools.product('ab',repeat=size):
                text=''.join(letters);costs=[]
                for cuts in itertools.product([False,True],repeat=size-1):
                    ends=[i+1 for i,cut in enumerate(cuts) if cut]+[size];start=0;parts=[]
                    for end in ends:parts.append(text[start:end]);start=end
                    if all(word in lexicon or len(word)==1 for word in parts):
                        costs.append(math.fsum(lexicon.get(word,fallback) for word in parts))
                result=m.segment(text,lexicon,unknown_cost=fallback)
                self.assertTrue(math.isclose(result['total_cost'],min(costs),rel_tol=1e-12,abs_tol=1e-12))
                self.assertEqual(m.reconstruct(result),text)

    def test_fallback_is_available_beside_long_matches(self):
        result=m.segment('abc',{'abc':20.,'bc':1.},unknown_cost=2.)
        self.assertEqual([r['text'] for r in result['tokens']],['a','bc'])
        self.assertEqual(result['fallback_count'],1);self.assertEqual(result['total_cost'],3.)
        self.assertEqual(result['tokens'][0]['utf8_span'],[0,1])

    def test_single_dictionary_character_is_not_duplicated_as_unknown(self):
        result=m.segment('a',{'a':3.},unknown_cost=1.)
        self.assertEqual(result['total_cost'],3.);self.assertEqual(result['fallback_count'],0)
        self.assertEqual(result['candidate_edges_examined'],1)

    def test_ties_are_deterministic_and_dictionary_order_does_not_change_them(self):
        a={'a':1.,'b':1.,'ab':2.};b=dict(reversed(list(a.items())))
        self.assertEqual(m.segment('ab',a),m.segment('ab',b))
        self.assertEqual([r['text'] for r in m.segment('ab',a)['tokens']],['ab'])
        self.assertEqual(m.segment('',a)['total_cost'],0.);self.assertEqual(m.segment('',a)['tokens'],[])

    def test_hand_scored_exact_token_spans_and_empty_convention(self):
        predicted=m.trace_spans('abcd',[(0,2),(2,4)]);gold=m.trace_spans('abcd',[(0,1),(1,2),(2,4)])
        score=m.token_span_score(predicted,gold)
        self.assertEqual(score['exact_spans'],1);self.assertEqual(score['precision'],.5)
        self.assertAlmostEqual(score['recall'],1/3);self.assertEqual(score['f1'],.4)
        self.assertEqual(m.token_span_score(m.trace_spans('',[]),m.trace_spans('',[]))['f1'],0.)
        with self.assertRaises(ValueError):m.token_span_score(predicted,m.trace_spans('ABCD',[(0,4)]))

    def test_byte_pieces_can_be_invalid_even_when_the_join_is_valid(self):
        result=m.demo()['byte_units']
        self.assertEqual(result['bytes'],[67,97,102,195,169]);self.assertEqual(result['codepoints'],4)
        self.assertEqual(result['individually_valid_utf8'],[True,True,True,False,False]);self.assertTrue(result['joined_decodes'])

    def test_demo_keeps_declared_gold_and_greedy_failure_separate(self):
        result=m.demo();self.assertTrue(all(result['roundtrips'].values()))
        self.assertEqual(result['declared_gold_scores']['longest']['f1'],0.)
        self.assertEqual(result['declared_gold_scores']['optimal']['f1'],1.)

    def test_dictionary_limits_and_invalid_costs_are_explicit(self):
        for lexicon in [{},{'':1},{'a b':1},{'a':-1},{'a':True},{'a':float('nan')},{'a':float('inf')},{'a'*65:1}]:
            with self.assertRaises(ValueError):m.segment('a',lexicon)
        for text in ['a b','a'*257]:
            with self.assertRaises(ValueError):m.segment(text,{'a':1})
        for cost in [0,-1,True,float('inf')]:
            with self.assertRaises(ValueError):m.segment('a',{'a':1},cost)
        with self.assertRaises(ValueError):m.segment('a',{'a':1},method='unknown')
        for method in ['optimal','longest']:
            with self.assertRaises(ValueError):m.segment('aa',{'a':1e308},method=method)


if __name__=='__main__':unittest.main()
