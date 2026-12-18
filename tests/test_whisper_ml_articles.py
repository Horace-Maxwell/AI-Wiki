"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='whisper';FORMULAS=6;CODE_LINES=66;name='whisper_contracts';KIND="concept"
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

class WhisperContractChecks(unittest.TestCase):
 def test_absolute_and_dynamic_floor_arithmetic(self):
  r=m.normalize_mel(np.tile([1e-12,1e-4,1,100],(80,1)));np.testing.assert_allclose(r['features'][0],[-.5,0,1,1.5]);self.assertEqual(r['dynamic_floor'],-6)
 def test_silence_not_bounded_to_minus_one(self):np.testing.assert_allclose(m.normalize_mel(np.zeros((80,3)))['features'],-1.5)
 def test_global_max_couples_quiet_and_loud_frames(self):
  r=m.demo()['context'];self.assertEqual(r['quiet_alone'],[-1]);self.assertEqual(r['quiet_with_loud'],[-.5,1.5])
 def test_gain_and_supported_band_shapes(self):
  a=np.array(m.normalize_mel(np.ones((128,2)))['features']);b=np.array(m.normalize_mel(np.full((128,2),100.))['features']);np.testing.assert_allclose(b-a,.5);self.assertEqual(a.shape,(128,2))
 def test_prefixes_distinguish_transcription_and_translation(self):
  a=m.prefix('zh');b=m.prefix('zh','translate');self.assertEqual(a[:2],b[:2]);self.assertNotEqual(a[2],b[2]);self.assertEqual(a[-1],'<|notimestamps|>');self.assertNotIn('<|notimestamps|>',m.prefix('zh',timestamps=True))
 def test_timestamp_grid_and_frame_geometry(self):
  r=m.timestamp_grid([0,.031,1.009,29.999,30]);self.assertEqual(r['ticks'],[0,2,50,1500,1500]);self.assertLessEqual(max(abs(x) for x in r['error']),.01+1e-12);self.assertEqual(480000//160,3000);self.assertEqual(160*2/16000,.02)
 def test_silence_override_prevents_retry(self):
  r=m.decision(-2,.9,3);self.assertFalse(r['retry']);self.assertTrue(r['skip']);self.assertFalse(r['reset_prompt'])
 def test_high_no_speech_alone_does_not_skip_confident_text(self):
  r=m.decision(-.2,.9,1);self.assertFalse(r['skip']);self.assertFalse(r['retry'])
 def test_strict_threshold_equalities(self):
  r=m.decision(-1,.9,1);self.assertFalse(r['retry']);self.assertTrue(r['skip']);r=m.decision(-2,.6,1);self.assertTrue(r['retry']);self.assertFalse(r['skip']);self.assertFalse(m.decision(-.2,.1,2.4)['retry'])
 def test_retry_schedule_and_exhaustion_are_explicit(self):
  r=m.demo();self.assertEqual(r['attempts']['selected'],1);self.assertFalse(r['attempts']['exhausted']);self.assertTrue(r['exhausted']['exhausted']);self.assertEqual(r['exhausted']['selected'],5)
 def test_prompt_reset_depends_on_retained_segment(self):
  self.assertFalse(m.decision(-.2,.1,1,temperature=.5)['reset_prompt']);self.assertTrue(m.decision(-.2,.1,1,temperature=.6)['reset_prompt']);self.assertTrue(m.decision(-.2,.1,1,condition_on_previous=False)['reset_prompt']);self.assertFalse(m.decision(-2,.9,3,temperature=.8,condition_on_previous=False)['reset_prompt'])
 def test_invalid_contracts_are_rejected(self):
  for x in [np.ones((79,2)),np.full((80,2),-1),np.full((80,2),np.nan),np.ones((80,65))]:
   with self.assertRaises(ValueError):m.normalize_mel(x)
  with self.assertRaises(ValueError):m.prefix('unsupported')
  with self.assertRaises(ValueError):m.timestamp_grid([30.1])
  with self.assertRaises(ValueError):m.decision(-2,1.2,1)
  with self.assertRaises(ValueError):m.select_attempt([])

class ArticleExamples(unittest.TestCase):

    def test_displayed_computations(self):
        r = m.demo()
        np.testing.assert_allclose(r['normalized_first_band'], [-0.5, 0, 1, 1.5])
        np.testing.assert_allclose(r['silence_first_band'], [-1.5, -1.5])
        self.assertEqual(r['geometry']['mel_frames'], 3000)
        self.assertEqual(r['geometry']['encoder_frames'], 1500)
        self.assertEqual(r['geometry']['timestamp_seconds'], 0.02)
        self.assertFalse(r['threshold']['retry'])
        self.assertTrue(r['threshold']['skip'])
        self.assertFalse(r['threshold']['reset_prompt'])
        self.assertTrue(r['exhausted']['exhausted'])

    def test_exercise_arithmetic_and_edge_cases(self):
        np.testing.assert_allclose(m.normalize_mel(np.zeros((80, 1)))['features'], np.full((80, 1), -1.5))
        self.assertEqual(m.prefix('zh', 'translate'), ['<|startoftranscript|>', '<|zh|>', '<|translate|>', '<|notimestamps|>'])
        r = m.decision(-1, 0.9, 1)
        self.assertFalse(r['retry'])
        self.assertTrue(r['skip'])
        self.assertFalse(m.decision(-2, 0.9, 3, temperature=0.8)['reset_prompt'])
        self.assertAlmostEqual(320 / 16000, 0.02)

def citation_spacing(text):
    prefix=re.match(r'^---\n.*?\n---\n',text,re.S)
    parts=re.split(r'(```.*?```)',text[prefix.end():],flags=re.S)
    return prefix[0]+''.join(p if i%2 else re.sub(r'(?<=[.!?])(?=\[[^\]\n]+\]\[[^\]\n]+\])',' ',p) for i,p in enumerate(parts))
CORRECTION=ROOT/'editorial/corrections/011h-citation-spacing'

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
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(CORRECTION/'before/tests'/Path(__file__).name).read_bytes())
        correction=json.loads((CORRECTION/'record.json').read_text())
        for file in [ROOT/f'src/content/articles/en/{TOPIC}.mdx',Path(__file__)]:
            self.assertEqual(hashlib.sha256(later_animation.frozen_bytes(file,TOPIC)).hexdigest(),correction['files'][str(file.relative_to(ROOT))]['after'])
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            self.assertEqual(citation_spacing((FOLDER/f'{locale}.mdx').read_text()) if locale=='en' else (FOLDER/f'{locale}.mdx').read_text(),read(locale))
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
    def test_responsive_figures_use_the_actual_program(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/audio'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-speech-recognition-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/audio/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
