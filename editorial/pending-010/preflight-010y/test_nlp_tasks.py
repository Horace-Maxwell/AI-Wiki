import copy
import itertools
import math
import random
import unittest
from collections import Counter
import nlp_tasks as m


def row(identifier,text,label,source='source'):
    return {'id':identifier,'text':text,'label':label,'source':source}


class TaskChecks(unittest.TestCase):
    def setUp(self):
        self.train=m.corpus(['meal','service','film'],'train');self.model=m.fit(self.train)

    def test_source_groups_and_fixed_corpus_counts(self):
        self.assertEqual(len(self.train),24)
        for kind in ['plain','contrast','negation']:
            test=m.corpus(['room','delivery'],kind);self.assertEqual(len(test),16)
            self.assertTrue(m.disjoint_sources(self.train,test));self.assertEqual(Counter(r['label'] for r in test),{0:8,1:8})

    def test_source_leakage_is_rejected_even_with_different_strings(self):
        with self.assertRaises(ValueError):m.disjoint_sources(self.train,[row('new','a different sentence',0,'meal')])
        with self.assertRaises(ValueError):m.disjoint_sources(self.train,[row(self.train[0]['id'],'new text',1,'outside')])

    def test_training_vocabulary_excludes_held_out_sources_and_contrast_word(self):
        self.assertEqual(len(self.model['vocabulary']),13)
        for token in ['room','delivery','but','not','is']:self.assertNotIn(token,self.model['vocabulary'])
        before=copy.deepcopy(self.model);m.predict('the room is good but bad',self.model);self.assertEqual(before,self.model)

    def test_multinomial_probabilities_match_independent_hand_counts(self):
        model=m.fit([row('a','red red',0),row('b','blue',1)])
        self.assertEqual(model['prior'],[.5,.5]);self.assertEqual(model['vocabulary'],['blue','red'])
        self.assertEqual(model['probability'][0],{'blue':.25,'red':.75})
        self.assertAlmostEqual(model['probability'][1]['blue'],2/3)
        self.assertAlmostEqual(model['probability'][1]['red'],1/3)
        self.assertEqual(m.predict('red blue',model),1)

    def test_probabilities_normalize_with_nonunit_smoothing(self):
        model=m.fit(self.train,alpha=.3)
        self.assertAlmostEqual(sum(model['prior']),1)
        for p in model['probability']:self.assertAlmostEqual(sum(p.values()),1);self.assertTrue(all(v>0 for v in p.values()))

    def test_log_scores_match_probability_products_and_repeated_occurrences(self):
        model=m.fit([row('a','red red',0),row('b','blue',1)])
        scores=m.scores('red red blue',model)
        for c in [0,1]:
            p=model['probability'][c];self.assertAlmostEqual(math.exp(scores[c]),.5*p['red']**2*p['blue'])
            self.assertAlmostEqual(m.scores('red red',model)[c]-m.scores('red',model)[c],math.log(p['red']))

    def test_unknown_words_and_empty_evidence_use_the_prior(self):
        self.assertEqual(m.predict('unseenword',self.model),0);self.assertEqual(m.predict('',self.model),0)
        model=m.fit([row('a','red',0),row('b','blue',1),row('c','green',1)])
        self.assertEqual(m.predict('unseenword',model),1)

    def test_last_clause_policy_uses_order_and_is_explicitly_limited(self):
        self.assertEqual(m.features('bad BUT nice but good','last-clause'),{'good':1})
        self.assertEqual(m.features('good but','last-clause'),{})
        self.assertEqual(m.features('not good','last-clause'),{'not':1,'good':1})
        self.assertEqual(m.tokens('Great, GREAT!42'),['great','great'])

    def test_permutations_preserve_bag_scores_exactly(self):
        words=['good','bad','the','meal','good'];wanted=m.scores(' '.join(words),self.model)
        rng=random.Random(13)
        for _ in range(25):rng.shuffle(words);self.assertEqual(m.scores(' '.join(words),self.model),wanted)

    def test_minimal_pair_has_identical_bag_evidence_and_distinct_labels(self):
        pair=m.corpus(['room'],'contrast')[:2]
        self.assertNotEqual(pair[0]['label'],pair[1]['label'])
        self.assertEqual(m.features(pair[0]['text']),m.features(pair[1]['text']))
        self.assertEqual(m.scores(pair[0]['text'],self.model),m.scores(pair[1]['text'],self.model))
        self.assertNotEqual(m.features(pair[0]['text'],'last-clause'),m.features(pair[1]['text'],'last-clause'))

    def test_representation_bound_matches_exhaustive_deterministic_maps(self):
        rows=m.corpus(['room'],'contrast')[:4];keys=[tuple(sorted(m.features(r['text']).items())) for r in rows];unique=sorted(set(keys));best=0
        for choices in itertools.product([0,1],repeat=len(unique)):
            prediction=dict(zip(unique,choices));score=sum(prediction[k]==r['label'] for k,r in zip(keys,rows))/len(rows);best=max(best,score)
        self.assertEqual(best,m.representation_bound(rows,'bag')['best_deterministic_accuracy']);self.assertEqual(best,.5)

    def test_confusion_matrix_and_macro_f1_hand_example(self):
        r=m.metrics([0,0,0,1],[0,1,1,1]);self.assertEqual(r['confusion_true_rows'],[[1,2],[0,1]])
        self.assertEqual(r['accuracy'],.5);self.assertEqual(r['macro_f1'],.5)
        self.assertEqual(r['per_class'][0]['precision'],1);self.assertAlmostEqual(r['per_class'][0]['recall'],1/3)

    def test_imbalanced_accuracy_and_absent_class_convention(self):
        r=m.metrics([0]*97+[1]*3,[0]*100)
        self.assertEqual(r['accuracy'],.97);self.assertAlmostEqual(r['macro_f1'],194/197/2)
        self.assertEqual(m.metrics([0,0],[0,0])['macro_f1'],.5)

    def test_complete_demo_keeps_contrast_improvement_and_negation_failure(self):
        r=m.demo()['results']
        self.assertEqual(r['bag']['plain']['accuracy'],1);self.assertEqual(r['last-clause']['plain']['accuracy'],1)
        self.assertEqual(r['bag']['contrast']['accuracy'],.5);self.assertEqual(r['last-clause']['contrast']['accuracy'],1)
        for result in r.values():self.assertEqual(result['negation']['accuracy'],0)

    def test_invalid_training_rows_and_configuration(self):
        for rows in [[],[row('a','red',0)],[row('a','',0),row('b','',1)],[row('a','red',0),row('a','blue',1)],[row('a','red',True)]]:
            with self.assertRaises(ValueError):m.fit(rows)
        for alpha in [0,-1,float('nan'),float('inf'),True,None]:
            with self.assertRaises(ValueError):m.fit(self.train,alpha)
        with self.assertRaises(ValueError):m.tokens('你好')
        with self.assertRaises(ValueError):m.features('text','unknown')
        with self.assertRaises(ValueError):m.metrics([],[])
        with self.assertRaises(ValueError):m.metrics([1],[True])
        with self.assertRaises(ValueError):m.metrics([1],[1,0])


if __name__=='__main__':unittest.main()
