from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'curriculum-learning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestCurriculumLearning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_derivative_and_moving_optimum(self):
        n=self.ns;F=n['F']
        for alpha in (F(0),F(1,4),F(1,2),F(1)):
            optimum=1/(1+9*alpha);self.assertEqual(n['gradient'](optimum,alpha),0)
            t=F(3,10);eps=F(1,1000000)
            self.assertEqual((n['objective'](t+eps,alpha)-n['objective'](t-eps,alpha))/(2*eps),n['gradient'](t,alpha))
        self.assertEqual(n['objective'](F(1,10),F(1)),F(9,40))
    def test_exact_control_and_equal_budget(self):
        n=self.ns;F=n['F'];control,cost=n['train']([F(1)]*12);course,ccost=n['train'](n['SCHEDULE'])
        self.assertEqual(cost,24);self.assertEqual(ccost,cost)
        for i,row in enumerate(control,1):self.assertEqual(row[0],F(1,10)*(1-F(1,2)**i))
        self.assertGreater(course[-1][2],control[-1][2]);self.assertAlmostEqual(float(course[-1][0]),.108766290975,places=12)
    def test_endpoint_pacing_and_invalid_weights(self):
        n=self.ns;F=n['F'];s=n['SCHEDULE'];self.assertEqual(s[:4],[0]*4);self.assertEqual(s[-4:],[1]*4)
        self.assertEqual(F(1,2)/(1+F(1,2)),F(1,3))
        for schedule in ([],[F(0)],[F(1),F(0),F(1)],[-1,1]):
            with self.assertRaises(ValueError):n['train'](schedule)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
