from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'he-initialization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class HeTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_literal_moments(self):
        ns=self.ns();F=ns['F'];m=ns['moment_audit']()
        self.assertEqual(m,dict(z_mean=0,z_second=2,h_mean=F(1,2),h_second=1,h_variance=F(3,4),active_probability=F(1,4)))
        self.assertEqual(ns['moment_audit'](2,F(1,2))['h_second'],F(1,4))
        self.assertEqual(ns['moment_audit'](2,1,F(1,4))['h_second'],F(17,16))
        self.assertEqual(ns['weight_variance'](2,F(1,4)),F(16,17))
        w=ns['gaussian_weights'](2,3,7);self.assertEqual((len(w),len(w[0])),(3,2))
        self.assertEqual(w,ns['gaussian_weights'](2,3,7));self.assertNotEqual(w,ns['gaussian_weights'](2,3,8))
    def test_symmetry_identity_across_fans(self):
        ns=self.ns();F=ns['F'];audit=ns['moment_audit']
        for n in (1,2,3,4):
            for a in (F(0),F(1,4),F(1)):
                m=audit(n,F(2,3),a)
                self.assertEqual(m['z_second'],F(4*n,9));self.assertEqual(m['h_second'],(1+a*a)*m['z_second']/2)
                self.assertEqual(m['h_variance'],m['h_second']-m['h_mean']**2)
    def test_contract(self):
        ns=self.ns()
        for args in [(0,1,0),(5,1,0),(True,1,0),(2,-1,0),(2,1,0.25)]:
            with self.assertRaises(ValueError):ns['moment_audit'](*args)
        with self.assertRaises(ValueError):ns['weight_variance'](0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
