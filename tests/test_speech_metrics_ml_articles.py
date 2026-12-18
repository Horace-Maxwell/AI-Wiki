"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='speech-metrics';FORMULAS=7;CODE_LINES=91;name='metrics';KIND="concept"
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
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-11),(a,b))
    else:case.assertEqual(a,b)
import numpy as np
docs={lang:(front(read(lang)),read(lang),program(read(lang))) for lang in ["en","zh"]}

import copy,itertools

class MetricsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.output=m.demo()
    def test_01_edit_counts(self):
        r=m.align('a b c','a x c z');self.assertEqual(r['counts'],dict(H=2,S=1,D=0,I=1));self.assertEqual(r['wer'],2/3)
        self.assertEqual(m.align('a b c','a')['counts'],dict(H=1,S=0,D=2,I=0))
    def test_02_independent_distance_oracle(self):
        def distance(a,b):
            if not a:return len(b)
            if not b:return len(a)
            return min(distance(a[1:],b[1:])+(a[0]!=b[0]),1+distance(a[1:],b),1+distance(a,b[1:]))
        strings=['']+[' '.join(s) for n in [1,2,3] for s in itertools.product('ab',repeat=n)]
        for a,b in itertools.product(strings,repeat=2):
            r=m.align(a,b);self.assertEqual(r['edits'],distance(a.split(),b.split()))
            c=r['counts'];self.assertEqual(c['H']+c['S']+c['D'],len(a.split()));self.assertEqual(c['H']+c['S']+c['I'],len(b.split()))
    def test_03_tie_policy(self):self.assertEqual(m.align('a b','b a')['operations'],['S','S'])
    def test_04_empty_reference(self):
        for hypothesis,n in [('',0),('invented words',2)]:
            r=m.align('',hypothesis);self.assertIsNone(r['wer']);self.assertEqual(r['counts']['I'],n)
    def test_05_normalization_and_over_100(self):
        self.assertEqual(self.output['normalization']['wer'],.5);self.assertEqual(self.output['over_100_percent']['wer'],3)
        self.assertEqual(m.align('a\n b','a b')['wer'],0)
    def test_06_micro_macro_reversal(self):
        s=self.output['corpus']['summary'];self.assertEqual(s['a']['pooled_wer'],.1);self.assertEqual(s['b']['pooled_wer'],.3)
        self.assertEqual(s['a']['macro_wer'],.5);self.assertAlmostEqual(s['b']['macro_wer'],1/6)
        self.assertEqual(s['a']['sentence_error_rate'],.5)
    def test_07_mixed_empty_corpus(self):
        r=m.evaluate([dict(id='1',speaker='s',reference='',a='x',b=''),dict(id='2',speaker='s',reference='y',a='y',b='y')])
        self.assertEqual(r['summary']['a']['pooled_wer'],1);self.assertEqual(r['summary']['a']['macro_wer'],0);self.assertEqual(r['summary']['a']['empty_reference_insertions'],1)
    def test_08_bootstrap_exact(self):
        r=self.output['bootstrap'];self.assertEqual(r['replicates'],4);np.testing.assert_allclose(r['differences'],[1,-.2,-.2,-1/3])
        np.testing.assert_allclose(r['percentile_95'],[-.3233333333333333,.91]);self.assertAlmostEqual(r['observed_delta'],-.2)
    def test_09_cluster_pairing(self):
        rows=[dict(id=str(i),speaker=str(i//2),reference='a b',a='a',b='a b') for i in range(4)]
        r=m.paired_bootstrap(rows);np.testing.assert_allclose(r['differences'],.5)
        for row in rows:row['a'],row['b']=row['b'],row['a']
        np.testing.assert_allclose(m.paired_bootstrap(rows)['differences'],-.5)
    def test_10_bootstrap_invalid(self):
        for rows in [[dict(id='1',speaker='s',reference='a',a='a',b='a')],[dict(id='1',speaker='s',reference='',a='',b=''),dict(id='2',speaker='t',reference='a',a='a',b='a')]]:
            with self.assertRaises(ValueError):m.paired_bootstrap(rows)
    def test_11_envelope_correlations(self):
        cases=self.output['envelope_cases']
        for name,value in [('same',1),('gain',1),('reversed',-1)]:self.assertAlmostEqual(cases[name]['score'],value)
        self.assertEqual(cases['silent']['status'],'degenerate-energy');self.assertEqual(cases['constant']['status'],'constant-envelope')
    def test_12_envelope_clipping(self):
        x=np.array([0.,1,2,3]);y=np.array([8.,0,0,1]);r=m.envelope_component(x,y,beta=-1)
        alpha=np.sqrt(14/65);clipped=np.minimum(alpha*y,(1+10**(.05))*x)
        np.testing.assert_allclose(r['clipped'],clipped);self.assertEqual(r['clipped'][0],0)
        self.assertAlmostEqual(r['score'],np.corrcoef(x,clipped)[0,1])
    def test_13_ratings_dimensions(self):
        r=self.output['ratings'];self.assertEqual(r['dimensions'],['SIG','BAK','OVRL']);self.assertEqual(r['replicates'],27)
        np.testing.assert_allclose(r['paired_mean_delta'],[-2/3,1,-2/3])
        self.assertGreater(r['a'][1],r['b'][1]);self.assertLess(r['a'][2],r['b'][2])
    def test_14_ratings_identical_and_shift(self):
        x=np.full((2,2,3),3.);r=m.ratings_summary(x,x)
        np.testing.assert_array_equal(r['listener_bootstrap_95'],np.zeros((3,2)))
        np.testing.assert_allclose(m.ratings_summary(x+1,x)['listener_bootstrap_95'],np.ones((3,2)))
    def test_15_input_validation(self):
        for text in [None,3,'x'*65,' '.join(['a']*129)]:
            with self.assertRaises(ValueError):m.tokens(text)
        for x,y,beta in [([1,2],[-1,2],-15),([1,2],[1,np.nan],-15),([1],[1],-15),([1,2],[1,2],0),([True,False],[1,2],-15)]:
            with self.assertRaises(ValueError):m.envelope_component(x,y,beta)
        with self.assertRaises(ValueError):m.ratings_summary(np.zeros((2,1,3)),np.ones((2,1,3)))
    def test_16_records_and_json(self):
        row=dict(id='1',speaker='s',reference='',a='',b='')
        with self.assertRaises(ValueError):m.evaluate([row,row])
        r=m.evaluate([row]);self.assertIsNone(r['summary']['a']['pooled_wer']);self.assertIsNone(r['summary']['a']['macro_wer'])
        json.dumps(self.output,allow_nan=False)

class ArticleExamples(unittest.TestCase):
    def test_displayed_numbers(self):
        d=m.demo()
        if name=='codec':
            self.assertAlmostEqual(d['training']['first'],.16636833282361252);self.assertAlmostEqual(d['training']['last'],.0465890376549014)
            self.assertAlmostEqual(d['training']['history'][1],.1746097857,places=8)
            self.assertEqual(d['protocol']['model_bytes'],192)
            for layer,expected in [('1',(20,10000,4000)),('2',(28,14000,8000))]:
                row=d['rates'][layer];self.assertEqual((row['packet_bytes'],row['packet_bps'],row['nominal_bps']),expected)
        else:
            s=d['corpus']['summary'];self.assertEqual(s['a']['pooled_wer'],.1);self.assertEqual(s['b']['pooled_wer'],.3)
            self.assertEqual(s['a']['macro_wer'],.5);self.assertAlmostEqual(s['b']['macro_wer'],1/6)
            np.testing.assert_allclose(d['bootstrap']['percentile_95'],[-.3233333333333333,.91]);np.testing.assert_allclose(d['ratings']['paired_mean_delta'],[-2/3,1,-2/3])
    def test_exercise_answers(self):
        if name=='codec':
            self.assertEqual(24000/320*8*np.log2(1024),6000)
            p=m.pack(np.zeros((32,1),int),128,b'abcd');self.assertEqual(len(p),20);self.assertEqual(len(p)*8/.016,10000)
            d=m.demo()['latent_vs_decoded'];np.testing.assert_allclose(d['latent_mse'],[.5,.145]);np.testing.assert_allclose(d['decoded_mse'],[.5,12.52])
            model=dict(encoder=np.eye(4,2),decoder=np.eye(2,4),books=np.zeros((2,4,2)));model['books'][:,1:]=4
            self.assertAlmostEqual(m.objective([.2,.1,0,0],model,beta=0)['gradient']['encoder'][0,0],-.02)
        else:
            r=m.align('','invented extra words');self.assertIsNone(r['wer']);self.assertEqual(r['counts']['I'],3)
            e=m.envelope_component([1,2,3,4],[2,4,6,8]);self.assertEqual(e['alpha'],.5);self.assertAlmostEqual(e['score'],1)
            s=m.demo()['bootstrap']['percentile_95'];self.assertLess(s[0],0);self.assertGreater(s[1],0)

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
        folder=ROOT/'public/examples/audio'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-codecs-metrics-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/audio/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
