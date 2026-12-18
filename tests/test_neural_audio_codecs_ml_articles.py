"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='neural-audio-codecs';FORMULAS=8;CODE_LINES=133;name='codec';KIND="concept"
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

class CodecTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.output=m.demo()
    def test_01_blocks(self):
        np.testing.assert_array_equal(m.blocks([1,.5,-1]),[[1,.5,-1,0]])
        for x in [[],[2],[float('nan')],[[0]],np.zeros(1025),[True]]:
            with self.assertRaises(ValueError):m.blocks(x)
    def test_02_quantizer_hand(self):
        b=np.zeros((2,4,2));b[0,1]=[1,0];b[1,1]=[0,.5]
        q=m.quantize([[1,.6]],b)
        np.testing.assert_array_equal(q['codes'],[[1,1]])
        np.testing.assert_allclose(q['values'],[[1,.5]])
        np.testing.assert_allclose(q['residual_mse'],[.68,.18,.005])
    def test_03_ties_and_zero(self):
        q=m.quantize([[0,0],[1,1]],np.zeros((2,4,2)))
        np.testing.assert_array_equal(q['codes'],0)
        np.testing.assert_allclose(q['residual_mse'],[.5,.5,.5])
    def test_04_residual_bound(self):
        rng=np.random.default_rng(23)
        for _ in range(20):
            b=rng.uniform(-8,8,(2,4,2));b[:,0]=0
            errors=m.quantize(rng.uniform(-64,64,(16,2)),b)['residual_mse']
            self.assertTrue(np.all(np.diff(errors)<=1e-12))
    def test_05_lloyd_bounds(self):
        b=np.zeros((2,4,2));b[:,1]=1;b[:,2]=-2;b[:,3]=3
        updated=m.update_books([[64,64],[60,60]],b)
        np.testing.assert_array_equal(updated[:,0],0)
        self.assertLessEqual(abs(updated).max(),8)
        np.testing.assert_array_equal(updated[:,2],b[:,2])
        self.assertFalse(np.shares_memory(updated,b))
    def test_06_decoder_gradient(self):
        x=np.array([.1,.5,-.3,.2,.6,-.2,.1,-.5]);p=m.initialize();r=m.objective(x,p);eps=1e-6
        for index in np.ndindex(p['decoder'].shape):
            plus=copy.deepcopy(p);minus=copy.deepcopy(p);plus['decoder'][index]+=eps;minus['decoder'][index]-=eps
            numerical=(m.objective(x,plus)['loss']-m.objective(x,minus)['loss'])/(2*eps)
            self.assertAlmostEqual(numerical,r['gradient']['decoder'][index],places=8)
    def test_07_encoder_surrogate_gradient(self):
        signal=np.array([.1,.5,-.3,.2,.6,-.2,.1,-.5]);p=m.initialize();r=m.objective(signal,p);x=m.blocks(signal);eps=1e-6
        def surrogate(e):
            z=x@e;q=z+r['quantized']-r['latent']
            return np.mean((q@p['decoder']-x)**2)+.25*np.mean((z-r['quantized'])**2)
        for index in np.ndindex(p['encoder'].shape):
            plus=p['encoder'].copy();minus=plus.copy();plus[index]+=eps;minus[index]-=eps
            self.assertAlmostEqual((surrogate(plus)-surrogate(minus))/(2*eps),r['gradient']['encoder'][index],places=8)
    def test_08_surrogate_not_discrete_derivative(self):
        p=dict(encoder=np.eye(4,2),decoder=np.eye(2,4),books=np.zeros((2,4,2)));p['books'][:,1:]=4
        x=[.2,.1,0,0];r=m.objective(x,p,beta=0);eps=1e-6
        plus=copy.deepcopy(p);minus=copy.deepcopy(p);plus['encoder'][0,0]+=eps;minus['encoder'][0,0]-=eps
        true=(m.objective(x,plus,beta=0)['loss']-m.objective(x,minus,beta=0)['loss'])/(2*eps)
        self.assertEqual(true,0);self.assertAlmostEqual(r['gradient']['encoder'][0,0],-.02)
    def test_09_packet_known_bits(self):
        packet=m.pack(np.array([[0,1],[2,3]]),8,b'abcd')
        self.assertEqual(packet,b'AWC1\x00\x08\x02\x02abcd\x1b')
        np.testing.assert_array_equal(m.unpack(packet,b'abcd')['codes'],[[0,1],[2,3]])
    def test_10_packet_padding_and_size(self):
        packet=m.pack(np.array([[3]]),1,b'abcd');self.assertEqual(packet[-1],192)
        for bad in [packet[:-1],packet+b'\0',packet[:-1]+b'\xc1',b'BAD!'+packet[4:]]:
            with self.assertRaises(ValueError):m.unpack(bad,b'abcd')
        with self.assertRaises(ValueError):m.unpack(packet,b'xxxx')
    def test_11_packet_extremes(self):
        for n,active in itertools.product([1,3,4,5,1024],[1,2]):
            c=np.arange(((n+3)//4)*active).reshape(-1,active)%4;p=m.pack(c,n,b'abcd');u=m.unpack(p,b'abcd')
            np.testing.assert_array_equal(c,u['codes']);self.assertEqual(u['length'],n)
            self.assertEqual(len(p),12+(c.size*2+7)//8)
    def test_12_roundtrip_and_model(self):
        p=m.initialize();x=np.linspace(-.5,.5,7)
        for active in [1,2]:
            packet=m.encode(x,p,active);decoded=m.decode(packet,p)
            np.testing.assert_allclose(decoded,m.objective(x,p,active)['signal']);self.assertEqual(len(decoded),7)
        q=copy.deepcopy(p);q['decoder'][0,0]+=.01
        with self.assertRaises(ValueError):m.decode(packet,q)
        q=copy.deepcopy(p);q['encoder']*=.5;self.assertEqual(m.model_tag(p),m.model_tag(q))
    def test_13_training(self):
        t=self.output['training'];self.assertLess(t['last'],t['first']);self.assertEqual(len(t['history']),26)
        self.assertGreater(t['history'][1],t['first'])
        self.assertAlmostEqual(t['last'],.0465890376549014,places=10)
        zero=m.fit(np.zeros(8),steps=2);self.assertEqual(zero['history'],[0,0,0])
    def test_14_rate_accounting(self):
        self.assertEqual(self.output['protocol']['model_bytes'],192)
        for active,expected in [('1',(4000,20,10000)),('2',(8000,28,14000))]:
            r=self.output['rates'][active];self.assertEqual((r['nominal_bps'],r['packet_bytes'],r['packet_bps']),expected)
    def test_15_latent_not_waveform(self):
        v=self.output['latent_vs_decoded'];np.testing.assert_allclose(v['latent_mse'],[.5,.145]);np.testing.assert_allclose(v['decoded_mse'],[.5,12.52])
    def test_16_invalid_model_and_settings(self):
        p=m.initialize()
        for bad in [dict(p,extra=1),dict(p,decoder=np.zeros((4,2))),dict(p,books=np.ones((2,4,2)))]:
            with self.assertRaises(ValueError):m.parameters(bad)
        for active in [0,3,True,1.5]:
            with self.assertRaises(ValueError):m.quantize([[0,0]],p['books'],active)
        for rate in [0,.2,float('nan'),True]:
            with self.assertRaises(ValueError):m.fit([0],steps=0,rate=rate)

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
