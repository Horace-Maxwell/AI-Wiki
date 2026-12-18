"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='named-entity-recognition';FORMULAS=8;CODE_LINES=204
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


def enumerate_paths(model,words,constrained):
    k=len(model['tags']);index={w:i for i,w in enumerate(model['vocabulary'])};paths=[]
    for ids in itertools.product(range(k),repeat=len(words)):
        labels=[model['tags'][i] for i in ids]
        if constrained:
            invalid=False
            for i,t in enumerate(labels):
                if t.startswith('I-') and (i==0 or labels[i-1]=='O' or labels[i-1][2:]!=t[2:]):invalid=True
            if invalid:continue
        value=0. if not ids else float(model['start'][ids[0]]+model['end'][ids[-1]])
        value+=sum(float(model['emission'][index.get(w,0),t]) for w,t in zip(words,ids))
        value+=sum(float(model['transition'][a,b]) for a,b in zip(ids,ids[1:]))
        paths.append((ids,value))
    maximum=max(v for _,v in paths);z=maximum+math.log(sum(math.exp(v-maximum) for _,v in paths))
    return [(ids,math.exp(v-z),v) for ids,v in paths],z


class NerChecks(unittest.TestCase):
    def test_zero_score_partition_counts_valid_and_unrestricted_paths(self):
        p=m.initialize([['x','y']])
        for key in ('emission','transition','start','end'):p[key][:]=0
        for constrained,count in [(True,11),(False,25)]:
            loss,_,r=m.loss_gradient(p,['x','y'],['B-PER','I-PER'],constrained)
            self.assertAlmostEqual(loss,math.log(count));self.assertAlmostEqual(r['log_partition'],math.log(count))
        node=m.infer(p,['x','y'])['node'];np.testing.assert_allclose(node[0],[3/11,4/11,0,4/11,0]);np.testing.assert_allclose(node[1],[3/11,3/11,1/11,3/11,1/11])
    def test_partition_and_best_path_match_independent_enumeration(self):
        p=m.initialize([['x','y']])
        for constrained in [True,False]:
            for words in [[],['x'],['x','y','x'],['unseen','y']]:
                paths,z=enumerate_paths(p,words,constrained);r=m.infer(p,words,constrained)
                self.assertAlmostEqual(r['log_partition'],z);best=max(paths,key=lambda row:row[2])
                self.assertEqual(r['tags'],[p['tags'][i] for i in best[0]]);self.assertAlmostEqual(r['best_score'],best[2])
    def test_node_and_edge_marginals_match_enumeration(self):
        p=m.initialize([['x','y']]);words=['x','y','x'];k=len(p['tags'])
        for constrained in [True,False]:
            paths,_=enumerate_paths(p,words,constrained);r=m.infer(p,words,constrained)
            node=np.zeros((3,k));edge=np.zeros((2,k,k))
            for ids,prob,_ in paths:
                for i,t in enumerate(ids):node[i,t]+=prob
                for i,(a,b) in enumerate(zip(ids,ids[1:])):edge[i,a,b]+=prob
            np.testing.assert_allclose(r['node'],node,atol=1e-12);np.testing.assert_allclose(r['edge'],edge,atol=1e-12)
            np.testing.assert_allclose(r['edge'].sum(axis=2),r['node'][:-1]);np.testing.assert_allclose(r['edge'].sum(axis=1),r['node'][1:])
    def test_all_parameter_gradients_with_repeated_token_rows(self):
        p=m.initialize([['x']]);words=['x','x'];tags=['B-PER','I-PER'];epsilon=1e-6
        for constrained in [True,False]:
            _,actual,_=m.loss_gradient(p,words,tags,constrained)
            for key in ['emission','transition','start','end']:
                expected=np.zeros_like(p[key])
                for index in np.ndindex(p[key].shape):
                    plus=copy.deepcopy(p);minus=copy.deepcopy(p);plus[key][index]+=epsilon;minus[key][index]-=epsilon
                    expected[index]=(m.loss_gradient(plus,words,tags,constrained)[0]-m.loss_gradient(minus,words,tags,constrained)[0])/(2*epsilon)
                np.testing.assert_allclose(actual[key],expected,atol=3e-8,rtol=2e-6)
    def test_forbidden_edges_have_zero_gradient_and_invalid_gold_is_rejected(self):
        p=m.initialize([['x','y']]);_,g,_=m.loss_gradient(p,['x','y'],['B-PER','I-PER']);start,edges=m.bio2_masks(p['tags'])
        np.testing.assert_array_equal(g['transition'][~edges],0.);np.testing.assert_array_equal(g['start'][~start],0.)
        with self.assertRaises(ValueError):m.loss_gradient(p,['x'],['I-PER'])
        self.assertTrue(math.isfinite(m.loss_gradient(p,['x'],['I-PER'],False)[0]))
    def test_learned_crf_scores_do_not_automatically_enforce_bio(self):
        p=m.initialize([['x']]);p['emission'][1,2]=100
        self.assertEqual(m.infer(p,['x'],False)['tags'],['I-PER'])
        self.assertNotEqual(m.infer(p,['x'],True)['tags'],['I-PER']);m.spans(m.infer(p,['x'],True)['tags'])
    def test_empty_sequence_convention_has_zero_loss_and_gradients(self):
        p=m.initialize([['x']]);loss,g,r=m.loss_gradient(p,[],[])
        self.assertEqual(loss,0.);self.assertEqual(r['tags'],[]);self.assertEqual(r['node'].shape,(0,5))
        for value in g.values():np.testing.assert_array_equal(value,0.)
    def test_path_invariant_shifts_change_log_partition_but_not_probabilities(self):
        p=m.initialize([['x','y']]);q=copy.deepcopy(p);q['emission']+=.7;q['transition']+=.4;words=['x','y','x'];gold=['B-PER','O','B-ORG']
        a,_,ra=m.loss_gradient(p,words,gold);b,_,rb=m.loss_gradient(q,words,gold)
        self.assertAlmostEqual(a,b);self.assertAlmostEqual(rb['log_partition']-ra['log_partition'],3*.7+2*.4)
        np.testing.assert_allclose(ra['node'],rb['node'],atol=1e-12)
    def test_gradient_row_and_total_sums_reflect_normalized_distributions(self):
        p=m.initialize([['x','y']]);_,g,_=m.loss_gradient(p,['x','y','x'],['B-PER','O','B-ORG'])
        np.testing.assert_allclose(g['emission'].sum(axis=1),0,atol=1e-12)
        for key in ['transition','start','end']:self.assertAlmostEqual(float(g[key].sum()),0.)
    def test_large_shared_offsets_do_not_destroy_conditional_loss_or_marginals(self):
        p=m.initialize([['x','y']])
        for key in ['emission','transition','start','end']:p[key][:]=1e20
        loss,gradient,r=m.loss_gradient(p,['x','y'],['B-PER','I-PER'])
        self.assertAlmostEqual(loss,math.log(11));np.testing.assert_allclose(r['node'].sum(axis=1),1.)
        self.assertAlmostEqual(gradient['transition'][1,2],-10/11)
    def test_large_end_offset_does_not_erase_other_small_scores(self):
        p=m.initialize([['x','y']]);p['start'][:]=[0.,.2,-.5,.7,1.];q=copy.deepcopy(p);q['end'][:]=1e20
        a,ga,_=m.loss_gradient(p,['x','y'],['B-PER','I-PER']);b,gb,_=m.loss_gradient(q,['x','y'],['B-PER','I-PER'])
        self.assertAlmostEqual(a,b,places=12)
        for key in ga:np.testing.assert_allclose(ga[key],gb[key],atol=1e-13)
    def test_large_logits_stay_finite(self):
        p=m.initialize([['x']]);p['emission'][1]=[2000,-2000,1000,-1000,0]
        value,gradient,r=m.loss_gradient(p,['x','x'],['B-PER','I-PER'])
        self.assertTrue(math.isfinite(value));np.testing.assert_allclose(r['node'].sum(axis=1),1,atol=1e-10)
        for g in gradient.values():self.assertTrue(np.isfinite(g).all())
    def test_iob1_conversion_preserves_adjacent_entity_boundaries(self):
        source=['I-ORG','I-ORG','O','I-PER','B-PER'];expected=['B-ORG','I-ORG','O','B-PER','B-PER']
        self.assertEqual(m.iob1_to_bio2(source),expected);self.assertEqual(m.spans(source,'IOB1'),[(0,2,'ORG'),(3,4,'PER'),(4,5,'PER')])
        self.assertEqual(m.spans(expected),m.spans(source,'IOB1'));self.assertEqual(source[0],'I-ORG')
    def test_invalid_bio2_is_not_silently_repaired_or_scored(self):
        for tags in [['I-PER'],['B-ORG','I-PER'],['I-'],['X-PER']]:
            with self.assertRaises(ValueError):m.spans(tags)
        with self.assertRaises(ValueError):m.span_metrics([['O']],[['I-PER']])
    def test_exact_span_scoring_distinguishes_boundaries_types_and_sentences(self):
        g=[['B-PER','I-PER'],['B-ORG']];p=[['B-PER','O'],['B-PER']];r=m.span_metrics(g,p)
        self.assertEqual((r['tp'],r['fp'],r['fn']),(0,2,2));self.assertEqual(r['f1'],0.)
        r=m.span_metrics([['B-PER'],['O']],[['O'],['B-PER']]);self.assertEqual(r['tp'],0)
    def test_outside_tokens_inflate_accuracy_without_changing_span_f1(self):
        r=m.demo();a=r['span_boundary_error'];b=r['outside_inflation']
        self.assertEqual(a['f1'],.5);self.assertEqual(b['f1'],.5);self.assertEqual(a['token_accuracy'],.75);self.assertEqual(b['token_accuracy'],23/24)
    def test_undefined_denominators_are_explicit(self):
        r=m.span_metrics([['O']],[['O']]);self.assertIsNone(r['f1']);self.assertIsNone(r['precision']);self.assertIsNone(r['recall']);self.assertEqual(r['token_accuracy'],1)
        self.assertEqual(m.span_metrics([['B-PER']],[['O']])['f1'],0)
        self.assertIsNone(m.span_metrics([],[])['token_accuracy'])
    def test_training_decreases_loss_and_leaves_initial_parameters_unchanged(self):
        words=[['x','y']];labels=[['B-PER','O']];p=m.initialize(words);old=copy.deepcopy(p)
        q,trace=m.train(p,words,labels,steps=15);self.assertLess(trace[-1],trace[0]);self.assertTrue(all(b<=a for a,b in zip(trace,trace[1:])))
        for key in ['emission','transition','start','end']:np.testing.assert_array_equal(p[key],old[key])
        self.assertEqual(q['tags'],p['tags'])
    def test_oov_mapping_does_not_expand_training_vocabulary(self):
        p=m.initialize([['x']]);original=p['vocabulary'].copy();r=m.infer(p,['unknown']);self.assertEqual(p['vocabulary'],original);self.assertEqual(len(r['tags']),1)
    def test_bad_tables_labels_and_hyperparameters_are_rejected(self):
        p=m.initialize([['x']])
        with self.assertRaises(ValueError):m.loss_gradient(p,['x'],['B-NEW'])
        for policy in [0,'BIO2']:
            with self.assertRaises(ValueError):m.infer(p,['x'],policy)
        for value in [float('nan'),float('inf')]:
            q=copy.deepcopy(p);q['start'][0]=value
            with self.assertRaises(ValueError):m.infer(q,['x'])
        for kwargs in [{'steps':-1},{'steps':True},{'rate':0},{'rate':float('inf')}]:
            with self.assertRaises(ValueError):m.train(p,[['x']],[['O']],**kwargs)


