"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='tf-idf';FORMULAS=6;CODE_LINES=123
FOLDER=ROOT/'editorial/pending-010'/TOPIC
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
import copy
import math
import unittest


class TfidfChecks(unittest.TestCase):
    def setUp(self):self.docs=[['a','a','b'],['a','c'],[]]

    def close(self,a,b):
        self.assertEqual(len(a),len(b))
        for x,y in zip(a,b):self.assertTrue(math.isclose(x,y,rel_tol=1e-12,abs_tol=1e-12),(x,y))

    def test_reference_df_cf_and_document_count_include_empty_document(self):
        model=m.fit(self.docs)
        self.assertEqual(model['vocabulary'],('a','b','c'));self.assertEqual(model['reference_documents'],3)
        self.assertEqual(model['document_frequency'],(2,1,1));self.assertEqual(model['collection_frequency'],(3,1,1))

    def test_three_named_idf_formulas_match_hand_values(self):
        self.close(m.fit(self.docs,idf='ir-book')['idf_weights'],[math.log(1.5),math.log(3),math.log(3)])
        self.close(m.fit(self.docs,idf='sklearn-smooth')['idf_weights'],[1+math.log(4/3),1+math.log(2),1+math.log(2)])
        self.close(m.fit(self.docs,idf='sklearn-no-smooth')['idf_weights'],[1+math.log(1.5),1+math.log(3),1+math.log(3)])
        self.close(m.fit(self.docs,idf='none')['idf_weights'],[1,1,1])

    def test_common_term_zero_in_ir_formula_but_one_in_plus_one_formulas(self):
        docs=[['common','rare'],['common']]
        self.assertEqual(m.fit(docs,idf='ir-book')['idf_weights'][0],0.)
        for scheme in ['sklearn-smooth','sklearn-no-smooth']:
            self.assertEqual(m.fit(docs,idf=scheme)['idf_weights'][0],1.)

    def test_tf_and_idf_are_separate_and_absent_terms_stay_zero(self):
        model=m.fit(self.docs,idf='ir-book',norm='none')
        row=m.transform(model,[self.docs[0]])[0]
        self.assertEqual(row['counts'],[2,1,0]);self.close(row['vector'],[2*math.log(1.5),math.log(3),0])
        self.assertEqual(row['normalizer'],1.)

    def test_binary_and_sublinear_tf_use_declared_formulas(self):
        binary=m.fit(self.docs,tf='binary',idf='none',norm='none')
        sub=m.fit(self.docs,tf='sublinear',idf='none',norm='none',log_base=10)
        self.close(m.transform(binary,[self.docs[0]])[0]['vector'],[1,1,0])
        self.close(m.transform(sub,[self.docs[0]])[0]['vector'],[1+math.log(2),1,0])

    def test_l1_and_l2_normalization_have_the_expected_denominators(self):
        for norm,expected in [('none',[2.,1.,0.]),('l1',[2/3,1/3,0.]),('l2',[2/math.sqrt(5),1/math.sqrt(5),0.])]:
            model=m.fit(self.docs,idf='none',norm=norm)
            self.close(m.transform(model,[self.docs[0]])[0]['vector'],expected)

    def test_empty_oov_and_zero_weight_have_distinct_diagnostics(self):
        model=m.fit([['common','rare'],['common']],idf='ir-book')
        rows=m.transform(model,[[],['new','new'],['common']])
        self.assertEqual([r['zero_reason'] for r in rows],['empty_input','all_oov','zero_idf_weights'])
        self.assertEqual(rows[1]['oov'],{'new':2});self.assertTrue(all(r['zero_vector'] for r in rows))
        self.assertEqual(m.transform(model,[]),[])

    def test_zero_query_returns_no_arbitrary_ranking(self):
        model=m.fit([['common','rare'],['common']],idf='ir-book')
        result=m.rank(model,[['rare'],['common']],['common'])
        self.assertEqual(result['status'],'zero_query');self.assertEqual(result['results'],[])

    def test_zero_document_cosine_is_undefined_but_retrieval_policy_scores_zero(self):
        self.assertIsNone(m.cosine([0,0],[1,0]));self.assertIsNone(m.cosine([],[]))
        model=m.fit([['a'],['b']],idf='none');result=m.rank(model,[[],['a']],['a'])
        self.assertEqual([r['document'] for r in result['results']],[1,0])
        self.assertEqual(result['results'][1],{'document':0,'score':0.,'zero_document':True})

    def test_dot_and_cosine_have_independent_known_values(self):
        self.assertEqual(m.dot([3,4],[4,3]),24.)
        self.assertAlmostEqual(m.cosine([3,4],[4,3]),24/25)
        self.assertAlmostEqual(m.cosine([1,0],[0,1]),0.)
        self.assertAlmostEqual(m.cosine([1e300,0],[1e300,0]),1.)

    def test_transform_and_rank_do_not_change_reference_statistics(self):
        model=m.fit(self.docs);saved=copy.deepcopy(model)
        m.transform(model,[['novel']]);m.rank(model,[['novel'],['a']],['novel','a'])
        self.assertEqual(model,saved);self.assertNotIn('novel',model['index'])

    def test_duplicate_term_changes_tf_without_changing_df(self):
        a=m.fit([['a','b'],['a']]);b=m.fit([['a','b','b','b'],['a']])
        self.assertEqual(a['document_frequency'],b['document_frequency']);self.assertEqual(a['idf_weights'],b['idf_weights'])
        self.assertNotEqual(a['collection_frequency'],b['collection_frequency'])

    def test_raw_tf_l2_is_invariant_to_whole_document_repetition(self):
        model=m.fit(self.docs,idf='none');a,b=m.transform(model,[self.docs[0],self.docs[0]*3])
        self.close(a['vector'],b['vector'])
        model=m.fit(self.docs,idf='none',tf='sublinear');a,b=m.transform(model,[self.docs[0],self.docs[0]*3])
        self.assertGreater(abs(a['vector'][0]-b['vector'][0]),.01)

    def test_idf_log_base_cancels_after_l2_only_for_the_pure_log_variant(self):
        a=m.fit(self.docs,idf='ir-book',log_base=math.e);b=m.fit(self.docs,idf='ir-book',log_base=10)
        self.close(m.transform(a,[self.docs[0]])[0]['vector'],m.transform(b,[self.docs[0]])[0]['vector'])
        a=m.fit(self.docs,idf='sklearn-smooth',log_base=math.e);b=m.fit(self.docs,idf='sklearn-smooth',log_base=10)
        self.assertGreater(abs(m.transform(a,[self.docs[0]])[0]['vector'][0]-m.transform(b,[self.docs[0]])[0]['vector'][0]),.01)

    def test_corpus_shift_reweights_rare_and_unchanged_frequency_terms(self):
        docs=m.demo()['reference'];a=m.fit(docs,idf='ir-book');b=m.fit(docs+[['satellite']]*4,idf='ir-book')
        self.assertEqual(a['vocabulary'],b['vocabulary'])
        self.assertAlmostEqual(a['idf_weights'][a['index']['satellite']],math.log(4))
        self.assertAlmostEqual(b['idf_weights'][b['index']['satellite']],math.log(8/5))
        self.assertAlmostEqual(b['idf_weights'][b['index']['orbit']],math.log(4))

    def test_ranking_ties_are_deterministic_and_scores_do_not_mean_relevance(self):
        model=m.fit([['a'],['b']],idf='none',norm='none')
        result=m.rank(model,[['a'],['a'],['b']],['a'],metric='dot')
        self.assertEqual([r['document'] for r in result['results']],[0,1,2])
        self.assertEqual([r['score'] for r in result['results']],[1.,1.,0.])

    def test_pretokenized_case_unicode_and_multiword_token_are_preserved(self):
        model=m.fit([['A','a','Café','Cafe\u0301','a b']])
        self.assertEqual(len(model['vocabulary']),5)
        self.assertEqual(m.transform(model,[['CAFÉ']])[0]['zero_reason'],'all_oov')

    def test_invalid_inputs_and_parameters_are_rejected(self):
        for rows in [[],[[]],'a b',[[None]],[['']],[['\ud800']]]:
            with self.assertRaises(ValueError):m.fit(rows)
        for options in [{'tf':'other'},{'idf':'other'},{'norm':'other'},{'log_base':1},{'log_base':0},{'log_base':True},{'log_base':math.inf},{'log_base':math.nan}]:
            with self.assertRaises(ValueError):m.fit(self.docs,**options)
        for a,b in [([1],[1,2]),([True],[1]),([math.nan],[1])]:
            with self.assertRaises(ValueError):m.cosine(a,b)
        with self.assertRaises(ValueError):m.dot([1e308],[1e308])
        with self.assertRaises(ValueError):m.rank(m.fit(self.docs),self.docs,['a'],metric='other')



