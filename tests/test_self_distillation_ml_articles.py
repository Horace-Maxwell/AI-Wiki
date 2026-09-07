from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'self-distillation.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestSelfDistillation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_temperature_weighted_gradient(self):
        import numpy as np
        n=self.ns;x,y=n['data']();teacher=n['train'](1);q=np.exp(n['log_softmax'](x@teacher/2));w=np.random.default_rng(3).normal(0,.1,(3,3));loss,g=n['objective'](w,x,y,q)
        for idx in np.ndindex(w.shape):
            p=w.copy();m=w.copy();p[idx]+=1e-6;m[idx]-=1e-6;self.assertAlmostEqual((n['objective'](p,x,y,q)[0]-n['objective'](m,x,y,q)[0])/2e-6,g[idx],places=7)
    def test_teacher_frozen_and_own_target_stationary(self):
        import numpy as np
        n=self.ns;teacher=n['train'](1);saved=teacher.copy();student=n['train'](2,teacher);np.testing.assert_array_equal(teacher,saved);self.assertEqual(student.shape,teacher.shape);x,y=n['data']();q=np.exp(n['log_softmax'](x@teacher/2));loss,g=n['objective'](teacher,x,y,q,mix=1.);self.assertLess(abs(loss),1e-14);np.testing.assert_array_equal(g,0)
    def test_equal_budget_baseline_and_holdout(self):
        import numpy as np
        n=self.ns;teacher=n['train'](1);student=n['train'](2,teacher);baseline=n['train'](2);values=[n['evaluate'](w) for w in (teacher,student,baseline)];self.assertTrue(all(acc==1. for acc,nll in values));self.assertAlmostEqual(values[1][1],.029141856,places=8);self.assertEqual(teacher.size,9)
        x,y=n['data']();xt,yt=n['data'](23,30);self.assertEqual(len(xt),90);self.assertFalse({tuple(row) for row in x}&{tuple(row) for row in xt});np.testing.assert_allclose(np.exp(n['log_softmax'](xt@student)).sum(axis=1),1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
