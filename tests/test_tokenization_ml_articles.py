"""Formal checks execute the production tokenization article, not a preflight import."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='tokenization';FORMULAS=6;CODE_LINES=129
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
import math
import unittest


class TokenizationChecks(unittest.TestCase):
    def test_every_policy_preserves_the_original_with_gaps(self):
        for text in ['', '  a\t b\n', 'Café 研究', 'e\u0301', '👩\u200d💻', "Mina's café—AI"]:
            for policy in ['codepoint','whitespace','regex']:
                trace=m.tokenize(text,policy)
                self.assertEqual(m.reconstruct(trace),text)
                for row in trace['tokens']:
                    a,b=row['codepoint_span'];c,d=row['utf8_span']
                    self.assertEqual(text[a:b],row['text'])
                    self.assertEqual(text.encode('utf-8')[c:d].decode('utf-8'),row['text'])

    def test_utf8_and_codepoint_offsets_have_independent_known_values(self):
        rows=m.tokenize('Café 研究','whitespace')['tokens']
        self.assertEqual([r['codepoint_span'] for r in rows],[[0,4],[5,7]])
        self.assertEqual([r['utf8_span'] for r in rows],[[0,5],[6,12]])
        emoji=m.tokenize('👩\u200d💻','codepoint')['tokens']
        self.assertEqual([r['utf8_span'] for r in emoji],[[0,4],[4,7],[7,11]])

    def test_whitespace_and_regex_policies_make_different_decisions(self):
        text="Mina's café—AI 3.50 研究生命"
        self.assertEqual([r['text'] for r in m.tokenize(text,'whitespace')['tokens']], ["Mina's",'café—AI','3.50','研究生命'])
        self.assertEqual([r['text'] for r in m.tokenize(text,'regex')['tokens']], ["Mina's",'café','—','AI','3','.','50','研究生命'])

    def test_combining_marks_are_not_silently_normalized_or_called_graphemes(self):
        trace=m.tokenize('e\u0301','regex')
        self.assertEqual([r['text'] for r in trace['tokens']],['e','\u0301'])
        self.assertEqual(m.reconstruct(trace),'e\u0301');self.assertNotEqual(m.reconstruct(trace),'é')
        self.assertEqual(len(m.tokenize('👩\u200d💻','codepoint')['tokens']),3)

    def test_reconstruction_depends_on_preserved_gaps(self):
        trace=m.tokenize('  a\t b\n','whitespace')
        self.assertEqual([r['gap'] for r in trace['tokens']],['  ','\t ']);self.assertEqual(trace['tail'],'\n')
        self.assertNotEqual(''.join(r['text'] for r in trace['tokens']),trace['raw'])
        trace['tokens'][0]['text']='x';self.assertEqual(m.reconstruct(trace),'  x\t b\n')

    def test_invalid_spans_strings_and_modes_are_rejected(self):
        for spans in [[(-1,1)],[(0,0)],[(0,4)],[(1,2),(0,1)],[(0,2),(1,3)],[(True,2)],[(0,1.5)],['ab']]:
            with self.assertRaises(ValueError):m.trace_spans('abc',spans)
        for text in [None,13,'\ud800']:
            with self.assertRaises(ValueError):m.tokenize(text,'regex')
        with self.assertRaises(ValueError):m.tokenize('abc','unknown')

    def test_longest_match_can_lose_to_global_additive_cost(self):
        lexicon={'研究':1.,'研究生':.5,'生命':1.,'命':4.}
        greedy=m.segment('研究生命',lexicon,method='longest');best=m.segment('研究生命',lexicon)
        self.assertEqual([r['text'] for r in greedy['tokens']],['研究生','命'])
        self.assertEqual([r['text'] for r in best['tokens']],['研究','生命'])
        self.assertEqual(greedy['total_cost'],4.5);self.assertEqual(best['total_cost'],2.)

    def test_optimal_cost_matches_exhaustive_cut_patterns(self):
        lexicon={'a':1.,'ab':.5,'ba':.75,'aba':.25};fallback=2.
        for size in range(1,7):
            for letters in itertools.product('ab',repeat=size):
                text=''.join(letters);costs=[]
                for cuts in itertools.product([False,True],repeat=size-1):
                    ends=[i+1 for i,cut in enumerate(cuts) if cut]+[size];start=0;parts=[]
                    for end in ends:parts.append(text[start:end]);start=end
                    if all(word in lexicon or len(word)==1 for word in parts):
                        costs.append(math.fsum(lexicon.get(word,fallback) for word in parts))
                result=m.segment(text,lexicon,unknown_cost=fallback)
                self.assertTrue(math.isclose(result['total_cost'],min(costs),rel_tol=1e-12,abs_tol=1e-12))
                self.assertEqual(m.reconstruct(result),text)

    def test_fallback_is_available_beside_long_matches(self):
        result=m.segment('abc',{'abc':20.,'bc':1.},unknown_cost=2.)
        self.assertEqual([r['text'] for r in result['tokens']],['a','bc'])
        self.assertEqual(result['fallback_count'],1);self.assertEqual(result['total_cost'],3.)
        self.assertEqual(result['tokens'][0]['utf8_span'],[0,1])

    def test_single_dictionary_character_is_not_duplicated_as_unknown(self):
        result=m.segment('a',{'a':3.},unknown_cost=1.)
        self.assertEqual(result['total_cost'],3.);self.assertEqual(result['fallback_count'],0)
        self.assertEqual(result['candidate_edges_examined'],1)

    def test_ties_are_deterministic_and_dictionary_order_does_not_change_them(self):
        a={'a':1.,'b':1.,'ab':2.};b=dict(reversed(list(a.items())))
        self.assertEqual(m.segment('ab',a),m.segment('ab',b))
        self.assertEqual([r['text'] for r in m.segment('ab',a)['tokens']],['ab'])
        self.assertEqual(m.segment('',a)['total_cost'],0.);self.assertEqual(m.segment('',a)['tokens'],[])

    def test_hand_scored_exact_token_spans_and_empty_convention(self):
        predicted=m.trace_spans('abcd',[(0,2),(2,4)]);gold=m.trace_spans('abcd',[(0,1),(1,2),(2,4)])
        score=m.token_span_score(predicted,gold)
        self.assertEqual(score['exact_spans'],1);self.assertEqual(score['precision'],.5)
        self.assertAlmostEqual(score['recall'],1/3);self.assertEqual(score['f1'],.4)
        self.assertEqual(m.token_span_score(m.trace_spans('',[]),m.trace_spans('',[]))['f1'],0.)
        with self.assertRaises(ValueError):m.token_span_score(predicted,m.trace_spans('ABCD',[(0,4)]))

    def test_byte_pieces_can_be_invalid_even_when_the_join_is_valid(self):
        result=m.demo()['byte_units']
        self.assertEqual(result['bytes'],[67,97,102,195,169]);self.assertEqual(result['codepoints'],4)
        self.assertEqual(result['individually_valid_utf8'],[True,True,True,False,False]);self.assertTrue(result['joined_decodes'])

    def test_demo_keeps_declared_gold_and_greedy_failure_separate(self):
        result=m.demo();self.assertTrue(all(result['roundtrips'].values()))
        self.assertEqual(result['declared_gold_scores']['longest']['f1'],0.)
        self.assertEqual(result['declared_gold_scores']['optimal']['f1'],1.)

    def test_dictionary_limits_and_invalid_costs_are_explicit(self):
        for lexicon in [{},{'':1},{'a b':1},{'a':-1},{'a':True},{'a':float('nan')},{'a':float('inf')},{'a'*65:1}]:
            with self.assertRaises(ValueError):m.segment('a',lexicon)
        for text in ['a b','a'*257]:
            with self.assertRaises(ValueError):m.segment(text,{'a':1})
        for cost in [0,-1,True,float('inf')]:
            with self.assertRaises(ValueError):m.segment('a',{'a':1},cost)
        with self.assertRaises(ValueError):m.segment('a',{'a':1},method='unknown')
        for method in ['optimal','longest']:
            with self.assertRaises(ValueError):m.segment('aa',{'a':1e308},method=method)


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
