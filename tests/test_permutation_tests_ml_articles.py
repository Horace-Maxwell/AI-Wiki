from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'permutation-tests.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class PermutationArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_exact_literal_counts(self):
        F=self.m['F'];p=self.m['permutation_test']
        self.assertEqual(p([4,5,6],[1,2,3]),(F(3),F(1,20),1,20))
        self.assertEqual(p([4,5,6],[1,2,3],'absolute'),(F(3),F(1,10),2,20))
        self.assertEqual(p([1,1],[0,0]),(F(1),F(1,6),1,6))
        self.assertEqual(p([1],[0,2,8],'absolute'),(F(-7,3),F(3,4),3,4))
        self.assertEqual(p([2,2],[2])[1],1)
    def test_assignment_calibration_and_symmetry(self):
        F=self.m['F'];p=self.m['permutation_test'];combinations=self.m['combinations'];values=[0,1,2,4,4]
        for direction in ('greater','absolute'):
            ps=[]
            for chosen in combinations(range(5),2):
                a=[values[i] for i in chosen];b=[values[i] for i in range(5) if i not in chosen]
                result=p(a,b,direction);ps.append(result[1])
                if direction=='absolute':self.assertEqual(result[1],p(b,a,direction)[1])
            for alpha in set(ps):self.assertLessEqual(F(sum(x<=alpha for x in ps),len(ps)),alpha)
    def test_contract(self):
        p=self.m['permutation_test']
        for a,b in [([],[1]),([1],[]),([True],[1]),([.5],[1]),([0]*12,[1])]:
            with self.assertRaises(ValueError):p(a,b)
        with self.assertRaises(ValueError):p([0],[1],'two-sided')

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
