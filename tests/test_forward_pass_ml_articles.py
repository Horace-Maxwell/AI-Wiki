from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'forward-pass.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ForwardTests(unittest.TestCase):
    def setup_model(self):
        ns={'__name__':'test'};exec(program(),ns)
        return ns,[[1,2],[-1,0],[2,-1]],[[1,-1,2],[0,1,-1]],[0,1,0],[[1,0],[0,-1],[2,1]],[0.5,-0.5]
    def test_literal_intermediates(self):
        ns,x,w,b,v,c=self.setup_model();out,cache=ns['forward'](x,w,b,v,c);np=ns['np']
        np.testing.assert_array_equal(cache['preactivation'],[[1,2,0],[-1,2,-2],[2,-2,5]])
        np.testing.assert_array_equal(cache['hidden'],[[1,2,0],[0,2,0],[2,0,5]])
        np.testing.assert_array_equal(out,[[1.5,-2.5],[0.5,-2.5],[12.5,4.5]])
    def test_rows_and_mutation_isolation(self):
        ns,x,w,b,v,c=self.setup_model();f=ns['forward'];np=ns['np'];out,cache=f(x,w,b,v,c)
        single=np.concatenate([f([r],w,b,v,c)[0] for r in x]);np.testing.assert_array_equal(single,out)
        np.testing.assert_array_equal(f([x[i] for i in (2,0,1)],w,b,v,c)[0],out[[2,0,1]])
        self.assertEqual(f([x[0]],w,b,v,c)[0].shape,(1,2))
        x[0][0]=99;w[0][0]=99;self.assertEqual(cache['preactivation'][0,0],1)
    def test_shape_and_value_contract(self):
        ns,x,w,b,v,c=self.setup_model();f=ns['forward']
        for args in [(x,w,[b],v,c),([],w,b,v,c),(x,w,b,[[1,2]],c),([[float('nan'),1]],w,b,v,c),([['a','b']],w,b,v,c),([[-9223372036854775808,0]],w,b,v,c)]:
            with self.assertRaises(ValueError):f(*args)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
