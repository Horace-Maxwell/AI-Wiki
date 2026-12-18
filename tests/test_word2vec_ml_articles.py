"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='word2vec';FORMULAS=9;CODE_LINES=152
FOLDER=ROOT/'editorial/pending-010'/TOPIC
def full(locale):return (ROOT/f'src/content/articles/{locale}/{TOPIC}.mdx').read_text()
def read(locale):return later_animation.strip(full(locale),TOPIC)
def front(text):return json.loads(re.match(r'^---\n(.*?)\n---',text,re.S)[1])
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S)[1]+'\n'
m=types.ModuleType(TOPIC)
exec(compile(program(read('en')),TOPIC+'-production-mdx','exec'),m.__dict__)
def equivalent(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:equivalent(case,a[key],b[key])
    elif isinstance(a,(list,tuple)):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):equivalent(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)
import copy,itertools,math,unittest
import numpy as np


def numeric_gradient(model,objective,epsilon=1e-6):
    result={k:np.zeros_like(v) for k,v in model.items()}
    for key,array in model.items():
        for index in np.ndindex(array.shape):
            plus={k:v.copy() for k,v in model.items()};minus={k:v.copy() for k,v in model.items()}
            plus[key][index]+=epsilon;minus[key][index]-=epsilon
            result[key][index]=(objective(plus)-objective(minus))/(2*epsilon)
    return result


