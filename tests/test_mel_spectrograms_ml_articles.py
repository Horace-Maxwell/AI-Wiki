"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='mel-spectrograms';FORMULAS=6;CODE_LINES=68;name='mel';KIND="concept"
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
import unittest
import numpy as np


class MelChecks(unittest.TestCase):
 def test_named_scales_have_different_coordinates(self):
  self.assertEqual(float(m.convert(1000)),15);self.assertAlmostEqual(float(m.convert(1000,'htk')),2595*np.log10(1+1000/700));self.assertNotEqual(float(m.convert(1000)),float(m.convert(1000,'htk')))
 def test_round_trip_and_upper_domain(self):
  x=np.array([0,100,999.9,1000,8000,24000,48000.])
  for scale in ('slaney','htk'):np.testing.assert_allclose(m.convert(m.convert(x,scale),scale,True),x,rtol=1e-13,atol=1e-10)
 def test_piecewise_continuity(self):
  self.assertAlmostEqual(float(m.convert(1000-1e-7)),float(m.convert(1000+1e-7)),places=7)
 def test_equal_mel_edges_not_equal_hz(self):
  r=m.bank();d=np.diff(m.convert(r['edges']));np.testing.assert_allclose(d,d[0]);self.assertGreater(np.ptp(np.diff(r['edges'])),10)
 def test_triangle_area_scaling(self):
  a=m.bank();p=m.bank(normalization='peak');factor=2/(a['edges'][2:]-a['edges'][:-2]);np.testing.assert_allclose(a['matrix'],p['matrix']*factor[:,None]);self.assertTrue((p['matrix']>=0).all());self.assertTrue((p['matrix']<=1+1e-14).all())
 def test_discrete_filter_can_be_empty(self):
  with self.assertRaises(ValueError):m.bank(nfft=4,bands=16)
 def test_parseval_one_sided_energy(self):
  x=np.array([1.,2.,3.,4.]);self.assertAlmostEqual(m.one_sided_energy(x).sum(),30);self.assertAlmostEqual(m.demo()['time_energy'],20)
 def test_pooling_loses_supported_spectral_detail(self):
  r=m.demo();a=np.array(r['collision']['first']);b=np.array(r['collision']['second']);matrix=np.array(r['filters']);self.assertTrue((b>=0).all());self.assertAlmostEqual(np.max(abs(a-b)),.25);np.testing.assert_allclose(matrix@a,matrix@b,atol=1e-14,rtol=0)
  changed=np.flatnonzero(a!=b);self.assertTrue(set(changed)<=set(r['collision']['active_bins']));self.assertEqual(len(changed),3)
 def test_power_gain_db_law(self):np.testing.assert_allclose(m.log_power([4,40])-m.log_power([1,10]),10*np.log10(4))
 def test_silence_floor_explicit(self):np.testing.assert_allclose(m.log_power([0,1e-20]),[-120,-120])
 def test_full_bank_configuration(self):
  r=m.bank(rate=48000,nfft=512,bands=10,scale='htk');self.assertEqual(r['matrix'].shape,(10,257));self.assertAlmostEqual(r['edges'][-1],24000)
 def test_invalid_configuration(self):
  for kw in [dict(rate=0),dict(nfft=5),dict(bands=True),dict(scale='unknown'),dict(fmax=5000),dict(normalization='x')]:
   with self.assertRaises(ValueError):m.bank(**kw)
  for x in [[-1],[float('nan')],[1j]]:
   with self.assertRaises(ValueError):m.log_power(x)

