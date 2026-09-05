import contextlib
import copy
from fractions import Fraction as F
import io
import itertools
from math import prod
from pathlib import Path
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'unsupervised-learning.mdx').read_text()


def program():
    return re.search(r'```python\n(.*?)\n```', article_text('en'), re.S).group(1)


def namespace():
    result = {'__name__': 'article_test'}
    exec(program(), result)
    return result


def moments_reference(components):
    # Recover binary cell probabilities by Mobius inversion of raw moments.
    total = sum(F(w) for w, a, b in components)
    ma = sum(F(w)*a for w, a, b in components)
    mb = sum(F(w)*b for w, a, b in components)
    mab = sum(F(w)*a*b for w, a, b in components)
    return (total-ma-mb+mab, mb-mab, ma-mab, mab)


def latent_allocation_likelihood(table, components):
    # Sum joint likelihoods of every complete latent assignment, grouped by
    # component sufficient statistics. Does not multiply marginal row masses.
    observations = tuple((a,b) for a,b,count in table for _ in range(count))
    answer = F(0)
    for assignment in itertools.product(range(len(components)), repeat=len(observations)):
        factors = []
        for j, (weight, pa, pb) in enumerate(components):
            group = tuple(x for x, z in zip(observations, assignment) if z == j)
            n = len(group)
            a, b = sum(x[0] for x in group), sum(x[1] for x in group)
            factors.append(F(weight)**n * F(pa)**a * (1-F(pa))**(n-a)
                           * F(pb)**b * (1-F(pb))**(n-b))
        answer += prod(factors, start=F(1))
    return answer


