from pathlib import Path
from fractions import Fraction as F
from itertools import product,combinations
import contextlib,copy,io,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'kernel-trick.mdx').read_text()


def authored():
    code=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
    ns={'__name__':'article'};exec(compile(code,'kernel-trick-article','exec'),ns)
    return ns,code


def feature(x):
    u=(F(1),F(x[0]),F(x[1]))
    return tuple(a*b for a in u for b in u)


def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))


def explicit(training,alpha,queries,center):
    basis=tuple(feature(x) for x in training)
    mu=tuple(sum(p[j] for p in basis)/len(basis) for j in range(9)) if center else (F(0),)*9
    shifted=tuple(tuple(v-m for v,m in zip(p,mu)) for p in basis)
    weight=tuple(sum((a*p[j] for a,p in zip(alpha,shifted)),F(0)) for j in range(9))
    q=tuple(tuple(v-m for v,m in zip(feature(x),mu)) for x in queries)
    return tuple(dot(weight,p) for p in q),tuple(tuple(dot(x,z) for z in shifted) for x in q),weight


class KernelTrickArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.api,cls.code=authored()

    def test_all_pairs_explicit_features(self):
        pts=tuple(product((-1,0,1),repeat=2))+((F(1,3),F(-2,5)),)
        got=self.api['kernel_matrix'](pts,pts)
        expected=tuple(tuple(dot(feature(x),feature(z)) for z in pts) for x in pts)
        self.assertEqual(got,expected)
        for alpha in ((1,)*10,tuple(range(-5,5)),(F(1,7),)*10):
            weight=tuple(sum(F(a)*feature(x)[j] for a,x in zip(alpha,pts)) for j in range(9))
            self.assertEqual(self.api['quadratic_form'](got,alpha),dot(weight,weight))

    def test_expansion_and_centered_feature_reference(self):
        datasets=(((0,0),(1,0),(0,1)),((1,2),(1,2),(-1,0)),((F(1,3),F(2,5)),))
        queries=((0,0),(1,1),(2,-1),(F(3,7),F(4,9)))
        for training in datasets:
            for alpha in ((F(1),)*len(training),tuple(F(i-1) for i in range(len(training)))):
                for center in (False,True):
                    model=self.api['make_expansion'](training,alpha,center)
                    expected,cross,weight=explicit(training,alpha,queries,center)
                    self.assertEqual(self.api['scores'](model,queries),expected)
                    self.assertEqual(self.api['query_kernel'](model,queries),cross)
                    gram=self.api['query_kernel'](model,training)
                    self.assertEqual(self.api['quadratic_form'](gram,alpha),dot(weight,weight))
                    if center:self.assertTrue(all(sum(row)==0 for row in gram))

    def test_invalid_similarity_certificate(self):
        pts=((0,0),(1,0),(2,0))
        k=self.api['kernel_matrix'](pts,pts,self.api['tempting_similarity'])
        self.assertEqual(k,((F(1),F(9,10),F(0)),(F(9,10),F(1),F(9,10)),(F(0),F(9,10),F(1))))
        self.assertTrue(all(0<=v<=1 for row in k for v in row))
        for i,j in combinations(range(3),2):self.assertGreaterEqual(k[i][i]*k[j][j]-k[i][j]**2,0)
        self.assertEqual(self.api['quadratic_form'](k,(1,-2,1)),F(-6,5))
        determinant=(k[0][0]*(k[1][1]*k[2][2]-k[1][2]*k[2][1])
                     -k[0][1]*(k[1][0]*k[2][2]-k[1][2]*k[2][0])
                     +k[0][2]*(k[1][0]*k[2][1]-k[1][1]*k[2][0]))
        self.assertEqual(determinant,F(-31,50))

    def test_kernel_closure_explicit_maps(self):
        pts=((-1,0),(0,1),(2,-1))
        linear=lambda x,z:dot(x,z)
        base=self.api['quadratic']
        summed=lambda x,z:2*linear(x,z)+3*base(x,z)
        multiplied=lambda x,z:linear(x,z)*base(x,z)
        fsum=lambda x:tuple(map(F,x))*2+feature(x)*3
        fproduct=lambda x:tuple(F(a)*b for a in x for b in feature(x))
        for kernel,mapping in ((summed,fsum),(multiplied,fproduct)):
            got=self.api['kernel_matrix'](pts,pts,kernel)
            self.assertEqual(got,tuple(tuple(dot(mapping(x),mapping(z)) for z in pts) for x in pts))
        negative=self.api['kernel_matrix'](((1,0),(-1,0)),((1,0),(-1,0)),linear)
        self.assertEqual(negative[0][1],-1)
        self.assertEqual(self.api['quadratic_form'](negative,(1,1)),0)

    def test_centering_is_independent_of_query_batch(self):
        training=((0,0),(1,0),(0,1));alpha=(1,-2,1)
        model=self.api['make_expansion'](training,alpha,True)
        saved=copy.deepcopy(model);queries=((1,1),(2,0))
        together=self.api['scores'](model,queries)
        separate=tuple(self.api['scores'](model,(x,))[0] for x in queries)
        self.assertEqual(together,separate)
        self.assertEqual(together,(F(-2),F(-15)))
        self.assertNotEqual(together[0],F(0))
        # A single query centered around its own feature mean becomes zero.
        own=feature(queries[0]);wrong=tuple(a-b for a,b in zip(own,own))
        self.assertEqual(dot(wrong,explicit(training,alpha,(),True)[2]),F(0))
        self.assertEqual(model,saved)

    def test_reorder_duplicate_and_empty_basis(self):
        training=[[0,0],[1,0],[0,1]];alpha=[1,-2,1];queries=[[2,1]]
        saved=copy.deepcopy((training,alpha,queries))
        for center in (False,True):
            a=self.api['make_expansion'](training,alpha,center)
            b=self.api['make_expansion'](list(reversed(training)),list(reversed(alpha)),center)
            self.assertEqual(self.api['scores'](a,queries),self.api['scores'](b,queries))
            twice=self.api['make_expansion'](training+training,[F(v,2) for v in alpha]*2,center)
            self.assertEqual(self.api['scores'](a,queries),self.api['scores'](twice,queries))
            self.assertEqual(self.api['scores'](a,()),())
        self.assertEqual((training,alpha,queries),saved)
        empty=self.api['make_expansion']((),())
        self.assertEqual(self.api['scores'](empty,((0,0),(1,1))),(F(0),F(0)))
        self.assertEqual(self.api['kernel_matrix'](((0,0),),()),((),))
        self.assertEqual(self.api['quadratic_form']((),()),F(0))
        with self.assertRaises(ValueError):self.api['make_expansion']((),(),True)

    def test_singular_gram_is_allowed(self):
        pts=((1,2),(1,2))
        k=self.api['kernel_matrix'](pts,pts)
        self.assertEqual(k[0],k[1])
        self.assertEqual(self.api['quadratic_form'](k,(1,-1)),0)
        model=self.api['make_expansion'](pts,(1,-1))
        self.assertEqual(self.api['scores'](model,((0,0),(5,7))),(F(0),F(0)))
        huge=10**80
        k=self.api['kernel_matrix'](((huge,0),),((huge,0),))
        self.assertEqual(k[0][0],F((1+huge*huge)**2))

    def test_invalid_inputs(self):
        for pts in (None,'xy',[(0,)],[(True,2)],[(0,1.0)],[(0,1),(0,'2')]):
            with self.assertRaises(ValueError):self.api['kernel_matrix'](pts,((0,0),))
        for alpha in ((),(True,),[0.5],['1']):
            with self.assertRaises(ValueError):self.api['make_expansion'](((0,0),),alpha)
        with self.assertRaises(ValueError):self.api['make_expansion'](((0,0),),(1,),1)
        for matrix,alpha in ((None,()),(((1,2),),(1,)),(((1,2),(3,1)),(1,1)),(((True,),),(1,)),(((1,),),(True,))):
            with self.assertRaises(ValueError):self.api['quadratic_form'](matrix,alpha)
        for kernel in (None,lambda x,z:0.5):
            with self.assertRaises(ValueError):self.api['kernel_matrix'](((0,0),),((0,0),),kernel)
        model=self.api['make_expansion'](((0,0),),(1,))
        with self.assertRaises(ValueError):self.api['scores'](model,[(0,0),(False,1)])

    def test_bilingual_code_and_stdout(self):
        texts=[article_text(lang) for lang in ('en','zh')]
        self.assertEqual(self.code,re.search(r'```python\n(.*?)\n```',texts[1],re.S).group(1))
        output=io.StringIO()
        with contextlib.redirect_stdout(output):exec(self.code,{'__name__':'__main__'})
        for text in texts:
            self.assertEqual(output.getvalue().strip(),re.search(r'```text\n(.*?)\n```',text,re.S).group(1))
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),
                             ['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'\$\$([\s\S]*?)\$\$',texts[0]),re.findall(r'\$\$([\s\S]*?)\$\$',texts[1]))


if __name__=='__main__':unittest.main()
