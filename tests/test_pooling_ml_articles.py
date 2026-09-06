from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'pooling.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class PoolingTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_literal_overlap_and_padding(self):
        n=self.ns();F=n['F'];f=n['pool'];r=f([1,3,3,0],2,1)
        self.assertEqual(r['output'],[3,3,3]);self.assertEqual(r['gradient'],[0,2,1,0])
        r=f([1,3,3,0],2,1,mode='mean');self.assertEqual(r['output'],[2,3,F(3,2)]);self.assertEqual(r['gradient'],[F(1,2),1,1,F(1,2)])
        for include,val,grad in [(True,2,F(2,3)),(False,3,1)]:
            r=f([2,4],3,1,1,'mean',include);self.assertEqual(r['output'],[val,val]);self.assertEqual(r['gradient'],[grad,grad])
        self.assertEqual(f([-4,-2],3,1,1)['output'],[-2,-2])
        self.assertEqual(f([0,1,0,0],2,2)['output'],[1,0]);self.assertEqual(f([0,0,1,0],2,2)['output'],[0,1])
    def test_backward_finite_differences(self):
        n=self.ns();F=n['F'];f=n['pool'];x=[1,4,2,0];u=[1,-2,3];e=F(1,1000)
        for mode in ('mean','max'):
            r=f(x,2,1,mode=mode,upstream=u)
            for i in range(4):
                a=x.copy();b=x.copy();a[i]+=e;b[i]-=e
                la=sum(v*w for v,w in zip(f(a,2,1,mode=mode)['output'],u));lb=sum(v*w for v,w in zip(f(b,2,1,mode=mode)['output'],u))
                self.assertEqual((la-lb)/(2*e),r['gradient'][i])
    def test_contract(self):
        f=self.ns()['pool']
        for args in [([],2,1),([1],0,1),([1],2,1),([1],1,0),([1],1,1,1),([float('nan')],1,1)]:
            with self.assertRaises(ValueError):f(*args)
        with self.assertRaises(ValueError):f([1,2],2,1,upstream=[1,1])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
