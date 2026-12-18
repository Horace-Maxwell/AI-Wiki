"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='wavenet';FORMULAS=8;CODE_LINES=112;name='wavenet';KIND="concept"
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

class WaveNetChecks(unittest.TestCase):
    def test_01_companding_inverse(self):
        x=np.linspace(-1,1,99)
        np.testing.assert_allclose(m.mu_transform(m.mu_transform(x),inverse=True),x,atol=1e-15)
        np.testing.assert_array_equal(m.mu_transform([-1,0,1]),[-1,0,1])

    def test_02_companding_resolution(self):
        self.assertGreater(float(m.mu_transform([.01])[0]),.01)
        np.testing.assert_allclose(m.mu_transform([-.1]),-m.mu_transform([.1]))

    def test_03_quantization_convention(self):
        np.testing.assert_array_equal(m.quantize([-1,0,1]),[0,8,15])
        np.testing.assert_allclose(m.decode([0,15]),[-1,1],atol=1e-15,rtol=0)
        self.assertGreater(m.decode([8])[0],0) # An even alphabet has no exact center.

    def test_04_quantization_error(self):
        x=np.linspace(-1,1,101);q=16;codes=m.quantize(x)
        self.assertLessEqual(np.max(abs(m.mu_transform(x)-(2*codes/(q-1)-1))),1/(q-1)+1e-14)

    def test_05_stable_probabilities(self):
        p=m.initialize();p['b']=np.linspace(-16,16,16)
        r=m.objective([0,15,1],p);np.testing.assert_allclose(r['probabilities'].sum(axis=1),1)
        self.assertTrue(np.isfinite(r['loss']));self.assertTrue(np.all(r['probabilities']>0))

    def test_06_uniform_loss(self):
        p=m.initialize();p={k:np.zeros_like(v) for k,v in p.items()}
        self.assertAlmostEqual(m.objective([0,3,15],p)['loss'],np.log(16))

    def test_07_all_parameter_gradients(self):
        p=m.initialize();codes=np.array([1,4,8,15,2,5,9,10,11]);r=m.objective(codes,p)
        self.assertEqual(p['r'].shape,(2,));self.assertTrue(np.all(abs(r['gradient']['r'])>1e-8))
        for name,a in p.items():
            for index in np.ndindex(a.shape):
                plus={k:v.copy() for k,v in p.items()};minus={k:v.copy() for k,v in p.items()}
                plus[name][index]+=1e-6;minus[name][index]-=1e-6
                numeric=(m.objective(codes,plus)['loss']-m.objective(codes,minus)['loss'])/2e-6
                self.assertAlmostEqual(r['gradient'][name][index],numeric,places=8,msg=str((name,index)))

    def test_08_no_present_or_future_leak(self):
        p=m.initialize();a=np.arange(20)%16;b=a.copy();b[7:]=(b[7:]+2)%16
        np.testing.assert_array_equal(m.objective(a,p)['logits'][:8],m.objective(b,p)['logits'][:8])

    def test_09_exact_receptive_neighborhood(self):
        p=m.initialize();a=np.arange(24)%16;b=a.copy();b[5]=(b[5]+3)%16
        delta=np.max(abs(m.objective(a,p)['logits']-m.objective(b,p)['logits']),axis=1)
        np.testing.assert_array_equal(np.flatnonzero(delta>1e-12),np.arange(6,14))

    def test_10_first_output_start_value(self):
        p=m.initialize();a=m.objective([0],p);b=m.objective([15],p)
        np.testing.assert_array_equal(a['logits'],b['logits'])
        np.testing.assert_array_equal(a['logits'][0],p['b'])

    def test_11_actual_training(self):
        x=.7*np.sin(2*np.pi*np.arange(96)/8);r=m.fit(m.quantize(x))
        self.assertLess(r['history'][-1],r['history'][0]/2)
        self.assertGreater(np.linalg.norm(r['parameters']['f']-m.initialize()['f']),.1)

    def test_12_sampling(self):
        p=m.initialize();a=m.sample(p,count=10,seed=3);b=m.sample(p,count=10,seed=3)
        np.testing.assert_array_equal(a,b);self.assertTrue(np.all((a>=0)&(a<16)))
        self.assertFalse(np.array_equal(a,m.sample(p,count=10,seed=4)))

    def test_13_invalid_codec(self):
        for x in [[np.nan],[1.01],[np.iinfo(np.int64).min],[True],[]]:
            with self.subTest(x=x),self.assertRaises(ValueError):m.quantize(x)
        for codes in [[-1],[16],[1.5],[]]:
            with self.subTest(codes=codes),self.assertRaises(ValueError):m.decode(codes)

    def test_14_invalid_network(self):
        for c in [[],[16],[-1],[1.1],[[1]],np.zeros(513,int)]:
            with self.subTest(c=str(c)[:20]),self.assertRaises(ValueError):m.objective(c,m.initialize())
        p=m.initialize();p['f'][0,0]=np.nan
        with self.assertRaises(ValueError):m.objective([1],p)

    def test_15_bounds_and_zero_steps(self):
        for kw in [dict(count=0),dict(temperature=0),dict(seed=-1)]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):m.sample(m.initialize(),**kw)
        r=m.fit([0,1],steps=0);self.assertEqual(len(r['history']),1)

    def test_16_demo(self):
        d=m.demo();self.assertEqual(d['causal']['maximum_change_at_or_before'],0.)
        self.assertEqual(d['causal']['changed_output_positions'],list(range(51,59)))



