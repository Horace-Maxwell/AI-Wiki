from pathlib import Path
import contextlib
import copy
from fractions import Fraction as F
import io
from itertools import combinations, product
import random
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'lightgbm.mdx').read_text()


CODE = re.findall(r'```python\n(.*?)```', article_text('en'), re.S)[0]
NS = {'__name__': 'article'}
exec(compile(CODE, 'lightgbm article', 'exec'), NS)


def raw_error(ids, y):
    # Pairwise dispersion: no histogram moments or split-gain expression.
    return sum(((y[i]-y[j])**2 for i, j in combinations(ids, 2)), F(0))/len(ids)


def direct_tree(x, y, cuts, cap, minimum=1, depth_limit=None, policy='leaf'):
    active = {0: (tuple(range(len(x))), 0)}
    next_id, events = 1, []
    while len(active) < cap:
        choices = []
        for node, (ids, depth) in active.items():
            if depth_limit is not None and depth >= depth_limit:
                continue
            candidates = []
            for k, c in enumerate(cuts):
                a = tuple(i for i in ids if x[i] <= c)
                b = tuple(i for i in ids if x[i] > c)
                if min(len(a), len(b)) >= minimum:
                    improvement = raw_error(ids, y)-raw_error(a, y)-raw_error(b, y)
                    if improvement > 0:
                        candidates.append((-improvement, k, a, b))
            if candidates:
                loss, k, a, b = min(candidates)
                rank = (loss, node) if policy == 'leaf' else (depth, node)
                choices.append((rank, node, depth, k, -loss, a, b))
        if not choices:
            break
        _, node, depth, k, gain, a, b = min(choices)
        del active[node]
        active[next_id] = a, depth+1
        active[next_id+1] = b, depth+1
        next_id += 2
        events.append((node, depth, k, gain, min(len(a), len(b))))
    predicted = [F(0)]*len(x)
    for ids, _ in active.values():
        mean = sum((F(y[i]) for i in ids), F(0))/len(ids)
        for i in ids:
            predicted[i] = mean
    return tuple(events), tuple(predicted), sum((raw_error(ids, y) for ids, _ in active.values()), F(0))


