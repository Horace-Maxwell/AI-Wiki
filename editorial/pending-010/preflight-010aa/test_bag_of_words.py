import copy
import itertools
import math
import unittest
import bag_of_words as m


class BagChecks(unittest.TestCase):
    def setUp(self):
        self.docs=[['nurses','train','pilots'],['pilots','train','nurses'],['pilots','train','pilots'],['quiet','trains','arrive']]
        self.model=m.fit(self.docs)

    def test_hand_counted_vocabulary_cf_df_and_dense_rows(self):
        self.assertEqual(self.model['vocabulary'],(('arrive',),('nurses',),('pilots',),('quiet',),('train',),('trains',)))
        self.assertEqual(self.model['collection_frequency'],(1,2,4,1,3,1))
        self.assertEqual(self.model['document_frequency'],(1,2,3,1,3,1))
        self.assertEqual(m.dense(m.transform(self.model,self.docs)),[[0,1,1,0,1,0],[0,1,1,0,1,0],[0,0,2,0,1,0],[1,0,0,1,0,1]])

    def test_csr_pointers_indices_and_counts_preserve_each_row(self):
        a=m.transform(self.model,self.docs)
        self.assertEqual(a['shape'],[4,6]);self.assertEqual(a['indptr'],[0,3,6,8,11])
        self.assertEqual(a['indices'],[1,2,4,1,2,4,2,4,0,3,5]);self.assertEqual(sum(a['data']),12)
        for lo,hi in zip(a['indptr'],a['indptr'][1:]):
            self.assertEqual(a['indices'][lo:hi],sorted(set(a['indices'][lo:hi])))

    def test_binary_changes_repetition_but_not_nonzero_locations(self):
        a=m.transform(self.model,self.docs);b=m.transform(self.model,self.docs,binary=True)
        self.assertEqual(a['indices'],b['indices']);self.assertEqual(a['indptr'],b['indptr'])
        self.assertEqual(b['data'],[1]*11);self.assertEqual(m.dense(b)[2],[0,0,1,0,1,0])
        self.assertEqual(b['generated_feature_occurrences'],[3,3,3,3])

    def test_training_vocabulary_is_not_refitted_during_transform(self):
        before=copy.deepcopy(self.model)
        a=m.transform(self.model,[['nurses','newword','newword'],['Nurses']])
        self.assertEqual(self.model,before);self.assertNotIn(('newword',),self.model['index'])
        self.assertEqual(a['unknown_features'],[[{'feature':['newword'],'occurrences':2}],[{'feature':['Nurses'],'occurrences':1}]])
        self.assertEqual(m.dense(a),[[0,1,0,0,0,0],[0,0,0,0,0,0]])

    def test_unknown_count_conservation_including_empty_rows(self):
        a=m.transform(self.model,[[],['unknown','unknown','train'],['pilots']])
        for row,(lo,hi) in enumerate(zip(a['indptr'],a['indptr'][1:])):
            missing=sum(x['occurrences'] for x in a['unknown_features'][row])
            self.assertEqual(sum(a['data'][lo:hi])+missing,a['generated_feature_occurrences'][row])
        self.assertEqual(m.transform(self.model,[])['indptr'],[0])

    def test_every_permutation_has_the_same_unigram_vector(self):
        original=['a','b','a','c'];model=m.fit([original]);wanted=m.dense(m.transform(model,[original]))[0]
        for perm in set(itertools.permutations(original)):
            self.assertEqual(m.dense(m.transform(model,[perm]))[0],wanted)

    def test_role_swap_stays_equal_for_every_linear_weight_assignment(self):
        a=m.transform(self.model,self.docs[:2])
        for weights in itertools.product([-1,0,1],repeat=6):
            scores=m.linear_scores(a,list(weights),bias=.2);self.assertEqual(scores[0],scores[1])

    def test_known_linear_scores_and_shape_validation(self):
        a=m.transform(self.model,self.docs)
        self.assertEqual(m.linear_scores(a,[0,2,-1,0,.5,0]),[1.5,1.5,-1.5,0.])
        for weights in [[1],['x']*6,[True]*6,[math.inf]*6]:
            with self.assertRaises(ValueError):m.linear_scores(a,weights)

    def test_bigram_features_distinguish_one_swap_but_not_all_sequences(self):
        model=m.fit(self.docs,order=2);a=m.dense(m.transform(model,self.docs[:2]));self.assertNotEqual(a[0],a[1])
        walks=[list('abaca'),list('acaba')];model=m.fit(walks,order=2);a=m.dense(m.transform(model,walks))
        self.assertNotEqual(walks[0],walks[1]);self.assertEqual(a[0],a[1]);self.assertEqual(sum(a[0]),4)

    def test_ngrams_never_cross_document_boundaries(self):
        model=m.fit([['a','b'],['c','d']],order=2)
        self.assertEqual(model['vocabulary'],(('a','b'),('c','d')))
        self.assertEqual(m.feature_counts(['a'],order=2),{})

    def test_stop_removal_can_destroy_negation_and_create_adjacency(self):
        rows=[['tea','not','hot'],['tea','hot']];model=m.fit(rows,stop_words=('not',))
        a=m.dense(m.transform(model,rows));self.assertEqual(a[0],a[1])
        self.assertNotIn(('tea','hot'),m.feature_counts(rows[0],order=2))
        self.assertIn(('tea','hot'),m.feature_counts(rows[0],order=2,stop_words=('not',)))

    def test_min_df_counts_documents_not_repeated_occurrences(self):
        model=m.fit([['rare']*10+['shared'],['shared']],min_df=2)
        self.assertEqual(model['vocabulary'],(('shared',),))

    def test_feature_cap_uses_collection_frequency_with_stable_ties(self):
        self.assertEqual(m.fit(self.docs,max_features=2)['vocabulary'],(('pilots',),('train',)))
        self.assertEqual(m.fit([['z'],['a']],max_features=1)['vocabulary'],(('a',),))
        self.assertEqual(m.fit(list(reversed(self.docs)),max_features=2),m.fit(self.docs,max_features=2))

    def test_sparse_entry_count_is_not_a_promise_of_smaller_python_memory(self):
        a=m.storage_counts(m.transform(self.model,self.docs))
        self.assertEqual((a['dense_cells'],a['nonzero_cells'],a['csr_numeric_entries']),(24,11,27))
        model=m.fit([[f'w{i}' for i in range(1000)]])
        a=m.storage_counts(m.transform(model,[['w0']]*10))
        self.assertEqual((a['dense_cells'],a['csr_numeric_entries']),(10000,31))

    def test_preprocessing_is_explicit_and_preserves_unicode_case_and_form(self):
        model=m.fit([['Café','Cafe\u0301','café','a b']])
        self.assertEqual(len(model['vocabulary']),4)
        self.assertEqual(m.transform(model,[['CAFÉ']])['unknown_features'][0][0]['feature'],['CAFÉ'])

    def test_input_documents_and_stop_list_are_not_mutated(self):
        docs=copy.deepcopy(self.docs);stop=['train'];before=copy.deepcopy(stop)
        model=m.fit(docs,stop_words=stop);m.transform(model,docs)
        self.assertEqual(docs,self.docs);self.assertEqual(stop,before)

    def test_invalid_inputs_and_empty_surviving_vocabulary(self):
        for rows in [[],[[]],'a b',[[None]],[['']],[['\ud800']]]:
            with self.assertRaises(ValueError):m.fit(rows)
        for options in [{'order':0},{'order':True},{'min_df':0},{'min_df':5},{'max_features':0},{'max_features':True},{'stop_words':'train'}]:
            with self.assertRaises(ValueError):m.fit(self.docs,**options)
        with self.assertRaises(ValueError):m.fit([['a']],stop_words=('a',))
        with self.assertRaises(ValueError):m.transform(self.model,self.docs,binary=1)

    def test_overflow_is_reported_instead_of_an_infinite_score(self):
        model=m.fit([['a','b']]);matrix=m.transform(model,[['a','b']])
        with self.assertRaises(ValueError):m.linear_scores(matrix,[1e308,1e308])


if __name__=='__main__':unittest.main()
