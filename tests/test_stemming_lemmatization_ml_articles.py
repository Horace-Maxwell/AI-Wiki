"""Formal checks execute the production stemming-lemmatization article, not a preflight import."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='stemming-lemmatization';FORMULAS=6;CODE_LINES=135
FOLDER=ROOT/'editorial/pending-010'/TOPIC
def full(locale):return (ROOT/f'src/content/articles/{locale}/{TOPIC}.mdx').read_text()
def read(locale):return later_animation.strip(full(locale),TOPIC)
def front(text):return json.loads(re.match(r'^---\n(.*?)\n---',text,re.S).group(1))
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S).group(1)+'\n'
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


class MorphologyChecks(unittest.TestCase):
    def test_y_alternates_by_preceding_consonant_status(self):
        self.assertEqual(m.consonants('y'),[True]);self.assertEqual(m.consonants('by'),[True,False])
        self.assertEqual(m.consonants('toy'),[True,False,True])
        self.assertEqual(m.consonants('syzygy'),[True,False,True,False,True,False])
        self.assertEqual(m.consonants('yyy'),[True,False,True])

    def test_measure_counts_vowel_to_consonant_transitions(self):
        for word,expected in [('',0),('a',0),('ab',1),('aba',1),('abab',2),('ababa',2),('yyy',1),('syzygy',2)]:
            self.assertEqual(m.measure(word),expected)
        self.assertFalse(m.vowel_present('tr'));self.assertTrue(m.vowel_present('by'))

    def test_double_and_cvc_conditions_are_not_just_suffix_strings(self):
        self.assertTrue(m.double_consonant('hopp'));self.assertFalse(m.double_consonant('see'))
        self.assertTrue(m.cvc('hop'));self.assertFalse(m.cvc('box'));self.assertFalse(m.cvc('toy'))
        self.assertFalse(m.cvc('snow'));self.assertFalse(m.cvc('ab'))

    def test_step1a_selects_longest_suffix_and_keeps_ss(self):
        self.assertEqual(m.step1a('dresses'),'dress');self.assertEqual(m.step1a('dress'),'dress')
        self.assertEqual(m.step1a('parties'),'parti');self.assertEqual(m.step1a('dogs'),'dog')
        self.assertEqual(m.step1a('s'),'')

    def test_eed_does_not_fall_through_to_ed_when_measure_fails(self):
        self.assertEqual(m.step1b('seed'),'seed');self.assertEqual(m.step1b('agreed'),'agree')
        self.assertEqual(m.step1b('red'),'red');self.assertEqual(m.step1b('playing'),'play')

    def test_step1b_repairs_are_conditional_and_mutually_exclusive(self):
        expected={'hopping':'hop','hoping':'hope','filing':'file','filling':'fill',
                  'buzzing':'buzz','missing':'miss','troubled':'trouble','seated':'seate'}
        for word,wanted in expected.items():self.assertEqual(m.step1b(word),wanted)
        self.assertEqual(m.stem('seated'),'seat')  # Step5a later removes the inserted e.

    def test_final_y_needs_a_vowel_in_the_remaining_stem(self):
        self.assertEqual(m.step1c('happy'),'happi');self.assertEqual(m.step1c('sky'),'sky')
        self.assertEqual(m.step1c('by'),'by');self.assertEqual(m.step1c('say'),'sai')

    def test_original_step2_keeps_abli_and_has_no_logi_or_bli_extension(self):
        self.assertEqual(m.step2('conformabli'),'conformable')
        self.assertEqual(m.step2('sensibli'),'sensibli');self.assertEqual(m.step2('geologi'),'geologi')
        self.assertEqual(m.step2('relational'),'relate');self.assertEqual(m.step2('conditional'),'condition')
        self.assertEqual(m.step2('ational'),'ational')

    def test_steps3_and4_respect_measure_and_ion_gate(self):
        self.assertEqual(m.step3('usefulness'),'useful');self.assertEqual(m.step3('hopeful'),'hope')
        self.assertEqual(m.step4('adoption'),'adopt');self.assertEqual(m.step4('million'),'million')
        self.assertEqual(m.step4('abatation'),'abatat');self.assertEqual(m.step4('ababion'),'ababion')
        # The longer EMENT match fails; ENT must not be tried afterward.
        self.assertEqual(m.step4('camement'),'camement')

    def test_final_e_and_double_l_have_different_guards(self):
        self.assertEqual(m.step5a('rate'),'rate');self.assertEqual(m.step5a('cease'),'ceas')
        self.assertEqual(m.step5a('probate'),'probat')
        self.assertEqual(m.step5b('controll'),'control');self.assertEqual(m.step5b('roll'),'roll')

    def test_full_trace_replays_every_stage_without_hiding_noops(self):
        result=m.stem_trace('replacements')
        self.assertEqual([v['step'] for v in result['stages']],['1a','1b','1c','2','3','4','5a','5b'])
        previous=result['raw']
        for item in result['stages']:
            self.assertEqual(item['before'],previous);self.assertEqual(item['changed'],item['before']!=item['after'])
            self.assertEqual(item['measure_after'],m.measure(item['after']));previous=item['after']
        self.assertEqual(previous,'replac');self.assertEqual(result['stem'],previous)

    def test_short_words_have_no_later_library_guard(self):
        self.assertEqual({word:m.stem(word) for word in ['','a','s','is','by','y']},
                         {'':'','a':'a','s':'','is':'i','by':'by','y':'y'})
        self.assertEqual(m.stem('lying'),'ly');self.assertEqual(m.stem('news'),'new')

    def test_distinct_lexical_meanings_can_share_a_stem(self):
        self.assertEqual(m.stem('university'),'univers');self.assertEqual(m.stem('universe'),'univers')
        self.assertEqual(m.stem('went'),'went');self.assertEqual(m.lemma_candidates('went','VERB'),[{'pos':'VERB','lemma':'go'}])

    def test_supplied_lemma_candidates_preserve_pos_and_remaining_ambiguity(self):
        self.assertEqual(m.lemma_candidates('saw','NOUN'),[{'pos':'NOUN','lemma':'saw'}])
        self.assertEqual(m.lemma_candidates('saw','VERB'),[{'pos':'VERB','lemma':'saw'},{'pos':'VERB','lemma':'see'}])
        self.assertEqual(len(m.lemma_candidates('saw')),3)
        self.assertEqual(m.lemma_candidates('unlistedword','NOUN'),[])
        self.assertEqual(m.lemma_candidates('cats','VERB'),[])

    def test_invalid_input_does_not_silently_change_case_language_or_tokenization(self):
        for word in ['Cats',"cat's",'two words','你好',23,None]:
            with self.assertRaises(ValueError):m.stem(word)
        with self.assertRaises(ValueError):m.lemma_candidates('saw','ADV')
        result=m.demo();self.assertEqual(result['collisions']['univers'],['university','universe'])
        self.assertEqual(result['unknown_lemma'],[])


class ArticleExamples(unittest.TestCase):
    def test_explained_exercise_and_table_results(self):
        if TOPIC == 'tokenization':
            lexicon={'研究':1.,'研究生':.5,'生命':4.,'命':4.}
            result=m.segment('研究生命',lexicon)
            self.assertEqual([r['text'] for r in result['tokens']],['研究生','命'])
            self.assertEqual(result['total_cost'],4.5)
            self.assertEqual(len(m.tokenize('Café','codepoint')['tokens']),4)
        elif TOPIC == 'stemming-lemmatization':
            self.assertEqual([m.measure(w) for w in ['tree','trouble','troubles']],[0,1,2])
            self.assertEqual(m.step1b('feed'),'feed')
            self.assertEqual([r['step'] for r in m.stem_trace('replacements')['stages'] if r['changed']],['1a','4'])
            self.assertEqual(m.stem('university'),m.stem('universe'))
        else:
            train=m.demo()['training_sentences']
            fitted=m.fit(train,3,.5);d=m.distribution(fitted,['blue','birds'])
            self.assertAlmostEqual(d['sing'],1/11);self.assertAlmostEqual(d['fly'],3/11)
            bigram=m.fit(train,2,0.)
            self.assertAlmostEqual(m.sequence_score(bigram,['blue','birds','sing'])['perplexity'],12**.25)
            self.assertAlmostEqual(math.exp((2+16)/(2+8)),6.0496474644129465)

class PublicationChecks(unittest.TestCase):
    def test_complete_program_and_bilingual_equations(self):
        en,zh=read('en'),read('zh')
        self.assertEqual(program(en),program(zh));self.assertEqual(program(en),(FOLDER/'example.py').read_text())
        self.assertEqual(len(program(en).splitlines()),CODE_LINES)
        equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',x,re.S|re.M) for x in [en,zh]]
        self.assertEqual(*equations);self.assertEqual(len(equations[0]),FORMULAS)

    def test_identity_anchors_answers_and_real_internal_links(self):
        for locale in ['en','zh']:
            text=read(locale);data=front(text)
            self.assertEqual(data['review'],'checked');self.assertEqual(data['locale'],locale);self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],'concept')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('**Answer:**' if locale=='en' else '<strong>答案：</strong>'),4)
            prose=re.sub(r'```.*?```','',text,flags=re.S)
            for target in re.findall(r'\]\(/'+locale+r'/wiki/([^/]+)/\)',prose):
                self.assertTrue((ROOT/f'src/content/articles/{locale}/{target}.mdx').exists(),target)

    def test_metadata_guides_aliases_and_actual_reference_targets(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())[TOPIC]
        guide=json.loads((ROOT/'src/data/topic-guides.json').read_text())[TOPIC]
        aliases=json.loads((ROOT/'src/data/aliases.json').read_text())[TOPIC]
        self.assertEqual(aliases,meta['aliases']);self.assertEqual(guide['objectives'],meta['objectives'])
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources)
        for locale in ['en','zh']:
            text=read(locale);self.assertEqual(front(text)['sources'],sources)
            body=re.sub(r'```.*?```','',text,flags=re.S);body=re.sub(r'`[^`]*`','',body)
            refs=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',body,re.M))
            used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
            self.assertEqual(set(refs),used);self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']})

    def test_recorded_output_is_reproduced_with_declared_tolerance(self):
        equivalent(self,m.demo(),json.loads((FOLDER/'example.stdout.txt').read_text()))

    def test_frozen_six_files_and_review_dependencies(self):
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        import difflib
        before=(FOLDER/Path(__file__).name).read_text()
        delta=''.join(difflib.unified_diff(before.splitlines(keepends=True),later_animation.frozen_form(__file__).splitlines(keepends=True),fromfile='frozen',tofile='current'))
        correction=ROOT/'editorial/corrections/010z-registration'
        self.assertEqual(delta,(correction/(TOPIC+'-test.diff')).read_text())
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC];self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ['en','zh']:
            frozen=(FOLDER/f'{locale}.mdx').read_text()
            self.assertEqual(frozen.count('"kind": "algorithm"'),1)
            self.assertEqual(frozen.replace('"kind": "algorithm"','"kind": "concept"',1),read(locale))
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)

    def test_responsive_figures_bind_the_actual_program_output(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/nlp'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ['en','zh']:
            text=read(locale);self.assertEqual(text.count('<figure data-segmentation-figure='),1)
            for suffix in ['','-mobile']:
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ['title','desc']:self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
