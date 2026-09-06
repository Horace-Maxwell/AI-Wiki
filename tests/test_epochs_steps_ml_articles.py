from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'epochs-steps.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class EpochTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_literal_trace(self):
        ns=self.ns();F=ns['F'];r=ns['train_epochs'](10,4,2,2)
        self.assertEqual([r[k] for k in ['microbatches','steps','fetched','used','discarded_gradients']],[6,4,20,20,0])
        self.assertEqual([len(v['ids']) for v in r['records']],[8,2,8,2])
        self.assertEqual(r['records'][0]['theta'],F(7,20));self.assertEqual(r['records'][1]['theta'],F(233,200))
        self.assertEqual(r['theta'],F(42173,20000))
        for epoch in (1,2):self.assertEqual([i for row in r['records'] if row['epoch']==epoch for i in row['ids']],list(range(10)))
    def test_tail_policies_and_counts(self):
        ns=self.ns();train=ns['train_epochs']
        drop=train(10,4,2,2,True,True);discard=train(10,4,2,2,False,False)
        self.assertEqual((drop['fetched'],drop['used'],drop['steps']),(16,16,2))
        self.assertEqual((discard['fetched'],discard['used'],discard['discarded_gradients']),(20,16,4))
        self.assertEqual(drop['theta'],discard['theta'])
        for n in (0,3,7,10):
            for last in (False,True):
                for flush in (False,True):
                    r=train(n,4,2,2,last,flush);m=n//4 if last else (n+3)//4
                    self.assertEqual(r['steps'],2*((m+1)//2 if flush else m//2))
                    self.assertEqual(r['fetched'],r['used']+r['discarded_gradients'])
    def test_contract_and_empty(self):
        f=self.ns()['train_epochs'];self.assertEqual(f(0,4,2,2)['steps'],0)
        for args in [(10,0,2,2),(10,4,0,2),(10,4,2,-1),(True,4,2,2),(10,4,2,2,1)]:
            with self.assertRaises(ValueError):f(*args)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
