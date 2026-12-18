"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='sentiment-analysis';FORMULAS=4;CODE_LINES=63;name='sentiment'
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
import unittest


class SentimentChecks(unittest.TestCase):
    def test_zero_net_can_be_conflict_instead_of_neutral(self):
        r=m.analyze('food good but food bad')['aspects']['food'];self.assertEqual(r['net'],0);self.assertEqual(r['label'],'conflict')
        self.assertEqual(m.analyze('food arrived')['aspects']['food']['label'],'neutral')
    def test_positive_and_negative_aspects_remain_distinct(self):
        r=m.demo()['mixed_aspects']['aspects'];self.assertEqual(r['food']['label'],'positive');self.assertEqual(r['service']['label'],'negative')
    def test_negation_changes_local_polarity(self):
        self.assertEqual(m.analyze('food not bad')['aspects']['food']['label'],'positive')
        self.assertEqual(m.analyze('food not good')['aspects']['food']['label'],'negative')
    def test_double_negation_parity_and_window_boundary(self):
        self.assertEqual(m.analyze('food not never good')['aspects']['food']['label'],'positive')
        self.assertEqual(m.analyze('food not a b c good')['aspects']['food']['label'],'positive')
    def test_contrast_stops_negation_scope(self):
        r=m.analyze('food not good but service good')['aspects'];self.assertEqual(r['food']['label'],'negative');self.assertEqual(r['service']['label'],'positive')
    def test_intensifier_and_negation_are_explicit(self):
        e=m.demo()['intensifier']['evidence'][0];self.assertEqual(e['base'],2);self.assertEqual(e['modifier'],1.5);self.assertEqual(e['value'],-3)
    def test_known_composition_and_sarcasm_failures_are_retained(self):
        r=m.demo()['cases'];self.assertEqual(r[4]['gold_intent'],'positive');self.assertEqual(r[4]['prediction'],'negative')
        self.assertEqual(r[5]['gold_intent'],'negative');self.assertEqual(r[5]['prediction'],'positive')
    def test_equal_accuracy_can_hide_different_errors(self):
        r=m.demo();self.assertAlmostEqual(r['with_negation']['accuracy'],4/6);self.assertEqual(r['with_negation']['accuracy'],r['without_negation']['accuracy'])
        self.assertNotEqual([c['prediction'] for c in r['cases']],[c['without_negation'] for c in r['cases']])
        self.assertEqual(r['with_negation']['macro_f1'],.75)
    def test_closest_term_and_preceding_tie_rule(self):
        r=m.analyze('food is good and service is bad');self.assertEqual([e['aspect'] for e in r['evidence']],['food','service'])
    def test_unassigned_opinions_and_implicit_aspects_not_invented(self):
        r=m.analyze('delicious but expensive');self.assertEqual(r['aspects'],{})
        r=m.analyze('great');self.assertEqual(r['unassigned_opinions'],1);self.assertIsNone(r['evidence'][0]['aspect'])
    def test_every_evidence_span_matches_original_text(self):
        text='  FOOD: Very GOOD!';r=m.analyze(text)
        for t in r['tokens']:self.assertEqual(text[slice(*t['span'])].casefold(),t['word'])
        for e in r['evidence']:self.assertEqual(text[slice(*e['span'])].casefold(),e['word'])
    def test_unicode_and_numbers_are_retained_as_tokens(self):
        r=m.analyze('屏幕 2 good');self.assertEqual([t['word'] for t in r['tokens']],['屏','幕','2','good'])
    def test_invalid_contracts_and_empty_text(self):
        for n in [-1,6,True]:
            with self.assertRaises(ValueError):m.analyze('food good',negation_window=n)
        with self.assertRaises(ValueError):m.analyze('food good',aspects=['food','food'])
        self.assertEqual(m.analyze('')['aspects'],{});self.assertEqual(m.metrics([],[])['macro_f1'],0)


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
