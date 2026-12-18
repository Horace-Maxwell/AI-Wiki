"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='relation-extraction';FORMULAS=6;CODE_LINES=118;name='relation'
FOLDER=ROOT/'editorial/pending-011'/TOPIC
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
import numpy as np
import copy,math,unittest
import numpy as np


class RelationChecks(unittest.TestCase):
    def test_names_are_masked_but_order_is_preserved(self):
        a=m.example('A','B',['works','for']);b=m.example('C','D',['works','for'])
        self.assertEqual(m.features(a),m.features(b));self.assertNotEqual(m.features(a),m.features(m.example('A','B',['works','for'],True)))
    def test_bag_sums_evidence_with_explicit_duplicates(self):
        r=m.example('A','B',['works','for']);one=m.features(r);r['sentences']*=2;two=m.features(r)
        self.assertEqual(two,{k:2*v for k,v in one.items()})
    def test_train_only_vocabulary_and_unknown_features(self):
        train=[m.example('A','B',['works','for'])];v=m.vocabulary(train);before=v.copy()
        x=m.transform([m.example('C','D',['spoke','near'])],v);self.assertEqual(x[0,0],4);self.assertEqual(v,before)
    def test_hand_zero_logits_loss_and_gradient(self):
        x=np.array([[1.,2.]]);loss,gw,gb,p=m.objective(x,np.array([0]),np.zeros((2,5)),np.zeros(5))
        self.assertAlmostEqual(loss,math.log(5));np.testing.assert_allclose(p,[np.ones(5)/5]);np.testing.assert_allclose(gb,[-.8,.2,.2,.2,.2]);np.testing.assert_allclose(gw,x.T@gb[None,:])
    def test_every_weight_and_bias_gradient(self):
        rng=np.random.default_rng(81);x=rng.normal(size=(3,4));y=np.array([0,3,4]);w=rng.normal(size=(4,5))*.1;b=rng.normal(size=5)*.1
        _,gw,gb,_=m.objective(x,y,w,b)
        for idx in np.ndindex(w.shape):
            a=w.copy();c=w.copy();a[idx]+=1e-6;c[idx]-=1e-6
            self.assertAlmostEqual((m.objective(x,y,a,b)[0]-m.objective(x,y,c,b)[0])/2e-6,gw[idx],places=8)
        for i in range(5):
            a=b.copy();c=b.copy();a[i]+=1e-6;c[i]-=1e-6
            self.assertAlmostEqual((m.objective(x,y,w,a)[0]-m.objective(x,y,w,c)[0])/2e-6,gb[i],places=8)
    def test_large_common_shift_preserves_loss_and_probabilities(self):
        x=np.array([[1.,2.]]);w=np.zeros((2,5));b=np.array([1.,2.,3.,4.,5.]);a=m.objective(x,np.array([0]),w,b);c=m.objective(x,np.array([0]),w,b+1e6)
        self.assertAlmostEqual(a[0],c[0]);np.testing.assert_allclose(a[3],c[3])
    def test_training_trace_and_disjoint_toy_predictions(self):
        r=m.demo();self.assertEqual(r['predictions'],r['gold']);self.assertEqual(r['test_metrics']['macro_f1'],1)
        self.assertTrue(all(a>=b-1e-12 for a,b in zip(r['loss_trace'],r['loss_trace'][1:])))
    def test_direction_error_counts_as_fp_and_fn_in_same_family(self):
        r=m.demo()['direction_error'];self.assertEqual(r['families']['employment'],{'tp':1,'fp':1,'fn':1,'f1':.5});self.assertEqual(r['macro_f1'],.25)
    def test_other_inflates_accuracy_without_improving_macro(self):
        a=m.demo()['direction_error'];b=m.demo()['other_inflation'];self.assertEqual(a['macro_f1'],b['macro_f1']);self.assertEqual(a['accuracy'],.25);self.assertEqual(b['accuracy'],21/24)
    def test_reversed_pair_cannot_leak_across_split(self):
        a=m.example('A','B',['works','for']);b=m.example('A','B',['is','in'],True)
        with self.assertRaises(ValueError):m.assert_disjoint_groups([a],[b])
    def test_overlapping_and_invalid_spans_rejected(self):
        for span in [[0,2],[2,2],[-1,0]]:
            r=m.example('A','B',[]);r['sentences'][0]['span1']=span
            with self.assertRaises(ValueError):m.features(r)
    def test_model_contract_and_empty_predictions(self):
        with self.assertRaises(ValueError):m.objective(np.ones((1,1)),[5],np.zeros((1,5)),np.zeros(5))
        with self.assertRaises(ValueError):m.objective(np.ones((1,1)),[0],np.full((1,5),np.nan),np.zeros(5))
        model=m.fit([m.example('A','B',['met'])],['other'],steps=1);self.assertEqual(m.predict(model,[]),([],[]))
    def test_inputs_and_registry_order_are_not_mutated(self):
        rows=[m.example('A','B',['met'])];before=copy.deepcopy(rows);a=m.fit(rows,['other'],steps=2);b=m.fit(rows,['other'],steps=2)
        self.assertEqual(rows,before);self.assertEqual(a['vocabulary'],b['vocabulary']);np.testing.assert_array_equal(a['weights'],b['weights'])


