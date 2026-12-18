"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='information-extraction';FORMULAS=3;CODE_LINES=97;name='information_extraction'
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
import numpy as np
import copy,unittest


def extract(documents):
    return m.extract(documents,['A','B','Aster','Beacon'])


class ExtractionChecks(unittest.TestCase):
    def test_exact_qualifiers_and_provenance(self):
        r=m.demo();claims=r['extraction']['claims'];self.assertEqual(len(claims),5)
        self.assertEqual([c['polarity'] for c in claims],['positive','negative','positive','positive','positive'])
        self.assertEqual(claims[2]['modality'],'possible');self.assertEqual(claims[3]['attribution'],'Cedar News')
        docs={d['id']:d['text'] for d in r['documents']}
        for c in claims:
            self.assertEqual(docs[c['document']][slice(*c['span'])],c['text'])
            for f in c['fields'].values():self.assertEqual(docs[c['document']][slice(*f['span'])],f['surface'])
    def test_manual_full_record_precision_and_recall(self):
        r=m.demo();a=r['qualified_score'];b=r['context_stripped_score']
        self.assertEqual((a['tp'],a['fp'],a['fn']),(5,0,1));self.assertAlmostEqual(a['f1'],10/11)
        self.assertEqual((b['tp'],b['fp'],b['fn']),(2,3,4));self.assertAlmostEqual(b['f1'],4/11)
    def test_missing_passive_is_explicit_not_silently_successful(self):
        r=m.demo()['extraction']['rejected'];self.assertEqual([(c['document'],c['reason']) for c in r],[('d4','invalid date'),('d6','unsupported grammar')])
    def test_offsets_survive_indentation_crlf_and_blank_lines(self):
        sentence='Aster acquired Beacon on 2024-03-04.';text='\r\n  '+sentence+' \r\n\t'+sentence+'\n'
        r=extract([{'id':'x','text':text}]);self.assertEqual(len(r['claims']),2)
        for c in r['claims']:
            self.assertEqual(text[slice(*c['span'])],sentence)
            self.assertEqual(text[slice(*c['fields']['subject']['span'])],'Aster')
    def test_date_validation_including_leap_year(self):
        rows=[{'id':str(i),'text':f'A acquired B on {date}.'} for i,date in enumerate(['2024-02-29','2023-02-29','2024-13-01','0000-01-01'])]
        r=extract(rows);self.assertEqual(len(r['claims']),1);self.assertEqual(len(r['rejected']),3)
    def test_unsupported_nested_negation_and_trailing_clause_rejected(self):
        for text in ['A may not acquire B on 2024-01-01.','A acquired B on 2024-01-01. It failed.','If A acquired B on 2024-01-01.']:
            r=extract([{'id':'x','text':text}]);self.assertFalse(r['claims']);self.assertEqual(len(r['rejected']),1)
    def test_conflicting_evidence_is_retained(self):
        g=m.demo()['groups'];aster=next(x for x in g if x['tuple'][0]=='aster labs')
        self.assertTrue(aster['opposing_assertions']);self.assertEqual(len(aster['evidence']),2)
        self.assertFalse(any(x['verified_real_world_fact'] for x in g))
    def test_possible_statement_is_not_an_opposing_assertion(self):
        c=copy.deepcopy(m.demo()['extraction']['claims'][:2]);c[1]['modality']='possible'
        self.assertFalse(m.aggregate(c)[0]['opposing_assertions'])
    def test_duplicate_content_retains_each_source(self):
        text='A acquired B on 2024-01-01.';r=extract([{'id':'a','text':text},{'id':'b','text':text}])
        self.assertEqual(len(m.aggregate(r['claims'])[0]['evidence']),2);self.assertNotEqual(*[c['id'] for c in r['claims']])
    def test_metric_duplicate_policy_and_zero_denominators(self):
        c=m.demo()['gold'][0];self.assertEqual(m.evaluate([c,c],[c])['f1'],1)
        self.assertEqual(m.evaluate([],[])['f1'],0);self.assertEqual(m.evaluate([],[c])['fn'],1)
    def test_entity_registry_required_and_unknown_names_abstain(self):
        for registry in [[],['A','a'],['']]:
            with self.assertRaises(ValueError):m.extract([],registry)
        r=m.extract([{'id':'x','text':'Unknown acquired B on 2024-01-01.'}],['A','B'])
        self.assertFalse(r['claims']);self.assertEqual(r['rejected'][0]['reason'],'unknown entity')
    def test_invalid_document_contract_rejected(self):
        for docs in [[{'id':'','text':'a'}],[{'id':'a','text':3}],[{'id':'x','text':''}]*2,[{'id':'x','text':'a'*50001}]]:
            with self.assertRaises(ValueError):extract(docs)
    def test_entity_normalization_is_not_fuzzy_linking(self):
        self.assertEqual(m.normalized('  Aster   Labs '),'aster labs');self.assertNotEqual(m.normalized('Aster'),m.normalized('Aster Labs'))
    def test_inputs_unchanged_and_ids_deterministic(self):
        docs=[{'id':'x','text':'A acquired B on 2024-01-01.'}];before=copy.deepcopy(docs)
        self.assertEqual(extract(docs),extract(docs));self.assertEqual(docs,before)


