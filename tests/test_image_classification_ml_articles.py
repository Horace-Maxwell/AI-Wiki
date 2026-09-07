from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'image-classification.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
m={'__name__':'example'};exec(program(),m)
class ImageClassificationTests(unittest.TestCase):
    def test_shifted_test_and_nonlearned_baselines(self):
        train,y=m['stripes']([1,2],seed=1);model=m['fit'](train,y)
        for positions,seed,expected in [([1,2],2,1.),([5,6],3,0.)]:
            x,y=m['stripes'](positions,seed=seed)
            self.assertEqual(m['measure'](y,m['probabilities'](x,model))['accuracy'],expected)
            np.testing.assert_equal(m['orientation_rule'](x),y)
            self.assertEqual(float((y==0).mean()),.5)
    def test_first_gradient_step(self):
        x=np.stack([np.ones((8,8)),np.zeros((8,8))]);w,b=m['fit'](x,[1,0],steps=1,rate=.5)
        np.testing.assert_allclose(w,np.full(64,.125));self.assertEqual(b,0)
    def test_equal_means_but_nonlinear_features_separate(self):
        x,y=m['stripes'](range(8),repeats=1,noise=0)
        np.testing.assert_equal(x[y==0].mean(axis=0),np.full((8,8),.125))
        np.testing.assert_equal(x[y==0].mean(axis=0),x[y==1].mean(axis=0))
        np.testing.assert_equal(m['orientation_rule'](x),y)
        np.testing.assert_equal(x.mean(axis=(1,2)),np.full(16,.125))
    def test_confusion_orientation_and_probability_boundary(self):
        self.assertEqual(m['measure']([0,0,1,1],[.1,.9,.4,.8]),{'accuracy':.5,'confusion':[[1,1],[1,1]]})
        self.assertEqual(m['measure']([1],[.5])['accuracy'],1)
        p=m['sigmoid'](np.array([-1000.,0,1000.]));np.testing.assert_equal(p,[0,.5,1]);self.assertTrue(np.isfinite(p).all())
    def test_invalid_contracts(self):
        for positions in [[],[-1],[8],[True]]:
            with self.assertRaises(ValueError):m['stripes'](positions)
        with self.assertRaises(ValueError):m['fit'](np.zeros((2,8,8)),[0,2])
        with self.assertRaises(ValueError):m['measure']([],[])
        with self.assertRaises(ValueError):m['measure']([0],[1.1])
        with self.assertRaises(ValueError):m['orientation_rule'](np.zeros((8,8)))


    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
