from pathlib import Path
from fractions import Fraction as F
from itertools import combinations, product
import contextlib, copy, io, random, re, unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'cart.mdx').read_text()


def fence(lang, kind):
    return re.findall(r'```' + kind + r'\n(.*?)\n```', article_text(lang), re.S)[0]


CODE = fence('en', 'python')
N = {'__name__': 'article'}
exec(CODE, N)


def subtrees(tree):
    # Enumerate all rooted prunings, with no effective-alpha calculation.
    yield tree._replace(threshold=None, left=None, right=None)
    if tree.threshold is not None:
        for left in subtrees(tree.left):
            for right in subtrees(tree.right):
                yield tree._replace(left=left, right=right)


def leaf_regions(tree, points):
    if tree.threshold is None:
        return ((points, tree.mean),)
    left = tuple(p for p in points if p[0] <= tree.threshold)
    right = tuple(p for p in points if p[0] > tree.threshold)
    return leaf_regions(tree.left, left) + leaf_regions(tree.right, right)


def actual_cost(tree, data):
    regions = leaf_regions(tree, data)
    risk = sum((sum(((y-mean)**2 for x,y in points), F())
                for points,mean in regions), F()) / len(data)
    return risk, len(regions)


def audit_path(case, data, min_leaf=1):
    tree = N['grow'](data, min_leaf)
    path = N['pruning_path'](tree)
    variants = tuple(subtrees(tree))
    costs = tuple(actual_cost(candidate, data) for candidate in variants)
    intersections = {F()}
    for (r,k),(s,j) in combinations(costs, 2):
        if k != j and (a := (s-r)/(k-j)) >= 0:
            intersections.add(a)
    ordered = sorted(intersections)
    alphas = ordered + [(a+b)/2 for a,b in zip(ordered,ordered[1:])] + [ordered[-1]+1]
    for alpha in alphas:
        chosen = N['at_alpha'](path, alpha)
        got = actual_cost(chosen, data)
        optimum = min(r+alpha*k for r,k in costs)
        smallest = min(k for r,k in costs if r+alpha*k == optimum)
        case.assertEqual((got[0]+alpha*got[1],got[1]), (optimum,smallest))
    case.assertEqual(tuple(a for a,t in path), tuple(sorted(set(a for a,t in path))))
    case.assertEqual(actual_cost(path[-1][1],data)[1],1)
    for alpha,candidate in path:
        case.assertEqual(N['statistics'](candidate),actual_cost(candidate,data))
    return len(variants), len(alphas)