class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='audio':
   self.assertAlmostEqual(r['tone']['rms'][0],.5/math.sqrt(2));self.assertAlmostEqual(r['tone']['rms_dbfs'][0],-9.030899869919436)
   self.assertAlmostEqual(r['offset']['population_variance'][0],.125);self.assertAlmostEqual(r['offset']['rms'][0],math.sqrt(.165));self.assertEqual(r['wav']['bytes'],300);self.assertEqual(r['mono_average']['rms'],[0])
  elif name=='sampling':
   self.assertAlmostEqual(r['amplitudes']['raw']['1000'],.6);self.assertAlmostEqual(r['amplitudes']['filtered']['500'],.9998770395,delta=5e-11);self.assertAlmostEqual(r['amplitudes']['filtered']['1000'],.000399992,delta=5e-11)
   self.assertEqual(r['filter_delay_samples'],31);self.assertLess(r['alias']['max_sample_difference'],2e-12)
  elif name=='stft':
   self.assertLess(r['max_reconstruction_error'],1e-14);self.assertEqual(r['unpadded_missing'],[0]);self.assertAlmostEqual(r['unpadded_first_input'],.8)
   self.assertEqual(r['zero_padding']['short_spacing_hz'],250);self.assertEqual(r['zero_padding']['dense_spacing_hz'],62.5);self.assertLess(r['zero_padding']['old_bins_error'],1e-12)
  elif name=='mel':
   self.assertAlmostEqual(r['time_energy'],20);self.assertAlmostEqual(r['spectral_energy'],20);self.assertAlmostEqual(r['collision']['spectrum_difference'],.25);self.assertLess(r['collision']['feature_difference'],1e-12)
   np.testing.assert_allclose(r['silence_db'],np.full(6,-120));self.assertEqual(float(m.convert(1000)),15)
  else:
   self.assertLess(r['full_inverse_error'],1e-14);self.assertAlmostEqual(r['truncation_error_energy'],3.9343592168,delta=5e-11);self.assertAlmostEqual(r['discarded_coefficient_energy'],r['truncation_error_energy'])
   self.assertAlmostEqual(r['expected_c0_shift'],2*math.log(4));self.assertAlmostEqual(r['max_offdiagonal_covariance'],.563082,delta=5e-7);np.testing.assert_allclose(r['lifter2'],[2,1,0,1],atol=1e-14)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='audio':
   a=m.stats([1,-1]);b=m.stats([2,0]);self.assertEqual(a['rms'],[1]);self.assertEqual(a['rms_dbfs'],[0]);self.assertEqual(b['population_variance'],[1]);self.assertAlmostEqual(b['rms_dbfs'][0],3.01029995664)
   self.assertEqual(m.quantize([1],16)['max_error'],1/32768);self.assertEqual(64*2,128);self.assertEqual(64/8000,.008)
  elif name=='sampling':
   self.assertEqual(m.folded_frequency(3000,4000),1000);self.assertEqual(31/8000*1000,3.875)
   np.testing.assert_allclose(m.tone(6500,phase=.4),m.tone(1500,phase=-.4),atol=2e-12);np.testing.assert_allclose(m.tone(4000,count=8,phase=-np.pi/2),np.zeros(8),atol=1e-14)
  elif name=='stft':
   a=m.analyze([1,2,3,4],frame=4,hop=2,pad=False);self.assertAlmostEqual(float(m.frame_energy(a['spectrum'],4)[0]),14)
   x=np.ones(32)*.8
   for n in (32,128):self.assertFalse(m.reconstruct(m.analyze(x,nfft=n,pad=False))['covered'][0])
   self.assertEqual(32/8000,.004);self.assertEqual(8/8000,.001)
  elif name=='mel':
   self.assertEqual((300-0)/2,150);self.assertEqual(2/(300-0),1/150);self.assertEqual(float(m.convert(15,inverse=True)),1000)
   with self.assertRaises(ValueError):m.bank(nfft=4,bands=16)
   r=m.demo();p=np.array(r['collision']['second']);self.assertTrue((p>=0).all());changed=np.flatnonzero(p!=1);self.assertEqual(len(changed),3);self.assertTrue(set(changed)<=set(r['collision']['active_bins']))
  else:
   a=m.transform(np.exp([[0.],[1.]]));np.testing.assert_allclose(a['features'].ravel(),[1/math.sqrt(2),-1/math.sqrt(2)],atol=1e-14)
   b=m.inverse_log(a['features'][:1],2);np.testing.assert_allclose(b.ravel(),[.5,.5]);self.assertAlmostEqual(float(np.sum((b-np.array([[0],[1]]))**2)),.5)
   with self.assertRaises(ValueError):m.inverse_log(np.ones((4,1)),4,lifter=2)
   low=np.array([[1e-14],[1e-10]]);self.assertGreater(abs((m.transform(4*low)['features']-m.transform(low)['features'])[1,0]),.1)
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
            text=read(locale);self.assertEqual(text.count('<figure data-audio-foundations-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/audio/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
