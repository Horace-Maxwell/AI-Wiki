from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'disentanglement.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestDisentanglement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_renderer_inverse_and_periodicity(self):
        import numpy as np
        n=self.ns
        for b in (-.7,0.,.8):
            for a in np.linspace(-np.pi,2*np.pi,9):
                z=n['code'](b,a);np.testing.assert_allclose(n['encode'](n['render'](z)),z,atol=1e-14);np.testing.assert_allclose(n['code'](b,a+2*np.pi),z,atol=1e-14);np.testing.assert_allclose(n['render'](n['code'](b+.4,a)),np.exp(.4)*n['render'](z))
        with self.assertRaises(ValueError):n['encode'](np.zeros(4))
    def test_jacobians_and_transported_actions(self):
        import numpy as np
        n=self.ns;mix=n['MIX'];b=.4;a=.6;h=1e-6;fd=np.column_stack([(n['code'](b+h,a)-n['code'](b-h,a))/(2*h),(n['code'](b,a+h)-n['code'](b,a-h))/(2*h)]);np.testing.assert_allclose(fd,n['jacobian'](a),atol=1e-9);jm=mix.T@fd;self.assertAlmostEqual(np.sum(jm[1:,0]**2)+jm[0,1]**2,.133695408,places=8)
        z=n['code'](b,a);u=z@mix
        def action(z):return np.array([z[0]+.2,np.cos(.3)*z[1]-np.sin(.3)*z[2],np.sin(.3)*z[1]+np.cos(.3)*z[2]])
        np.testing.assert_allclose(action(u@np.linalg.inv(mix))@mix,n['code'](b+.2,a+.3)@mix)
    def test_supervised_calibration_and_exact_reconstruction(self):
        import numpy as np
        n=self.ns;mix=n['MIX'];unmix=n['calibration']();np.testing.assert_allclose(unmix,np.linalg.inv(mix),atol=2e-15)
        for b in (-.3,.4):
            for a in np.linspace(0,2*np.pi,7):
                z=n['code'](b,a);np.testing.assert_allclose(z@mix@unmix,z,atol=3e-15);np.testing.assert_allclose(n['render'](z@mix@np.linalg.inv(mix)),n['render'](z),atol=3e-15)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
