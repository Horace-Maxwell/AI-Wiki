import copy
import math
import unittest
import tf_idf as m


class TfidfChecks(unittest.TestCase):
    def setUp(self):self.docs=[['a','a','b'],['a','c'],[]]

    def close(self,a,b):
        self.assertEqual(len(a),len(b))
        for x,y in zip(a,b):self.assertTrue(math.isclose(x,y,rel_tol=1e-12,abs_tol=1e-12),(x,y))

    def test_reference_df_cf_and_document_count_include_empty_document(self):
        model=m.fit(self.docs)
        self.assertEqual(model['vocabulary'],('a','b','c'));self.assertEqual(model['reference_documents'],3)
        self.assertEqual(model['document_frequency'],(2,1,1));self.assertEqual(model['collection_frequency'],(3,1,1))

    def test_three_named_idf_formulas_match_hand_values(self):
        self.close(m.fit(self.docs,idf='ir-book')['idf_weights'],[math.log(1.5),math.log(3),math.log(3)])
        self.close(m.fit(self.docs,idf='sklearn-smooth')['idf_weights'],[1+math.log(4/3),1+math.log(2),1+math.log(2)])
        self.close(m.fit(self.docs,idf='sklearn-no-smooth')['idf_weights'],[1+math.log(1.5),1+math.log(3),1+math.log(3)])
        self.close(m.fit(self.docs,idf='none')['idf_weights'],[1,1,1])

    def test_common_term_zero_in_ir_formula_but_one_in_plus_one_formulas(self):
        docs=[['common','rare'],['common']]
        self.assertEqual(m.fit(docs,idf='ir-book')['idf_weights'][0],0.)
        for scheme in ['sklearn-smooth','sklearn-no-smooth']:
            self.assertEqual(m.fit(docs,idf=scheme)['idf_weights'][0],1.)

    def test_tf_and_idf_are_separate_and_absent_terms_stay_zero(self):
        model=m.fit(self.docs,idf='ir-book',norm='none')
        row=m.transform(model,[self.docs[0]])[0]
        self.assertEqual(row['counts'],[2,1,0]);self.close(row['vector'],[2*math.log(1.5),math.log(3),0])
        self.assertEqual(row['normalizer'],1.)

    def test_binary_and_sublinear_tf_use_declared_formulas(self):
        binary=m.fit(self.docs,tf='binary',idf='none',norm='none')
        sub=m.fit(self.docs,tf='sublinear',idf='none',norm='none',log_base=10)
        self.close(m.transform(binary,[self.docs[0]])[0]['vector'],[1,1,0])
        self.close(m.transform(sub,[self.docs[0]])[0]['vector'],[1+math.log(2),1,0])

    def test_l1_and_l2_normalization_have_the_expected_denominators(self):
        for norm,expected in [('none',[2.,1.,0.]),('l1',[2/3,1/3,0.]),('l2',[2/math.sqrt(5),1/math.sqrt(5),0.])]:
            model=m.fit(self.docs,idf='none',norm=norm)
            self.close(m.transform(model,[self.docs[0]])[0]['vector'],expected)

    def test_empty_oov_and_zero_weight_have_distinct_diagnostics(self):
        model=m.fit([['common','rare'],['common']],idf='ir-book')
        rows=m.transform(model,[[],['new','new'],['common']])
        self.assertEqual([r['zero_reason'] for r in rows],['empty_input','all_oov','zero_idf_weights'])
        self.assertEqual(rows[1]['oov'],{'new':2});self.assertTrue(all(r['zero_vector'] for r in rows))
        self.assertEqual(m.transform(model,[]),[])

    def test_zero_query_returns_no_arbitrary_ranking(self):
        model=m.fit([['common','rare'],['common']],idf='ir-book')
        result=m.rank(model,[['rare'],['common']],['common'])
        self.assertEqual(result['status'],'zero_query');self.assertEqual(result['results'],[])

    def test_zero_document_cosine_is_undefined_but_retrieval_policy_scores_zero(self):
        self.assertIsNone(m.cosine([0,0],[1,0]));self.assertIsNone(m.cosine([],[]))
        model=m.fit([['a'],['b']],idf='none');result=m.rank(model,[[],['a']],['a'])
        self.assertEqual([r['document'] for r in result['results']],[1,0])
        self.assertEqual(result['results'][1],{'document':0,'score':0.,'zero_document':True})

    def test_dot_and_cosine_have_independent_known_values(self):
        self.assertEqual(m.dot([3,4],[4,3]),24.)
        self.assertAlmostEqual(m.cosine([3,4],[4,3]),24/25)
        self.assertAlmostEqual(m.cosine([1,0],[0,1]),0.)
        self.assertAlmostEqual(m.cosine([1e300,0],[1e300,0]),1.)

    def test_transform_and_rank_do_not_change_reference_statistics(self):
        model=m.fit(self.docs);saved=copy.deepcopy(model)
        m.transform(model,[['novel']]);m.rank(model,[['novel'],['a']],['novel','a'])
        self.assertEqual(model,saved);self.assertNotIn('novel',model['index'])

    def test_duplicate_term_changes_tf_without_changing_df(self):
        a=m.fit([['a','b'],['a']]);b=m.fit([['a','b','b','b'],['a']])
        self.assertEqual(a['document_frequency'],b['document_frequency']);self.assertEqual(a['idf_weights'],b['idf_weights'])
        self.assertNotEqual(a['collection_frequency'],b['collection_frequency'])

    def test_raw_tf_l2_is_invariant_to_whole_document_repetition(self):
        model=m.fit(self.docs,idf='none');a,b=m.transform(model,[self.docs[0],self.docs[0]*3])
        self.close(a['vector'],b['vector'])
        model=m.fit(self.docs,idf='none',tf='sublinear');a,b=m.transform(model,[self.docs[0],self.docs[0]*3])
        self.assertGreater(abs(a['vector'][0]-b['vector'][0]),.01)

    def test_idf_log_base_cancels_after_l2_only_for_the_pure_log_variant(self):
        a=m.fit(self.docs,idf='ir-book',log_base=math.e);b=m.fit(self.docs,idf='ir-book',log_base=10)
        self.close(m.transform(a,[self.docs[0]])[0]['vector'],m.transform(b,[self.docs[0]])[0]['vector'])
        a=m.fit(self.docs,idf='sklearn-smooth',log_base=math.e);b=m.fit(self.docs,idf='sklearn-smooth',log_base=10)
        self.assertGreater(abs(m.transform(a,[self.docs[0]])[0]['vector'][0]-m.transform(b,[self.docs[0]])[0]['vector'][0]),.01)

    def test_corpus_shift_reweights_rare_and_unchanged_frequency_terms(self):
        docs=m.demo()['reference'];a=m.fit(docs,idf='ir-book');b=m.fit(docs+[['satellite']]*4,idf='ir-book')
        self.assertEqual(a['vocabulary'],b['vocabulary'])
        self.assertAlmostEqual(a['idf_weights'][a['index']['satellite']],math.log(4))
        self.assertAlmostEqual(b['idf_weights'][b['index']['satellite']],math.log(8/5))
        self.assertAlmostEqual(b['idf_weights'][b['index']['orbit']],math.log(4))

    def test_ranking_ties_are_deterministic_and_scores_do_not_mean_relevance(self):
        model=m.fit([['a'],['b']],idf='none',norm='none')
        result=m.rank(model,[['a'],['a'],['b']],['a'],metric='dot')
        self.assertEqual([r['document'] for r in result['results']],[0,1,2])
        self.assertEqual([r['score'] for r in result['results']],[1.,1.,0.])

    def test_pretokenized_case_unicode_and_multiword_token_are_preserved(self):
        model=m.fit([['A','a','Café','Cafe\u0301','a b']])
        self.assertEqual(len(model['vocabulary']),5)
        self.assertEqual(m.transform(model,[['CAFÉ']])[0]['zero_reason'],'all_oov')

    def test_invalid_inputs_and_parameters_are_rejected(self):
        for rows in [[],[[]],'a b',[[None]],[['']],[['\ud800']]]:
            with self.assertRaises(ValueError):m.fit(rows)
        for options in [{'tf':'other'},{'idf':'other'},{'norm':'other'},{'log_base':1},{'log_base':0},{'log_base':True},{'log_base':math.inf},{'log_base':math.nan}]:
            with self.assertRaises(ValueError):m.fit(self.docs,**options)
        for a,b in [([1],[1,2]),([True],[1]),([math.nan],[1])]:
            with self.assertRaises(ValueError):m.cosine(a,b)
        with self.assertRaises(ValueError):m.dot([1e308],[1e308])
        with self.assertRaises(ValueError):m.rank(m.fit(self.docs),self.docs,['a'],metric='other')


if __name__=='__main__':unittest.main()
