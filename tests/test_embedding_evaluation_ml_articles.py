from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'embedding-evaluation.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestEmbeddingEvaluation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_literal_graded_metrics(self):
        import numpy as np
        n=self.ns;r=n['metrics'](['junk','a','b'],{'a':2,'b':1},2);expected=(3/np.log2(3))/(3+1/np.log2(3));np.testing.assert_allclose(r,[.5,.5,expected]);np.testing.assert_allclose(n['metrics'](['a','b'],{'a':2,'b':1},2),[1,1,1]);self.assertIsNone(n['metrics'](['a'],{},2))
        with self.assertRaises(ValueError):n['metrics'](['a','a'],{'a':1},2)
        with self.assertRaises(ValueError):n['metrics'](['a'],{'a':-1},2)
    def test_norms_ties_and_ids(self):
        import numpy as np
        n=self.ns;q=np.array([1.,0]);d=np.array([[1.,0],[1.,0],[0,1]]);ids=['b','a','c'];self.assertEqual(n['ranking'](q,d,ids),['a','b','c']);self.assertEqual(n['ranking'](q,d*np.array([[2.],[.3],[5.]]),ids),['a','b','c'])
        with self.assertRaises(ValueError):n['ranking'](np.zeros(2),d,ids)
        with self.assertRaises(ValueError):n['ranking'](q,d,['a','a','c'])
    def test_query_and_domain_averages(self):
        import numpy as np
        n=self.ns;rows,micro,macro=n['evaluate']();np.testing.assert_allclose(rows[:3],1);np.testing.assert_allclose(rows[3],0);np.testing.assert_allclose(micro,.75);np.testing.assert_allclose(macro,.5);dot=n['evaluate'](False);np.testing.assert_allclose(dot[1][:2],.375);self.assertAlmostEqual(dot[1][2],.304089350,places=8)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
