from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'neural-architecture-search.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestNeuralArchitectureSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_search_space_parameter_counts_and_selection(self):
        n=self.ns;winner,rows=n['search']();self.assertEqual(len(rows),6);self.assertEqual(sum(len(r['scores']) for r in rows),12)
        self.assertEqual((winner['width'],winner['activation']),(2,'relu'));self.assertEqual(winner['validation_mean'],min(r['validation_mean'] for r in rows))
        for row in rows:
            a,w,b,c,activation=row['model'];self.assertEqual(a.size+w.size+b.size+1,row['parameters']);self.assertEqual(row['parameters'],3*row['width']+1);self.assertAlmostEqual(row['validation_mean'],sum(row['scores'])/2)
    def test_first_training_step_finite_difference(self):
        import numpy as np
        n=self.ns;x=np.linspace(-1,1,16);y=x*x
        for activation in ('tanh','relu'):
            initial=n['fit'](2,activation,7,steps=0);p=np.r_[initial[0],initial[1],initial[2],initial[3]]
            def value(v):return np.mean((n['predict']((v[:2],v[2:4],v[4:6],v[6],activation),x)-y)**2)/2
            grad=[]
            for i in range(7):
                d=np.eye(7)[i]*1e-6;grad.append((value(p+d)-value(p-d))/2e-6)
            actual=n['fit'](2,activation,7,steps=1);got=np.r_[actual[0],actual[1],actual[2],actual[3]];np.testing.assert_allclose(got,p-.1*np.array(grad),atol=1e-9)
    def test_literal_scores_and_invalid_architectures(self):
        import numpy as np
        n=self.ns;winner,rows=n['search']();self.assertAlmostEqual(winner['validation_mean'],.050045662,places=9)
        x=np.linspace(-.97,.97,31);self.assertAlmostEqual(np.mean((n['predict'](winner['model'],x)-x*x)**2),.067002642,places=9)
        for width,activation in [(3,'relu'),(2,'sigmoid')]:
            with self.assertRaises(ValueError):n['fit'](width,activation,7)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
