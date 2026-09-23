"""Numerical semantics and SVG geometry of the three original 014j figures."""
from pathlib import Path
from fractions import Fraction as F
import importlib.util
import itertools
import unittest
from computed_figure_checks import ComputedFigureChecks, NS

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('dqn_figures', R / 'scripts/render-dqn-examples.py')
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)


class DQNFigures(ComputedFigureChecks, unittest.TestCase):
    renderer = f

    def test_dqn_model_optimum_and_failures_preserved(self):
        d = self.data['dqn']
        for actual, right in zip(d['grids']['optimal']['values'], [F(729, 1000), F(81, 100), F(9, 10), F(1)]):
            self.assertAlmostEqual(actual[0], .2)
            self.assertAlmostEqual(actual[1], float(right))
        values = d['bars']['returns']['values']
        self.assertEqual([i for i, r in enumerate(values) if r > .7], [0, 5, 6, 7])
        self.assertEqual([i for i, r in enumerate(values) if r == .2], [1, 2, 3, 4])
        self.assertAlmostEqual(d['numbers']['mean'], sum(values) / len(values))
        self.assertEqual(d['numbers']['parameters'], 106)
        self.assertEqual(d['numbers']['steps'], 3000)

    def test_replay_physical_and_chronological_orders(self):
        d = self.data['experience-replay']
        self.assertEqual(d['grids']['retained']['values'], [[3, 4, 2], [2, 3, 4]])
        self.assertEqual(d['numbers']['pointer'], 2)
        self.assertEqual(d['bars']['means']['values'], [2., 3.])

    def test_replay_exact_space_and_finite_counts(self):
        d = self.data['experience-replay']
        triples = list(itertools.product(range(3), repeat=3))
        self.assertEqual([tuple(x['indices']) for x in d['triples']], triples)
        self.assertEqual(sum(x['repeated'] for x in d['triples']), 21)
        self.assertEqual(d['numbers']['total'], 27)
        self.assertAlmostEqual(d['bars']['duplicates']['values'][0], 7 / 9)
        self.assertEqual(d['bars']['duplicates']['values'][1], .775)
        self.assertEqual(d['bars']['counts']['values'], [4027, 3998, 3975])

    def test_hard_copy_uses_previous_target(self):
        rows = self.data['target-networks']['grids']['clock']['values']
        self.assertEqual(rows, [[1, 0, 0], [2, 0, 0], [3, 0, 3], [4, 3, 3], [5, 3, 3], [6, 3, 6]])

    def test_soft_average_and_network_target_change(self):
        d = self.data['target-networks']
        value = F(0)
        expected = []
        for i in range(1, 7):
            value = F(3, 4) * value + F(i, 4)
            expected.append(float(value))
        self.assertEqual(d['plots']['soft']['series'][1]['values'], expected)
        rows = d['grids']['network']['values']
        for before, online, copied in rows[:3]:
            self.assertEqual(before, online)
            self.assertNotEqual(before, copied)
        self.assertEqual(rows[-1], [1., 1., 1.])
        self.assertLess(d['numbers']['loss_after'], d['numbers']['loss_before'])

    def test_matrix_cells_values_labels_and_bounds(self):
        for (topic, lang, mobile), svg in self.trees.items():
            grids = self.data[topic]['grids']
            seen = set()
            width, height = map(float, svg.attrib['viewBox'].split()[2:])
            for rect in svg.findall('.//s:rect[@data-kg-cell]', NS):
                a = rect.attrib
                key, i, j = a['data-kg-cell'].split(':')
                i, j = int(i), int(j)
                seen.add((key, i, j))
                value = grids[key]['values'][i][j]
                self.assertEqual(float(a['data-value']), value)
                self.assertAlmostEqual(float(a['fill-opacity']), abs(value) / max(map(abs, grids[key]['domain'])))
                self.assertEqual(a['fill'], f.ORANGE if value < 0 else f.BLUE)
                self.assertEqual(svg.find(f'.//s:text[@data-kg-cell-label="{key}:{i}:{j}"]', NS).text, f'{value:.3g}')
                self.assertGreaterEqual(float(a['x']), 0)
                self.assertGreaterEqual(float(a['y']), 0)
                self.assertLessEqual(float(a['x']) + float(a['width']), width)
                self.assertLessEqual(float(a['y']) + float(a['height']), height)
            self.assertEqual(seen, {(k, i, j) for k, g in grids.items() for i, row in enumerate(g['values']) for j in range(len(row))})


if __name__ == '__main__':
    unittest.main()
