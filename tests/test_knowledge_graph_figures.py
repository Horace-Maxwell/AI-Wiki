"""Independent 014e values, semantic flows, matrices and shared SVG geometry."""
from pathlib import Path
import importlib.util
import math
import re
import unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks, NS

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('kg_figures', R/'scripts/render-knowledge-graph-examples.py')
f = importlib.util.module_from_spec(spec); spec.loader.exec_module(f)


class KnowledgeGraphFigureChecks(ComputedFigureChecks, unittest.TestCase):
    renderer = f

    def test_graph_sources_and_identity(self):
        d = self.data['knowledge-graphs']
        self.assertEqual(d['numbers'], dict(input_rows=6, facts=4, assertions=5, evidence_paths=2))
        self.assertEqual([x['value'] for x in d['flows']['evidence']], ['person:1', 'lab:1', 'city:1'])
        self.assertEqual(d['result']['residence'], 'unknown')

    def test_rdf_bag_flow(self):
        d = self.data['rdf-sparql']
        self.assertEqual([x['value'] for x in d['flows']['query']], [5, 2, 2, 1])
        self.assertFalse(d['result']['same_integer_term'])
        self.assertTrue(d['result']['same_integer_value'])
        self.assertFalse(d['result']['blank_scope_equal'])
        self.assertEqual(d['numbers']['empty_pattern_rows'], 1)

    def test_context_scores_by_hand(self):
        d = self.data['entity-linking']; a = np.array(d['grids']['candidates']['values'])
        expected = np.tile([.09, .045, .015], (3, 1))+np.eye(3)*.85*math.sqrt(3)/2
        np.testing.assert_allclose(a, expected, atol=1e-12)
        self.assertEqual(np.argmax(a, axis=1).tolist(), [0, 1, 2])
        self.assertEqual(d['result']['removed_gold'][1], 'abstain')

    def test_filtered_ranks_do_not_change_scores(self):
        d = self.data['knowledge-graph-completion']
        self.assertEqual(d['grids']['ranks']['values'], [[2, 1], [1, 1]])
        self.assertEqual(d['numbers'], dict(raw_mrr=.75, filtered_mrr=1, tie_average=3.5))
        self.assertEqual((d['result']['scores']['d'], d['result']['scores']['e']), (1.2, 1.1))

    def test_translational_fit_and_separate_geometry(self):
        d = self.data['transe']; p = d['plots']['training']
        self.assertEqual(p['x'], [0, 1, 10, 50, 100, 200, 400, 600])
        values = p['series'][0]['values']
        self.assertAlmostEqual(values[0], .5978610453110379)
        self.assertEqual(values[-1], 0)
        self.assertEqual(d['numbers'], dict(tail_gap=2, error_sum=2, entity_min=1, entity_max=1))
        self.assertEqual([x['value'] for x in d['flows']['tails']], ['+1', '0', '−1'])

    def test_direction_matrices_and_data_loss(self):
        d = self.data['knowledge-graph-embeddings']
        for model in ['distmult', 'complex']:
            a = d['grids'][model]['values']
            self.assertTrue(all(a[i][i] is None for i in range(3)))
            for i in range(3):
                for j in range(i+1, 3):
                    if model == 'distmult': self.assertAlmostEqual(a[i][j], a[j][i], delta=1e-20)
                    else: self.assertGreater(a[i][j], 4); self.assertLess(a[j][i], -4)
        self.assertAlmostEqual(d['bars']['data_loss']['values'][0], math.log(2))
        self.assertLess(d['bars']['data_loss']['values'][1], .01)
        self.assertEqual(d['numbers'], dict(distmult_parameters=8, complex_parameters=16))

    def test_flow_labels_and_positions(self):
        for (topic, lang, mobile), svg in self.trees.items():
            expected = {(key, i) for key, rows in self.data[topic]['flows'].items() for i in range(len(rows))}
            boxes = svg.findall('.//s:rect[@data-flow]', NS)
            self.assertEqual({(x.attrib['data-flow'], int(x.attrib['data-step'])) for x in boxes}, expected)
            width, height = map(float, svg.attrib['viewBox'].split()[2:])
            for node in boxes:
                a = node.attrib; key, i = a['data-flow'], int(a['data-step']); row = self.data[topic]['flows'][key][i]
                self.assertGreaterEqual(float(a['x']), 0)
                self.assertLessEqual(float(a['x'])+float(a['width']), width)
                self.assertLessEqual(float(a['y'])+float(a['height']), height)
                self.assertEqual(svg.find(f'.//s:text[@data-flow-value="{key}:{i}"]', NS).text, str(row['value']))
                self.assertEqual(svg.find(f'.//s:text[@data-flow-label="{key}:{i}"]', NS).text, row['label'][lang])
            for key, rows in self.data[topic]['flows'].items():
                self.assertEqual(len(svg.findall(f'.//s:path[@data-flow-edge]', NS)), sum(max(0, len(r)-1) for r in self.data[topic]['flows'].values()))

    def test_matrix_values_geometry_and_missing_cells(self):
        for (topic, lang, mobile), svg in self.trees.items():
            seen = set(); width, height = map(float, svg.attrib['viewBox'].split()[2:])
            for node in svg.findall('.//s:rect[@data-kg-cell]', NS):
                a = node.attrib; key, i, j = a['data-kg-cell'].split(':'); i, j = int(i), int(j); seen.add((key, i, j))
                grid = self.data[topic]['grids'][key]; value = grid['values'][i][j]
                self.assertEqual(a['data-missing'], str(value is None).lower())
                scale = max(abs(x) for x in grid['domain'])
                self.assertAlmostEqual(float(a['fill-opacity']), 0 if value is None else abs(value)/scale, delta=6e-12)
                label = svg.find(f'.//s:text[@data-kg-cell-label="{key}:{i}:{j}"]', NS)
                self.assertEqual(label.text, '—' if value is None else f'{value:.3g}')
                if value is not None: self.assertEqual(float(a['data-value']), value)
                else: self.assertNotIn('data-value', a)
                self.assertGreaterEqual(float(a['x']), 0); self.assertGreaterEqual(float(a['y']), 0)
                self.assertLessEqual(float(a['x'])+float(a['width']), width+1e-7)
                self.assertLessEqual(float(a['y'])+float(a['height']), height)
            self.assertEqual(seen, {(key, i, j) for key, grid in self.data[topic]['grids'].items() for i, row in enumerate(grid['values']) for j in range(len(row))})

    def test_translation_arrows_leave_the_shared_head(self):
        for (topic, lang, mobile), svg in self.trees.items():
            if topic != 'transe':
                continue
            up = svg.find('.//s:path[@data-flow-edge="tails:0"]', NS)
            down = svg.find('.//s:path[@data-flow-edge="tails:1"]', NS)
            for path, direction in [(up, -1), (down, 1)]:
                x1, y1, x2, y2 = map(float, re.findall(r'-?\d+(?:\.\d+)?', path.attrib['d']))
                self.assertEqual(x1, x2)
                self.assertGreater((y2-y1)*direction, 0)
                self.assertEqual(path.attrib['marker-end'], 'url(#arrow)')


if __name__ == '__main__':
    unittest.main()
