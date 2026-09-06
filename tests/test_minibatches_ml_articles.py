from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'minibatches.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MinibatchTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_literal_distributions(self):
        ns=self.ns();F=ns['F'];audit=ns['audit']
        self.assertEqual(audit(replacement=True),(16,F(1),F(5,2),F(183,64)))
        self.assertEqual(audit(replacement=False),(6,F(1),F(5,3),F(17,6)))
        updated,g=ns['batch_step'](1,range(4));self.assertEqual((updated,g),(F(3,4),1));self.assertEqual(ns['full_loss'](updated),F(89,32))
    def test_variance_laws_and_steps(self):
        ns=self.ns();F=ns['F'];audit=ns['audit']
        for theta in (-2,0,1):
            for b in (1,2,4):
                for replacement in (True,False):
                    _,mean,var,_=audit(theta,b,replacement)
                    self.assertEqual(mean,theta)
                    expected=F(5,b) if replacement else F(5,b)*F(4-b,3)
                    self.assertEqual(var,expected)
        self.assertEqual(ns['batch_step'](1,[0,1]),(F(1,4),3))
    def test_contract(self):
        ns=self.ns()
        for theta,indices in [(1,[]),(1,[4]),(1,[True]),(17,[0]),(0.5,[0])]:
            with self.assertRaises(ValueError):ns['batch_step'](theta,indices)
        for b in (0,5,True):
            with self.assertRaises(ValueError):ns['audit'](batch_size=b)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