class UnsupervisedLearningArticles(unittest.TestCase):
    def setUp(self):
        self.api = namespace()
        self.candidates = self.api['demo_candidates']()
        self.table = ((0,0,3),(0,1,1),(1,0,1),(1,1,3))

    def test_complete_bilingual_example(self):
        self.assertEqual(program(), re.search(r'```python\n(.*?)\n```', article_text('zh'), re.S).group(1))
        output = io.StringIO()
        with contextlib.redirect_stdout(output): exec(program(), {'__name__':'__main__'})
        for lang in ('en','zh'):
            self.assertEqual(output.getvalue().strip(), re.search(r'```text\n(.*?)\n```', article_text(lang), re.S).group(1))

    def test_independent_moment_inversion(self):
        mixtures = [c for _, c in self.candidates] + [
            ((1,0,0),), ((1,1,1),), ((F(1,3),0,1),(F(2,3),1,0)),
            ((0,1,0),(F(1,4),F(1,3),F(2,3)),(F(3,4),1,F(1,5))),
        ]
        for components in mixtures:
            mass = moments_reference(components)
            self.assertEqual(self.api['distribution'](components), mass)
            self.assertEqual(sum(mass), 1)
            for i, x in enumerate(self.api['PATTERNS']):
                posterior = self.api['posterior'](components, x)
                if mass[i] == 0:
                    self.assertIsNone(posterior)
                else:
                    # Apply the inversion to each component's subprobability measure.
                    expected = tuple(moments_reference((c,))[i] / mass[i] for c in components)
                    self.assertEqual(posterior, expected)
                    self.assertEqual(sum(posterior), 1)

    def test_latent_assignment_likelihood_and_selection(self):
        tables = [self.table, ((0,0,1),(1,0,1),(1,1,1)), ((0,1,2),(1,0,2))]
        for table in tables:
            result = self.api['fit_candidates'](table, self.candidates)
            scores = {name: latent_allocation_likelihood(table, c) for name, c in self.candidates}
            for row in result['reports']:
                self.assertEqual(row['likelihood'], scores[row['name']])
            best = max(scores.values())
            self.assertEqual(result['winners'], tuple(name for name, score in scores.items() if score == best))
        result = self.api['fit_candidates'](self.table, self.candidates)
        self.assertEqual(result['reports'][0]['likelihood'], F(729, 16777216))
        self.assertEqual(result['reports'][0]['likelihood']/result['reports'][3]['likelihood'], F(729,256))

    def test_equal_observations_different_latent_meanings(self):
        components = [c for _, c in self.candidates[:3]]
        masses = [self.api['distribution'](c) for c in components]
        self.assertEqual(masses, [(F(3,8), F(1,8), F(1,8), F(3,8))]*3)
        posteriors = [tuple(self.api['posterior'](c, x)[1] for x in self.api['PATTERNS']) for c in components]
        self.assertEqual(tuple(p[2] for p in posteriors), (1,0,F(5,12)))
        self.assertNotEqual(posteriors[0], posteriors[1])
        self.assertNotEqual(posteriors[0], tuple(1-p for p in posteriors[1]))
        self.assertTrue(all(0 < p < 1 for p in posteriors[2]))
        # Every possible new bit pair retains equal marginal probability.
        for x in self.api['PATTERNS']:
            table = ((x[0],x[1],5),)
            self.assertEqual(self.api['fit_candidates'](table, self.candidates[:3])['winners'],
                             ('A-groups','B-groups','soft-groups'))

    def test_impossible_observation_is_not_an_arbitrary_winner(self):
        components = ((1,0,0),)
        self.assertIsNone(self.api['posterior'](components, (1,1)))
        result = self.api['fit_candidates'](((1,1,1),), (('zero',components),))
        self.assertEqual((result['status'],result['winners']), ('incompatible',()))
        result = self.api['fit_candidates'](((0,0,2),(1,1,0)), (('zero',components),))
        self.assertEqual(result['reports'][0]['likelihood'], 1)

    def test_merge_order_and_input_preservation(self):
        table = [[1,1,1],[0,0,3],[1,0,1],[1,1,2],[0,1,1]]
        candidates = list(self.candidates)
        old = copy.deepcopy((table, candidates))
        baseline = self.api['fit_candidates'](self.table, candidates)
        self.assertEqual(self.api['fit_candidates'](table, candidates), baseline)
        self.assertEqual((table,candidates), old)
        reversed_result = self.api['fit_candidates'](list(reversed(table)), list(reversed(candidates)))
        self.assertEqual(reversed_result['winners'], tuple(reversed(baseline['winners'])))
        self.assertEqual(reversed_result['reports'], tuple(reversed(baseline['reports'])))

    def test_zero_weights_and_label_permutation(self):
        c = self.candidates[2][1]
        self.assertEqual(self.api['distribution'](c), self.api['distribution'](tuple(reversed(c))))
        for x in self.api['PATTERNS']:
            p = self.api['posterior'](c, x)
            self.assertEqual(self.api['posterior'](tuple(reversed(c)), x), tuple(reversed(p)))
            extended = c + ((0,1,1),)
            self.assertEqual(self.api['posterior'](extended, x), p+(0,))

    def test_validation(self):
        for c in ([], 'x', [(1,)], [(True,0,0)], [(1,.5,0)], [(1,2,0)], [(F(1,2),0,0)], [(1,0,0),(1,1,1)]):
            with self.assertRaises(ValueError): self.api['distribution'](c)
        for table in ([], [(0,0,0)], [(0,0,-1)], [(0,0,True)], [(True,0,1)], [(0,0,1.0)], [(2,0,1)], [(0,0)]):
            with self.assertRaises(ValueError): self.api['fit_candidates'](table, self.candidates)
        for candidates in ([], [(' ',((1,0,0),))], [('x',((1,0,0),)),('x',((1,1,1),))], [('bad',[])], [42]):
            with self.assertRaises(ValueError): self.api['fit_candidates'](self.table, candidates)
        for x in ([False,0], [0,2], [0], '01', [0.0,1]):
            with self.assertRaises(ValueError): self.api['posterior'](self.candidates[0][1], x)


if __name__ == '__main__':
    unittest.main()
