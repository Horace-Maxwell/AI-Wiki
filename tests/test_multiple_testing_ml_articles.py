from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'multiple-testing.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MultipleTestingArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_literal_adjustments(self):
        F=self.m['F'];a=self.m['adjust'];p=list(map(F,['.001','.012','.018','.04','.2']))
        expected={'bonferroni':['.005','.06','.09','.2','1'],'holm':['.005','.048','.054','.08','.2'],'bh':['.005','.03','.03','.05','.2']}
        for method,values in expected.items():self.assertEqual(a(p,method),list(map(F,values)))
        self.assertEqual(a([F(3,100),F(4,100)],'bh'),[F(4,100)]*2)
        self.assertEqual(a([F(1,100),F(3,100),F(4,100)],'holm'),[F(3,100),F(6,100),F(6,100)])
    def test_order_ties_and_by(self):
        F=self.m['F'];a=self.m['adjust'];p=[F(1),F(0),F(1,50),F(1,50)]
        for method in ('bonferroni','holm','bh','by'):
            out=a(p,method);self.assertEqual(out[0],1);self.assertEqual(out[1],0);self.assertEqual(out[2],out[3])
            self.assertEqual(a(p[::-1],method),out[::-1]);self.assertEqual(a([F(1,4)],method),[F(1,4)])
        self.assertEqual(a([F(1,100),F(1,50)],'by'),[F(3,100)]*2)
    def test_contract(self):
        for p in [[],[True],[0.1],[-1],[2],[0]*1001]:
            with self.assertRaises(ValueError):self.m['adjust'](p,'bh')
        with self.assertRaises(ValueError):self.m['adjust']([0],'unknown')

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
