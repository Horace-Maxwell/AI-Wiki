from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'bptt.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class BPTTTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_literal_and_forward_sensitivities(self):
        n=self.ns();F=n['F'];f=n['bptt'];x=[1,2,-1];y=[0,1,0];w=F(1,2);r=f(x,y,w,1,0)
        self.assertEqual(r['states'],[1,F(5,2),F(1,4)]);self.assertEqual(r['loss'],F(53,96));self.assertEqual([r[k] for k in ('w','u','b','h0')],[F(3,4),F(77,48),F(59,48),F(29,96)])
        h=F(0);sw=su=sb=F(0);totals=[F(0)]*3
        for value,target in zip(x,y):
            sw,su,sb=h+w*sw,value+w*su,1+w*sb;h=w*h+value
            totals=[v+(h-target)*s/3 for v,s in zip(totals,(sw,su,sb))]
        self.assertEqual(totals,[r[k] for k in ('w','u','b')])
        updated=[v-F(1,10)*r[k] for v,k in zip((w,F(1),F(0)),('w','u','b'))];self.assertLess(f(x,y,*updated)['loss'],r['loss'])
    def test_finite_differences_and_detached_surrogate(self):
        n=self.ns();F=n['F'];f=n['bptt'];params=[F(1,2),F(1),F(0)];x=[1,2,-1];y=[0,1,0];e=F(1,100000)
        full=f(x,y,*params);cut=f(x,y,*params,cuts=(1,));self.assertEqual(cut['states'],full['states']);self.assertEqual(cut['loss'],full['loss']);self.assertEqual((cut['u'],cut['b']),(F(4,3),F(23,24)))
        def frozen(p):
            w,u,b=p;h=F(0);loss=F(0)
            for t,(value,target) in enumerate(zip(x,y),1):
                h=w*h+u*value+b;loss+=(h-target)**2/6
                if t==1:h=F(1)
            return loss
        for j,k in enumerate(('w','u','b')):
            a=params.copy();b=params.copy();a[j]+=e;b[j]-=e
            self.assertLess(abs(float((f(x,y,*a)['loss']-f(x,y,*b)['loss'])/(2*e)-full[k])),1e-8)
            self.assertLess(abs(float((frozen(a)-frozen(b))/(2*e)-cut[k])),1e-8)
    def test_contract(self):
        f=self.ns()['bptt']
        for args in [([],[],1,1,0),([1],[1,2],1,1,0),([float('nan')],[0],1,1,0)]:
            with self.assertRaises(ValueError):f(*args)
        for cuts in [(0,),(2,),(1,1),(True,)]:
            with self.assertRaises(ValueError):f([1,2],[0,0],1,1,0,cuts=cuts)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
