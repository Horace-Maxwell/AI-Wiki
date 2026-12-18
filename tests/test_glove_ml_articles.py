"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='glove';FORMULAS=8;CODE_LINES=120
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
import copy,math,unittest
import numpy as np


def numeric_gradient(model,x,epsilon=1e-6):
    out={k:np.zeros_like(v) for k,v in model.items()}
    for key,array in model.items():
        for i in np.ndindex(array.shape):
            plus={k:v.copy() for k,v in model.items()};minus={k:v.copy() for k,v in model.items()}
            plus[key][i]+=epsilon;minus[key][i]-=epsilon
            out[key][i]=(m.loss_gradient(plus,x)[0]-m.loss_gradient(minus,x)[0])/(2*epsilon)
    return out


class GloveChecks(unittest.TestCase):
    def test_symmetric_inverse_distance_counts_by_hand(self):
        result=m.cooccurrences([['a','b','a']]);self.assertEqual(result['vocabulary'],('a','b'))
        np.testing.assert_array_equal(result['matrix'],[[1,2],[2,0]])
    def test_unweighted_and_left_only_policies_change_counts(self):
        np.testing.assert_array_equal(m.cooccurrences([['a','b','a']],weighted=False)['matrix'],[[2,2],[2,0]])
        np.testing.assert_array_equal(m.cooccurrences([['a','b','a']],symmetric=False)['matrix'],[[.5,1],[1,0]])
    def test_distinct_positions_with_same_word_create_diagonal_counts(self):
        np.testing.assert_array_equal(m.cooccurrences([['a','a']])['matrix'],[[2]])
    def test_sentence_boundaries_are_not_cooccurrences(self):
        np.testing.assert_array_equal(m.cooccurrences([['a'],[],['b']])['matrix'],np.zeros((2,2)))
    def test_window_distance_and_vocabulary_order(self):
        result=m.cooccurrences([['c','a','b']],window=1)
        self.assertEqual(result['vocabulary'],('a','b','c'))
        np.testing.assert_array_equal(result['matrix'],[[0,1,1],[1,0,0],[1,0,0]])
    def test_weight_function_zero_power_region_and_cap(self):
        np.testing.assert_allclose(m.weighting([0,.25,1,4],xmax=1,alpha=.5),[0,.5,1,1])
        self.assertEqual(m.weighting([3],xmax=3)[0],1.)
    def test_zero_count_is_not_a_log_one_regression_target(self):
        p=m.initialize(2,2);p['word_bias'][:]=7
        loss,g,d=m.loss_gradient(p,np.zeros((2,2)))
        self.assertEqual(loss,0);self.assertFalse(d['observed'].any())
        for value in g.values():np.testing.assert_array_equal(value,0)
    def test_half_scaled_loss_and_bias_derivative_by_hand(self):
        p=m.initialize(2,2)
        for k in p:p[k][:]=0
        x=np.array([[0,2.],[1.,0]]);f=(2/3)**.75
        loss,g,d=m.loss_gradient(p,x)
        self.assertAlmostEqual(loss,.5*f*math.log(2)**2)
        np.testing.assert_allclose(g['word_bias'],[-f*math.log(2),0]);np.testing.assert_allclose(g['context_bias'],[0,-f*math.log(2)])
        np.testing.assert_array_equal(g['word'],0)
    def test_all_parameter_gradients_match_central_differences(self):
        p=m.initialize(3,2);x=np.array([[0,2,1],[2,0,.5],[1,.5,0]])
        _,gradient,_=m.loss_gradient(p,x);numeric=numeric_gradient(p,x)
        for key in p:np.testing.assert_allclose(gradient[key],numeric[key],atol=2e-9,rtol=2e-6)
    def test_isolated_word_has_no_direct_gradient(self):
        p=m.initialize(3,2);x=np.array([[0,2,0],[1,0,0],[0,0,0]])
        _,g,_=m.loss_gradient(p,x)
        for key in ['word','context']:np.testing.assert_array_equal(g[key][2],0)
        for key in ['word_bias','context_bias']:self.assertEqual(g[key][2],0)
    def test_transposing_counts_and_swapping_tables_preserves_objective(self):
        p=m.initialize(3,2);x=np.array([[0,2,0],[1,0,.5],[0,3,0]])
        swapped={'word':p['context'],'context':p['word'],'word_bias':p['context_bias'],'context_bias':p['word_bias']}
        self.assertAlmostEqual(m.loss_gradient(p,x)[0],m.loss_gradient(swapped,x.T)[0])
    def test_opposite_bias_shift_preserves_all_pair_predictions(self):
        p=m.initialize(3,2);other=copy.deepcopy(p);other['word_bias']+=3;other['context_bias']-=3
        x=m.cooccurrences([['a','b','c']])['matrix']
        self.assertAlmostEqual(m.loss_gradient(p,x)[0],m.loss_gradient(other,x)[0])
    def test_invertible_coordinate_change_preserves_cross_scores_not_cosines(self):
        a=np.array([[1.,0.],[1.,1.]]);b=np.array([[.2,.5],[-.4,.3]]);t=np.diag([2.,.5])
        aa=a@t;bb=b@np.linalg.inv(t).T
        np.testing.assert_allclose(a@b.T,aa@bb.T)
        self.assertAlmostEqual(m.cosine(a[0],a[1]),1/math.sqrt(2));self.assertAlmostEqual(m.cosine(aa[0],aa[1]),2/math.sqrt(4.25))
        self.assertNotAlmostEqual(m.cosine(a[0],a[1]),m.cosine(aa[0],aa[1]))
    def test_uniform_count_scale_can_be_absorbed_in_bias_when_weights_saturated(self):
        p=m.initialize(2,2);x=np.array([[0,2],[1,0]])
        shifted=copy.deepcopy(p);shifted['word_bias']+=math.log(2)
        self.assertAlmostEqual(m.loss_gradient(p,x,xmax=1)[0],m.loss_gradient(shifted,2*x,xmax=1)[0])
    def test_training_decreases_exact_declared_objective(self):
        x=m.cooccurrences([['a','b','a'],['b','c']])['matrix'];p=m.initialize(3,2)
        fitted,trace=m.train(p,x,steps=40)
        self.assertEqual(len(trace),41);self.assertLess(trace[-1],trace[0]);self.assertTrue(all(b<a for a,b in zip(trace,trace[1:])))
        self.assertAlmostEqual(trace[-1],m.loss_gradient(fitted,x)[0])
    def test_training_and_counting_do_not_mutate_inputs(self):
        rows=[['a','b','a']];saved=copy.deepcopy(rows);x=m.cooccurrences(rows)['matrix'];p=m.initialize(2,2);old=copy.deepcopy(p);before=x.copy()
        m.train(p,x,steps=3);self.assertEqual(rows,saved);np.testing.assert_array_equal(x,before)
        for key in p:np.testing.assert_array_equal(p[key],old[key])
    def test_zero_steps_and_no_observations_preserve_parameters(self):
        p=m.initialize(2,2)
        for steps in [0,4]:
            fitted,trace=m.train(p,np.zeros((2,2)),steps=steps);self.assertEqual(trace,[0.])
            for key in p:np.testing.assert_array_equal(fitted[key],p[key])
    def test_seeded_initialization_and_unicode_counts(self):
        a=m.initialize(2,2);b=m.initialize(2,2);np.testing.assert_array_equal(a['word'],b['word'])
        self.assertFalse(np.array_equal(a['word'],a['context']))
        r=m.cooccurrences([['é','e\u0301']]);self.assertEqual(len(r['vocabulary']),2)
    def test_invalid_counts_parameters_and_hyperparameters(self):
        p=m.initialize(2,2)
        for x in [np.zeros((3,3)),[[-1,0],[0,1]],[[math.nan,0],[0,1]]]:
            with self.assertRaises(ValueError):m.loss_gradient(p,x)
        for options in [{'xmax':0},{'alpha':0},{'alpha':2},{'xmax':True}]:
            with self.assertRaises(ValueError):m.weighting([1],**options)
        for rows in [[],[[]],'a b',[['\ud800']],[['']]]:
            with self.assertRaises(ValueError):m.cooccurrences(rows)
        with self.assertRaises(ValueError):m.cooccurrences([['a']],window=True)
    def test_nonfinite_and_overflow_are_errors_zero_cosine_undefined(self):
        p=m.initialize(2,2);p['word'][:]=1e308;p['context'][:]=1e308
        with self.assertRaises(ValueError):m.loss_gradient(p,np.ones((2,2)))
        self.assertIsNone(m.cosine([0,0],[1,0]))
        self.assertAlmostEqual(m.cosine([1e300,0],[1e300,0]),1)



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