class ArticleExamples(unittest.TestCase):
    def test_article_hand_calculation(self):
        if TOPIC == 'bag-of-words':
            rows=m.demo()['training']; fitted=m.fit(rows, min_df=2)
            self.assertEqual(fitted['vocabulary'], (('nurses',), ('pilots',), ('train',)))
            matrix=m.transform(m.fit(rows), rows)
            self.assertEqual(m.dense(matrix)[3], [1,0,0,1,0,1])
            self.assertEqual(m.linear_scores(matrix, [0,2,-1,0,.5,0])[3], 0.)
        elif TOPIC == 'tf-idf':
            rows=m.demo()['reference']; fitted=m.fit(rows,idf='ir-book',norm='none')
            vectors=m.transform(fitted,[rows[0],['orbit','satellite']])
            self.assertAlmostEqual(m.dot(vectors[0]['vector'],vectors[1]['vector']),6*math.log(2)**2)
            self.assertAlmostEqual(m.cosine(vectors[0]['vector'],vectors[1]['vector']),3/math.sqrt(10))
        else:
            from fractions import Fraction as F
            fitted=m.fit(m.demo()['training'])
            expected={'add-k':(F(3,13),F(1,13)), 'witten-bell':(F(7,24),F(1,9)),
                      'absolute':(F(7,24),F(1,9)), 'kneser-ney':(F(3,8),F(1,24))}
            for method,(route,quay) in expected.items():
                row=m.probabilities(fitted,'old',method)
                self.assertEqual((row['route'],row['quay']),(route,quay));self.assertEqual(sum(row.values()),1)

    def test_article_boundary_and_transfer_examples(self):
        if TOPIC == 'bag-of-words':
            fitted=m.fit(m.demo()['training'])
            matrix=m.transform(fitted,[['nurses','newword','newword'],[],['Nurses']])
            self.assertEqual([sum(row) for row in m.dense(matrix)],[1,0,0])
            self.assertEqual(matrix['unknown_features'][0],[{'feature':['newword'],'occurrences':2}])
            binary=m.transform(fitted,[['pilots','pilots']],binary=True)
            self.assertNotEqual(sum(binary['data']),binary['generated_feature_occurrences'][0])
        elif TOPIC == 'tf-idf':
            for rows,zero in [([['a','a','b'],['a','c'],[]],False),([['a','a','b'],['a','c']],True)]:
                fitted=m.fit(rows,idf='ir-book')
                self.assertEqual(m.transform(fitted,[['a']])[0]['zero_vector'],zero)
            rows=m.demo()['reference']; shifted=m.fit(rows+[['satellite']]*4,idf='ir-book')
            self.assertAlmostEqual(shifted['idf_weights'][shifted['index']['satellite']],math.log(8/5))
            self.assertAlmostEqual(shifted['idf_weights'][shifted['index']['orbit']],math.log(4))
        else:
            result=m.demo();fitted=m.fit(result['training'])
            self.assertEqual(result['development_selection']['selection']['weight'],.75)
            self.assertEqual(result['trained_unk']['unk_targets'],3)
            self.assertEqual(len(result['trained_unk']['vocabulary']),6)
            for method in m.METHODS:
                if method=='stupid-backoff':continue
                expected='finite_log_probability' if method=='add-k' else 'zero_probability'
                self.assertEqual(m.evaluate(fitted,[['novel','route']],method)['status'],expected)
                expected='zero_probability' if method=='mle' else 'finite_log_probability'
                self.assertEqual(m.evaluate(fitted,[['new','quay']],method)['status'],expected)

    def test_article_identity_and_numeric_limits(self):
        if TOPIC == 'bag-of-words':
            rows=m.demo()['training']; fitted=m.fit(rows,order=2)
            self.assertNotEqual(*m.dense(m.transform(fitted,rows[:2])))
            walks=[list('abaca'),list('acaba')]; fitted=m.fit(walks,order=2)
            self.assertEqual(*m.dense(m.transform(fitted,walks)))
        elif TOPIC == 'tf-idf':
            rows=m.demo()['reference']
            scores=[]
            for base in [math.e,10]:
                fitted=m.fit(rows,idf='ir-book',log_base=base)
                scores.append(m.rank(fitted,rows,['orbit','satellite'])['results'][0]['score'])
            self.assertAlmostEqual(*scores)
            self.assertIsNone(m.cosine([0,0],[1,0]))
        else:
            from fractions import Fraction as F
            fitted=m.fit(m.demo()['training'])
            self.assertEqual(sum(m.probabilities(fitted,'old','stupid-backoff').values()),F(61,45))
            self.assertEqual(sum(m.probabilities(fitted,'unknown','stupid-backoff').values()),F(2,5))
            self.assertAlmostEqual(m.evaluate(fitted,[['harbor','quay']],'mle')['perplexity'],(3/2)**(1/3))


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
            self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],'concept')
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
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources)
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
        folder=ROOT/'public/examples/nlp'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-text-feature-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
