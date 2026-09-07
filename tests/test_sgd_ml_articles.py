from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'sgd.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class SGDChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_all_short_paths_against_closed_forms(self):
        from fractions import Fraction as F
        from itertools import product
        run=self.ns['replay'];y=(-1,1,3);constant=[];means=[]
        for ids in product(range(3),repeat=5):
            a=run(y,ids)[-1];b=run(y,ids,schedule='mean')[-1]
            self.assertEqual(a,sum(F(y[i],2**(5-k)) for k,i in enumerate(ids)))
            self.assertEqual(b,sum(F(y[i]) for i in ids)/5);constant.append(a);means.append(b)
        for vals,mu,var in ((constant,F(31,32),F(341,384)),(means,F(1),F(8,15))):
            self.assertEqual(sum(vals)/len(vals),mu);self.assertEqual(sum((v-mu)**2 for v in vals)/len(vals),var)
    def test_sampler_and_objective(self):
        from fractions import Fraction as F
        ids,history=self.ns['sampled']((-1,1,3),8)
        self.assertEqual(ids,[1,0,1,2,0,0,2,0]);self.assertEqual(history,self.ns['replay']((-1,1,3),ids))
        loss=self.ns['objective']
        for x in history:self.assertEqual(loss(x,(-1,1,3)),(x-1)**2/2+F(4,3))
        self.assertTrue(any(loss(b,(-1,1,3))>loss(a,(-1,1,3)) for a,b in zip(history,history[1:])))
    def test_nonuniform_correction_and_contract(self):
        from fractions import Fraction as F
        p=(F(1,2),F(1,4),F(1,4));g=(1,-1,-3)
        self.assertEqual(sum(pi*gi for pi,gi in zip(p,g)),F(-1,2));self.assertEqual(sum(pi*gi/(3*pi) for pi,gi in zip(p,g)),-1)
        for ids in ((-1,), (3,), (True,),tuple([0]*65)):
            with self.assertRaises(ValueError):self.ns['replay']((-1,1,3),ids)
        self.assertEqual(self.ns['replay']((-1,1,3),[]),[F(0)])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
