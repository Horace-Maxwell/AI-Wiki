"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='language-evaluation';FORMULAS=6;CODE_LINES=77;name='language_evaluation';KIND="concept"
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
import numpy as np

class EvaluationTests(unittest.TestCase):
    def test_repetition_uses_clipped_counts(self):
        c=m.config(order=1,beta=2);r=m.corpus(['aaa'],['ab'],c);self.assertEqual(r['counts'],[[[1,3,2]]]);self.assertAlmostEqual(r['score'],5/11)
    def test_averages_orders_before_f_score(self):
        c=m.config(order=2,beta=2,whitespace=True,lowercase=True);r=m.corpus(['A B'],['ab'],c)
        self.assertAlmostEqual(r['precision'],1/3);self.assertAlmostEqual(r['recall'],.5);self.assertAlmostEqual(r['score'],5/11)
    def test_identity_and_empty_contract(self):
        for text in ['a','中文','abcdef']:self.assertEqual(m.corpus([text],[text])['score'],1)
        for a,b in [('', ''),('','a'),('a','')]:self.assertEqual(m.corpus([a],[b])['score'],0)
    def test_short_sentences_use_available_orders(self):
        r=m.corpus(['a'],['a'],m.config(order=6));self.assertEqual(r['effective_order'],1)
    def test_configuration_and_signature(self):
        d=m.demo()['settings'];self.assertEqual(d[0]['score'],0);self.assertEqual(d[1]['score'],1);self.assertAlmostEqual(d[2]['score'],5/11);self.assertEqual(len({r['signature'] for r in d}),3)
    def test_aggregation_can_reverse_ranking(self):
        d=m.demo()['aggregation'];self.assertAlmostEqual(d['A']['score'],10/12);self.assertAlmostEqual(d['B']['score'],6/12);self.assertEqual(d['A']['macro'],.5);self.assertAlmostEqual(d['B']['macro'],.7)
    def test_no_ngrams_cross_sentence_boundaries(self):
        r=m.corpus(['a','b'],['ab','']);self.assertEqual(r['effective_order'],1);self.assertEqual(np.array(r['counts'])[:,1,1].sum(),0)
    def test_negation_error_can_keep_high_overlap(self):
        r=m.demo()['negation'];self.assertNotEqual(r['reference'],r['candidate']);self.assertGreater(r['score']['score'],.7)
    def test_paired_enumeration_matches_four_hand_cases(self):
        r=m.demo()['paired'];self.assertEqual(r['resamples'],4);self.assertAlmostEqual(r['observed'],1/3);self.assertAlmostEqual(r['mean'],(.6+1/3+1/3-1)/4);self.assertAlmostEqual(r['positive_fraction'],3/4);np.testing.assert_allclose(r['interval95'],[-1,.6])
    def test_identical_systems_have_zero_difference(self):
        r=m.demo()['identical'];self.assertEqual(r['interval95'],[0,0]);self.assertEqual(r['positive_fraction'],0);self.assertEqual(r['mean'],0)
    def test_paired_permutation_and_system_swap(self):
        d=m.demo()['aggregation'];a,b,refs=[d[k] for k in ['a','b','references']];c=m.config(order=1,beta=1);r=m.paired_bootstrap(a,b,refs,c);reversed_order=m.paired_bootstrap(a[::-1],b[::-1],refs[::-1],c);self.assertEqual(r,reversed_order)
        swapped=m.paired_bootstrap(b,a,refs,c);self.assertAlmostEqual(r['observed'],-swapped['observed']);np.testing.assert_allclose(r['interval95'],[-swapped['interval95'][1],-swapped['interval95'][0]])
    def test_invalid_configuration_and_alignment(self):
        for args in [dict(order=True),dict(order=0),dict(beta=0),dict(beta=float('nan')),dict(whitespace=1)]:
            with self.assertRaises(ValueError):m.config(**args)
        for h,r in [([],[]),(['a'],[]),(['x'*201],['a'])]:
            with self.assertRaises(ValueError):m.corpus(h,r)
        with self.assertRaises(ValueError):m.paired_bootstrap(['a']*6,['a']*6,['a']*6)

class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='chinese':
   self.assertAlmostEqual(r['scores']['word']['f1'],2/5);self.assertAlmostEqual(r['scores']['boundary']['f1'],2/3)
   self.assertAlmostEqual(r['coarse']['expected_selected'],1.05);self.assertAlmostEqual(r['coarse']['expected_expanded'],3.0696);self.assertAlmostEqual(r['fine']['expected_expanded'],2.267625)
   self.assertEqual(r['single_seed']['coarse'],[3,4,5,6]);self.assertEqual(r['single_seed']['fine'],[3,4]);self.assertEqual(r['code_points']['python_length'],3);self.assertEqual(r['code_points']['utf16_units'],4)
  elif name=='language_evaluation':
   self.assertAlmostEqual(r['negation']['score']['score'],.775790,delta=5e-7)
   self.assertAlmostEqual(r['paired']['mean'],1/15);self.assertEqual(r['paired']['resamples'],4);np.testing.assert_allclose(r['paired']['interval95'],[-1,.6])
   self.assertEqual(r['settings'][0]['score'],0);self.assertEqual(r['settings'][1]['score'],1);self.assertAlmostEqual(r['settings'][2]['score'],5/11)
  else:
   np.testing.assert_allclose(r['base']['literal'][0],[.5,.5,0]);np.testing.assert_allclose(r['base']['listener'][0],[.4,.6,0]);self.assertAlmostEqual(r['costly_square']['listener'][0][1],.388505,delta=5e-7)
   self.assertAlmostEqual(r['biased']['listener'][0][0],.953930,delta=5e-7);np.testing.assert_allclose(r['only_red']['listener'],[[.5,.5]]);self.assertAlmostEqual(r['strong']['listener'][0][1],33/35)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='chinese':
   from itertools import product
   p=.15;mean=second=0.
   for a,b in product((0,1),repeat=2):
    w=p**(a+b)*(1-p)**(2-a-b);k=3*a+4*b;mean+=w*k;second+=w*k*k
   self.assertAlmostEqual(mean,1.05);self.assertAlmostEqual(second-mean*mean,3.1875);self.assertAlmostEqual(7*p*(1-p),.8925)
   self.assertEqual(m.masking('甲乙',['甲乙'],0)['expected_partial_words'],0);self.assertEqual(m.masking('甲乙',['甲乙'],1)['expected_partial_words'],0)
  elif name=='language_evaluation':
   r=m.demo();a=r['aggregation'];self.assertEqual(a['A']['macro'],.5);self.assertAlmostEqual(a['B']['macro'],.7);self.assertAlmostEqual(a['A']['score'],10/12);self.assertAlmostEqual(a['B']['score'],6/12)
   self.assertEqual(r['identical']['interval95'],[0,0]);self.assertEqual(r['identical']['positive_fraction'],0)
  else:
   d=m.demo();self.assertAlmostEqual((1/3)*(1/3)+(1/2)*(1/3),5/18);self.assertAlmostEqual((1/6)/(5/18),3/5)
   a=m.infer(d['meaning']);b=m.infer(d['meaning'],costs=[1,1,1,1]);np.testing.assert_allclose(a['speaker'],b['speaker'])
   self.assertAlmostEqual(m.infer(d['meaning'],costs=[0,math.log(2),0,0])['listener'][0][1],.5)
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
            self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],KIND)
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
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources);self.assertEqual(guide['level'],front(read('en'))['level'])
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
            text=read(locale);self.assertEqual(text.count('<figure data-language-finale-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
