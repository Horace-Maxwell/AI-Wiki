from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'skip-connections.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class SkipTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_path_sums_and_depth(self):
        n=self.ns();F=n['F'];evaluate=n['evaluate'];chain=n['chain'];paths=n['paths']
        self.assertEqual(paths(chain((2,3))),[1,2,3,6]);self.assertEqual(paths(chain((-1,3))),[1,-1,3,-3])
        for coeffs in [(2,3),(-1,3),(F(1,2),F(-1,3),2)]:
            r=evaluate(chain(coeffs),2);self.assertEqual(r['input_derivative'],sum(paths(chain(coeffs))));self.assertEqual(r['values'][-1],2*r['input_derivative'])
        for a in (F(0),F(1,2),F(-1,2)):self.assertEqual(evaluate(chain([a]*20))['input_derivative'],(1+a)**20)
        self.assertEqual(evaluate([[(0,2)],[(0,-2),(1,1)]])['input_derivative'],0)
    def test_input_and_edge_finite_differences(self):
        n=self.ns();F=n['F'];f=n['evaluate'];rows=[[(0,F(1,2))],[(0,2),(1,3)],[(1,-1),(2,F(1,3))]];r=f(rows,2);e=F(1,1000)
        self.assertEqual((f(rows,2+e)['values'][-1]-f(rows,2-e)['values'][-1])/(2*e),r['input_derivative'])
        for i,row in enumerate(rows):
            for j,(parent,w) in enumerate(row):
                plus=[v.copy() for v in rows];minus=[v.copy() for v in rows];plus[i][j]=(parent,w+e);minus[i][j]=(parent,w-e)
                self.assertEqual((f(plus,2)['values'][-1]-f(minus,2)['values'][-1])/(2*e),r['edge_derivatives'][i][j])
    def test_contract_and_audit_budget(self):
        n=self.ns();f=n['evaluate']
        for rows in [[],[[(1,1)]],[[(0,float('nan'))]],[[(True,1)]],[[]]]:
            with self.assertRaises(ValueError):f(rows)
        with self.assertRaises(ValueError):n['paths'](n['chain']([1]*13))
        self.assertEqual(f(n['chain']([1]*13))['input_derivative'],8192)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
