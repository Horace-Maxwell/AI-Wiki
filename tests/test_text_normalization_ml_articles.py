"""Formal checks execute the production text-normalization article, not a preflight import."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='text-normalization';FORMULAS=6;CODE_LINES=95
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

import itertools
import unittest
import unicodedata as ud


class NormalizationChecks(unittest.TestCase):
    def test_canonical_equivalence_in_all_four_forms(self):
        for form in m.FORMS:self.assertEqual(m.unicode_form('Café',form),m.unicode_form('Cafe\u0301',form))
        self.assertEqual(m.unicode_form('Cafe\u0301'),'Café');self.assertEqual(m.unicode_form('Café','NFD'),'Cafe\u0301')

    def test_compatibility_distinctions_depend_on_the_form(self):
        for raw,wanted in [('①','1'),('ＡＩ','AI'),('ℝ','R'),('ﬃ','ffi')]:
            self.assertEqual(m.unicode_form(raw,'NFKC'),wanted);self.assertNotEqual(m.unicode_form(raw,'NFC'),wanted)

    def test_canonical_order_composition_exclusion_and_hangul(self):
        self.assertEqual(m.unicode_form('e\u0301\u0323','NFD'),'e\u0323\u0301')
        self.assertEqual(m.unicode_form('\u0344','NFC'),'\u0308\u0301')
        self.assertEqual(m.unicode_form('가','NFD'),'가');self.assertEqual(m.unicode_form('가','NFC'),'가')

    def test_casefold_can_require_another_normalization_pass(self):
        folded=m.unicode_form('ǰ').casefold();self.assertEqual(folded,'j\u030c');self.assertFalse(ud.is_normalized('NFC',folded))
        self.assertEqual(m.key('ǰ','NFC',True),'ǰ');self.assertTrue(ud.is_normalized('NFC',m.key('ǰ','NFC',True)))

    def test_casefold_is_not_lowercase_or_locale_specific_collation(self):
        self.assertEqual(m.key('Straße',None,True),'strasse');self.assertNotEqual(m.key('Straße',None,True),'Straße'.lower())
        self.assertEqual(m.key('İ',None,True),'i\u0307')
        self.assertEqual(m.key('a\u00adb','NFKC',True),'a\u00adb')

    def test_raw_text_and_stage_lengths_are_preserved(self):
        raw='  Straße\tCafe\u0301  ';r=m.pipeline(raw,'NFKC',True,True)
        self.assertEqual(r['raw'],raw);self.assertEqual(r['normalized'],'strasse café');self.assertEqual(r['unicode_database'],ud.unidata_version)
        self.assertEqual(r['stages'][0]['operation'],'input')
        for step in r['stages']:self.assertEqual(step['code_points'],len(step['text']));self.assertEqual(step['utf8_bytes'],len(step['text'].encode('utf-8')))

    def test_bytes_codepoints_and_display_clusters_are_not_conflated(self):
        step=m.pipeline('👩\u200d💻')['stages'][0];self.assertEqual(step['code_points'],3);self.assertEqual(step['utf8_bytes'],11)
        self.assertEqual(len(m.character_report('e\u0301')),2)
        self.assertEqual(m.character_report('e\u0301')[1]['combining_class'],230)

    def test_old_offsets_are_not_reused_after_expansion(self):
        r=m.offset_example();self.assertEqual(r['raw_codepoint_span'],[7,11]);self.assertEqual(r['normalized_codepoint_span'],[8,12])
        self.assertEqual(r['wrong_slice_if_reused'],' caf');self.assertEqual(r['correct_slice'],'café')

    def test_normalized_chunks_need_not_have_a_normalized_concatenation(self):
        for form in ['NFC','NFKC']:
            left=m.unicode_form('e',form);right=m.unicode_form('\u0301',form)
            self.assertTrue(ud.is_normalized(form,left));self.assertTrue(ud.is_normalized(form,right));self.assertFalse(ud.is_normalized(form,left+right))
        for form in ['NFD','NFKD']:
            left=m.unicode_form('e\u0301',form);right=m.unicode_form('\u0323',form)
            self.assertTrue(ud.is_normalized(form,left));self.assertTrue(ud.is_normalized(form,right));self.assertFalse(ud.is_normalized(form,left+right))

    def test_characterwise_normalization_is_not_whole_string_normalization(self):
        text='e\u0301';self.assertNotEqual(''.join(m.unicode_form(c) for c in text),m.unicode_form(text))
        self.assertFalse(m.demo()['whole_string_counterexample']['equal'])

    def test_declared_policies_are_idempotent_on_a_fixed_generated_sample(self):
        alphabet=['A','\u0301','\u0323','ǰ','ß','①','\t']
        for chars in itertools.product(alphabet,repeat=2):
            text=''.join(chars)
            for form in [None,*m.FORMS]:
                value=m.key(text,form,True,True);self.assertEqual(m.key(value,form,True,True),value,(repr(text),form))

    def test_collision_counts_and_duplicate_raw_rows_have_different_denominators(self):
        r=m.audit(['Café','Cafe\u0301','Café']);self.assertEqual(r['input_rows'],3);self.assertEqual(r['distinct_raw'],2);self.assertEqual(r['distinct_keys'],1)
        self.assertEqual(r['duplicate_raw_rows'],1);self.assertEqual(r['collapsed_distinct_fraction'],.5)
        self.assertEqual(r['collisions'],[{'key':'Café','originals':['Café','Cafe\u0301']}]);self.assertEqual(m.audit([])['collapsed_distinct_fraction'],0)

    def test_actual_demo_retains_more_distinctions_with_nfc(self):
        r=m.demo();self.assertEqual(r['audits']['canonical']['distinct_keys'],17);self.assertEqual(r['audits']['compatibility']['distinct_keys'],13);self.assertEqual(r['audits']['search_policy']['distinct_keys'],11)
        for v in r['audits'].values():self.assertEqual(v['distinct_raw'],18);self.assertTrue(v['idempotent_on_these_inputs'])
        self.assertTrue(all(r['unresolved_distinctions'].values()))

    def test_whitespace_policy_is_explicit_and_does_not_remove_zero_width_space(self):
        raw=' \tA\u00a0 B\n';self.assertEqual(m.key(raw,None),raw);self.assertEqual(m.key(raw,None,False,True),'A B')
        self.assertEqual(m.key('A\u200bB',None,False,True),'A\u200bB')

    def test_invalid_strings_forms_and_policy_flags(self):
        for text in [None,b'bytes',42,'\ud800','\udfff']:
            with self.assertRaises(ValueError):m.pipeline(text)
        for form in ['invalid',0,[]]:
            with self.assertRaises(ValueError):m.pipeline('x',form)
        with self.assertRaises(ValueError):m.pipeline('x',fold=1)
        with self.assertRaises(ValueError):m.pipeline('x',collapse='yes')
        self.assertEqual(m.key(''),'')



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
            self.assertEqual(data['review'],'checked');self.assertEqual(data['locale'],locale);self.assertEqual(data['topic'],TOPIC)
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
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),later_animation.frozen_form(__file__).encode())
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC];self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ['en','zh']:
            self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)

    def test_responsive_figures_bind_the_actual_program_output(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/nlp'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ['en','zh']:
            text=read(locale);self.assertEqual(text.count('<figure data-nlp-figure='),1)
            for suffix in ['','-mobile']:
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ['title','desc']:self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
