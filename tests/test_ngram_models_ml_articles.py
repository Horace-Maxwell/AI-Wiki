"""Formal checks execute the production ngram-models article, not a preflight import."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='ngram-models';FORMULAS=7;CODE_LINES=142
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

import copy
import json
import math
import unittest


class NgramChecks(unittest.TestCase):
    def setUp(self):
        self.train=[['red','birds','sing'],['blue','birds','fly'],['red','birds','fly'],['blue','fish','swim']]

    def test_training_counts_include_one_eos_and_exclude_bos_from_targets(self):
        model=m.fit(self.train)
        self.assertEqual(model['training_prediction_events'],16);self.assertEqual(model['training_sentences'],4)
        self.assertEqual(len(model['vocabulary']),9);self.assertNotIn(m.BOS,model['vocabulary'])
        self.assertEqual(sum(c[m.EOS] for c in model['counts'].values()),4)
        self.assertEqual(sum(c[m.BOS] for c in model['counts'].values()),0)

    def test_order_minus_one_start_padding_and_empty_sentences(self):
        model=m.fit([[],['a']],order=3)
        self.assertEqual(dict(model['counts'][(m.BOS,m.BOS)]),{m.EOS:1,'a':1})
        self.assertEqual(dict(model['counts'][(m.BOS,'a')]),{m.EOS:1})
        self.assertTrue(all(m.EOS not in h for h in model['counts']))
        self.assertEqual(model['training_prediction_events'],3)
        self.assertEqual(m.sequence_score(model,[])['probability'],.5)

    def test_bigram_conditionals_match_hand_counts(self):
        model=m.fit(self.train);p=m.distribution(model,['birds'])
        self.assertAlmostEqual(p['fly'],2/3);self.assertAlmostEqual(p['sing'],1/3)
        self.assertEqual(p[m.UNK],0.);self.assertAlmostEqual(math.fsum(p.values()),1.)
        self.assertAlmostEqual(m.distribution(model,[])['red'],.5)

    def test_sequence_probability_and_perplexity_match_hand_products(self):
        model=m.fit(self.train);r=m.sequence_score(model,['red','birds','fly'])
        self.assertAlmostEqual(r['probability'],1/3);self.assertEqual(r['prediction_events'],4)
        self.assertAlmostEqual(r['mean_nll_nats'],math.log(3)/4);self.assertAlmostEqual(r['perplexity'],3**.25)
        self.assertAlmostEqual(r['perplexity'],2**(-math.log2(1/3)/4))
        p=m.sequence_score(model,['blue','birds','sing'])
        self.assertAlmostEqual(p['probability'],1/12)

    def test_eos_probability_is_not_dropped_when_it_is_less_than_one(self):
        model=m.fit([['a'],['a','a']]);r=m.sequence_score(model,['a'])
        self.assertAlmostEqual(r['probability'],2/3);self.assertEqual(len(r['log_terms']),2)
        self.assertAlmostEqual(r['perplexity'],math.sqrt(1.5))

    def test_corpus_score_weights_events_not_sentence_perplexities(self):
        rows=[['a'],['a','a']];r=m.evaluate(m.fit(rows),rows)
        self.assertEqual(r['prediction_events'],5)
        self.assertAlmostEqual(r['mean_nll_nats'],-(math.log(2/3)+math.log(2/9))/5)
        self.assertAlmostEqual(r['perplexity'],(27/4)**.2)

    def test_more_context_can_create_a_zero_on_recombined_text(self):
        bigram=m.fit(self.train,2);trigram=m.fit(self.train,3);sentence=['blue','birds','sing']
        self.assertEqual(m.sequence_score(bigram,sentence)['status'],'finite_log_probability')
        r=m.sequence_score(trigram,sentence)
        self.assertEqual(r['status'],'zero_probability');self.assertEqual(r['first_zero_event'],2)
        self.assertIsNone(r['perplexity']);self.assertEqual(r['probability'],0.)
        self.assertLessEqual(m.evaluate(trigram,self.train)['mean_nll_nats'],m.evaluate(bigram,self.train)['mean_nll_nats'])

    def test_positive_additive_smoothing_normalizes_unseen_histories(self):
        model=m.fit(self.train,3,.5);p=m.distribution(model,['unknown','history'])
        self.assertTrue(all(math.isclose(v,1/9,rel_tol=1e-12,abs_tol=1e-12) for v in p.values()))
        self.assertAlmostEqual(sum(p.values()),1.)
        self.assertIsNotNone(m.sequence_score(model,['green','birds','fly'])['perplexity'])
        with self.assertRaises(ValueError):m.distribution(m.fit(self.train,3),['unknown','history'])

    def test_training_only_vocabulary_and_coarsening_are_explicit(self):
        model=m.fit(self.train,2,.5,min_count=2)
        self.assertEqual(set(model['vocabulary']),{'red','blue','birds','fly',m.EOS,m.UNK})
        self.assertEqual(model['observed_unk_targets'],3)
        self.assertEqual(m.mapped_tokens(model,['blue','fish','swim']),['blue',m.UNK,m.UNK])
        self.assertEqual(m.mapped_tokens(model,['green']),[m.UNK]);self.assertNotIn('green',model['frequency'])
        self.assertFalse(m.demo()['vocabulary_change']['comparable_to_full_vocabulary'])

    def test_unknown_test_word_is_a_true_mle_zero_not_a_new_vocabulary_entry(self):
        model=m.fit(self.train);before=copy.deepcopy(model)
        r=m.sequence_score(model,['green','birds','fly'])
        self.assertEqual(r['first_zero_event'],0);self.assertEqual(r['mapped_tokens'][0],m.UNK)
        self.assertEqual(model,before);self.assertNotIn('green',model['vocabulary'])

    def test_log_space_survives_sequence_probability_underflow(self):
        model=m.fit([['a']],2,.5);r=m.sequence_score(model,['a']*1000)
        self.assertEqual(r['status'],'finite_log_probability');self.assertTrue(math.isfinite(r['log_probability']))
        self.assertEqual(r['probability'],0.);self.assertTrue(r['probability_underflow']);self.assertTrue(math.isfinite(r['perplexity']))

    def test_tiny_positive_alpha_is_not_misreported_as_mathematical_zero(self):
        model=m.fit([['a']],1,5e-324);r=m.sequence_score(model,['b']*1000)
        self.assertEqual(r['status'],'finite_log_probability');self.assertTrue(r['probability_underflow'])
        self.assertTrue(math.isfinite(r['mean_nll_nats']));self.assertIsNone(r['perplexity']);self.assertTrue(r['perplexity_overflow'])
        json.dumps(r,allow_nan=False)

    def test_sampling_is_repeatable_and_cap_is_not_eos(self):
        model=m.fit(self.train,3,.5);before=copy.deepcopy(model)
        self.assertEqual(m.generate(model,seed=19),m.generate(model,seed=19));self.assertEqual(model,before)
        capped=m.generate(model,max_new_tokens=0)
        self.assertEqual(capped['generated'],[]);self.assertFalse(capped['ended_with_eos']);self.assertEqual(capped['stop_reason'],'length_cap')
        empty=m.generate(m.fit([[]]),max_new_tokens=1)
        self.assertEqual(empty['generated'],[]);self.assertTrue(empty['ended_with_eos']);self.assertEqual(empty['prediction_draws'],1)

    def test_finite_sentence_mass_matches_an_independent_geometric_sum(self):
        model=m.fit([['a'],['a','a']])
        mass=math.fsum(m.sequence_score(model,['a']*n)['probability'] for n in range(1,11))
        self.assertAlmostEqual(mass,1-3**-10)

    def test_history_uses_only_the_declared_context_after_validating_markers(self):
        model=m.fit(self.train,3,.5)
        self.assertEqual(m.distribution(model,['red','blue','birds']),m.distribution(model,['blue','birds']))
        self.assertEqual(m.context_key(model,['red']),(m.BOS,'red'))
        self.assertEqual(m.context_key(m.fit(self.train,1),['red','birds']),())
        for history in [[m.EOS],['red',m.BOS],['\ud800'],'red']:
            with self.assertRaises(ValueError):m.distribution(model,history)

    def test_invalid_configuration_and_reserved_input_markers(self):
        for rows in [[],['not pretokenized'],[[m.BOS]],[[m.EOS]],[[m.UNK]],[['']],[[None]]]:
            with self.assertRaises(ValueError):m.fit(rows)
        for order in [0,5,True,1.5]:
            with self.assertRaises(ValueError):m.fit(self.train,order=order)
        for alpha in [-1,True,float('nan'),float('inf'),1e308]:
            with self.assertRaises(ValueError):m.fit(self.train,alpha=alpha)
        for minimum in [0,True,1.5]:
            with self.assertRaises(ValueError):m.fit(self.train,min_count=minimum)
        model=m.fit(self.train)
        with self.assertRaises(ValueError):m.evaluate(model,[])
        with self.assertRaises(ValueError):m.generate(model,max_new_tokens=-1)
        with self.assertRaises(ValueError):m.generate(model,seed=True)

    def test_all_demo_results_are_strict_json_with_explicit_zero_status(self):
        result=m.demo();encoded=json.dumps(result,allow_nan=False)
        self.assertNotIn('Infinity',encoded);self.assertEqual(result['training_prediction_events'],16)
        for value in result['results'].values():
            self.assertEqual(value['training']['prediction_events'],16)
            self.assertEqual(value['test_scores']['seen']['prediction_events'],4)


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
