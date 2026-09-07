from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'double-descent.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestDoubleDescent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_exact_orthogonal_and_omitted_signal_risks(self):
        import numpy as np
        n=self.ns;a=n['risk_given_design']([[1,0,0],[0,1,0]],[1,2,3],.2)
        np.testing.assert_allclose(a[:3],[0,9,.08]);self.assertEqual(a[3],2)
        b=n['risk_given_design']([[1],[0]],[1,2],.2);np.testing.assert_allclose(b[:3],[4,0,4.04])
        c=n['risk_given_design'](np.zeros((2,3)),[1,2,3],.2);self.assertEqual(sum(c[:3]),14);self.assertEqual(c[3],0)
    def test_independent_pseudoinverse_and_interpolation(self):
        import numpy as np
        n=self.ns;x=np.array([[1.,0.,1.],[0.,1.,1.]]);y=np.array([1.,-1.]);fit=n['fit_minimum_norm'](x,y)
        np.testing.assert_allclose(fit,[1,-1,0],atol=1e-14);np.testing.assert_allclose(x@fit,y,atol=1e-14)
        self.assertLess(np.linalg.norm(fit),np.linalg.norm(fit+[1,1,-1]))
        beta=np.array([1.,2.,3.]);pinv=np.linalg.pinv(x);reference=np.linalg.norm(beta-pinv@x@beta)**2+.04*np.sum(pinv**2)
        self.assertAlmostEqual(sum(n['risk_given_design'](x,beta,.2)[:3]),reference)
    def test_reproducible_risk_pattern_and_rank_boundary(self):
        n=self.ns;rows={r['width']:r for r in n['experiment']()}
        self.assertLess(rows[4]['quartiles'][1],rows[1]['quartiles'][1]);self.assertGreater(rows[12]['quartiles'][1],10);self.assertLess(rows[48]['quartiles'][1],rows[12]['quartiles'][1])
        for width,row in rows.items():
            self.assertLessEqual(row['quartiles'][0],row['quartiles'][1]);self.assertLessEqual(row['quartiles'][1],row['quartiles'][2])
            if width>=12:self.assertEqual(row['expected_training_mse'],0)
        with self.assertRaises(ValueError):n['risk_given_design']([[1,2]],[1],.2)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