class NerExplanations(unittest.TestCase):
    def test_printed_loss_parameter_scope_and_mention_example(self):
        fixture=m.initialize([['x']])
        self.assertEqual({k:fixture[k].size for k in ('emission','transition','start','end')},
                         {'emission':10,'transition':25,'start':5,'end':5})
        result=m.demo()
        self.assertAlmostEqual(result['loss_trace'][0],4.039219,delta=5e-7)
        self.assertAlmostEqual(result['loss_trace'][-1],.075138,delta=5e-7)
        self.assertEqual(m.spans(result['gold'][0]),[(0,1,'PER'),(2,4,'ORG')])

    def test_background_accuracy_claim_uses_unchanged_entity_errors(self):
        from fractions import Fraction as Q
        result=m.demo();a=result['span_boundary_error'];b=result['outside_inflation']
        for r in [a,b]:self.assertEqual((r['tp'],r['fp'],r['fn']),(1,1,1))
        self.assertEqual(Q(2*a['tp'],2*a['tp']+a['fp']+a['fn']),Q(1,2))
        self.assertAlmostEqual(b['token_accuracy'],float(Q(23,24)))
        self.assertGreater(b['token_accuracy'],a['token_accuracy'])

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
            self.assertEqual(set(refs),used);self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']} | {'https://github.com/glample/tagger/blob/1c9618889fb89500cc5e70c45c27859b89d44449/loader.py'})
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
            text=read(locale);self.assertEqual(text.count('<figure data-structured-nlp-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