class CartTests(unittest.TestCase):
    def test_all_subtree_objectives_at_every_line_intersection(self):
        rng = random.Random(193)
        models = [tuple(enumerate(ys)) for ys in ((0,), (1,1,1), (0,1,0),
                  (0,2,4,6), (0,0,1,3,0), (1,2,1,2,8,9,8,9))]
        models += [tuple((i//2, rng.randrange(-3,5)) for i in range(6)) for _ in range(8)]
        models += [tuple((i, rng.randrange(-3,5)) for i in range(5)) for _ in range(12)]
        for data in models:
            for min_leaf in (1,2):
                audit_path(self,data,min_leaf)

    def test_main_tied_sibling_and_ancestor_cutoffs(self):
        data = tuple(zip(range(8),(1,2,1,2,8,9,8,9)))
        tree = N['grow'](data); before = copy.deepcopy(tree)
        path = N['pruning_path'](tree)
        self.assertEqual(tree.threshold,F(7,2))
        self.assertEqual(tuple((a,*N['statistics'](t)) for a,t in path),
                         ((F(),F(),8),(F(1,24),F(1,4),2),(F(49,4),F(25,2),1)))
        self.assertEqual(N['statistics'](N['at_alpha'](path,F(1,24)-F(1,1000)))[1],8)
        self.assertEqual(N['statistics'](N['at_alpha'](path,F(1,24)))[1],2)
        self.assertEqual(N['statistics'](N['at_alpha'](path,F(49,4)))[1],1)
        self.assertEqual(tree,before)

    def test_split_gains_and_training_denominator(self):
        data = ((0,0),(1,0),(2,1),(3,3),(4,0))
        tree = N['grow'](data)
        # Independent raw second moments for every cut, including nonwinning cuts.
        def sse(ys):
            return sum(y*y for y in ys) - F(sum(ys)**2,len(ys))
        scores = tuple((sse([y for x,y in data[:k]])+sse([y for x,y in data[k:]]),k)
                       for k in range(1,len(data)))
        self.assertEqual(tree.threshold,F(2*min(scores)[1]-1,2))
        for points,mean in leaf_regions(tree,data):
            self.assertEqual(mean,F(sum(y for x,y in points),len(points)))
        # Duplicated feature coordinates cannot be separated; their residual stays nonzero.
        fixed=N['grow'](((0,0),(0,2),(1,5)))
        self.assertEqual(N['statistics'](fixed),(F(2,3),2))

    def test_greedy_partition_is_not_global_fixed_size_optimum(self):
        ys=(0,0,1,3,0);data=tuple(enumerate(ys));tree=N['grow'](data)
        risks=[actual_cost(t,data)[0] for t in subtrees(tree) if actual_cost(t,data)[1]==3]
        self.assertEqual(min(risks),F(2,5))
        partitions=[]
        for cuts in combinations(range(1,5),2):
            risk=F()
            for lo,hi in zip((0,)+cuts,cuts+(5,)):
                vals=ys[lo:hi];mean=F(sum(vals),len(vals))
                risk+=sum((F(y)-mean)**2 for y in vals)/5
            partitions.append((risk,cuts))
        self.assertEqual(min(partitions),(F(2,15),(3,4)))

    def test_validation_selects_without_changing_path_or_means(self):
        data=tuple(zip(range(8),(1,2,1,2,8,9,8,9)))
        path=N['pruning_path'](N['grow'](data));before=copy.deepcopy(path)
        clean=tuple((i,F(3,2) if i<4 else F(17,2)) for i in range(8))
        got=N['select'](path,clean)
        self.assertEqual(got['validation_mse'],(F(1,4),F(),F(49,4)))
        self.assertEqual(got['index'],1)
        self.assertEqual(N['select'](path,data)['index'],0)
        self.assertEqual(path,before)
        # At x=0, y=13/4 is equidistant from the two-leaf prediction 3/2 and root 5.
        tied=N['select'](path,((0,F(13,4)),))
        self.assertEqual(tied['validation_mse'][1],tied['validation_mse'][2])
        self.assertEqual(tied['index'],2)

    def test_classification_losses_and_gain_are_distinct(self):
        p=(F(3,4),F(1,4))
        gini=1-sum(q*q for q in p)
        squared=F()
        for label,probability in enumerate(p):
            squared+=probability*sum((F(k==label)-p[k])**2 for k in range(2))
        self.assertEqual(gini,F(3,8));self.assertEqual(squared,gini)
        self.assertEqual(1-max(p),F(1,4))
        self.assertNotEqual(gini,1-max(p))

    def test_boundaries_scaling_order_and_input_preservation(self):
        data=[(0,1),(1,3),(2,2),(3,6)]
        before=copy.deepcopy(data);tree=N['grow'](data)
        self.assertEqual(N['grow'](list(reversed(data))),tree)
        self.assertEqual(data,before)
        self.assertEqual(N['statistics'](N['grow'](data,9))[1],1)
        singleton=N['pruning_path'](N['grow'](((1,7),)))
        self.assertEqual(len(singleton),1)
        self.assertEqual(N['predict'](singleton[0][1],-100),7)
        shifted=N['pruning_path'](N['grow']([(x,3*y+7) for x,y in data]))
        original=N['pruning_path'](tree)
        self.assertEqual(tuple(a for a,t in shifted),tuple(9*a for a,t in original))
        for (a,t),(b,u) in zip(original,shifted):
            for x in (F(1,2),F(1,2)-F(1,100),-1,10):
                self.assertEqual(N['predict'](u,x),3*N['predict'](t,x)+7)

    def test_invalid_inputs(self):
        for bad in ([],(),None,[(0,)],[(0,1,2)],[(True,1)],[(0,False)],[(0,1.5)],[(float('inf'),1)]):
            with self.assertRaises(ValueError):N['grow'](bad)
        for bad in (0,-1,True,F(1),1.0):
            with self.assertRaises(ValueError):N['grow'](((0,0),),bad)
        path=N['pruning_path'](N['grow'](((0,1),)))
        for bad in (-1,True,1.0):
            with self.assertRaises(ValueError):N['at_alpha'](path,bad)
        with self.assertRaises(ValueError):N['select'](path,[])
        with self.assertRaises(ValueError):N['predict'](path[0][1],float('nan'))

    def test_bilingual_code_output_and_structure(self):
        self.assertEqual(CODE,fence('zh','python'))
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf):exec(CODE,{'__name__':'__main__'})
        for lang in ('en','zh'):
            self.assertEqual(buf.getvalue().rstrip(),fence(lang,'text'))
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',article_text(lang)),
                ['intuition','theory','implementation','limitations','exercises','research'])
        displays=lambda lang:re.findall(r'^\$\$(.*?)\$\$$',article_text(lang),re.M)
        self.assertEqual(displays('en'),displays('zh'))


if __name__=='__main__':unittest.main()