class Word2vecChecks(unittest.TestCase):
    def test_fixed_window_events_preserve_boundaries_and_roles(self):
        v=m.vocabulary([['a','b','c'],['d','e'],[],['z']]);rows=m.examples(v)
        decoded=[(v['words'][r['input'][0]],v['words'][r['target']]) for r in rows]
        self.assertEqual(decoded,[('a','b'),('b','a'),('b','c'),('c','b'),('d','e'),('e','d')])
        self.assertNotIn(('c','d'),decoded)
    def test_cbow_contexts_include_both_sides_without_self_position(self):
        v=m.vocabulary([['a','b','a']]);rows=m.examples(v,kind='cbow')
        self.assertEqual(rows,[{'input':[1],'target':0},{'input':[0,0],'target':1},{'input':[1],'target':0}])
    def test_wide_window_covers_all_other_positions_once(self):
        v=m.vocabulary([['a','b','c']]);self.assertEqual(len(m.examples(v,window=9)),6)
    def test_counts_vocab_case_and_unicode_are_explicit(self):
        v=m.vocabulary([['A','a','é','e\u0301','a']]);self.assertEqual(v['words'],('A','a','e\u0301','é'))
        np.testing.assert_array_equal(v['counts'],[1,2,1,1])
    def test_uniform_softmax_hand_loss_and_gradient(self):
        model={'input':np.array([[1.,0.],[0.,1.],[1.,1.]]),'output':np.zeros((3,2))}
        loss,g,d=m.loss_gradient(model,[0,1],2)
        self.assertAlmostEqual(loss,math.log(3));np.testing.assert_allclose(d['probabilities'],[1/3]*3)
        np.testing.assert_allclose(g['output'],[[1/6,1/6],[1/6,1/6],[-1/3,-1/3]])
        np.testing.assert_array_equal(g['input'],0)
    def test_softmax_gradient_finite_difference_with_repeated_context(self):
        model=m.initialize(3,2)
        loss,g,_=m.loss_gradient(model,[0,0,1],2);n=numeric_gradient(model,lambda p:m.loss_gradient(p,[0,0,1],2)[0])
        for k in g:np.testing.assert_allclose(g[k],n[k],atol=2e-9,rtol=2e-6)
    def test_sgns_gradient_with_duplicate_and_positive_noise_draws(self):
        model=m.initialize(3,2)
        _,g,_=m.loss_gradient(model,[0],1,[2,2,1]);n=numeric_gradient(model,lambda p:m.loss_gradient(p,[0],1,[2,2,1])[0])
        for k in g:np.testing.assert_allclose(g[k],n[k],atol=2e-9,rtol=2e-6)
    def test_repeated_negative_accumulates_two_gradient_contributions(self):
        model={'input':np.eye(3),'output':np.zeros((3,3))}
        loss,g,d=m.loss_gradient(model,[0],1,[2,2])
        self.assertAlmostEqual(loss,3*math.log(2));np.testing.assert_array_equal(g['output'][2],[1,0,0])
        np.testing.assert_array_equal(g['output'][1],[-.5,0,0]);self.assertEqual(sum(d['binary_scores']),1.5)
    def test_positive_only_sgns_is_supported(self):
        model=m.initialize(1,2);loss,g,_=m.loss_gradient(model,[0],0,[])
        self.assertGreater(loss,0);self.assertTrue(np.isfinite(g['input']).all())
        self.assertEqual(m.fixed_negatives([{'input':[0],'target':0}],[1],k=0,exclude_positive=True)[0]['negative'],[])
    def test_stable_extreme_logits_avoid_false_overflow(self):
        model={'input':np.array([[1000.],[-1000.]]),'output':np.array([[1.],[-1.]])}
        loss,_,d=m.loss_gradient(model,[0],1);self.assertAlmostEqual(loss,2000);self.assertEqual(sum(d['probabilities']),1)
        loss,_,_=m.loss_gradient(model,[0],1,[0]);self.assertAlmostEqual(loss,2000)
    def test_softmax_invariant_to_shared_output_shift(self):
        model=m.initialize(3,2);other=copy.deepcopy(model);other['output']+=np.array([4.,-3.])
        a=m.loss_gradient(model,[0,1],2);b=m.loss_gradient(other,[0,1],2)
        self.assertAlmostEqual(a[0],b[0]);np.testing.assert_allclose(a[2]['probabilities'],b[2]['probabilities'])
    def test_cbow_order_is_lost_but_multiplicity_changes_context(self):
        model=m.initialize(3,2);a=m.loss_gradient(model,[0,1],2);b=m.loss_gradient(model,[1,0],2)
        self.assertEqual(a[0],b[0]);np.testing.assert_array_equal(a[1]['input'],b[1]['input'])
        self.assertNotAlmostEqual(a[0],m.loss_gradient(model,[0,0,1],2)[0],places=10)
    def test_noise_power075_is_distinct_from_sqrt_and_uniform(self):
        np.testing.assert_allclose(m.noise_distribution([1,16]),[1/9,8/9])
        np.testing.assert_allclose(m.noise_distribution([1,16],power=.5),[1/5,4/5])
        np.testing.assert_allclose(m.noise_distribution([1,16],power=0),[.5,.5])
    def test_excluding_target_renormalizes_noise(self):
        np.testing.assert_array_equal(m.noise_distribution([1,16],exclude=1),[1,0])
        with self.assertRaises(ValueError):m.noise_distribution([1],exclude=0)
    def test_fixed_draws_reproduce_and_never_change_input_events(self):
        rows=[{'input':[0],'target':1}]*10;before=copy.deepcopy(rows)
        a=m.fixed_negatives(rows,[1,16],exclude_positive=True);self.assertEqual(a,m.fixed_negatives(rows,[1,16],exclude_positive=True))
        self.assertTrue(all(r['negative']==[0,0] for r in a));self.assertEqual(rows,before)
    def test_batch_gradient_matches_mean_of_events_and_finite_difference(self):
        model=m.initialize(3,2);rows=[{'input':[0,1],'target':2},{'input':[1],'target':0}]
        loss,g=m.batch(model,rows);self.assertAlmostEqual(loss,sum(m.loss_gradient(model,r['input'],r['target'])[0] for r in rows)/2)
        numeric=numeric_gradient(model,lambda p:m.batch(p,rows)[0])
        for k in g:np.testing.assert_allclose(g[k],numeric[k],atol=2e-9,rtol=2e-6)
    def test_batch_training_reduces_fixed_objective_without_mutating_initial(self):
        vocab=m.vocabulary([['a','b','c'],['a','b']]);model=m.initialize(3,2);before=copy.deepcopy(model)
        for rows in [m.examples(vocab),m.examples(vocab,kind='cbow'),m.fixed_negatives(m.examples(vocab),vocab['counts'])]:
            fitted,trace=m.train(model,rows,steps=20)
            self.assertLess(trace[-1],trace[0]);self.assertTrue(all(b<a for a,b in zip(trace,trace[1:])))
        for k in before:np.testing.assert_array_equal(model[k],before[k])
    def test_initialization_is_seeded_with_separate_parameter_tables(self):
        a=m.initialize(3,2);b=m.initialize(3,2);c=m.initialize(3,2,seed=8)
        np.testing.assert_array_equal(a['input'],b['input']);self.assertFalse(np.array_equal(a['input'],a['output']));self.assertFalse(np.array_equal(a['input'],c['input']))
    def test_invalid_shapes_indices_counts_and_policies(self):
        model=m.initialize(3,2)
        for inputs,target,negative in [([],1,None),([True],1,None),([3],1,None),([0],-1,None),([0],1,[3])]:
            with self.assertRaises(ValueError):m.loss_gradient(model,inputs,target,negative)
        for counts in [[],[0,1],[-1,1],[math.nan,1]]:
            with self.assertRaises(ValueError):m.noise_distribution(counts)
        for sentences in [[],[[]],'a b',[['']],[['\ud800']]]:
            with self.assertRaises(ValueError):m.vocabulary(sentences)
        with self.assertRaises(ValueError):m.examples(m.vocabulary([['a']]),window=0)
        with self.assertRaises(ValueError):m.batch(model,[])
    def test_nonfinite_parameters_and_objective_overflow_are_rejected(self):
        for value in [math.nan,math.inf,1e308]:
            model={'input':np.full((2,2),value),'output':np.full((2,2),value)}
            with self.assertRaises(ValueError):m.loss_gradient(model,[0],1)



