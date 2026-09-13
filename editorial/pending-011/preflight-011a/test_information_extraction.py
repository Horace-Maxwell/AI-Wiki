import copy,unittest
import information_extraction as m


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

if __name__=='__main__':unittest.main()
