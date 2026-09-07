from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'adagrad.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class AdagradChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_literal_fit_and_local_optimality(self):
        import numpy as np
        step=self.ns['step'];p,s,e=step([0,0],[0,0],[-1,9]);np.testing.assert_allclose(p,[5/11,-45/91]);np.testing.assert_array_equal(s,[1,81])
        np.testing.assert_allclose(np.array([-1.,9.])+(np.sqrt(s)+.1)*p/.5,0,atol=1e-14)
        rows=self.ns['fit']();self.assertLess(rows[-1][2],.02)
        p0=np.zeros(2);s0=np.zeros(2);step(p0,s0,[1,1]);np.testing.assert_array_equal(p0,0);np.testing.assert_array_equal(s0,0)
    def test_history_and_scale(self):
        import numpy as np
        step=self.ns['step'];p=np.zeros(2);s=np.zeros(2)
        for g in ([1,0],[1,0],[1,0],[1,1]):p,s,e=step(p,s,g)
        np.testing.assert_array_equal(s,[4,1]);np.testing.assert_allclose(e,[.5/2.1,.5/1.1])
        a=step([0],[0],[1],eps=.01)[0];b=step([0],[0],[10],eps=.1)[0];np.testing.assert_allclose(a,b)
        self.assertNotAlmostEqual(step([0],[0],[1])[0][0],step([0],[0],[10])[0][0])
    def test_closed_accumulator_and_contract(self):
        import numpy as np
        step=self.ns['step'];p=np.zeros(1);s=np.zeros(1)
        for t in range(1,9):
            before=p.copy();p,s,e=step(p,s,[2]);self.assertEqual(s[0],4*t);self.assertAlmostEqual(abs(p[0]-before[0]),1/(2*np.sqrt(t)+.1))
        for acc,g in (([-1],[1]),([0],[float('nan')]),([0],[1,2])):
            with self.assertRaises(ValueError):step([0],acc,g)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
