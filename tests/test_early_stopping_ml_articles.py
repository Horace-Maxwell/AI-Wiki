from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'early-stopping.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class EarlyStopTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_training_and_restore(self):
        n=self.ns();F=n['F'];r=n['train']()
        self.assertEqual([row[1] for row in r['trace']],[F(1,2),F(7,8),F(37,32),F(175,128)])
        self.assertEqual([row[3] for row in r['trace']],[F(1,8),F(1,128),F(25,2048),F(2209,32768)])
        self.assertEqual((r['reason'],r['best_epoch'],r['restored_theta'],r['best_loss']),('patience',2,F(7,8),F(1,128)))
        self.assertEqual((r['restored_theta']-1)**2/2,r['best_loss'])
        self.assertTrue(all(a[2]>b[2] for a,b in zip(r['trace'],r['trace'][1:])))
        self.assertEqual(F(2)/(1+F(9,7)),r['restored_theta'])
    def test_plateau_threshold_and_budget(self):
        n=self.ns();F=n['F'];C=n['EarlyStop'];c=C(2,F(1,4))
        self.assertFalse(c.observe(0,0,1));self.assertFalse(c.observe(1,1,F(3,4)));self.assertTrue(c.observe(2,2,F(3,4)))
        self.assertEqual(c.snapshot,(0,0))
        p=C(2);p.observe(0,0,1);p.observe(1,1,F(1,2));p.observe(2,2,F(1,2));self.assertTrue(p.observe(3,3,F(1,2)))
        zero=n['train'](0);self.assertEqual((zero['trace'],zero['best_epoch'],zero['reason']),([],0,'budget'))
        self.assertEqual(n['train'](1)['restored_theta'],F(1,2))
    def test_contract_and_state(self):
        n=self.ns();C=n['EarlyStop'];c=C();c.observe(0,0,1)
        for args in [(0,0,1),(1,0,-1),(1,0,float('nan'))]:
            with self.assertRaises(ValueError):c.observe(*args)
        self.assertEqual((c.last,c.bad,c.snapshot),(0,0,(0,0)))
        c.observe(1,1,1);c.observe(2,2,1)
        with self.assertRaises(ValueError):c.observe(3,3,0)
        for p in (0,True,33):
            with self.assertRaises(ValueError):C(p)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
