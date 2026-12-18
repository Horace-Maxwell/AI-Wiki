"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='fasttext';FORMULAS=8;CODE_LINES=164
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


def numeric_gradient(p,inputs,target,negatives,aggregation,epsilon=1e-6):
    result={k:np.zeros_like(v) for k,v in p.items()}
    for key,array in p.items():
        for index in np.ndindex(array.shape):
            plus={k:v.copy() for k,v in p.items()};minus={k:v.copy() for k,v in p.items()}
            plus[key][index]+=epsilon;minus[key][index]-=epsilon
            result[key][index]=(m.loss_gradient(plus,inputs,target,negatives,aggregation)[0]-m.loss_gradient(minus,inputs,target,negatives,aggregation)[0])/(2*epsilon)
    return result


class FastTextChecks(unittest.TestCase):
    def test_trigram_example_and_boundary_markers(self):
        self.assertEqual(m.substrings('where',3,3),['<wh','whe','her','ere','re>'])
        self.assertEqual(m.substrings('a',1,1),['a'])
        self.assertEqual(m.substrings('a',4,4),[])
    def test_unicode_ngrams_count_codepoints_not_utf8_bytes_or_graphemes(self):
        self.assertEqual(m.substrings('é',1,2),['<é','é','é>'])
        self.assertEqual(m.substrings('研究',3,3),['<研究','研究>'])
        self.assertIn('\u0301',m.substrings('e\u0301',1,1));self.assertNotEqual(m.substrings('é'),m.substrings('e\u0301'))
    def test_ascii_hash_known_value_and_unsigned_empty_basis(self):
        self.assertEqual(m.hash32('a'),3826002220);self.assertEqual(m.hash32('a',False),3826002220)
        self.assertEqual(m.hash32(''),2166136261)
    def test_legacy_signed_nonascii_hash_has_declared_byte_semantics(self):
        # UTF-8 C3 A9; legacy promotion uses FFFFFFC3 and FFFFFFA9.
        expected=((((2166136261^0xffffffc3)*16777619)&0xffffffff)^0xffffffa9)*16777619&0xffffffff
        self.assertEqual(m.hash32('é'),expected);self.assertNotEqual(m.hash32('é'),m.hash32('é',False))
        self.assertTrue(0<=m.hash32('研究')<2**32)
    def test_whole_word_row_is_separate_from_hashed_substrings(self):
        model=m.build([['where','her']],minn=3,maxn=3,buckets=7);rows=m.features(model,'where')
        self.assertEqual(rows[0],{'id':model['index']['where'],'text':'where','kind':'whole_word','seen_gram':None})
        self.assertEqual([r['text'] for r in rows[1:]],['<wh','whe','her','ere','re>'])
        self.assertTrue(all(r['id']>=len(model['words']) for r in rows[1:]))
    def test_repeated_raw_substrings_are_not_deduplicated(self):
        model=m.build([['aaaa','other']],minn=3,maxn=3,buckets=97);rows=m.features(model,'aaaa')
        copies=[r for r in rows if r['text']=='aaa'];self.assertEqual(len(copies),2);self.assertEqual(copies[0]['id'],copies[1]['id'])
        self.assertEqual(len(rows),5)
    def test_collision_can_merge_oov_without_any_shared_raw_gram(self):
        model=m.build([['cat','dog']],minn=3,maxn=3,buckets=1)
        a=m.vector(model,'zzzz');b=m.vector(model,'qqqq')
        self.assertEqual(a['vector'],b['vector']);self.assertFalse(a['known_word'])
        self.assertFalse(set(r['text'] for r in a['trace'])&set(r['text'] for r in b['trace']))
    def test_sum_and_mean_export_have_explicit_scale(self):
        model=m.build([['cat','cats']])
        for word in ['cats','catlike']:
            total=m.vector(model,word,'sum');average=m.vector(model,word,'mean')
            np.testing.assert_allclose(total['vector'],np.array(average['vector'])*average['feature_count'])
    def test_oov_has_no_whole_word_row_and_reports_unknown_grams(self):
        model=m.build([['cat','cats']]);row=m.vector(model,'catlike')
        self.assertFalse(row['known_word']);self.assertTrue(all(r['kind']=='subword' for r in row['trace']))
        self.assertTrue(any(r['seen_gram'] for r in row['trace']));self.assertTrue(any(not r['seen_gram'] for r in row['trace']))
    def test_empty_subword_oov_has_zero_vector_and_reason(self):
        model=m.build([['longword']],minn=6,maxn=6);row=m.vector(model,'a')
        self.assertEqual(row['feature_count'],0);self.assertEqual(row['vector'],[0.,0.,0.]);self.assertEqual(row['zero_reason'],'no_subwords')
        self.assertEqual(m.vector(model,'longword')['trace'][0]['kind'],'whole_word')
    def test_zero_output_hand_gradient_accumulates_bucket_occurrences(self):
        p={'input':np.array([[1.,0.],[0.,1.]]),'output':np.zeros((3,2))}
        loss,g=m.loss_gradient(p,[0,0],1,[2,2])
        self.assertAlmostEqual(loss,3*math.log(2));np.testing.assert_array_equal(g['input'],0)
        np.testing.assert_array_equal(g['output'][1],[-1,0]);np.testing.assert_array_equal(g['output'][2],[2,0])
    def test_sum_gradient_finite_difference_with_repeated_rows_and_negatives(self):
        p=m.build([['cat','dog','play']],buckets=3,dim=2)['parameters'];inputs=[3,3,4]
        _,g=m.loss_gradient(p,inputs,0,[1,1,2]);numeric=numeric_gradient(p,inputs,0,[1,1,2],'sum')
        for key in p:np.testing.assert_allclose(g[key],numeric[key],atol=2e-9,rtol=2e-6)
    def test_mean_gradient_has_the_chain_rule_divisor(self):
        p=m.build([['cat','dog','play']],buckets=3,dim=2)['parameters'];inputs=[3,3,4]
        _,g=m.loss_gradient(p,inputs,0,[1,2],'mean');numeric=numeric_gradient(p,inputs,0,[1,2],'mean')
        for key in p:np.testing.assert_allclose(g[key],numeric[key],atol=2e-9,rtol=2e-6)
    def test_sum_vs_scaled_mean_scores_and_parameter_derivatives(self):
        p=m.build([['cat','dog']],buckets=3,dim=2)['parameters'];inputs=[0,2,2];scaled=copy.deepcopy(p);scaled['input']*=3
        a,ga=m.loss_gradient(p,inputs,0,[1],'sum');b,gb=m.loss_gradient(scaled,inputs,0,[1],'mean')
        self.assertAlmostEqual(a,b);np.testing.assert_allclose(ga['output'],gb['output']);np.testing.assert_allclose(ga['input']/3,gb['input'])
    def test_fixed_noise_uses_exclusion_and_is_reproducible(self):
        sentences=[['cat','dog'],['cat','play']];model=m.build(sentences);a=m.fixed_events(model,sentences)
        self.assertEqual(a,m.fixed_events(model,sentences));self.assertEqual(len(a),4)
        self.assertTrue(all(r['target'] not in r['negative'] for r in a))
        # With only one permitted alternative, every replacement draw is that target.
        two=m.build([['a','b']]);rows=m.fixed_events(two,[['a','b']],k=5)
        self.assertEqual(rows[0]['negative'],[0]*5);self.assertEqual(rows[1]['negative'],[1]*5)
    def test_positive_only_objective_supports_one_word_vocabulary(self):
        model=m.build([['a','a']]);events=m.fixed_events(model,[['a','a']],k=0)
        self.assertTrue(all(r['negative']==[] for r in events));self.assertGreater(m.batch(model['parameters'],events,'sum')[0],0)
    def test_training_decreases_fixed_loss_and_preserves_unused_random_rows(self):
        sentences=[['cat','plays'],['cats','play']];model=m.build(sentences,buckets=31,dim=2);events=m.fixed_events(model,sentences);before=copy.deepcopy(model)
        fitted,trace=m.train(model,events,steps=20)
        self.assertLess(trace[-1],trace[0]);self.assertTrue(all(b<a for a,b in zip(trace,trace[1:])))
        used={i for row in events for i in row['input']};self.assertEqual(fitted['touched_rows'],used)
        for index in set(range(len(model['parameters']['input'])))-used:
            np.testing.assert_array_equal(fitted['parameters']['input'][index],before['parameters']['input'][index])
        for key in model['parameters']:np.testing.assert_array_equal(model['parameters'][key],before['parameters'][key])
        self.assertEqual(model['touched_rows'],set())
    def test_nonzero_random_oov_vector_does_not_imply_any_training(self):
        model=m.build([['cat','dog']]);row=m.vector(model,'catlike')
        self.assertTrue(any(row['vector']));self.assertEqual(row['used_in_update_occurrences'],0)
    def test_extreme_finite_logits_and_overflow_contract(self):
        p={'input':np.array([[1000.]]),'output':np.array([[1.],[-1.]])}
        loss,g=m.loss_gradient(p,[0],1,[0]);self.assertEqual(loss,2000.);self.assertTrue(np.isfinite(g['input']).all())
        p={'input':np.full((2,2),1e308),'output':np.full((2,2),1e308)}
        with self.assertRaises(ValueError):m.loss_gradient(p,[0,1],1,[0])
    def test_invalid_tokens_ranges_shapes_and_sampling_inputs(self):
        for word in ['',None,'a b','<cat>','\ud800']:
            with self.assertRaises(ValueError):m.substrings(word)
        for options in [{'minn':0},{'minn':4,'maxn':3},{'buckets':0},{'dim':True}]:
            with self.assertRaises(ValueError):m.build([['cat']],**options)
        p=m.build([['cat','dog']],buckets=3)['parameters']
        for inputs,target,negatives in [([],0,[1]),([99],0,[1]),([0],0,[0]),([0],-1,[])]:
            with self.assertRaises(ValueError):m.loss_gradient(p,inputs,target,negatives)
        with self.assertRaises(ValueError):m.fixed_events(m.build([['a']]),[['a','a']],k=1)
        with self.assertRaises(ValueError):m.train(m.build([['a','b']]),[],steps=1)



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
        self.assertEqual(meta['aliases'][:2],['fastText','fasttext'])
        self.assertEqual(aliases,meta['aliases'][:1]+meta['aliases'][2:])
        self.assertEqual(len({a.lower() for a in aliases}),len(aliases))
        self.assertEqual({a.lower() for a in aliases},{a.lower() for a in meta['aliases']})
        self.assertEqual(guide['objectives'],meta['objectives'])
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
        import difflib
        delta=''.join(difflib.unified_diff((FOLDER/Path(__file__).name).read_text().splitlines(keepends=True),later_animation.frozen_form(__file__).splitlines(keepends=True),fromfile='frozen',tofile='current'))
        self.assertEqual(delta,(ROOT/'editorial/corrections/010ab-aliases/fasttext-test.diff').read_text())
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