class ArticleExamples(unittest.TestCase):
    def test_printed_training_numbers_and_contribution_counts(self):
        result=m.demo()
        if TOPIC=='word2vec':
            expected={'skipgram_softmax':(1.792461,.680052),'cbow_softmax':(1.791993,.775125),'sgns_fixed_draws':(2.079576,1.525548)}
            for key,(first,last) in expected.items():
                self.assertAlmostEqual(result['runs'][key]['loss_trace'][0],first,delta=5e-7)
                self.assertAlmostEqual(result['runs'][key]['loss_trace'][-1],last,delta=5e-7)
        elif TOPIC=='glove':
            self.assertAlmostEqual(result['loss_trace'][0],5.584310,delta=5e-7)
            self.assertAlmostEqual(result['loss_trace'][-1],.002498,delta=5e-7)
            self.assertAlmostEqual(result['nonidentifiability']['old_word_cosine'],.707107,delta=5e-7)
            self.assertAlmostEqual(result['nonidentifiability']['new_word_cosine'],.970143,delta=5e-7)
        else:
            self.assertAlmostEqual(result['loss_trace'][0],2.082240,delta=5e-7)
            self.assertAlmostEqual(result['loss_trace'][-1],1.211318,delta=5e-7)
            self.assertEqual([(r['word'],r['feature_count'],r['used_in_update_occurrences'],sum(t['seen_gram'] is True for t in r['trace'])) for r in result['queries']],
                [('cats',8,8,7),('catlike',13,6,3),('東京',3,2,0)])

    def test_new_explanatory_math_has_independent_small_checks(self):
        if TOPIC=='word2vec':
            branch=m.sigmoid(np.array([-math.log(2),0.]))
            leaves=[branch[0],(1-branch[0])*branch[1],(1-branch[0])*(1-branch[1])]
            np.testing.assert_allclose(leaves,[1/3]*3);self.assertAlmostEqual(sum(leaves),1.)
            mean=sum(p*d for p,d in zip(leaves,[1,2,2]));self.assertAlmostEqual(mean,5/3)
            self.assertGreater(mean,math.log2(3))
            model={'input':np.eye(3),'output':np.zeros((3,3))}
            self.assertEqual(float(m.sigmoid(model['output']@model['input'][0]).sum()),1.5)
        elif TOPIC=='glove':
            x=np.array([[8.,2.],[2.,8.]])
            parameters={'word':np.eye(2),'context':np.log(x).T,'word_bias':np.zeros(2),'context_bias':np.zeros(2)}
            loss,_,diagnostics=m.loss_gradient(parameters,x)
            self.assertEqual(loss,0.)
            logratio=diagnostics['prediction'][0,0]-diagnostics['prediction'][1,0]-math.log(x[0].sum())+math.log(x[1].sum())
            self.assertAlmostEqual(logratio,math.log(4))
            self.assertAlmostEqual(math.exp(logratio),(x[0,0]/x[0].sum())/(x[1,0]/x[1].sum()))
        else:
            # Verify the explained supervised formula, not an implemented classifier.
            a=np.array([[1.,0.,1.,0.],[0.,1.,0.,1.]])
            b=np.array([[1.,0.],[0.,1.],[-1.,-1.]])
            counts=np.array([2.,1.,0.,0.]);x=counts/counts.sum()
            self.assertEqual(np.linalg.matrix_rank(b@a),2)
            np.testing.assert_allclose(a@x,[2/3,1/3])
            logits=b@a@x;weights=np.exp(logits-logits.max());probability=weights/weights.sum()
            self.assertAlmostEqual(float(probability.sum()),1.)
            self.assertTrue(np.all(probability>0));self.assertTrue(math.isfinite(-math.log(probability[0])))

    def test_article_event_and_feature_contracts(self):
        if TOPIC=='word2vec':
            result=m.demo();self.assertEqual(sum(map(len,result['training'])),21)
            self.assertEqual(len(result['vocabulary']),6)
            self.assertEqual((len(result['skipgram_events']),len(result['cbow_events'])),(28,21))
            np.testing.assert_allclose(m.noise_distribution([1,16],power=1),[1/17,16/17])
        elif TOPIC=='glove':
            result=m.demo();self.assertEqual(result['weighting'],{'xmax':3.,'alpha':.75})
            self.assertEqual(len(result['loss_trace']),101)
            for pair in result['observed_fits']:self.assertGreater(pair['count'],0)
            no_pairs=m.cooccurrences([['a'],['b']])['matrix']
            self.assertEqual(m.loss_gradient(m.initialize(2),no_pairs)[0],0.)
        else:
            self.assertEqual(m.substrings('cats',3,4),['<ca','<cat','cat','cats','ats','ats>','ts>'])
            result=m.demo();self.assertEqual(result['events'],12);self.assertEqual(sum(map(len,result['training'])),12)
            self.assertEqual(result['hash_examples']['é'],{'legacy_signed':1023043777,'unsigned_fnv1a':513665217})
            self.assertEqual(result['hash_examples']['研究'],{'legacy_signed':10380332,'unsigned_fnv1a':2284355628})