class ArticleExamples(unittest.TestCase):
    def test_displayed_computations(self):
        d=m.demo()
        if name=='tts':
            self.assertAlmostEqual(d['training']['first'],1.8009823178924929);self.assertAlmostEqual(d['training']['last'],.023389798587038442)
            self.assertEqual(d['normal']['boundaries'][-1],25);self.assertEqual(d['fast']['length'],12);self.assertAlmostEqual(d['training']['predicted'][-1],4.830112805452254)
        elif name=='vocoder':
            self.assertAlmostEqual(d['recovery']['history'][0],.4042606117556792);self.assertAlmostEqual(d['recovery']['history'][-1],.0013044958214814607)
            self.assertAlmostEqual(d['recovery']['waveform_mse'],.15784431507935248);self.assertAlmostEqual(d['recovery']['other_seed_mse'],.1312933418266043)
            self.assertLess(d['roundtrip_error'],1e-14)
        elif name=='wavenet':
            self.assertAlmostEqual(d['training_first'],2.763943970573264);self.assertAlmostEqual(d['training_last'],1.0954977058289028)
            self.assertEqual(sum(np.asarray(v).size for v in d['parameters'].values()),49);self.assertEqual(d['causal']['changed_output_positions'],list(range(51,59)))
        else:
            self.assertAlmostEqual(d['training_first'],.7537243193593157);self.assertAlmostEqual(d['training_last'],.3617740649488814)
            self.assertEqual(d['original_frames'],7);self.assertEqual(d['padded_frames'],8);self.assertEqual(d['padding'],1)
            np.testing.assert_array_equal(d['teacher']['feedback'][2],d['mel_target'][3])
    def test_exercise_answers_and_independent_examples(self):
        if name=='tts':
            self.assertEqual(m.normalize('12','digits'),['one','two'])
            r=m.expand(np.eye(4),[2,2,3,1],.5);np.testing.assert_array_equal(r['phone_indices'],[0,1,2,2,3])
            a=m.duration_labels(np.eye(4)[[3,2,2,1,0,0]]);self.assertEqual(a['focus'],1);self.assertEqual(a['backward_steps'],3)
            self.assertEqual(m.expand([[1]],[.4],.5)['counts'][0],0)
        elif name=='vocoder':
            x=np.sin(np.arange(64));np.testing.assert_allclose(abs(m.stft(x)),abs(m.stft(-x)),atol=1e-14,rtol=0)
            self.assertAlmostEqual(np.mean((x-(-x))**2),4*np.mean(x*x))
            a=m.source_filter(f0=125);b=m.source_filter(f0=250);self.assertEqual(a['pole_radii'],b['pole_radii'])
            ids,w=m.geometry(32,16,4);den=np.zeros(32);np.add.at(den,ids.ravel(),np.broadcast_to(w*w,ids.shape).ravel());np.testing.assert_allclose(den,2)
        elif name=='wavenet':
            self.assertEqual(m.quantize([0])[0],8);self.assertAlmostEqual(m.mu_transform(m.decode([8]))[0],1/15)
            p={k:np.zeros_like(v) for k,v in m.initialize().items()};self.assertAlmostEqual(m.objective([0,1,2],p)['loss'],np.log(16))
            p['f'][0,0]=1;p['s'][0]=1;p['o'][0]=1
            self.assertAlmostEqual(m.objective([8,0],p)['logits'][1,0],.5*np.tanh(1/15))
            for lang in ['en','zh']:self.assertIn(r'h_t^{(0)}=\widehat z_{t-1}',docs[lang][1])
            c=np.arange(24)%16;altered=c.copy();altered[20]=(altered[20]+2)%16
            np.testing.assert_array_equal(m.objective(c,m.initialize())['logits'][:21],m.objective(altered,m.initialize())['logits'][:21])
        else:
            d=m.demo();r=m.pack(d['mel_target']);np.testing.assert_array_equal(r['feedback'][2],d['mel_target'][3])
            np.testing.assert_array_equal(r['padded'][-1],[0,0]);self.assertEqual(len(r['blocks']),4)
            y=np.zeros((4,2));y[2]=1;np.testing.assert_allclose((m.smoother(4)@y)[1],[.1,.1])
            self.assertEqual(d['inference']['stopping'],'external fixed step limit')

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
            text=read(locale);self.assertEqual(text.count('<figure data-tts-vocoders-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/audio/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
