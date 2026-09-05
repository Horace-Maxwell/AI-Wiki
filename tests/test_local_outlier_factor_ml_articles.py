from pathlib import Path
from fractions import Fraction as F
import contextlib, io, re, unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'local-outlier-factor.mdx').read_text()


def code():
    return re.search(r'```python\n(.*?)\n```', article_text('en'), re.S).group(1)


def api():
    ns = {'__name__': 'article_test'}
    exec(code(), ns)
    return ns['fit_lof']


def interval_integral_reference(xs, k):
    # Grow symmetric intervals until they contain k other record identities.
    # Obtain mean reach by integrating the survival count of distances/radii,
    # rather than summing pairwise maxima as the implementation does.
    xs = tuple(map(F, xs)); n = len(xs); radii, ns = [], []
    for i, x in enumerate(xs):
        for r in sorted({abs(y-x) for j,y in enumerate(xs) if j != i}):
            inside = tuple(j for j,y in enumerate(xs) if j != i and x-r <= y <= x+r)
            if len(inside) >= k:
                radii.append(r); ns.append(inside); break
    means = []
    for i, neighbors in enumerate(ns):
        cuts = sorted({F(0)} | {abs(xs[j]-xs[i]) for j in neighbors}
                      | {radii[j] for j in neighbors})
        area = F(0)
        for lo, hi in zip(cuts, cuts[1:]):
            t = (lo+hi)/2
            count = sum(abs(xs[j]-xs[i]) > t or radii[j] > t for j in neighbors)
            area += (hi-lo)*count
        means.append(area / len(neighbors))
    # Each directed edge transports 1/|N_i| of its target's density to i.
    densities = tuple(1/m if m else None for m in means)
    incoming = [F(0)]*n; missing = [False]*n
    for j in range(n):
        for i in range(n):
            if j in ns[i]:
                if densities[j] is None: missing[i] = True
                else: incoming[i] += densities[j] / len(ns[i])
    scores = tuple(None if densities[i] is None or missing[i]
                   else incoming[i]*means[i] for i in range(n))
    statuses = tuple('zero-own-reach' if not means[i] else
                     'zero-neighbor-reach' if missing[i] else 'finite' for i in range(n))
    return tuple(radii), tuple(ns), tuple(means), densities, scores, statuses


class LocalOutlierArticles(unittest.TestCase):
    def setUp(self): self.fit = api()

    def test_interval_survival_integral_reference(self):
        cases = [(0,1,2,20,22,24,60), (0,1,-1,4), (0,0,5), (2,2,2),
                 (0,1), (F(-1,3),F(1,2),F(7,4),3), (0,1,2,8), (0,1,2,8,9)]
        for xs in cases:
            for k in sorted({1,min(2,len(xs)-1),len(xs)-1}):
                r = self.fit(xs,k); want = interval_integral_reference(xs,k)
                self.assertEqual(tuple(r[f] for f in
                    ('radius','neighbors','mean_reach','density','lof','status')), want)
                for i,row in enumerate(r['reach']):
                    self.assertEqual(sum(row,F(0)), r['mean_reach'][i]*len(row))
                    self.assertGreaterEqual(len(row),k)
                    self.assertNotIn(i,r['neighbors'][i])

    def test_executed_local_density_example(self):
        r = self.fit((0,1,2,20,22,24,60),2)
        self.assertEqual(r['lof'], (F(7,8),F(4,3),F(7,8),F(7,8),F(4,3),F(7,8),F(259,24)))
        self.assertEqual(r['density'],tuple(map(F,('2/3','1/2','2/3','1/3','1/4','1/3','1/37'))))
        self.assertEqual(r['reach'][-1],(38,36))
        for i,row in enumerate(r['neighbors']):
            ratios = [r['density'][j]/r['density'][i] for j in row]
            self.assertLessEqual(min(ratios),r['lof'][i]);self.assertLessEqual(r['lof'][i],max(ratios))

    def test_ties_and_direction(self):
        r = self.fit((0,1,-1,4),1)
        self.assertEqual(r['neighbors'][0],(1,2))
        r = self.fit((0,1,2),2)
        self.assertEqual(r['radius'],(2,1,2))
        self.assertEqual(r['reach'][0][0],1)
        self.assertEqual(r['reach'][1][0],2)
        self.assertEqual(r['lof'],(F(7,8),F(4,3),F(7,8)))

    def test_zero_reach_and_two_records(self):
        r = self.fit((0,0,5),1)
        self.assertEqual(r['lof'],(None,None,None))
        self.assertEqual(r['density'],(None,None,F(1,5)))
        self.assertEqual(r['status'],('zero-own-reach','zero-own-reach','zero-neighbor-reach'))
        self.assertTrue(all(s=='finite' for s in self.fit((0,0,5),2)['status']))
        self.assertEqual(self.fit((2,2,2),2)['lof'],(None,None,None))
        self.assertEqual(self.fit((0,7),1)['lof'],(F(1),F(1)))

    def test_scale_translation_permutation(self):
        xs = (0,1,2,20,22,24,60); r = self.fit(xs,2)
        for a,b in [(F(-3,7),F(8,3)),(100,1000)]:
            q = self.fit(tuple(a*x+b for x in xs),2)
            self.assertEqual(q['lof'],r['lof']);self.assertEqual(q['neighbors'],r['neighbors'])
            self.assertEqual(q['density'],tuple(d/abs(a) for d in r['density']))
        perm = (6,2,0,5,1,4,3)
        q = self.fit(tuple(xs[i] for i in perm),2)
        self.assertEqual(q['lof'],tuple(r['lof'][i] for i in perm))
        for i,p in enumerate(perm):self.assertEqual({perm[j] for j in q['neighbors'][i]},set(r['neighbors'][p]))

    def test_refit_changes_existing_score_and_input_is_preserved(self):
        xs = [0,1,2,8];r=self.fit(xs,2)
        self.assertEqual(xs,[0,1,2,8]);self.assertEqual(r['lof'][3],F(91,24))
        q=self.fit(xs+[9],2)
        self.assertEqual(q['lof'][3],F(8,3));self.assertEqual(r['lof'][3],F(91,24))
        xs[0]=100
        self.assertEqual(r['values'],(0,1,2,8))

    def test_invalid_inputs(self):
        for xs in [None,(),[0],'01',{0,1},[0,True],[0,1.0],[0,'1'],[0,float('nan')]]:
            with self.assertRaises(ValueError):self.fit(xs,1)
        for k in [0,-1,3,True,F(1),1.0,None]:
            with self.assertRaises(ValueError):self.fit((0,1,2),k)

    def test_bilingual_program_stdout_and_structure(self):
        en,zh=article_text('en'),article_text('zh')
        self.assertEqual(code(),re.search(r'```python\n(.*?)\n```',zh,re.S).group(1))
        output=io.StringIO()
        with contextlib.redirect_stdout(output):exec(code(),{'__name__':'__main__'})
        for text in (en,zh):
            self.assertEqual(output.getvalue().rstrip(),re.search(r'```text\n(.*?)\n```',text,re.S).group(1))
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$\n(.*?)\n\$\$',en,re.S),re.findall(r'\$\$\n(.*?)\n\$\$',zh,re.S))


if __name__ == '__main__': unittest.main()
