from pathlib import Path
from fractions import Fraction as F
import contextlib,copy,io,itertools,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'nearest-centroid.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'tested'};exec(CODE,N)


def affine_reference(X,y,Q,scales):
    # Expand squared distances into affine scores from raw group sums.
    labels=tuple(dict.fromkeys(y));scores=[]
    for k in labels:
        rows=[x for x,label in zip(X,y) if label==k];n=len(rows)
        sums=[sum(F(x[j]) for x in rows) for j in range(len(scales))]
        w=[2*v/(n*s*s) for v,s in zip(sums,scales)]
        b=-sum(v*v/(n*n*s*s) for v,s in zip(sums,scales))
        scores.append((w,b))
    return tuple(labels[max(range(len(labels)),key=lambda k:sum(a*b for a,b in zip(scores[k][0],q))+scores[k][1])] for q in Q)


class NearestCentroidChecks(unittest.TestCase):
    def test_affine_reference_and_centroid_minimum(self):
        total=0
        Q=tuple(itertools.product((-3,0,2,7),repeat=2))
        for middle in itertools.product((-2,1,4),repeat=2):
            X=((-2,2),middle,(5,-1),(7,1),(0,-4));y=('A','A','B','B','C')
            for scales in ((F(1),F(1)),(F(10),F(1)),(F(1,3),F(2))):
                model=N['fit'](X,y,scales)
                self.assertEqual(N['predict'](model,Q),affine_reference(X,y,Q,scales));total+=len(Q)
                for label,center in zip(*model[:2]):
                    rows=[r for r,k in zip(X,y) if k==label]
                    base=sum(((F(x)-c)/s)**2 for row in rows for x,c,s in zip(row,center,scales))
                    for candidate in ((F(0),F(0)),(F(2,3),F(-5))):
                        value=sum(((F(x)-c)/s)**2 for row in rows for x,c,s in zip(row,candidate,scales))
                        gap=len(rows)*sum(((a-b)/s)**2 for a,b,s in zip(center,candidate,scales))
                        self.assertEqual(value-base,gap)
        self.assertEqual(total,432)

    def test_exact_ties_and_class_replication(self):
        X=((-2,2),(2,2),(5,-1),(7,1));y=('A','A','B','B');Q=((3,1),(3,0),(2,0))
        model=N['fit'](X,y);self.assertEqual(N['predict'](model,Q),('A','B','A'))
        doubled=N['fit'](X[:2]*10+X[2:],y[:2]*10+y[2:]);self.assertEqual(model,doubled)
        reversed_model=N['fit'](X[::-1],y[::-1]);self.assertEqual(N['predict'](reversed_model,Q),('B','B','A'))
        self.assertEqual(N['predict'](N['fit'](((5,),),('solo',)),((100,),)),('solo',))

    def test_transforms_and_exact_arithmetic(self):
        X=((-2,2),(2,2),(5,-1),(7,1));y=('A','A','B','B');Q=((2,0),(3,1),(5,1))
        base=N['predict'](N['fit'](X,y),Q)
        transforms=[(lambda p:(p[0]+10**100,p[1]-9),(1,1)),(lambda p:(100*p[0],p[1]),(100,1)),(lambda p:(-p[1],p[0]),(1,1))]
        for transform,scales in transforms:
            self.assertEqual(N['predict'](N['fit'](tuple(map(transform,X)),y,scales),tuple(map(transform,Q))),base)
        self.assertEqual(N['predict'](N['fit'](X,y,(10,1)),((2,0),)),('B',))
        epsilon=F(1,10**100)
        model=N['fit'](((0,),(epsilon,)),('zero','tiny'))
        self.assertEqual(N['predict'](model,((epsilon/2,),(epsilon*3/4,))),('zero','tiny'))

    def test_failures_inputs_and_no_mutation(self):
        X=[[-2],[2],[-1],[1]];y=['outer','outer','inner','inner'];before=copy.deepcopy((X,y))
        model=N['fit'](X,y);self.assertEqual(N['predict'](model,X),('outer',)*4);self.assertEqual((X,y),before)
        snapshot=copy.deepcopy(model);N['predict'](model,[[9]]);self.assertEqual(model,snapshot)
        self.assertEqual(N['predict'](model,()),())
        for args in [((),()),(((1,),),()),(((),),('A',)),(((1,),(1,2)),('A','B')),(((True,),),('A',)),(((1.,),),('A',)),(((1,),),('',)),(((1,),),(1,))]:
            with self.assertRaises(ValueError):N['fit'](*args)
        for scales in ((0,),(-1,),(True,),(1.,),(),None):
            if scales is None:continue
            with self.assertRaises(ValueError):N['fit'](((1,),),('A',),scales)
        for rows in (None,[[True]],[[1.]],[[1,2]],'x'):
            with self.assertRaises(ValueError):N['predict'](model,rows)

    def test_complete_bilingual_example(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        texts=[article_text(l) for l in ('en','zh')]
        for t in texts:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',t,re.S)[1],CODE)
            self.assertEqual(re.search(r'```text\n(.*?)\n```',t,re.S)[1]+'\n',out.getvalue())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',t),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(t.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',texts[0],re.S),re.findall(r'\$\$(.*?)\$\$',texts[1],re.S))

if __name__=='__main__':unittest.main()
