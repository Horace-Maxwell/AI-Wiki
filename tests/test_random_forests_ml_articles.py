from pathlib import Path
from fractions import Fraction as F
from itertools import combinations,product
from math import comb
import contextlib,copy,io,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'random-forests.mdx').read_text()


def fence(lang,kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python');N={'__name__':'article'};exec(CODE,N)


def disagree_impurity(ids,y):
    # Ordered sample pairs give Gini; repetitions retain their multiplicity.
    return F(sum(y[a]!=y[b] for a in ids for b in ids),len(ids)**2)


def audit_node(test,node,ids,X,y,n,depth,cap,m,min_leaf,credits):
    test.assertEqual(node.size,len(ids));test.assertEqual(node.impurity,disagree_impurity(ids,y))
    test.assertEqual(node.prediction,int(sum(y[i] for i in ids)>F(len(ids),2)))
    if not node.impurity or depth==cap or len(ids)<2*min_leaf:
        test.assertEqual(node.features,());test.assertIsNone(node.feature);return 0
    test.assertEqual(len(node.features),m);test.assertEqual(tuple(sorted(set(node.features))),node.features)
    # Independently score prefix partitions via pair disagreement; no parent entropy scan.
    candidates=[]
    for j in node.features:
        values=sorted(set(X[i][j] for i in ids))
        for k in range(1,len(values)):
            left=tuple(i for i in ids if X[i][j] in values[:k]);right=tuple(i for i in ids if X[i][j] in values[k:])
            if min(len(left),len(right))<min_leaf:continue
            cost=F(len(left),len(ids))*disagree_impurity(left,y)+F(len(right),len(ids))*disagree_impurity(right,y)
            candidates.append((cost,j,F(values[k-1]+values[k],2),left,right))
    if not candidates or min(candidates)[0]>=node.impurity:
        test.assertIsNone(node.feature);return 1
    cost,j,t,left,right=min(candidates)
    test.assertEqual((node.feature,node.threshold),(j,t));test.assertEqual(node.gain,node.impurity-cost)
    credits[j]+=F(len(ids),n)*(node.impurity-cost)
    return 1+audit_node(test,node.left,left,X,y,n,depth+1,cap,m,min_leaf,credits)+audit_node(test,node.right,right,X,y,n,depth+1,cap,m,min_leaf,credits)


def leaf_predicate_votes(root,query):
    # Accumulate complete path inequalities and match leaves without tree_vote.
    pending=[(root,())];values=[]
    while pending:
        node,rules=pending.pop()
        if node.feature is None:
            if all((query[j]<=t)==left for j,t,left in rules):values.append(node.prediction)
        else:
            pending.append((node.left,rules+((node.feature,node.threshold,True),)))
            pending.append((node.right,rules+((node.feature,node.threshold,False),)))
    assert len(values)==1
    return values[0]


class RandomForestTests(unittest.TestCase):
    def test_independent_node_and_prediction_audit(self):
        X=((0,0,3),(0,1,1),(1,0,4),(1,1,2),(2,0,0),(2,1,5));y=(0,1,1,0,1,1)
        queries=tuple(product((F(-1),F(1,2),F(3,2),F(3)),(0,1),(1,4)))
        audited=0
        for m in (1,2,3):
            for seed in (0,7):
                f=N['fit_forest'](X,y,trees=4,max_features=m,max_depth=3,seed=seed)
                credit=[F()]*3
                for root,bag in zip(f['roots'],f['bags']):
                    self.assertEqual(len(bag),len(X));self.assertTrue(all(0<=i<len(X) for i in bag))
                    audited+=audit_node(self,root,bag,X,y,len(X),0,3,m,1,credit)
                self.assertEqual(f['mdi_raw'],tuple(c/4 for c in credit))
                expected=tuple(tuple(leaf_predicate_votes(t,q) for t in f['roots']) for q in queries)
                self.assertEqual(N['vote_matrix'](f,queries),expected)
                self.assertEqual(N['predict'](f,queries),tuple(int(sum(v)>2) for v in expected))
        self.assertGreater(audited,20)

    def test_main_same_bags_redundancy_and_mdi_telescope(self):
        X=tuple((i%2,i%2,(7*i)%17) for i in range(16));y=tuple(i%2 for i in range(16))
        test=tuple((label,label,noise) for label in (0,1) for noise in (1,4,8,12,16));truth=tuple(r[0] for r in test)
        forests=[N['fit_forest'](X,y,max_features=m) for m in (3,1)]
        self.assertEqual(forests[0]['bags'],forests[1]['bags'])
        self.assertEqual(tuple(t.feature for t in forests[0]['roots']),(0,)*13)
        self.assertEqual(N['Counter'](t.feature for t in forests[1]['roots']),{0:5,1:6,2:2})
        for f in forests:
            self.assertEqual(N['error'](f,test,truth),0)
            total=F()
            for root in f['roots']:
                stack=[root];leaves=F()
                while stack:
                    node=stack.pop()
                    if node.feature is None:leaves+=F(node.size,16)*node.impurity
                    else:stack.extend((node.left,node.right))
                total+=root.impurity-leaves
            self.assertEqual(sum(f['mdi_raw']),total/13)
        self.assertGreater(forests[1]['mdi_raw'][2],0)
        self.assertEqual(N['permutation_change'](forests[0],test,truth),(F(3,5),0,0))
        self.assertEqual(N['permutation_change'](forests[1],test,truth),(0,F(3,5),0))

    def test_sample_subset_probability_and_constant_selected_feature(self):
        for m in range(1,6):
            subsets=tuple(combinations(range(5),m))
            missing=sum(not set(s)&{0,1} for s in subsets)
            expected=F(comb(3,m) if m<=3 else 0,comb(5,m))
            self.assertEqual(F(missing,len(subsets)),expected)
        f=N['fit_forest'](((0,0),(1,0)),(0,1),trees=1,seed=4,max_features=1)
        self.assertEqual(f['bags'],((0,1),));self.assertEqual(f['roots'][0].features,(1,))
        self.assertIsNone(f['roots'][0].feature)
        other=N['fit_forest'](((0,0),(1,0)),(0,1),trees=1,seed=4,max_features=2)
        self.assertEqual(other['roots'][0].feature,0)

    def test_stopping_pure_depth_minimum_and_exact_ties(self):
        X=((0,0),(1,1));y=(0,1)
        for args in ({'max_depth':0},{'min_leaf':3}):
            f=N['fit_forest'](X,y,trees=2,seed=4,**args)
            self.assertEqual(f['mdi_raw'],(0,0));self.assertTrue(all(t.feature is None for t in f['roots']))
        f=N['fit_forest'](X,(1,1),trees=2,max_features=2)
        self.assertTrue(all(t.features==() and t.prediction==1 for t in f['roots']))
        tied=N['fit_forest'](X,y,trees=1,max_features=2,seed=4)
        self.assertEqual((tied['roots'][0].feature,tied['roots'][0].threshold),(0,F(1,2)))
        self.assertEqual(N['predict'](tied,((F(1,2),10),(F(1,2)+F(1,100),-10))),(0,1))

    def test_prefix_votes_are_not_monotonic_error(self):
        X=((0,),(0,),(0,));y=(0,1,1)
        f=N['fit_forest'](X,y,trees=3,max_depth=0,seed=6)
        self.assertEqual(f['bags'],((2,0,1),(1,0,0),(0,2,2)))
        self.assertEqual(N['vote_matrix'](f,((0,),)),((1,0,1),))
        errors=[]
        for B in (1,2,3):
            prefix=N['fit_forest'](X,y,trees=B,max_depth=0,seed=6)
            self.assertEqual(prefix['roots'],f['roots'][:B]);errors.append(N['error'](prefix,((0,),),(1,)))
        self.assertEqual(errors,[0,1,0])

    def test_permutation_validation_and_negative_changes(self):
        X=((0,),(1,));y=(0,1);f=N['fit_forest'](X,y,trees=1,seed=4)
        before=copy.deepcopy(f);old=N['fit_forest']
        def forbid(*args,**kwargs):raise AssertionError('refit during evaluation')
        N['fit_forest']=forbid
        try:
            self.assertEqual(N['permutation_change'](f,X,(1,0),seed=31),(F(-1),))
            self.assertEqual(N['permutation_change'](f,((0,),),(1,),seed=31),(0,))
        finally:N['fit_forest']=old
        self.assertEqual(f,before)

    def test_inputs_preservation_and_invalid_cases(self):
        X=[[0,1],[1,0]];y=[0,1];before=copy.deepcopy((X,y))
        f=N['fit_forest'](X,y,trees=2);self.assertEqual((X,y),before)
        self.assertEqual(f,N['fit_forest'](X,y,trees=2))
        for xx,yy in [([],[]),([[]],[0]),([[0],[0,1]],[0,1]),([[True]],[0]),([[0.]],[0]),([[0]],[True]),([[0]],[2]),([[0]],[]),(None,[0])]:
            with self.assertRaises(ValueError):N['fit_forest'](xx,yy)
        for kw in ({'trees':0},{'trees':True},{'max_features':0},{'max_features':3},{'max_depth':-1},{'max_depth':True},{'min_leaf':0},{'seed':-1},{'seed':1.0}):
            with self.assertRaises(ValueError):N['fit_forest'](X,y,**kw)
        for xx in ([],[[0]],[[0,True]],[[F(1),float('inf')]]):
            with self.assertRaises(ValueError):N['predict'](f,xx)
        with self.assertRaises(ValueError):N['permutation_change'](f,X,y,True)

    def test_bilingual_equations_code_and_stdout(self):
        self.assertEqual(CODE,fence('zh','python'));out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),fence('en','text')+'\n');self.assertEqual(fence('en','text'),fence('zh','text'))
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for s in docs:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',s)),4)


if __name__=='__main__':unittest.main()
