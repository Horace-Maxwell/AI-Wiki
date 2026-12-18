"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='coreference';FORMULAS=9;CODE_LINES=125;name='coref'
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
import itertools,math,unittest
import numpy as np


class CoreferenceChecks(unittest.TestCase):
    def test_dummy_and_exact_hand_distribution(self):
        p=np.zeros((3,3));p[1,0]=math.log(11/9);p[2,:2]=math.log(3/4);r=m.distribution(np.zeros(3),p)
        np.testing.assert_allclose(r[1]['probabilities'],[.45,.55]);np.testing.assert_allclose(r[2]['probabilities'],[.4,.3,.3])
    def test_independent_forest_enumeration_is_normalized(self):
        r=m.distribution(np.array([.2,-.3,.5]),np.zeros((3,3)));total=0.
        for indices in itertools.product(*(range(len(row['antecedents'])) for row in r)):
            total+=math.prod(row['probabilities'][j] for row,j in zip(r,indices))
        self.assertAlmostEqual(total,1)
    def test_map_forest_is_not_necessarily_map_partition(self):
        r=m.demo()['map_forest_counterexample'];mass={}
        for indices in itertools.product(*(range(len(row['antecedents'])) for row in r['rows'])):
            links=[row['antecedents'][j] for row,j in zip(r['rows'],indices)];key=tuple(map(tuple,m.clusters(links)))
            mass[key]=mass.get(key,0)+math.prod(row['probabilities'][j] for row,j in zip(r['rows'],indices))
        self.assertEqual(r['clusters'],[[0,1],[2]]);self.assertAlmostEqual(math.exp(r['log_probability']),.22)
        self.assertAlmostEqual(mass[((0,1,2),)],.33);self.assertEqual(max(mass,key=mass.get),((0,1,2),))
    def test_multiple_gold_antecedents_are_marginalized(self):
        loss,gm,gp=m.loss_gradient(np.zeros(3),np.zeros((3,3)),[0,0,0])
        self.assertAlmostEqual(loss,math.log(3));np.testing.assert_allclose(gp[2,:2],[-1/6,-1/6])
    def test_all_active_score_gradients(self):
        mm=np.array([.2,-.1,.3]);p=np.array([[0,0,0],[.4,0,0],[-.2,.1,0.]])
        loss,gm,gp=m.loss_gradient(mm,p,[0,0,0])
        for i in range(3):
            a=mm.copy();b=mm.copy();a[i]+=1e-6;b[i]-=1e-6
            self.assertAlmostEqual((m.loss_gradient(a,p,[0,0,0])[0]-m.loss_gradient(b,p,[0,0,0])[0])/2e-6,gm[i],places=8)
            for j in range(i):
                a=p.copy();b=p.copy();a[i,j]+=1e-6;b[i,j]-=1e-6
                self.assertAlmostEqual((m.loss_gradient(mm,a,[0,0,0])[0]-m.loss_gradient(mm,b,[0,0,0])[0])/2e-6,gp[i,j],places=8)
    def test_pruned_gold_uses_dummy(self):
        mask=np.zeros((3,3),dtype=bool);mask[2,1]=True
        loss,gm,gp=m.loss_gradient(np.zeros(3),np.zeros((3,3)),[0,1,0],mask)
        self.assertAlmostEqual(loss,math.log(2));self.assertEqual(gp[2,1],.5);self.assertEqual(gp[2,0],0)
    def test_nongold_mentions_do_not_form_a_none_cluster(self):
        loss,gm,gp=m.loss_gradient(np.zeros(2),np.zeros((2,2)),[None,None]);self.assertAlmostEqual(loss,math.log(2));self.assertEqual(gp[1,0],.5)
    def test_loss_stays_finite_when_gold_probability_underflows(self):
        p=np.zeros((2,2));p[1,0]=1000;loss,gm,gp=m.loss_gradient(np.zeros(2),p,[0,1])
        self.assertAlmostEqual(loss,1000);self.assertTrue(np.isfinite(gm).all());self.assertEqual(gp[1,0],1)
    def test_training_fits_fixed_toy_without_mutating_input(self):
        r=m.demo();self.assertEqual(r['trained']['clusters'],[[0,2],[1,3]])
        self.assertTrue(all(a>=b-1e-12 for a,b in zip(r['loss_trace'],r['loss_trace'][1:])))
        mm=np.zeros(2);p=np.zeros((2,2));m.fit(mm,p,[0,0],steps=1);np.testing.assert_array_equal(mm,0);np.testing.assert_array_equal(p,0)
    def test_split_metrics_are_distinct(self):
        r=m.measures([['a','b','c']],[['a','b'],['c']])
        self.assertAlmostEqual(r['muc']['precision'],1);self.assertAlmostEqual(r['muc']['recall'],.5)
        self.assertAlmostEqual(r['b3']['recall'],5/9);self.assertAlmostEqual(r['b3']['precision'],1)
        self.assertAlmostEqual(r['ceaf_e']['recall'],.8);self.assertAlmostEqual(r['ceaf_e']['precision'],.4)
    def test_missing_spurious_mentions_match_paper_example(self):
        r=m.demo()['missing_spurious_example'];self.assertAlmostEqual(r['muc']['f1'],.4)
        self.assertAlmostEqual(r['b3']['recall'],35/84);self.assertAlmostEqual(r['b3']['precision'],.5)
        self.assertAlmostEqual(r['ceaf_e']['recall'],.65);self.assertAlmostEqual(r['ceaf_e']['precision'],1.3/3)
    def test_ceaf_matching_matches_permutation_oracle(self):
        key=[['a','b'],['c','d'],['e']];resp=[['a','c'],['b','d','e']]
        scores=[sum(2*len(set(resp[i])&set(key[j]))/(len(resp[i])+len(key[j])) for i,j in enumerate(choice)) for choice in itertools.permutations(range(3),2)]
        r=m.measures(key,resp);self.assertAlmostEqual(r['ceaf_e']['precision']*2,max(scores))
    def test_metrics_are_permutation_invariant(self):
        k=[['a','b'],['c']];r=[['b','c'],['a']]
        self.assertEqual(m.measures(k,r),m.measures([['c'],['b','a']],[['a'],['c','b']]))
    def test_empty_and_singleton_policy_is_explicit(self):
        self.assertEqual(m.decode([],np.zeros((0,0)))['clusters'],[])
        self.assertEqual(m.measures([],[])['mean_f1'],0)
        r=m.measures([['a']],[['a']]);self.assertEqual(r['muc']['f1'],0);self.assertEqual(r['b3']['f1'],1)
    def test_future_links_bad_masks_and_duplicate_partition_rejected(self):
        with self.assertRaises(ValueError):m.clusters([-1,1])
        with self.assertRaises(ValueError):m.distribution([0],[[0]],np.ones((1,1),dtype=bool))
        with self.assertRaises(ValueError):m.distribution([0],[[math.nan]])
        with self.assertRaises(ValueError):m.measures([['a'],['a']],[['a']])
        with self.assertRaises(ValueError):m.measures([[]],[])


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
        correction=ROOT/'editorial/corrections/011a-literal-sets'
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(correction/Path(__file__).name).read_bytes())
        recorded=json.loads((correction/'correction.json').read_text())
        self.assertEqual(recorded['tests'][str(Path(__file__).relative_to(ROOT))]['after'],hashlib.sha256(later_animation.frozen_form(__file__).encode()).hexdigest())
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            original=(FOLDER/f'{locale}.mdx').read_text();current=read(locale)
            expected=current.replace('\\{','{').replace('\\}','}')
            old_normalized=original.replace('\\{','{').replace('\\}','}')
            self.assertEqual(expected,old_normalized)
            saved=recorded['files'][f'src/content/articles/{locale}/{TOPIC}.mdx']
            self.assertEqual(saved['before'],hashlib.sha256(original.encode()).hexdigest())
            self.assertEqual(saved['after'],hashlib.sha256(current.encode()).hexdigest())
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
