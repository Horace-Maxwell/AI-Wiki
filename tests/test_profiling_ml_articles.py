from pathlib import Path
import contextlib,gc,io,json,re,unittest,tracemalloc


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'profiling.mdx').read_text()
def program():return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class ProfilingArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'profile_test'};exec(program(),self.m)
    def test_semantics_with_known_counts(self):
        for rows,queries,expected in [([],[],[]),([7,7,9],[7,8,7],[2,0,2]),([0,1000,0],[1000,0],[1,2]),([],list(range(3)),[0,0,0])]:
            r,q=self.m['prepare'](rows,queries)
            self.assertEqual(self.m['scan'](r,q),expected)
            self.assertEqual(self.m['build_and_query'](r,q),expected)
    def test_actual_measurement_structure(self):
        was_enabled=gc.isenabled();result=self.m['experiment']([7,7,9],[7,8,7])
        self.assertEqual(gc.isenabled(),was_enabled)
        self.assertEqual((result['rows'],result['queries'],result['result_sum'],result['scan_one_calls']),(3,3,4,3))
        self.assertTrue(result['results_equal']);self.assertFalse(tracemalloc.is_tracing())
        self.assertEqual(set(result['timing']),{'scan','build_and_query','query_existing_index'})
        for item in result['timing'].values():
            self.assertEqual(len(item['seconds']),3);self.assertEqual(item['minimum'],min(item['seconds']))
            self.assertTrue(all(v>=0 for v in item['seconds']))
        for item in result['traced_memory'].values():
            self.assertGreaterEqual(item['peak_bytes'],item['retained_bytes'])
    def test_allocation_cleanup_and_existing_trace(self):
        def fail():raise LookupError('injected workload failure')
        with self.assertRaises(LookupError):self.m['traced_peak'](fail)
        self.assertFalse(tracemalloc.is_tracing())
        tracemalloc.start()
        try:
            with self.assertRaises(RuntimeError):self.m['traced_peak'](lambda:[])
            self.assertTrue(tracemalloc.is_tracing())
        finally:tracemalloc.stop()
    def test_input_contract(self):
        for rows,queries in [([True],[]),([1001],[]),([1.0],[]),(range(2),[]),([1]*5001,[]),([],[1]*201)]:
            with self.assertRaises(ValueError):self.m['prepare'](rows,queries)
    def test_bilingual_sample_is_observation_not_timing_golden(self):
        texts=[article_text(l) for l in ['en','zh']]
        for text in texts:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',text,re.S)[1],program())
            sample=json.loads(re.search(r'```text\n(.*?)\n```',text,re.S)[1])
            self.assertEqual((sample['result_sum'],sample['scan_one_calls']),(2000,120))
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',texts[0],re.S),re.findall(r'\$\$(.*?)\$\$',texts[1],re.S))
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'),4);self.assertEqual(texts[1].count('<strong>答案：</strong>'),4)


if __name__=='__main__':unittest.main()
