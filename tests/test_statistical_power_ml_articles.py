from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'statistical-power.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class PowerArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_literal_size_power_and_discrete_drop(self):
        F=self.m['F'];d=self.m['design'];c,size,power,beta=d(10,F(1,2),F(4,5))
        self.assertEqual((c,size,power),(9,F(11,1024),F(3670016,9765625)))
        self.assertEqual(power+beta,1);self.assertGreater(d(18,F(1,2),F(4,5))[2],d(20,F(1,2),F(4,5))[2])
        self.assertTrue(all(d(n,F(1,2),F(4,5))[2]<F(4,5) for n in range(1,18)))
        self.assertGreaterEqual(d(18,F(1,2),F(4,5))[2],F(4,5))
    def test_tail_endpoints_and_minimal_critical_region(self):
        F=self.m['F'];tails=self.m['tails'];d=self.m['design']
        self.assertEqual(tails(2,0),[1,0,0,0]);self.assertEqual(tails(2,1),[1,1,1,0])
        for n in [5,10,20,40]:
            c,size,_,_=d(n,F(1,2),F(4,5));t=tails(n,F(1,2))
            self.assertLessEqual(size,F(1,20));self.assertGreater(t[c-1],F(1,20))
    def test_contract(self):
        for n,p0,p1,a in [(0,0,1,1),(True,0,1,1),(5,-1,1,self.m['F'](1,20)),(5,0.5,1,self.m['F'](1,20)),(5,0,1,True)]:
            with self.assertRaises(ValueError):self.m['design'](n,p0,p1,a)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
