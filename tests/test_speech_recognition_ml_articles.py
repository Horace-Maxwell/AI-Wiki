"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='speech-recognition';FORMULAS=6;CODE_LINES=54;name='asr';KIND="concept"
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

class ASRChecks(unittest.TestCase):
 def test_exact_transcript_has_no_errors(self):
  r=m.evaluate(['hello world'],['hello world']);self.assertEqual(r['micro_error_rate'],0);self.assertEqual(r['sentence_error_rate'],0)
 def test_each_edit_count_and_reconstructed_alignment(self):
  r=m.align(['a','b','c'],['a','X','c','d']);self.assertEqual(r['counts'],dict(C=2,S=1,D=0,I=1));self.assertEqual(r['error_rate'],2/3)
  self.assertEqual([s['reference'] for s in r['path'] if s['reference'] is not None],['a','b','c']);self.assertEqual([s['hypothesis'] for s in r['path'] if s['hypothesis'] is not None],['a','X','c','d'])
 def test_deletion_and_empty_hypothesis(self):
  r=m.align(['a','b'],[]);self.assertEqual(r['counts']['D'],2);self.assertEqual(r['error_rate'],1)
 def test_insertion_error_rate_exceeds_one(self):self.assertEqual(m.demo()['above_one']['micro_error_rate'],2)
 def test_empty_reference_is_not_silently_zero(self):
  r=m.demo()['empty'];self.assertIsNone(r['utterances'][0]['error_rate']);self.assertEqual(r['micro_error_rate'],2);self.assertEqual(r['macro_error_rate'],0);self.assertEqual(r['macro_defined'],1);self.assertEqual(r['empty_reference_insertions'],2)
 def test_all_empty_denominator_undefined(self):
  r=m.demo()['all_empty'];self.assertIsNone(r['micro_error_rate']);self.assertIsNone(r['macro_error_rate']);self.assertEqual(r['errors'],1)
 def test_micro_macro_rank_reversal(self):
  r=m.demo();self.assertAlmostEqual(r['A']['micro_error_rate'],1/11);self.assertAlmostEqual(r['B']['micro_error_rate'],2/11);self.assertEqual(r['A']['macro_error_rate'],.5);self.assertEqual(r['B']['macro_error_rate'],.1)
 def test_word_and_character_units_differ(self):
  r=m.demo()['units'];self.assertEqual(r['word']['micro_error_rate'],2);self.assertEqual(r['character']['micro_error_rate'],0)
 def test_explicit_normalization_and_nfc(self):
  r=m.demo()['normalization'];self.assertEqual(r['raw']['micro_error_rate'],1);self.assertEqual(r['normalized']['micro_error_rate'],0);self.assertEqual(m.tokens('e\u0301','character'),['é']);self.assertEqual(m.tokens("don't",normalize=True),["don't"])
 def test_sclite_costs_change_error_breakdown(self):
  r=m.demo()['cost_policy'];self.assertEqual(r['unit']['counts']['S'],2);self.assertEqual(r['sclite_weights']['counts']['S'],0);self.assertEqual(r['sclite_weights']['counts']['D'],1);self.assertEqual(r['sclite_weights']['counts']['I'],1);self.assertEqual(r['sclite_weights']['cost'],6)
 def test_small_error_can_reverse_instruction(self):self.assertEqual(m.demo()['semantic_counterexample']['micro_error_rate'],1/3)
 def test_reject_invalid_inputs(self):
  for refs,hyp in [([],[]),(['a'],[]),(['a']*17,['a']*17)]:
   with self.assertRaises(ValueError):m.evaluate(refs,hyp)
  for x in ['a '*129,7]:
   with self.assertRaises(ValueError):m.tokens(x)
  with self.assertRaises(ValueError):m.align(['a'],['b'],(0,1,1))
  with self.assertRaises(ValueError):m.tokens('a',unit='phoneme')

class ArticleExamples(unittest.TestCase):

    def test_displayed_computations(self):
        r = m.demo()
        for system, micro, macro in [('A', 1 / 11, 0.5), ('B', 2 / 11, 0.1)]:
            self.assertAlmostEqual(r[system]['micro_error_rate'], micro)
            self.assertAlmostEqual(r[system]['macro_error_rate'], macro)
        self.assertEqual(r['above_one']['micro_error_rate'], 2)
        self.assertEqual(r['empty']['micro_error_rate'], 2)
        self.assertEqual(r['empty']['macro_error_rate'], 0)
        self.assertEqual(r['units']['word']['errors'], 2)
        self.assertEqual(r['units']['character']['errors'], 0)
        self.assertAlmostEqual(r['semantic_counterexample']['micro_error_rate'], 1 / 3)
        self.assertEqual(r['cost_policy']['unit']['counts']['S'], 2)
        self.assertEqual(r['cost_policy']['sclite_weights']['counts'], dict(C=1, S=0, D=1, I=1))

    def test_exercise_arithmetic_and_edge_cases(self):
        self.assertEqual(m.evaluate([''], ['two words'])['empty_reference_insertions'], 2)
        self.assertIsNone(m.evaluate([''], ['two words'])['micro_error_rate'])
        self.assertEqual(m.evaluate(['go'], ['go now please'])['micro_error_rate'], 2)
        self.assertEqual(m.tokens("Don't!", normalize=True), ["don't"])
        r = m.demo()
        self.assertLess(r['A']['micro_error_rate'], r['B']['micro_error_rate'])
        self.assertGreater(r['A']['macro_error_rate'], r['B']['macro_error_rate'])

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