class ArticleExamples(unittest.TestCase):
    def test_declared_numeric_examples(self):
        r=m.demo()
        if name=='information_extraction':
            self.assertEqual(len(r['extraction']['claims']),5);self.assertEqual(len(r['extraction']['rejected']),2)
            self.assertEqual((r['qualified_score']['tp'],r['qualified_score']['fp'],r['qualified_score']['fn']),(5,0,1))
            self.assertEqual((r['context_stripped_score']['tp'],r['context_stripped_score']['fp'],r['context_stripped_score']['fn']),(2,3,4));return
        if name=='sentiment':
            self.assertEqual(len(r['cases']),6);self.assertAlmostEqual(r['with_negation']['accuracy'],4/6)
            self.assertEqual(r['with_negation']['macro_f1'],.75);self.assertAlmostEqual(r['without_negation']['macro_f1'],2/3);return
        if name=='text_classification':
            self.assertEqual(r['alpha'],.25);self.assertEqual([x['macro_f1'] for x in r['validation_trials']],[1,1,1])
            self.assertAlmostEqual(r['automatic_metrics']['accuracy_all'],2/3)
            self.assertEqual(r['selective_metrics']['coverage'],.5);self.assertEqual(r['selective_metrics']['accuracy_accepted'],1)
            self.assertAlmostEqual(r['majority_metrics']['macro_f1'],1/6);return
        expected={'srl':(.823570,.007673),'coref':(3.178054,.051008),'relation':(1.609438,.016209)}[name]
        self.assertAlmostEqual(r['loss_trace'][0],expected[0],delta=5e-7)
        self.assertAlmostEqual(r['loss_trace'][-1],expected[1],delta=5e-7)
        self.assertEqual(len(r['loss_trace']),81 if name=='relation' else 51)
    def test_exercise_arithmetic(self):
        if name=='srl':
            e=m.demo()['example'];scores=np.asarray(e['features'])[:,0].copy()
            scores[5]=6.5001;self.assertEqual(m.infer(7,1,e['spans'],scores)['selected'],[0,5,6])
            scores[5]=6.4999;self.assertEqual(m.infer(7,1,e['spans'],scores)['selected'],[0,2,3,6])
            self.assertEqual(2*3/(2*3+1+1),.75)
        elif name=='information_extraction':
            r=m.demo();self.assertAlmostEqual(r['qualified_score']['f1'],10/11)
            self.assertAlmostEqual(r['context_stripped_score']['f1'],4/11);self.assertAlmostEqual(.9**3,.729)
        elif name=='relation':
            r=m.demo();self.assertEqual(r['direction_error']['macro_f1'],.25)
            self.assertEqual(r['other_inflation']['accuracy'],21/24)
            gold=[0,1,2,4];pred=[1,1,4,2]
            directional=sum(2*sum(a==b==c for a,b in zip(gold,pred))/(gold.count(c)+pred.count(c)) if gold.count(c)+pred.count(c) else 0 for c in range(4))/4
            self.assertAlmostEqual(directional,1/6);self.assertNotEqual(directional,r['direction_error']['macro_f1'])
        elif name=='sentiment':
            r=m.demo();self.assertEqual(r['intensifier']['evidence'][0]['value'],-3)
            self.assertEqual(r['cases'][4]['prediction'],'negative');self.assertEqual(r['cases'][4]['gold_intent'],'positive')
            self.assertEqual(r['mixed_aspects']['aspects']['food']['label'],'positive');self.assertEqual(r['mixed_aspects']['aspects']['service']['label'],'negative')
        elif name=='text_classification':
            model=m.fit([m.row('a','x x y','a'),m.row('b','y','b')])
            r=m.predict(model,[m.row('q','x x','a')])[0];self.assertAlmostEqual(r['probabilities'][0],81/106)
            r=m.demo()['selective_metrics'];self.assertEqual((r['coverage'],r['accuracy_all'],r['accuracy_accepted']),(.5,.5,1))
        else:
            r=m.measures([['a','b','c']],[['a','b'],['c']])
            self.assertAlmostEqual(r['b3']['f1'],5/7)
            self.assertAlmostEqual(r['ceaf_e']['f1'],8/15)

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
            self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],'engineering')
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
            text=read(locale);self.assertEqual(text.count('<figure data-language-task-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)


if __name__=='__main__':unittest.main()
