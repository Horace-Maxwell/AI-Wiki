"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='vocoder';FORMULAS=7;CODE_LINES=81;name='vocoder';KIND="concept"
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

class VocoderChecks(unittest.TestCase):
    def test_01_roundtrip(self):
        x=np.random.default_rng(3).normal(size=64)
        for length,hop in [(8,1),(16,4),(32,16)]:
            np.testing.assert_allclose(m.istft(m.stft(x,length,hop),64,hop),x,atol=1e-14)

    def test_02_exact_window_denominator(self):
        ids,w=m.geometry(32,16,4);den=np.zeros(32)
        np.add.at(den,ids.ravel(),np.broadcast_to(w*w,ids.shape).ravel())
        np.testing.assert_allclose(den,2.,atol=1e-14)

    def test_03_analysis_basis_lstsq(self):
        rng=np.random.default_rng(2);raw=rng.normal(size=(8,8));s=np.fft.fft(raw,axis=1,norm='ortho')
        # Construct the whole real analysis operator independently from impulses.
        basis=np.column_stack([m.stft(row,8,4).ravel() for row in np.eye(32)])
        expected=np.linalg.lstsq(np.vstack([basis.real,basis.imag]),np.r_[s.real.ravel(),s.imag.ravel()],rcond=None)[0]
        np.testing.assert_allclose(m.istft(s,32,4),expected,atol=1e-13)

    def test_04_projection_idempotence_and_orthogonality(self):
        rng=np.random.default_rng(4);s=np.fft.fft(rng.normal(size=(8,16)),axis=1,norm='ortho')
        projected=m.stft(m.istft(s,64,8),16,8)
        np.testing.assert_allclose(m.stft(m.istft(projected,64,8),16,8),projected,atol=1e-14)
        valid=m.stft(rng.normal(size=64),16,8)
        self.assertAlmostEqual(float(np.vdot(s-projected,valid).real),0.,places=12)

    def test_05_gl_nonincreasing(self):
        x=np.sin(2*np.pi*np.arange(64)/16);mag=abs(m.stft(x,16,4))
        r=m.reconstruct(mag,64,4,30)
        self.assertTrue(np.all(np.diff(r['history'])<=1e-12));self.assertLess(r['history'][-1],r['history'][0]/10)

    def test_06_zero_magnitude(self):
        r=m.reconstruct(np.zeros((8,16)),64,8,2)
        np.testing.assert_array_equal(r['signal'],np.zeros(64));self.assertEqual(r['history'][-1],0.)

    def test_07_phase_ambiguity(self):
        x=np.linspace(-1,1,64)
        np.testing.assert_allclose(abs(m.stft(x,16,4)),abs(m.stft(-x,16,4)),atol=1e-14,rtol=0)
        self.assertGreater(np.mean((x-(-x))**2),1)

    def test_08_seed_reproducibility(self):
        mag=abs(m.stft(np.sin(np.arange(64)),16,8));a=m.reconstruct(mag,64,8,5,7);b=m.reconstruct(mag,64,8,5,7)
        np.testing.assert_allclose(a['signal'],b['signal'],atol=1e-13,rtol=0)
        self.assertFalse(np.allclose(a['signal'],m.reconstruct(mag,64,8,5,8)['signal']))

    def test_09_invalid_geometry(self):
        for args in [(15,8,4),(64,7,1),(64,16,3),(64,16,16),(64,128,4),(64,16,True)]:
            with self.subTest(args=args),self.assertRaises(ValueError):m.geometry(*args)

    def test_10_invalid_spectrum(self):
        a=np.zeros((8,16),complex);a[0,1]=1j
        with self.assertRaises(ValueError):m.istft(a,64,8)
        for a in [np.full((8,16),np.nan),np.ones((7,16)),np.ones((8,16))*10001]:
            with self.subTest(shape=a.shape),self.assertRaises(ValueError):m.istft(a,64,8)

    def test_11_invalid_reconstruction(self):
        for a in [-np.ones((8,16)),np.ones((8,16))*33,np.zeros((7,16))]:
            with self.subTest(shape=a.shape),self.assertRaises(ValueError):m.reconstruct(a,64)
        for kw in [dict(iterations=-1),dict(seed=-1),dict(iterations=True)]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):m.reconstruct(np.zeros((8,16)),64,**kw)

    def test_12_stable_source_filter(self):
        r=m.source_filter();self.assertTrue(all(0<x<1 for x in r['pole_radii']))
        np.testing.assert_allclose(r['pole_radii'],np.exp(-np.pi*np.array([100,120,180])/8000))
        self.assertAlmostEqual(float(np.max(abs(r['signal']))),1.)

    def test_13_pitch_not_formants(self):
        a=m.source_filter();b=m.source_filter(f0=250)
        np.testing.assert_array_equal(a['formants'],b['formants']);self.assertEqual(a['pole_radii'],b['pole_radii'])
        np.testing.assert_allclose(a['excitation'][:-64],a['excitation'][64:],atol=1e-13)
        np.testing.assert_allclose(b['excitation'][:-32],b['excitation'][32:],atol=1e-13)
        self.assertFalse(np.allclose(a['signal'],b['signal']))

    def test_14_noise_and_seed(self):
        a=m.source_filter(noise=.5);b=m.source_filter(noise=.5)
        np.testing.assert_allclose(a['signal'],b['signal'],atol=1e-13,rtol=0)
        self.assertFalse(np.allclose(a['signal'],m.source_filter(noise=0)['signal']))

    def test_15_source_filter_boundaries(self):
        for kw in [dict(f0=0),dict(fs=0),dict(formants=[4000]),dict(bandwidths=[0,0,0]),dict(n=0),dict(noise=np.nan),dict(formants=[np.iinfo(np.int64).min])]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):m.source_filter(**kw)

    def test_16_demo(self):
        d=m.demo();self.assertLess(d['roundtrip_error'],1e-14)
        self.assertLess(d['recovery']['sign_flipped_magnitude_error'],1e-14)
        self.assertGreater(d['recovery']['waveform_mse'],d['recovery']['history'][-1])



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
