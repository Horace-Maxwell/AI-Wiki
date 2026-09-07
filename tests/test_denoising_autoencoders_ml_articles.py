from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'denoising-autoencoders.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestDenoisingAutoencoders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_expected_loss_gradient(self):
        import numpy as np
        n=self.ns;w=np.array([[.8,.1],[-.2,.6]]);loss,g=n['objective'](w)
        for k in range(4):
            d=np.eye(4)[k].reshape(2,2)*1e-6;self.assertAlmostEqual(g.ravel()[k],(n['objective'](w+d)[0]-n['objective'](w-d)[0])/2e-6,places=9)
    def test_optimum_spectrum_and_training(self):
        import numpy as np
        n=self.ns;w=n['optimum']();np.testing.assert_allclose(n['objective'](w)[1],0,atol=1e-15);np.testing.assert_allclose(np.linalg.eigvalsh(w),[4/9,36/41]);np.testing.assert_allclose(n['train'](),w,atol=2e-9);self.assertLess(n['objective'](w)[0],.25)
    def test_noise_boundaries_and_error_decomposition(self):
        import numpy as np
        n=self.ns;np.testing.assert_allclose(n['optimum'](0),np.eye(2),atol=1e-15);self.assertAlmostEqual(n['objective'](np.eye(2))[0],.25);self.assertAlmostEqual(n['objective'](np.zeros((2,2)))[0],1);self.assertTrue(np.all(np.linalg.eigvalsh(n['optimum'](100))<.02))
        with self.assertRaises(ValueError):n['objective'](np.eye(2),-.1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
