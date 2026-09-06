from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'transfer-learning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TransferTests(unittest.TestCase):
    def setUp(self):
        self.ns={'__name__':'test'};exec(program(),self.ns)
        from itertools import product
        self.x=list(product((-1,1),repeat=2));self.y=[row[1] for row in self.x]
    def test_frozen_information_loss_and_alignment(self):
        ns=self.ns;source=ns['fit_linear'](self.x,[row[0] for row in self.x]);self.assertEqual(source,(1,0))
        frozen=ns['frozen_head'](source,self.x,self.y);self.assertEqual(frozen,(0,0));self.assertEqual(ns['mse'](self.x,self.y,frozen),1)
        self.assertEqual(ns['mse'](self.x,self.y,source),2)
        aligned=ns['frozen_head'](source,[(1,1)],[2]);self.assertEqual(aligned,(2,0))
        self.assertEqual(ns['mse'](self.x,[2*r[0] for r in self.x],aligned),0)
    def test_exact_gradient_path_and_target_only(self):
        from fractions import Fraction as F
        ns=self.ns
        for steps in [0,1,5,20]:
            q=F(1,2**steps);w=ns['fine_tune'](self.x,self.y,(1,0),steps)
            self.assertEqual(w,(q,1-q));self.assertEqual(ns['mse'](self.x,self.y,w),2*q*q)
        scratch=ns['fine_tune'](self.x,self.y,(0,0),20);self.assertEqual(ns['mse'](self.x,self.y,scratch),F(1,2**40))
        self.assertEqual(ns['fit_linear'](self.x,self.y),(0,1))
    def test_invalid_contracts(self):
        ns=self.ns
        for x,y in [([],[]),([(1,1)],[2]),([(0,1)],[1]),([(True,1)],[1]),([(1,1)],[])]:
            with self.assertRaises(ValueError):ns['fit_linear'](x,y)
        with self.assertRaises(ValueError):ns['frozen_head']((0,0),self.x,self.y)
        for kwargs in [dict(rate=0),dict(rate=1),dict(steps=True),dict(steps=101)]:
            with self.assertRaises(ValueError):ns['fine_tune'](self.x,self.y,(1,0),**kwargs)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
