import unittest
import stemming_lemmatization as m


class MorphologyChecks(unittest.TestCase):
    def test_y_alternates_by_preceding_consonant_status(self):
        self.assertEqual(m.consonants('y'),[True]);self.assertEqual(m.consonants('by'),[True,False])
        self.assertEqual(m.consonants('toy'),[True,False,True])
        self.assertEqual(m.consonants('syzygy'),[True,False,True,False,True,False])
        self.assertEqual(m.consonants('yyy'),[True,False,True])

    def test_measure_counts_vowel_to_consonant_transitions(self):
        for word,expected in [('',0),('a',0),('ab',1),('aba',1),('abab',2),('ababa',2),('yyy',1),('syzygy',2)]:
            self.assertEqual(m.measure(word),expected)
        self.assertFalse(m.vowel_present('tr'));self.assertTrue(m.vowel_present('by'))

    def test_double_and_cvc_conditions_are_not_just_suffix_strings(self):
        self.assertTrue(m.double_consonant('hopp'));self.assertFalse(m.double_consonant('see'))
        self.assertTrue(m.cvc('hop'));self.assertFalse(m.cvc('box'));self.assertFalse(m.cvc('toy'))
        self.assertFalse(m.cvc('snow'));self.assertFalse(m.cvc('ab'))

    def test_step1a_selects_longest_suffix_and_keeps_ss(self):
        self.assertEqual(m.step1a('dresses'),'dress');self.assertEqual(m.step1a('dress'),'dress')
        self.assertEqual(m.step1a('parties'),'parti');self.assertEqual(m.step1a('dogs'),'dog')
        self.assertEqual(m.step1a('s'),'')

    def test_eed_does_not_fall_through_to_ed_when_measure_fails(self):
        self.assertEqual(m.step1b('seed'),'seed');self.assertEqual(m.step1b('agreed'),'agree')
        self.assertEqual(m.step1b('red'),'red');self.assertEqual(m.step1b('playing'),'play')

    def test_step1b_repairs_are_conditional_and_mutually_exclusive(self):
        expected={'hopping':'hop','hoping':'hope','filing':'file','filling':'fill',
                  'buzzing':'buzz','missing':'miss','troubled':'trouble','seated':'seate'}
        for word,wanted in expected.items():self.assertEqual(m.step1b(word),wanted)
        self.assertEqual(m.stem('seated'),'seat')  # Step5a later removes the inserted e.

    def test_final_y_needs_a_vowel_in_the_remaining_stem(self):
        self.assertEqual(m.step1c('happy'),'happi');self.assertEqual(m.step1c('sky'),'sky')
        self.assertEqual(m.step1c('by'),'by');self.assertEqual(m.step1c('say'),'sai')

    def test_original_step2_keeps_abli_and_has_no_logi_or_bli_extension(self):
        self.assertEqual(m.step2('conformabli'),'conformable')
        self.assertEqual(m.step2('sensibli'),'sensibli');self.assertEqual(m.step2('geologi'),'geologi')
        self.assertEqual(m.step2('relational'),'relate');self.assertEqual(m.step2('conditional'),'condition')
        self.assertEqual(m.step2('ational'),'ational')

    def test_steps3_and4_respect_measure_and_ion_gate(self):
        self.assertEqual(m.step3('usefulness'),'useful');self.assertEqual(m.step3('hopeful'),'hope')
        self.assertEqual(m.step4('adoption'),'adopt');self.assertEqual(m.step4('million'),'million')
        self.assertEqual(m.step4('abatation'),'abatat');self.assertEqual(m.step4('ababion'),'ababion')
        # The longer EMENT match fails; ENT must not be tried afterward.
        self.assertEqual(m.step4('camement'),'camement')

    def test_final_e_and_double_l_have_different_guards(self):
        self.assertEqual(m.step5a('rate'),'rate');self.assertEqual(m.step5a('cease'),'ceas')
        self.assertEqual(m.step5a('probate'),'probat')
        self.assertEqual(m.step5b('controll'),'control');self.assertEqual(m.step5b('roll'),'roll')

    def test_full_trace_replays_every_stage_without_hiding_noops(self):
        result=m.stem_trace('replacements')
        self.assertEqual([v['step'] for v in result['stages']],['1a','1b','1c','2','3','4','5a','5b'])
        previous=result['raw']
        for item in result['stages']:
            self.assertEqual(item['before'],previous);self.assertEqual(item['changed'],item['before']!=item['after'])
            self.assertEqual(item['measure_after'],m.measure(item['after']));previous=item['after']
        self.assertEqual(previous,'replac');self.assertEqual(result['stem'],previous)

    def test_short_words_have_no_later_library_guard(self):
        self.assertEqual({word:m.stem(word) for word in ['','a','s','is','by','y']},
                         {'':'','a':'a','s':'','is':'i','by':'by','y':'y'})
        self.assertEqual(m.stem('lying'),'ly');self.assertEqual(m.stem('news'),'new')

    def test_distinct_lexical_meanings_can_share_a_stem(self):
        self.assertEqual(m.stem('university'),'univers');self.assertEqual(m.stem('universe'),'univers')
        self.assertEqual(m.stem('went'),'went');self.assertEqual(m.lemma_candidates('went','VERB'),[{'pos':'VERB','lemma':'go'}])

    def test_supplied_lemma_candidates_preserve_pos_and_remaining_ambiguity(self):
        self.assertEqual(m.lemma_candidates('saw','NOUN'),[{'pos':'NOUN','lemma':'saw'}])
        self.assertEqual(m.lemma_candidates('saw','VERB'),[{'pos':'VERB','lemma':'saw'},{'pos':'VERB','lemma':'see'}])
        self.assertEqual(len(m.lemma_candidates('saw')),3)
        self.assertEqual(m.lemma_candidates('unlistedword','NOUN'),[])
        self.assertEqual(m.lemma_candidates('cats','VERB'),[])

    def test_invalid_input_does_not_silently_change_case_language_or_tokenization(self):
        for word in ['Cats',"cat's",'two words','你好',23,None]:
            with self.assertRaises(ValueError):m.stem(word)
        with self.assertRaises(ValueError):m.lemma_candidates('saw','ADV')
        result=m.demo();self.assertEqual(result['collisions']['univers'],['university','universe'])
        self.assertEqual(result['unknown_lemma'],[])


if __name__=='__main__':unittest.main()
