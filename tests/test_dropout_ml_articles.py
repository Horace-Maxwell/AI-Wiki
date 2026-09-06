from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'dropout.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class DropoutTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_literal_masks_and_moments(self):
        n=self.ns();F=n['F'];f=n['audit'];r=f((1,2),(2,-1),1,F(1,2))
        self.assertEqual([x[2] for x in r['rows']],[0,-4,4,0]);self.assertEqual([x[1] for x in r['rows']],[F(1,4)]*4)
        self.assertEqual((r['mean'],r['variance'],r['loss'],r['expected_relu']),(0,8,F(9,2),1))
        self.assertEqual(r['gradient'],(1,-6));self.assertEqual(f((1,2),(F(19,10),F(-2,5)),1,F(1,2))['loss'],F(213,100))
    def test_gradient_and_identity(self):
        n=self.ns();F=n['F'];f=n['audit'];h=(1,-2,3);w=(F(1,2),-1,F(2,3));eps=F(1,1000)
        for q in (F(1,4),F(3,4),F(1)):
            r=f(h,w,2,q)
            for j in range(3):
                a=list(w);b=list(w);a[j]+=eps;b[j]-=eps
                self.assertEqual((f(h,a,2,q)['loss']-f(h,b,2,q)['loss'])/(2*eps),r['gradient'][j])
        r=f((1,2),(2,-1),1,1);self.assertEqual((r['mean'],r['variance'],r['loss'],r['gradient']),(0,0,F(1,2),(-1,-2)))
    def test_contract(self):
        f=self.ns()['audit']
        for args in [((1,),(1,),0,0),((1,),(1,),0,2),((1,),(1,2),0,1),((float('inf'),),(1,),0,1),((),(),0,1)]:
            with self.assertRaises(ValueError):f(*args)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
