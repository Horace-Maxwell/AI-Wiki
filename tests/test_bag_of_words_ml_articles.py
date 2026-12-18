"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='bag-of-words';FORMULAS=6;CODE_LINES=116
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
import itertools
import math
import unittest


class BagChecks(unittest.TestCase):
    def setUp(self):
        self.docs=[['nurses','train','pilots'],['pilots','train','nurses'],['pilots','train','pilots'],['quiet','trains','arrive']]
        self.model=m.fit(self.docs)

    def test_hand_counted_vocabulary_cf_df_and_dense_rows(self):
        self.assertEqual(self.model['vocabulary'],(('arrive',),('nurses',),('pilots',),('quiet',),('train',),('trains',)))
        self.assertEqual(self.model['collection_frequency'],(1,2,4,1,3,1))
        self.assertEqual(self.model['document_frequency'],(1,2,3,1,3,1))
        self.assertEqual(m.dense(m.transform(self.model,self.docs)),[[0,1,1,0,1,0],[0,1,1,0,1,0],[0,0,2,0,1,0],[1,0,0,1,0,1]])

    def test_csr_pointers_indices_and_counts_preserve_each_row(self):
        a=m.transform(self.model,self.docs)
        self.assertEqual(a['shape'],[4,6]);self.assertEqual(a['indptr'],[0,3,6,8,11])
        self.assertEqual(a['indices'],[1,2,4,1,2,4,2,4,0,3,5]);self.assertEqual(sum(a['data']),12)
        for lo,hi in zip(a['indptr'],a['indptr'][1:]):
            self.assertEqual(a['indices'][lo:hi],sorted(set(a['indices'][lo:hi])))

    def test_binary_changes_repetition_but_not_nonzero_locations(self):
        a=m.transform(self.model,self.docs);b=m.transform(self.model,self.docs,binary=True)
        self.assertEqual(a['indices'],b['indices']);self.assertEqual(a['indptr'],b['indptr'])
        self.assertEqual(b['data'],[1]*11);self.assertEqual(m.dense(b)[2],[0,0,1,0,1,0])
        self.assertEqual(b['generated_feature_occurrences'],[3,3,3,3])

    def test_training_vocabulary_is_not_refitted_during_transform(self):
        before=copy.deepcopy(self.model)
        a=m.transform(self.model,[['nurses','newword','newword'],['Nurses']])
        self.assertEqual(self.model,before);self.assertNotIn(('newword',),self.model['index'])
        self.assertEqual(a['unknown_features'],[[{'feature':['newword'],'occurrences':2}],[{'feature':['Nurses'],'occurrences':1}]])
        self.assertEqual(m.dense(a),[[0,1,0,0,0,0],[0,0,0,0,0,0]])

    def test_unknown_count_conservation_including_empty_rows(self):
        a=m.transform(self.model,[[],['unknown','unknown','train'],['pilots']])
        for row,(lo,hi) in enumerate(zip(a['indptr'],a['indptr'][1:])):
            missing=sum(x['occurrences'] for x in a['unknown_features'][row])
            self.assertEqual(sum(a['data'][lo:hi])+missing,a['generated_feature_occurrences'][row])
        self.assertEqual(m.transform(self.model,[])['indptr'],[0])

    def test_every_permutation_has_the_same_unigram_vector(self):
        original=['a','b','a','c'];model=m.fit([original]);wanted=m.dense(m.transform(model,[original]))[0]
        for perm in set(itertools.permutations(original)):
            self.assertEqual(m.dense(m.transform(model,[perm]))[0],wanted)

    def test_role_swap_stays_equal_for_every_linear_weight_assignment(self):
        a=m.transform(self.model,self.docs[:2])
        for weights in itertools.product([-1,0,1],repeat=6):
            scores=m.linear_scores(a,list(weights),bias=.2);self.assertEqual(scores[0],scores[1])

    def test_known_linear_scores_and_shape_validation(self):
        a=m.transform(self.model,self.docs)
        self.assertEqual(m.linear_scores(a,[0,2,-1,0,.5,0]),[1.5,1.5,-1.5,0.])
        for weights in [[1],['x']*6,[True]*6,[math.inf]*6]:
            with self.assertRaises(ValueError):m.linear_scores(a,weights)

    def test_bigram_features_distinguish_one_swap_but_not_all_sequences(self):
        model=m.fit(self.docs,order=2);a=m.dense(m.transform(model,self.docs[:2]));self.assertNotEqual(a[0],a[1])
        walks=[list('abaca'),list('acaba')];model=m.fit(walks,order=2);a=m.dense(m.transform(model,walks))
        self.assertNotEqual(walks[0],walks[1]);self.assertEqual(a[0],a[1]);self.assertEqual(sum(a[0]),4)

    def test_ngrams_never_cross_document_boundaries(self):
        model=m.fit([['a','b'],['c','d']],order=2)
        self.assertEqual(model['vocabulary'],(('a','b'),('c','d')))
        self.assertEqual(m.feature_counts(['a'],order=2),{})

    def test_stop_removal_can_destroy_negation_and_create_adjacency(self):
        rows=[['tea','not','hot'],['tea','hot']];model=m.fit(rows,stop_words=('not',))
        a=m.dense(m.transform(model,rows));self.assertEqual(a[0],a[1])
        self.assertNotIn(('tea','hot'),m.feature_counts(rows[0],order=2))
        self.assertIn(('tea','hot'),m.feature_counts(rows[0],order=2,stop_words=('not',)))

    def test_min_df_counts_documents_not_repeated_occurrences(self):
        model=m.fit([['rare']*10+['shared'],['shared']],min_df=2)
        self.assertEqual(model['vocabulary'],(('shared',),))

    def test_feature_cap_uses_collection_frequency_with_stable_ties(self):
        self.assertEqual(m.fit(self.docs,max_features=2)['vocabulary'],(('pilots',),('train',)))
        self.assertEqual(m.fit([['z'],['a']],max_features=1)['vocabulary'],(('a',),))
        self.assertEqual(m.fit(list(reversed(self.docs)),max_features=2),m.fit(self.docs,max_features=2))

    def test_sparse_entry_count_is_not_a_promise_of_smaller_python_memory(self):
        a=m.storage_counts(m.transform(self.model,self.docs))
        self.assertEqual((a['dense_cells'],a['nonzero_cells'],a['csr_numeric_entries']),(24,11,27))
        model=m.fit([[f'w{i}' for i in range(1000)]])
        a=m.storage_counts(m.transform(model,[['w0']]*10))
        self.assertEqual((a['dense_cells'],a['csr_numeric_entries']),(10000,31))

    def test_preprocessing_is_explicit_and_preserves_unicode_case_and_form(self):
        model=m.fit([['Café','Cafe\u0301','café','a b']])
        self.assertEqual(len(model['vocabulary']),4)
        self.assertEqual(m.transform(model,[['CAFÉ']])['unknown_features'][0][0]['feature'],['CAFÉ'])

    def test_input_documents_and_stop_list_are_not_mutated(self):
        docs=copy.deepcopy(self.docs);stop=['train'];before=copy.deepcopy(stop)
        model=m.fit(docs,stop_words=stop);m.transform(model,docs)
        self.assertEqual(docs,self.docs);self.assertEqual(stop,before)

    def test_invalid_inputs_and_empty_surviving_vocabulary(self):
        for rows in [[],[[]],'a b',[[None]],[['']],[['\ud800']]]:
            with self.assertRaises(ValueError):m.fit(rows)
        for options in [{'order':0},{'order':True},{'min_df':0},{'min_df':5},{'max_features':0},{'max_features':True},{'stop_words':'train'}]:
            with self.assertRaises(ValueError):m.fit(self.docs,**options)
        with self.assertRaises(ValueError):m.fit([['a']],stop_words=('a',))
        with self.assertRaises(ValueError):m.transform(self.model,self.docs,binary=1)

    def test_overflow_is_reported_instead_of_an_infinite_score(self):
        model=m.fit([['a','b']]);matrix=m.transform(model,[['a','b']])
        with self.assertRaises(ValueError):m.linear_scores(matrix,[1e308,1e308])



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
