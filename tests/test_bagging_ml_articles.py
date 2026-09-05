from pathlib import Path
from fractions import Fraction as F
from itertools import product, combinations
from math import factorial
import contextlib
import copy
import io
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'bagging.mdx').read_text()


def authored():
    code = re.search(r'```python\n(.*?)\n```', article_text('en'), re.S).group(1)
    namespace = {'__name__': 'article'}
    exec(compile(code, 'bagging-article', 'exec'), namespace)
    return namespace, code


def weighted_oracle(rows, counts):
    # Enumerate ordered bipartitions of distinct x values, not cut positions.
    support = [(F(x), F(y), c) for (x, y), c in zip(rows, counts) if c]
    xs = set(x for x, y, c in support)
    candidates = [(None, support, [])]
    for size in range(1, len(xs)):
        for chosen in combinations(sorted(xs), size):
            a, b = set(chosen), xs - set(chosen)
            if max(a) < min(b):
                candidates.append(((max(a) + min(b)) / 2,
                                   [r for r in support if r[0] in a],
                                   [r for r in support if r[0] in b]))
    def leaf(group):
        total = sum(c for x, y, c in group)
        level = sum((y*c for x, y, c in group), F(0)) / total
        # Pairwise dispersion identity avoids residual squares around the fit.
        error = sum((u[2]*v[2]*(u[1]-v[1])**2
                     for u, v in combinations(group, 2)), F(0)) / total
        return level, error
    scored = []
    for threshold, left, right in candidates:
        a, e = leaf(left)
        b, f = leaf(right) if right else (a, F(0))
        scored.append((e+f, threshold is not None,
                       threshold or F(0), a, b, threshold))
    sse, flag, order, a, b, threshold = min(scored)
    return {'threshold': threshold, 'left': a, 'right': b, 'sse': sse}


def eval_oracle(tree, x):
    # Step-function form, independently of the production conditional.
    a, b, t = tree['left'], tree['right'], tree['threshold']
    return a + (b-a)*int(t is not None and x > t)


def compositions(n, slots):
    if slots == 1:
        yield (n,)
    else:
        for c in range(n+1):
            for tail in compositions(n-c, slots-1):
                yield (c,) + tail


class BaggingArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.api, cls.code = authored()

    def test_stumps_against_weighted_partitions(self):
        datasets = [((0,0),(1,1),(2,4)), ((0,0),(0,3),(2,1)),
                    ((-2,3),(0,-1),(1,4),(3,2))]
        for rows in datasets:
            for counts in compositions(len(rows), len(rows)):
                data = tuple(row for row,c in zip(rows,counts) for _ in range(c))
                self.assertEqual(self.api['fit_stump'](data),
                                 weighted_oracle(rows, counts))

    def test_multinomial_ensemble_and_oob(self):
        for rows in [((0,0),(1,1),(2,4)), ((0,0),(0,1),(0,4)),
                     ((-1,2),(1,0),(3,5),(4,1))]:
            n = len(rows)
            bags = tuple(product(range(n), repeat=n))
            got = self.api['fit_bagging'](rows, bags)
            queries = (F(-3), F(1,2), F(2), F(6))
            sums = [F(0)]*len(queries)
            oob_sums, counts = [F(0)]*n, [0]*n
            by_counts = {}
            for cs in compositions(n,n):
                weight = factorial(n)
                for c in cs:
                    weight //= factorial(c)
                # Sequential exact integer division is safe here: each partial
                # factorial product divides n!, since the counts sum to n.
                tree = weighted_oracle(rows,cs)
                by_counts[cs] = tree
                for j,x in enumerate(queries):
                    sums[j] += weight*eval_oracle(tree,x)
                for i, (x,y) in enumerate(rows):
                    if cs[i] == 0:
                        oob_sums[i] += weight*eval_oracle(tree,F(x))
                        counts[i] += weight
            self.assertEqual(self.api['predict'](got,queries),
                             tuple(v/n**n for v in sums))
            oob = tuple(v/c for v,c in zip(oob_sums,counts))
            self.assertEqual(got['oob'],oob)
            self.assertEqual(got['oob_counts'],tuple(counts))
            self.assertEqual(got['coverage'],F(1))
            self.assertEqual(got['oob_mse'],
                             sum((p-F(row[1]))**2 for p,row in zip(oob,rows))/n)
            self.assertEqual(got['draws'],bags)
            self.assertEqual(got['models'], tuple(by_counts[tuple(b.count(i)
                                for i in range(n))] for b in bags))

    def test_no_oob_and_partial_coverage(self):
        rows = ((0,0),(1,1),(2,4))
        got = self.api['fit_bagging'](rows,((0,1,2),(2,1,0)))
        self.assertEqual((got['oob'],got['coverage'],got['oob_mse']),
                         ((None,None,None),F(0),None))
        single = self.api['fit_bagging'](((3,7),),((0,),))
        self.assertEqual(single['oob_counts'],(0,))
        self.assertIsNone(single['oob_mse'])
        partial = self.api['fit_bagging'](rows,((0,0,1),))
        self.assertEqual((partial['oob_counts'],partial['oob'],
                          partial['coverage'],partial['oob_mse']),
                         ((0,0,1),(None,None,F(1)),F(1,3),F(9)))
        # Identical coordinates are not identical record indices.
        twins = self.api['fit_bagging'](((0,2),(0,9)),((0,0),))
        self.assertEqual(twins['oob'],(None,F(2)))

    def test_multiplicity_and_tie_rules(self):
        a = self.api['fit_stump'](((0,0),(0,0),(0,3)))
        self.assertEqual(a['left'],F(1))
        constant = self.api['fit_stump'](((0,4),(1,4),(2,4)))
        self.assertIsNone(constant['threshold'])
        tied = self.api['fit_stump'](((0,0),(1,1),(2,0)))
        self.assertEqual(tied['threshold'],F(1,2))
        self.assertEqual(self.api['stump_value'](tied,F(1,2)),tied['left'])

    def test_mean_invariance_and_finite_bag_noise(self):
        rows = ((0,0),(0,1),(0,4))
        all_bags = tuple(product(range(3),repeat=3))
        whole = self.api['fit_bagging'](rows,all_bags)
        self.assertEqual(self.api['predict'](whole,(-2,0,3)),(F(5,3),)*3)
        one = self.api['fit_bagging'](rows,((0,0,0),))
        self.assertEqual(self.api['predict'](one,(0,)),(F(0),))
        # Main-data training MSE rises; this is not a fresh-data claim.
        fit = self.api['fit_bagging'](((0,0),(1,1),(2,4)),all_bags)
        error = sum((a-b)**2 for a,b in zip(self.api['predict'](fit,(0,1,2)),(0,1,4)))/3
        self.assertEqual(error,F(290,729))
        self.assertGreater(error,F(1,6))

    def test_order_relabel_and_input_immutability(self):
        rows = [[0,0],[1,1],[2,4]]
        bags = [[0,0,2],[1,1,0],[2,2,1]]
        original = copy.deepcopy((rows,bags))
        result = self.api['fit_bagging'](rows,bags)
        reverse = self.api['fit_bagging'](rows,list(reversed(bags)))
        for key in ('oob','oob_counts','coverage','oob_mse'):
            self.assertEqual(result[key],reverse[key])
        order = (2,0,1)
        moved = self.api['fit_bagging']([rows[i] for i in order],
                    [[order.index(i) for i in b] for b in bags])
        self.assertEqual(self.api['predict'](result,(-1,0,1,2,3)),
                         self.api['predict'](moved,(-1,0,1,2,3)))
        self.assertEqual(moved['oob'],tuple(result['oob'][i] for i in order))
        self.assertEqual((rows,bags),original)
        self.assertEqual(self.api['predict'](result,()),())

    def test_invalid_inputs(self):
        for rows in ([],None,[(0,)],[(True,2)],[(0,1.0)],[(0,2),(1,'x')]):
            with self.assertRaises(ValueError): self.api['fit_stump'](rows)
        rows = ((0,0),(1,1))
        for bags in ([],None,[(0,)],[(0,2)],[(0,True)],[(0,F(1))],
                     [(0,1),(0,-1)],'01'):
            with self.assertRaises(ValueError): self.api['fit_bagging'](rows,bags)
        model = self.api['fit_bagging'](rows,((0,0),))
        for xs in (None,'1',[False],[0,1.0],[0,object()]):
            with self.assertRaises(ValueError): self.api['predict'](model,xs)

    def test_exact_large_fraction_and_coverage_probability(self):
        y = F(10**90+1,7)
        model = self.api['fit_bagging'](((F(1,3),y),),((0,),))
        self.assertEqual(self.api['predict'](model,(F(1,4),)),(y,))
        for n in range(1,5):
            bags = tuple(product(range(n),repeat=n))
            q = F(sum(0 not in b for b in bags),len(bags))
            self.assertEqual(q,F(n-1,n)**n)
            uncovered_pairs = sum(0 in a and 0 in b for a in bags for b in bags)
            self.assertEqual(F(uncovered_pairs,len(bags)**2),(1-q)**2)

    def test_bilingual_code_output_structure(self):
        texts = [article_text(lang) for lang in ('en','zh')]
        self.assertEqual(self.code,re.search(r'```python\n(.*?)\n```',texts[1],re.S).group(1))
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):exec(self.code,{'__name__':'__main__'})
        for text in texts:
            self.assertEqual(stream.getvalue().strip(),
                             re.search(r'```text\n(.*?)\n```',text,re.S).group(1))
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),
                             ['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'\$\$([\s\S]*?)\$\$',texts[0]),
                         re.findall(r'\$\$([\s\S]*?)\$\$',texts[1]))


if __name__ == '__main__':
    unittest.main()
