from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'lstm.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class LSTMTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_constant_gates_and_retention(self):
        n=self.ns();m=n['math'];history,j=n['run']([0,0,0],[0]*4,[0]*4,[0,m.log(3),m.log(3),0])
        for t,state in enumerate(history,1):
            self.assertAlmostEqual(state['c'],1.6*(1-.75**t),places=13)
            self.assertAlmostEqual(state['h'],.5*m.tanh(state['c']),places=13)
            for key,value in [('i',.5),('f',.75),('g',.8),('o',.5)]:self.assertAlmostEqual(state[key],value,places=14)
        self.assertAlmostEqual(j[1][1],27/64,places=14);self.assertAlmostEqual(j[0][1],.5*(1-m.tanh(37/40)**2)*27/64,places=14)
    def test_full_state_jacobians(self):
        n=self.ns();run=n['run'];wi=[.2,-.1,.4,.3];wh=[.5,-.3,.2,.4];b=[0,.1,-.2,.3];e=1e-5
        for xs in [[.3],[.3,-.2,.4]]:
            history,j=run(xs,wi,wh,b,.2,-.4)
            for column in range(2):
                a=[.2,-.4];z=a.copy();a[column]+=e;z[column]-=e
                plus=run(xs,wi,wh,b,*a)[0][-1];minus=run(xs,wi,wh,b,*z)[0][-1]
                for row,key in enumerate(('h','c')):self.assertAlmostEqual((plus[key]-minus[key])/(2*e),j[row][column],places=9)
    def test_contract_and_sigmoid(self):
        n=self.ns();self.assertEqual(n['sigmoid'](1000),1);self.assertEqual(n['sigmoid'](-1000),0)
        for args in [(float('nan'),0,0,[0]*4,[0]*4,[0]*4),(0,0,0,[0]*3,[0]*4,[0]*4)]:
            with self.assertRaises(ValueError):n['cell'](*args)
        with self.assertRaises(ValueError):n['run']([],[0]*4,[0]*4,[0]*4)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