class PublicationChecks(unittest.TestCase):
    def test_complete_program_and_bilingual_equations(self):
        en,zh=read('en'),read('zh')
        self.assertEqual(program(en),program(zh));self.assertEqual(program(en),(FOLDER/'example.py').read_text())
        self.assertEqual(len(program(en).splitlines()),CODE_LINES)
        equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',x,re.S|re.M) for x in (en,zh)]
        self.assertEqual(*equations);self.assertEqual(len(equations[0]),FORMULAS)
    def test_identity_anchors_answers_and_real_internal_links(self):
        for locale in ('en','zh'):
            text=read(locale);data=front(text)
            self.assertEqual(data['review'],'checked');self.assertEqual(data['locale'],locale)
            self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],'concept')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('**Answer:**' if locale=='en' else '<strong>答案：</strong>'),4)
            prose=re.sub(r'```.*?```','',text,flags=re.S)
            for target in re.findall(r'\]\(/'+locale+r'/wiki/([^/]+)/\)',prose):
                self.assertTrue((ROOT/f'src/content/articles/{locale}/{target}.mdx').exists(),target)
    def test_metadata_guides_aliases_and_reference_targets(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())[TOPIC]
        guide=json.loads((ROOT/'src/data/topic-guides.json').read_text())[TOPIC]
        aliases=json.loads((ROOT/'src/data/aliases.json').read_text())[TOPIC]
        self.assertEqual(aliases,meta['aliases']);self.assertEqual(guide['objectives'],meta['objectives'])
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources)
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(front(text)['sources'],sources)
            body=re.sub(r'```.*?```','',text,flags=re.S);body=re.sub(r'`[^`]*`','',body)
            refs=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',body,re.M))
            used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
            self.assertEqual(set(refs),used);self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']})
    def test_recorded_output_is_reproduced(self):
        equivalent(self,m.demo(),json.loads((FOLDER/'example.stdout.txt').read_text()))
    def test_frozen_files_and_final_review_bindings(self):
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),later_animation.frozen_form(__file__).encode())
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
    def test_responsive_figures_use_the_actual_program(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/nlp'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-word-vector-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
