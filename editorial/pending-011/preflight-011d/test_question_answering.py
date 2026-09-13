import unittest
import numpy as np
import question_answering as m


class QATests(unittest.TestCase):
    def test_tfidf_and_cosine_by_hand(self):
        store=m.index([dict(id='a',text='red red'),dict(id='b',text='red blue')])
        self.assertEqual(store['vocabulary'],['blue','red']);np.testing.assert_allclose(store['idf'],[np.log(3/2)+1,1])
        hits=m.retrieve(store,'red',2);self.assertEqual(hits[0]['document']['id'],'a');self.assertAlmostEqual(hits[0]['score'],1)
        self.assertAlmostEqual(hits[1]['score'],1/np.sqrt(1+(np.log(3/2)+1)**2))

    def test_no_terms_or_only_unknown_terms(self):
        store=m.index([dict(id='a',text='the is in')])
        self.assertEqual(m.retrieve(store,'Where is Unknown?',2),[])

    def test_retrieval_is_not_sufficient_for_answer(self):
        r=m.demo();self.assertEqual(r['depth1']['support_recall'],.5);self.assertEqual(r['depth1']['accuracy'],2/3)
        first=r['depth1']['rows'][0]['prediction'];self.assertEqual(first['retrieved'][0]['id'],'river-no-answer');self.assertIsNone(first['answer'])

    def test_depth_two_recovers_supported_fact(self):
        r=m.demo()['depth2'];self.assertEqual(r['support_recall'],1);self.assertEqual(r['accuracy'],1);self.assertEqual(r['coverage'],2/3)

    def test_evidence_offsets_match_source_exactly(self):
        doc=dict(id='x',text='  A note.  River Hall is in Cedar. Another note.')
        e=m.read_fact(doc,'River Hall')[0]
        self.assertEqual(doc['text'][e['start']:e['end']],e['quote']);self.assertEqual(e['quote'],'River Hall is in Cedar.')

    def test_name_and_tense_must_match_reader_contract(self):
        for text in ['River Hall was in Birch.','Other Hall is in Cedar.','If River Hall is in Cedar.','River Hall is not in Cedar.']:
            self.assertEqual(m.read_fact(dict(id='x',text=text),'River Hall'),[])

    def test_conflicting_evidence_abstains(self):
        s=m.index([dict(id='a',text='River Hall is in Cedar.'),dict(id='b',text='River Hall is in Pine.')])
        r=m.answer(s,'Where is River Hall?',2);self.assertEqual(r['status'],'conflicting_evidence');self.assertIsNone(r['answer']);self.assertEqual(len(r['evidence']),2)

    def test_duplicate_same_answer_is_not_conflict(self):
        s=m.index([dict(id='a',text='River Hall is in Cedar.'),dict(id='b',text='River Hall is in Cedar.')])
        self.assertEqual(m.answer(s,'Where is River Hall?',2)['answer'],'Cedar')

    def test_unsupported_and_empty_metric_denominators(self):
        s=m.index([dict(id='a',text='River Hall is in Cedar.')])
        self.assertEqual(m.answer(s,'Who built River Hall?',2)['status'],'unsupported_question')
        r=m.evaluate(s,[dict(question='Where is Unknown?',answers=[],support_ids=[])],1)
        self.assertIsNone(r['support_recall']);self.assertIsNone(r['accuracy_when_answered']);self.assertEqual(r['accuracy'],1)

    def test_inputs_copied_and_ties_deterministic(self):
        docs=[dict(id='z',text='red'),dict(id='a',text='red')];s=m.index(docs);docs[0]['text']='blue'
        self.assertEqual(s['documents'][0]['text'],'red');self.assertEqual([h['document']['id'] for h in m.retrieve(s,'red',2)],['a','z'])

    def test_invalid_index_and_depth(self):
        for docs in ([],[dict(id='',text='x')],[dict(id='x',text='a'),dict(id='x',text='b')]):
            with self.assertRaises(ValueError):m.index(docs)
        s=m.index([dict(id='a',text='x')])
        for k in (0,65,True):
            with self.assertRaises(ValueError):m.retrieve(s,'x',k)


if __name__=='__main__':unittest.main()
