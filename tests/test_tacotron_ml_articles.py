"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='tacotron';FORMULAS=7;CODE_LINES=102;name='tacotron';KIND="concept"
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

class TacotronChecks(unittest.TestCase):
    def setUp(self):
        self.memory=np.array([[1.,0.],[0.,1.],[-1.,.5]])
        self.mel=np.array([[.2,.1],[.3,.2],[.5,.4],[.6,.5],[.7,.4],[.4,.2],[.1,.1]])
        self.linear=self.mel@np.array([[1.,.5,.2],[.3,.8,1.1]])

    def test_01_packing(self):
        r=m.pack(self.mel);self.assertEqual(r['padding'],1);self.assertEqual(r['blocks'].shape,(4,2,2))
        np.testing.assert_array_equal(r['padded'][-1],[0,0])

    def test_02_teacher_forcing_every_rth_frame(self):
        r=m.pack(self.mel);np.testing.assert_array_equal(r['feedback'],np.vstack([np.zeros(2),self.mel[[1,3,5]]]))
        r=m.pack(self.mel,r=3);np.testing.assert_array_equal(r['feedback'],np.vstack([np.zeros(2),self.mel[[2,5]]]))

    def test_03_attention_normalization_and_context(self):
        a,c,_=m.attention(self.memory,np.zeros(2),np.zeros(2))
        np.testing.assert_allclose(a,1/3);np.testing.assert_allclose(c,self.memory.mean(axis=0))

    def test_04_context_is_convex(self):
        a,c,_=m.attention(self.memory,np.array([.2,.3]),np.array([.4,-.6]))
        self.assertTrue(np.all(a>0));self.assertAlmostEqual(a.sum(),1)
        self.assertTrue(np.all(c<=self.memory.max(axis=0)));self.assertTrue(np.all(c>=self.memory.min(axis=0)))

    def test_05_all_parameter_gradients(self):
        p=m.initialize();r=m.objective(self.memory,self.mel,self.linear,p)
        for name,a in p.items():
            for index in np.ndindex(a.shape):
                plus={k:v.copy() for k,v in p.items()};minus={k:v.copy() for k,v in p.items()}
                plus[name][index]+=1e-6;minus[name][index]-=1e-6
                numeric=(m.objective(self.memory,self.mel,self.linear,plus)['loss']-m.objective(self.memory,self.mel,self.linear,minus)['loss'])/2e-6
                self.assertAlmostEqual(r['gradient'][name][index],numeric,places=8,msg=str((name,index)))

    def test_06_l1_loss_includes_padding(self):
        p=m.initialize();r=m.objective(self.memory,self.mel,self.linear,p)
        expected=np.mean(abs(r['mel']-np.pad(self.mel,((0,1),(0,0)))))+np.mean(abs(r['linear']-np.pad(self.linear,((0,1),(0,0)))))
        self.assertAlmostEqual(r['loss'],expected)
        unpadded=np.mean(abs(r['mel'][:-1]-self.mel))+np.mean(abs(r['linear'][:-1]-self.linear))
        self.assertNotAlmostEqual(r['loss'],unpadded)

    def test_07_l1_subgradient_at_zero(self):
        p={k:np.zeros_like(v) for k,v in m.initialize().items()}
        r=m.objective(self.memory,np.zeros((2,2)),np.zeros((2,3)),p)
        self.assertEqual(r['loss'],0.)
        for g in r['gradient'].values():np.testing.assert_array_equal(g,0)

    def test_08_post_context_future_access(self):
        k=m.smoother(4);y=np.zeros((4,2));y[2]=1
        np.testing.assert_allclose((k@y)[1],[.1,.1])
        np.testing.assert_allclose(k.sum(axis=1),[.9,1,1,.9])

    def test_09_inference_feedback(self):
        r=m.generate(self.memory,m.initialize())
        np.testing.assert_array_equal(r['feedback'][0],[0,0])
        np.testing.assert_array_equal(r['feedback'][1:],r['mel'][[1,3,5]])
        self.assertEqual(r['stopping'],'external fixed step limit')

    def test_10_training_changes_parameters(self):
        r=m.fit(self.memory,self.mel,self.linear)
        self.assertLess(r['history'][-1],r['history'][0]/2)
        for name in r['parameters']:self.assertGreater(np.linalg.norm(r['parameters'][name]-m.initialize()[name]),1e-4)

    def test_11_teacher_vs_inference(self):
        p=m.initialize();a=m.objective(self.memory,self.mel,self.linear,p);b=m.generate(self.memory,p)
        np.testing.assert_allclose(a['mel'][:2],b['mel'][:2],atol=1e-14,rtol=0)
        self.assertFalse(np.allclose(a['mel'][2:],b['mel'][2:]))

    def test_12_reduction_factor_one(self):
        r=m.objective(self.memory,self.mel,self.linear,m.initialize(1),r=1)
        self.assertEqual(r['padding'],0);self.assertEqual(r['attention'].shape,(7,3))

    def test_13_invalid_frames(self):
        for frames in [[],[[1]],[[np.nan,0]],[[np.iinfo(np.int64).min,0]]]:
            with self.subTest(frames=frames),self.assertRaises(ValueError):m.pack(frames)
        with self.assertRaises(ValueError):m.objective(self.memory,self.mel,self.linear[:-1],m.initialize())

    def test_14_invalid_parameters(self):
        p=m.initialize();p['v']=np.zeros(3)
        with self.assertRaises(ValueError):m.objective(self.memory,self.mel,self.linear,p)
        p=m.initialize();p['w'][0,0]=np.inf
        with self.assertRaises(ValueError):m.generate(self.memory,p)

    def test_15_limits(self):
        for kw in [dict(r=0),dict(steps=0),dict(steps=17)]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):m.generate(self.memory,m.initialize(),**kw)
        r=m.fit(self.memory,self.mel,self.linear,steps=0);self.assertEqual(len(r['history']),1)

    def test_16_demo(self):
        d=m.demo();self.assertEqual(d['padded_frames'],8);self.assertEqual(d['padding'],1)
        self.assertEqual(len(d['teacher']['mel']),8);self.assertEqual(len(d['inference']['mel']),8)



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