class ArticleExamples(unittest.TestCase):
    def test_declared_numeric_examples(self):
        r=m.demo()
        if name=='information_extraction':
            self.assertEqual(len(r['extraction']['claims']),5);self.assertEqual(len(r['extraction']['rejected']),2)
            self.assertEqual((r['qualified_score']['tp'],r['qualified_score']['fp'],r['qualified_score']['fn']),(5,0,1))
            self.assertEqual((r['context_stripped_score']['tp'],r['context_stripped_score']['fp'],r['context_stripped_score']['fn']),(2,3,4));return
        if name=='sentiment':
            self.assertEqual(len(r['cases']),6);self.assertAlmostEqual(r['with_negation']['accuracy'],4/6)
            self.assertEqual(r['with_negation']['macro_f1'],.75);self.assertAlmostEqual(r['without_negation']['macro_f1'],2/3);return
        if name=='text_classification':
            self.assertEqual(r['alpha'],.25);self.assertEqual([x['macro_f1'] for x in r['validation_trials']],[1,1,1])
            self.assertAlmostEqual(r['automatic_metrics']['accuracy_all'],2/3)
            self.assertEqual(r['selective_metrics']['coverage'],.5);self.assertEqual(r['selective_metrics']['accuracy_accepted'],1)
            self.assertAlmostEqual(r['majority_metrics']['macro_f1'],1/6);return
        expected={'srl':(.823570,.007673),'coref':(3.178054,.051008),'relation':(1.609438,.016209)}[name]
        self.assertAlmostEqual(r['loss_trace'][0],expected[0],delta=5e-7)
        self.assertAlmostEqual(r['loss_trace'][-1],expected[1],delta=5e-7)
        self.assertEqual(len(r['loss_trace']),81 if name=='relation' else 51)
    def test_exercise_arithmetic(self):
        if name=='srl':
            e=m.demo()['example'];scores=np.asarray(e['features'])[:,0].copy()
            scores[5]=6.5001;self.assertEqual(m.infer(7,1,e['spans'],scores)['selected'],[0,5,6])
            scores[5]=6.4999;self.assertEqual(m.infer(7,1,e['spans'],scores)['selected'],[0,2,3,6])
            self.assertEqual(2*3/(2*3+1+1),.75)
        elif name=='information_extraction':
            r=m.demo();self.assertAlmostEqual(r['qualified_score']['f1'],10/11)
            self.assertAlmostEqual(r['context_stripped_score']['f1'],4/11);self.assertAlmostEqual(.9**3,.729)
        elif name=='relation':
            r=m.demo();self.assertEqual(r['direction_error']['macro_f1'],.25)
            self.assertEqual(r['other_inflation']['accuracy'],21/24)
            gold=[0,1,2,4];pred=[1,1,4,2]
            directional=sum(2*sum(a==b==c for a,b in zip(gold,pred))/(gold.count(c)+pred.count(c)) if gold.count(c)+pred.count(c) else 0 for c in range(4))/4
            self.assertAlmostEqual(directional,1/6);self.assertNotEqual(directional,r['direction_error']['macro_f1'])
        elif name=='sentiment':
            r=m.demo();self.assertEqual(r['intensifier']['evidence'][0]['value'],-3)
            self.assertEqual(r['cases'][4]['prediction'],'negative');self.assertEqual(r['cases'][4]['gold_intent'],'positive')
            self.assertEqual(r['mixed_aspects']['aspects']['food']['label'],'positive');self.assertEqual(r['mixed_aspects']['aspects']['service']['label'],'negative')
        elif name=='text_classification':
            model=m.fit([m.row('a','x x y','a'),m.row('b','y','b')])
            r=m.predict(model,[m.row('q','x x','a')])[0];self.assertAlmostEqual(r['probabilities'][0],81/106)
            r=m.demo()['selective_metrics'];self.assertEqual((r['coverage'],r['accuracy_all'],r['accuracy_accepted']),(.5,.5,1))
        else:
            r=m.measures([['a','b','c']],[['a','b'],['c']])
            self.assertAlmostEqual(r['b3']['f1'],5/7)
            self.assertAlmostEqual(r['ceaf_e']['f1'],8/15)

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
            text=read(locale);self.assertEqual(text.count('<figure data-language-task-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)


if __name__=='__main__':unittest.main()