class LightGBMTests(unittest.TestCase):
    def test_raw_partition_reference(self):
        rng = random.Random(505)
        datasets = [(list(range(8)), [0, 1, 0, 1, 5, 5, 9, 9]),
                    ([0, 0, 1, 3], [0, 2, 1, 5]),
                    ([1], [7])]
        datasets += [(sorted(rng.randrange(4) for _ in range(6)),
                      [rng.randrange(-2, 4) for _ in range(6)]) for _ in range(3)]
        for x, y in datasets:
            cuts = [F(-1, 2), F(1, 2), F(3, 2), F(5, 2), F(7, 2), F(11, 2), F(15, 2)]
            for policy, cap in product(('leaf', 'breadth'), (1, 3, 4)):
                model = NS['fit'](x, y, cuts, max_leaves=cap, policy=policy)
                ref = direct_tree(x, y, cuts, cap, policy=policy)
                self.assertEqual((model['events'], model['predictions'], model['sse']), ref)
                self.assertEqual(model['histogram_row_updates'], len(x)+sum(e[4] for e in ref[0]))
                self.assertEqual(NS['predict'](model, x), model['predictions'])

    def test_histogram_subtraction_and_equal_boundary(self):
        y, bins = [1, -2, 3, 4, 0], [0, 2, 1, 2, 0]
        parent = NS['histogram'](range(5), bins, y, 4)
        for left in ((0,), (0, 2), (1, 3, 4)):
            a = NS['histogram'](left, bins, y, 4)
            remaining = [i for i in range(5) if i not in left]
            expected = tuple((sum(bins[i] == b for i in remaining),
                              sum(y[i] for i in remaining if bins[i] == b),
                              sum(y[i]**2 for i in remaining if bins[i] == b)) for b in range(4))
            self.assertEqual(NS['difference'](parent, a), expected)
        model = NS['fit']([0, 1, 2], [0, 0, 6], [1], max_leaves=2)
        self.assertEqual(NS['predict'](model, [1, F(3, 2)]), (0, 6))
        coarse = NS['fit']([0, 1, 2, 3], [0, 0, 4, 4], [F(5, 2)], max_leaves=2)
        self.assertEqual(coarse['sse'], F(32, 3))

    def test_leaf_budget_depth_and_global_example(self):
        x, y = list(range(8)), [0, 1, 0, 1, 5, 5, 9, 9]
        cuts = [F(2*i+1, 2) for i in range(7)]
        leaf = NS['fit'](x, y, cuts)
        breadth = NS['fit'](x, y, cuts, policy='breadth')
        self.assertEqual(leaf['sse'], 1)
        self.assertEqual(breadth['sse'], F(50, 3))
        # All three-interval partitions prove only this example's optimum.
        global_three = min(sum(raw_error(tuple(range(a, b)), y) for a, b in zip((0,)+cut, cut+(8,)))
                           for cut in combinations(range(1, 8), 2))
        self.assertEqual(global_three, leaf['sse'])
        for minimum, depth in ((2, None), (1, 0), (1, 1), (3, 3)):
            model = NS['fit'](x, y, cuts, max_leaves=6, min_leaf=minimum, max_depth=depth)
            ref = direct_tree(x, y, cuts, 6, minimum, depth)
            self.assertEqual((model['events'], model['predictions'], model['sse']), ref)

    def test_goss_finite_population_moments(self):
        for g in ([6, 2, -1, 1], [3, -3, 1], [0, 0, 0], [F(1, 2), -2, 4, -1]):
            for keep in (0, 1):
                ordered = sorted(range(len(g)), key=lambda i: (-abs(g[i]), i))
                low = [F(g[i]) for i in ordered[keep:]]
                R = len(low)
                mean = sum(low, F(0))/R
                population_variance = sum(((a-mean)**2 for a in low), F(0))/R
                for take in range(1, R+1):
                    result = NS['goss_moments'](g, keep, take)
                    # Without-replacement sample-mean covariance, no subset enumeration.
                    variance = F(0) if R == 1 else F(R*R*(R-take), take*(R-1))*population_variance
                    total = sum(g, F(0))
                    self.assertEqual(result['mean_sum'], total)
                    self.assertEqual(result['mean_squared_sum'], total*total+variance)
                    self.assertEqual(result['weight'], F(R, take))
        self.assertEqual(NS['goss_moments']([6, 2, -1, 1], 1, 1)['mean_squared_sum'], 78)

    def test_exclusive_recovery_and_conflict(self):
        caps = (2, 3, 1)
        rows = [r for r in product(*(range(c+1) for c in caps)) if sum(v != 0 for v in r) <= 1]
        packed, offsets = NS['pack_exclusive'](rows, caps)
        decoded = [tuple(z-offset if offset < z <= offset+cap else 0
                         for offset, cap in zip(offsets, caps)) for z in packed]
        self.assertEqual(decoded, rows)
        self.assertEqual(len(set(packed)), len(rows))
        # Recover each original feature-bin histogram by predicates on packed codes.
        weights = list(range(1, len(rows)+1))
        for j, cap in enumerate(caps):
            for value in range(cap+1):
                original = sum(w for w, row in zip(weights, rows) if row[j] == value)
                recovered = sum(w for w, z in zip(weights, packed)
                                if (z == offsets[j]+value if value else not offsets[j] < z <= offsets[j]+cap))
                self.assertEqual(original, recovered)
        self.assertEqual(NS['pack_exclusive']([], caps)[0], ())
        with self.assertRaises(ValueError):
            NS['pack_exclusive']([(1, 1)], [2, 2])
        self.assertEqual(1+3, NS['pack_exclusive']([(0, 2)], [2, 2])[0][0])

    def test_constants_invalid_inputs_and_preservation(self):
        args = [[0, 1], [2, 2], []]
        before = copy.deepcopy(args)
        m = NS['fit'](*args)
        self.assertEqual(m['events'], ())
        self.assertEqual(NS['predict'](m, []), ())
        self.assertEqual(args, before)
        for kw in ({'max_leaves': 0}, {'max_leaves': True}, {'min_leaf': 0}, {'max_depth': -1},
                   {'max_depth': False}, {'policy': 'other'}):
            with self.assertRaises(ValueError): NS['fit']([0], [1], [], **kw)
        for x, y, c in (([], [], []), ([0], [], []), ([0.0], [1], []), ([0], [True], []),
                        ([0], [1], [2, 2]), ([0], [1], [2, 1])):
            with self.assertRaises(ValueError): NS['fit'](x, y, c)
        for g, k, r in (([], 0, 1), ([1], 1, 1), ([1], 0, 0), ([1], False, 1), ([1], 0, 2)):
            with self.assertRaises(ValueError): NS['goss_moments'](g, k, r)
        for rows, caps in (([], []), ([(1,)], [0]), ([(3,)], [2]), ([(True,)], [1]), ([(1, 0)], [1])):
            with self.assertRaises(ValueError): NS['pack_exclusive'](rows, caps)

    def test_complete_bilingual_example(self):
        self.assertEqual(CODE, re.findall(r'```python\n(.*?)```', article_text('zh'), re.S)[0])
        output = io.StringIO()
        with contextlib.redirect_stdout(output): exec(compile(CODE, 'article main', 'exec'), {'__name__': '__main__'})
        for lang in ('en', 'zh'):
            text = article_text(lang)
            self.assertEqual(output.getvalue().strip(), re.findall(r'```text\n(.*?)```', text, re.S)[0].strip())
            self.assertEqual(re.findall(r'<h2 id="(.*?)">', text), ['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>', text)), 4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$', article_text('en'), re.S), re.findall(r'\$\$(.*?)\$\$', article_text('zh'), re.S))


if __name__ == '__main__':
    unittest.main()
