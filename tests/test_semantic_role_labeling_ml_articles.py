"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='semantic-role-labeling';FORMULAS=8;CODE_LINES=114;name='srl'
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


def enumerate_subsets(spans,scores,core):
    valid=[]
    for flags in itertools.product([False,True],repeat=len(spans)):
        indices=[i for i,flag in enumerate(flags) if flag];tokens=[];roles=[];ok=True
        for i in indices:
            start,end,role=spans[i]
            if set(range(start,end))&set(tokens) or (role in core and role in roles):ok=False;break
            tokens.extend(range(start,end));roles.append(role)
        if ok:valid.append((indices,float(sum(scores[i] for i in indices))))
    return valid


class SrlChecks(unittest.TestCase):
    def test_hand_partition_best_and_marginals(self):
        r=m.infer(2,None,[(0,1,'ARG0'),(1,2,'ARG0'),(1,2,'ARG1')],np.log([2,3,5]))
        self.assertAlmostEqual(math.exp(r['log_partition']),21);self.assertEqual(r['selected'],[0,2])
        self.assertAlmostEqual(math.exp(r['best_score']),10);np.testing.assert_allclose(r['marginals'],[12/21,3/21,15/21])
    def test_relaxing_core_uniqueness_adds_mass(self):
        r=m.infer(2,None,[(0,1,'ARG0'),(1,2,'ARG0'),(1,2,'ARG1')],np.log([2,3,5]),core=())
        self.assertAlmostEqual(math.exp(r['log_partition']),27)
    def test_independent_subset_oracle(self):
        rng=np.random.default_rng(33);spans=[(0,1,'ARG0'),(1,2,'ARG0'),(0,2,'ARG1'),(2,3,'ARG1'),(1,3,'M'),(0,3,'M')]
        for _ in range(8):
            scores=rng.normal(size=6);rows=enumerate_subsets(spans,scores,('ARG0','ARG1'));z=sum(math.exp(s) for _,s in rows)
            r=m.infer(3,None,spans,scores,core=('ARG0','ARG1'))
            self.assertAlmostEqual(r['log_partition'],math.log(z));self.assertAlmostEqual(r['best_score'],max(s for _,s in rows))
            for i in range(6):self.assertAlmostEqual(r['marginals'][i],sum(math.exp(s) for ids,s in rows if i in ids)/z)
    def test_score_derivatives_are_marginals(self):
        spans=[(0,1,'ARG0'),(1,2,'ARG0'),(1,2,'ARG1')];scores=np.array([.2,-.1,.4]);r=m.infer(2,None,spans,scores)
        for i in range(3):
            a=scores.copy();b=scores.copy();a[i]+=1e-6;b[i]-=1e-6
            numeric=(m.infer(2,None,spans,a)['log_partition']-m.infer(2,None,spans,b)['log_partition'])/2e-6
            self.assertAlmostEqual(numeric,r['marginals'][i],places=8)
    def test_linear_loss_full_gradient(self):
        e=m.demo()['example'];x=np.array(e['features']);w=np.array([.2,-.3,.1]);args=(7,1,e['spans'],x)
        loss,gradient,_=m.loss_gradient(*args,w,e['gold'])
        for i in range(len(w)):
            a=w.copy();b=w.copy();a[i]+=1e-6;b[i]-=1e-6
            numeric=(m.loss_gradient(*args,a,e['gold'])[0]-m.loss_gradient(*args,b,e['gold'])[0])/2e-6
            self.assertAlmostEqual(numeric,gradient[i],places=7)
    def test_global_argmax_avoids_greedy_conflicts(self):
        r=m.demo();self.assertEqual(r['initial']['selected'],[0,2,3,6]);self.assertAlmostEqual(r['initial']['best_score'],11.5)
        self.assertEqual(r['final']['selected'],r['example']['gold']);self.assertTrue(all(a>=b-1e-12 for a,b in zip(r['loss_trace'],r['loss_trace'][1:])))
    def test_adjunct_role_can_repeat(self):
        r=m.infer(2,None,[(0,1,'M'),(1,2,'M')],[1,1]);self.assertEqual(r['selected'],[0,1])
    def test_empty_sentence_and_empty_candidates(self):
        for n in (0,3):
            r=m.infer(n,None,[],[]);self.assertEqual(r['selected'],[]);self.assertEqual(r['log_partition'],0)
    def test_negative_scores_keep_empty_map(self):
        r=m.infer(2,None,[(0,1,'A'),(1,2,'B')],[-2,-3]);self.assertEqual(r['selected'],[]);self.assertGreater(r['log_partition'],0)
    def test_log_domain_does_not_overflow_at_large_scores(self):
        r=m.infer(2,None,[(0,1,'A'),(1,2,'B')],[1000,1000]);self.assertAlmostEqual(r['log_partition'],2000);np.testing.assert_allclose(r['marginals'],[1,1])
    def test_invalid_spans_and_predicate_rejected(self):
        for n,p,spans in [(3,1,[(0,2,'A')]),(2,None,[(1,1,'A')]),(2,None,[(0,3,'A')]),(2,3,[(0,1,'A')]),(2,None,[(0,1,'')])]:
            with self.assertRaises(ValueError):m.infer(n,p,spans,[0])
    def test_duplicate_candidates_roles_and_bad_scores_rejected(self):
        with self.assertRaises(ValueError):m.infer(1,None,[(0,1,'A')]*2,[0,0])
        with self.assertRaises(ValueError):m.infer(1,None,[(0,1,'A')],[0],core=('A','A'))
        for score in [math.nan,math.inf,1e200]:
            with self.assertRaises(ValueError):m.infer(1,None,[(0,1,'A')],[score])
    def test_invalid_gold_rejected(self):
        spans=[(0,1,'ARG0'),(1,2,'ARG0'),(0,2,'ARG1')]
        for gold in [[0,0],[0,1],[0,2],[3]]:
            with self.assertRaises(ValueError):m.loss_gradient(2,None,spans,np.ones((3,1)),[1],gold)
    def test_tie_is_deterministic_and_input_is_unchanged(self):
        spans=[(0,1,'A'),(1,2,'B')];scores=np.zeros(2);a=m.infer(2,None,spans,scores);b=m.infer(2,None,spans,scores)
        self.assertEqual(a,b);np.testing.assert_array_equal(scores,[0,0]);self.assertEqual(spans,[(0,1,'A'),(1,2,'B')])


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
