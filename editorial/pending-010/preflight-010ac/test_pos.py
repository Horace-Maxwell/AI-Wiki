import copy,itertools,math,unittest
import numpy as np
import pos as m


def hand_model():
    return {'tags':['N','V'],'vocabulary':['<UNK>','x','y'],
            'transition':np.array([[.2,.6,.2],[.6,.1,.3],[.4,.4,.2]]),
            'emission':np.array([[.1,.6,.3],[.2,.2,.6]])}


def enumerate_paths(model,words):
    result=[];k=len(model['tags']);index={w:i for i,w in enumerate(model['vocabulary'])}
    for path in itertools.product(range(k),repeat=len(words)):
        value=1.;previous=k
        for word,current in zip(words,path):value*=model['transition'][previous,current]*model['emission'][current,index.get(word,0)];previous=current
        value*=model['transition'][previous,k];result.append((path,float(value)))
    return result


class PosChecks(unittest.TestCase):
    def test_hand_path_evidence_and_posterior_fractions(self):
        r=m.decode(hand_model(),['x','y']);self.assertEqual(r['tags'],['N','V'])
        self.assertAlmostEqual(math.exp(r['log_joint']),81/3125)
        self.assertAlmostEqual(math.exp(r['log_evidence']),207/6250)
        np.testing.assert_allclose(r['posteriors'],[[20/23,3/23],[4/23,19/23]])
    def test_dynamic_programs_against_exhaustive_paths(self):
        p=hand_model()
        for words in [['x'],['x','y','x'],['new','y','y'],[]]:
            oracle=enumerate_paths(p,words);result=m.decode(p,words)
            best=max(oracle,key=lambda x:x[1]);self.assertEqual(result['tags'],[p['tags'][i] for i in best[0]])
            self.assertAlmostEqual(math.exp(result['log_evidence']),sum(v for _,v in oracle))
            self.assertAlmostEqual(math.exp(result['log_joint']),best[1])
    def test_all_marginals_match_enumerated_conditional_probabilities(self):
        p=hand_model();words=['y','x','y','x'];oracle=enumerate_paths(p,words);z=sum(v for _,v in oracle)
        expected=[[sum(v for path,v in oracle if path[i]==tag)/z for tag in range(2)] for i in range(len(words))]
        np.testing.assert_allclose(m.decode(p,words)['posteriors'],expected,rtol=1e-12,atol=1e-12)
    def test_eos_can_change_the_best_tag(self):
        p=hand_model();p['transition']=np.array([[.99,0,.01],[.1,0,.9],[.75,.25,0.]])
        p['emission']=np.array([[.1,.8,.1],[.2,.6,.2]])
        self.assertEqual(int(np.argmax(p['transition'][2,:2]*p['emission'][:,1])),0)
        self.assertEqual(m.decode(p,['x'])['tags'],['V'])
    def test_empty_sentence_uses_start_to_end_mass(self):
        p=hand_model();r=m.decode(p,[]);self.assertEqual(r['tags'],[]);self.assertEqual(r['posteriors'],[])
        self.assertAlmostEqual(math.exp(r['log_joint']),.2);self.assertEqual(m.log_joint(p,[],[]),r['log_joint'])
        p['transition'][2]=[.5,.5,0];self.assertEqual(m.decode(p,[])['status'],'impossible')
    def test_counting_preserves_sentence_boundaries(self):
        p=m.fit([[('x','N')],[('y','V')]],alpha=0)
        np.testing.assert_array_equal(p['transition'],[[0,0,1],[0,0,1],[.5,.5,0]])
        self.assertEqual(m.decode(p,['x','y'])['status'],'impossible')
    def test_training_empty_rows_add_boundary_events(self):
        p=m.fit([[],[('x','N')]],alpha=0)
        self.assertAlmostEqual(p['transition'][1,1],.5);self.assertEqual(p['emission'].shape,(1,2))
    def test_mle_unknown_is_impossible_not_arbitrarily_labeled(self):
        p=m.fit([[('x','N')]],alpha=0);r=m.decode(p,['new'])
        self.assertEqual(r['status'],'impossible');self.assertIsNone(r['tags']);self.assertIsNone(r['posteriors'])
        self.assertEqual(r['oov_positions'],[0]);self.assertIsNone(r['log_joint'])
    def test_smoothing_and_train_only_rare_mapping(self):
        p=m.fit([[('x','N'),('x','N'),('rare','V')]],min_count=2)
        self.assertEqual(p['vocabulary'],['<UNK>','x']);self.assertEqual(m.decode(p,['test-only'])['status'],'ok')
        self.assertNotIn('test-only',p['vocabulary']);self.assertGreater(p['emission'][1,0],p['emission'][0,0])
    def test_capitalization_is_not_silently_normalized(self):
        p=m.fit([[('Word','N')]]);r=m.decode(p,['word','Word']);self.assertEqual(r['oov_positions'],[0])
    def test_word_majority_and_ties_are_explicit_baseline_choices(self):
        p=m.fit([[('x','V')],[('x','N')]])
        self.assertEqual(m.majority(p,['x','unknown']),['N','N'])
    def test_dense_probabilities_stay_stochastic_at_huge_alpha(self):
        for alpha in [0,.5,1e308]:
            p=m.fit([[('x','N'),('y','V')]],alpha=alpha)
            for key in ['transition','emission']:
                self.assertTrue(np.isfinite(p[key]).all());np.testing.assert_allclose(p[key].sum(axis=1),1.)
            self.assertEqual(m.decode(p,['x'])['status'],'ok' if alpha else 'impossible')
    def test_log_space_survives_probability_underflow(self):
        p=hand_model();r=m.decode(p,['x']*1000)
        self.assertTrue(math.isfinite(r['log_evidence']));self.assertEqual(math.exp(r['log_evidence']),0.)
        np.testing.assert_allclose(np.sum(r['posteriors'],axis=1),1,atol=1e-11)
    def test_joint_score_matches_recovered_path(self):
        p=hand_model();words=['y','x'];r=m.decode(p,words)
        self.assertEqual(m.log_joint(p,words,r['tags']),r['log_joint']);self.assertLessEqual(r['log_joint'],r['log_evidence'])
    def test_calls_do_not_change_corpus_model_or_query(self):
        corpus=[[('x','N'),('y','V')]];original=copy.deepcopy(corpus);p=m.fit(corpus);a=p['transition'].copy();b=p['emission'].copy();q=['new','x']
        m.decode(p,q);m.majority(p,q);self.assertEqual(corpus,original);self.assertEqual(q,['new','x']);np.testing.assert_array_equal(p['transition'],a);np.testing.assert_array_equal(p['emission'],b)
    def test_malformed_inputs_and_nonstochastic_tables_are_rejected(self):
        for sentences in [[],[[]],[['bad']],[[('x',)]],[[('<UNK>','N')]],[[('a b','N')]]]:
            with self.assertRaises(ValueError):m.fit(sentences)
        for kwargs in [{'alpha':-1},{'alpha':True},{'alpha':float('nan')},{'min_count':0},{'min_count':True}]:
            with self.assertRaises(ValueError):m.fit([[('x','N')]],**kwargs)
        for value in [-1,float('nan'),2.]:
            p=hand_model();p['emission'][0,0]=value
            with self.assertRaises(ValueError):m.decode(p,['x'])
        with self.assertRaises(ValueError):m.log_joint(hand_model(),['x'],['unknown-tag'])
    def test_accuracy_reports_token_and_sentence_units_and_undefined_empty_denominators(self):
        r=m.accuracy([['N','V'],['N']],[['N','N'],['N']]);self.assertEqual(r['token_accuracy'],2/3);self.assertEqual(r['sentence_accuracy'],.5)
        self.assertIsNone(m.accuracy([],[])['token_accuracy'])
        with self.assertRaises(ValueError):m.accuracy([['N']],[[]])
    def test_demo_is_deterministic_and_does_not_claim_treebank_accuracy(self):
        a=m.demo();b=m.demo();self.assertEqual(a,b);self.assertEqual(a['hmm_accuracy']['correct'],6);self.assertEqual(a['majority_accuracy']['correct'],4)
        self.assertIn('not TnT',a['scope']);self.assertEqual(a['unsmoothed_unknown']['status'],'impossible')
if __name__=='__main__':unittest.main()
