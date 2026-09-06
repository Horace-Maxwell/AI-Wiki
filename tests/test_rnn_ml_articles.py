from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'rnn.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class RNNTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def args(self):return [[.5],[-.5]],[[.5,.25],[-.25,.5]],[0,.1]
    def test_first_state_and_chunks(self):
        n=self.ns();np=n['np'];f=n['rnn'];x=[[1],[0],[-1],[2]];args=self.args();h,last=f(x,*args)
        np.testing.assert_allclose(h[0],[np.tanh(.5),np.tanh(-.4)],atol=1e-14)
        a,c=f(x[:2],*args);b,_=f(x[2:],*args,c);np.testing.assert_array_equal(h,np.concatenate((a,b)))
        reset=f([[0]],*args)[1];self.assertFalse(np.allclose(h[1],reset));np.testing.assert_array_equal(f([], *args,last)[1],last)
    def test_prefix_and_state_derivative(self):
        n=self.ns();np=n['np'];f=n['rnn'];args=self.args();x=[[1],[0],[-1]];history,last=f(x,*args);J=np.eye(2);wh=np.array(args[1])
        for h in history:J=np.diag(1-h*h)@wh@J
        e=1e-5
        for j in range(2):
            a=np.zeros(2);b=np.zeros(2);a[j]=e;b[j]=-e
            np.testing.assert_allclose((f(x,*args,a)[1]-f(x,*args,b)[1])/(2*e),J[:,j],atol=1e-9)
        np.testing.assert_array_equal(f([[1],[0],[4]],*args)[0][:2],history[:2])
    def test_contract(self):
        n=self.ns();f=n['rnn'];args=self.args();self.assertEqual(f([], *args)[0].shape,(0,2))
        for seq in [[[float('nan')]],[[1,2]]]:
            with self.assertRaises(ValueError):f(seq,*args)
        with self.assertRaises(ValueError):f([[1]],*args,[0])
        with self.assertRaises(ValueError):f([[1]],[[1]],[[1,2]],[0])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
