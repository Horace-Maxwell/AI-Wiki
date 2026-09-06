from pathlib import Path
import json,re,subprocess,sys,unittest
from tempfile import TemporaryDirectory


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'parallel-computing.mdx').read_text()
def program():return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class ParallelArticles(unittest.TestCase):
    def test_closed_integer_reference(self):
        ns={'__name__':'article'};exec(program(),ns)
        for n in (0,1,2,3,127,1000,200000):
            r=ns['task_sum'](('job',n));self.assertEqual(r['sum'],n*(n-1)*(2*n-1)//6)
            self.assertEqual(r['id'],'job')
    def test_real_spawn_program_and_remote_failure(self):
        with TemporaryDirectory(prefix='aiwiki-spawn-check-') as name:
            p=Path(name)/'workload.py';p.write_text(program())
            completed=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,check=True,timeout=15)
        r=json.loads(completed.stdout);ns=(0,1,2,100000,150000,200000)
        self.assertEqual(r['sums'],[n*(n-1)*(2*n-1)//6 for n in ns])
        self.assertEqual(r['ordered_ids'],['empty','one','two','a','b','c'])
        self.assertTrue(r['all_outside_parent']);self.assertIn(r['workers_observed'],(1,2))
        self.assertEqual(r['worker_failure'],'a sum task requires a nonnegative bound')
    def test_identity_resource_contract_and_empty_batch(self):
        ns={'__name__':'article'};exec(program(),ns);run=ns['run_jobs']
        self.assertEqual(run([]),[])
        for jobs in [ [('a',1),('a',2)], [('a',True)], [('a',200001)], [('a',)], [('a',1)]*13]:
            with self.assertRaises(ValueError):run(jobs)
        for workers in (0,5,True,1.5):
            with self.assertRaises(ValueError):run([],workers)
    def test_paired_code_formulas_and_observed_output(self):
        texts=[article_text(l) for l in ('en','zh')]
        for s in texts:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',s,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research'])
            sample=json.loads(re.search(r'```text\n(.*?)\n```',s,re.S)[1]);self.assertTrue(sample['all_outside_parent'])
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',texts[0],re.S),re.findall(r'\$\$(.*?)\$\$',texts[1],re.S))
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'),4);self.assertEqual(texts[1].count('<strong>答案：</strong>'),4)


if __name__=='__main__':unittest.main()
