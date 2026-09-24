"""Independent arithmetic and actual SVG geometry for the four 015a figures."""
from pathlib import Path
from fractions import Fraction as F
import importlib.util
import itertools
import math
import unittest
from computed_figure_checks import ComputedFigureChecks, NS

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('dqn_extension_figures', R / 'scripts/render-dqn-extension-examples.py')
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)


class DQNExtensionFigures(ComputedFigureChecks, unittest.TestCase):
    renderer = f

    def test_double_estimator_independent_enumeration(self):
        d = self.data['double-dqn']
        for key, means in [('equal_means',[F(0),F(0)]),('unequal_means',[F(0),F(1,2)])]:
            triples = []
            for errors in itertools.product([-1,1],repeat=4):
                x = [means[i]+errors[i] for i in range(2)]
                y = [means[i]+errors[i+2] for i in range(2)]
                chosen = 0 if x[0]>=x[1] else 1
                triples.append([max(x),y[chosen],x[chosen]])
            expected = [float(sum(row[i] for row in triples)/16) for i in range(3)]
            self.assertEqual(d['bars'][key]['values'],expected)
        self.assertEqual(d['numbers']['unequal_max'],.5)
        self.assertEqual(d['numbers']['double_target'],2+.9*1)
        self.assertEqual(d['numbers']['dqn_target'],2+.9*3)

    def test_double_control_results_do_not_invent_gain(self):
        d = self.data['double-dqn']
        expected = [float(F(729,1000)) if i in [0,5,6,7] else .2 for i in range(8)]
        for pair,want in zip(d['grids']['returns']['values'],expected):
            self.assertEqual(pair[0],pair[1])
            self.assertAlmostEqual(pair[0],want)
        for name in ['dqn_mean','double_mean']:
            self.assertAlmostEqual(d['numbers'][name],sum(expected)/8)

    def test_dueling_mean_split_and_shift(self):
        d = self.data['dueling-dqn']
        self.assertEqual(d['grids']['split']['values'],[[1,2,3],[-1,0,1],[1,2,3]])
        self.assertEqual(d['numbers']['hand_value'],2)
        self.assertEqual(d['numbers']['shift'],7)
        self.assertLess(d['numbers']['change'],2e-15)
        self.assertGreater(d['numbers']['change'],0)

    def test_dueling_actual_fit_and_mean(self):
        d = self.data['dueling-dqn']
        expected = [[2,2,2],[1,3,1],[0,0,4]]
        for row,want,v in zip(d['grids']['fitted']['values'],expected,d['bars']['value']['values']):
            self.assertAlmostEqual(sum(row)/3,v)
            for a,b in zip(row,want): self.assertLess(abs(a-b),.00023)
        self.assertEqual(d['numbers']['parameters'],46)
        self.assertEqual(d['numbers']['steps'],1200)
        self.assertGreater(d['numbers']['loss_before'],2)
        self.assertLess(d['numbers']['loss_after'],1e-8)

    def test_replay_weights_and_exact_expectations(self):
        d = self.data['prioritized-replay']
        p = [F(1,7),F(2,7),F(4,7)]
        w = [1/(3*x) for x in p]
        normalized = [x/max(w) for x in w]
        for row,want in zip(d['grids']['weights']['values'],[p,w,normalized]):
            for a,b in zip(row,want): self.assertAlmostEqual(a,float(b))
        gradients = [-2,1,4]
        means = [F(sum(gradients),3),sum(a*b for a,b in zip(p,gradients)),
                 sum(a*b*c for a,b,c in zip(p,w,gradients)),sum(a*b*c for a,b,c in zip(p,normalized,gradients))]
        for a,b in zip(d['bars']['means']['values'],means): self.assertAlmostEqual(a,float(b))

    def test_replay_counts_and_last_update_protocol(self):
        d = self.data['prioritized-replay']
        self.assertEqual(d['bars']['counts']['values'],[2012,4077,7911])
        self.assertEqual(sum(d['bars']['counts']['values']),14000)
        expected = [[F(1,12),F(7,12),F(4,12)],[F(7,18),F(7,18),F(4,18)]]
        for row,want in zip(d['grids']['updates']['values'],expected):
            for a,b in zip(row,want): self.assertAlmostEqual(a,float(b))
        self.assertEqual(d['result']['after_overwrite_rows'],[3,1,2])

    def test_categorical_mass_moments_and_clipping(self):
        d = self.data['distributional-rl']
        rows = d['grids']['mass']['values']
        self.assertEqual(rows,[[.5,0,0,0,.5],[0,0,1,0,0],[0,.25,.25,.25,.25],[0,0,1,0,0],[0,0,0,0,1]])
        for row in rows: self.assertEqual(sum(row),1)
        z = [-2,-1,0,1,2]
        mean = sum(a*b for a,b in zip(z,rows[2]))
        variance = sum((a-mean)**2*b for a,b in zip(z,rows[2]))
        self.assertEqual(d['numbers']['projected_mean'],mean)
        self.assertEqual(d['bars']['variances']['values'],[4,1,variance])
        self.assertEqual(d['numbers']['unclipped_mean'],3)
        self.assertEqual(d['numbers']['clipped_mean'],2)

    def test_categorical_entropy_lower_bound(self):
        before,after,entropy = self.data['distributional-rl']['bars']['loss']['values']
        self.assertAlmostEqual(before,math.log(5))
        self.assertAlmostEqual(entropy,math.log(4))
        self.assertLess(after,before)
        self.assertGreater(after,entropy)

    def test_every_matrix_cell_matches_value_and_geometry(self):
        for (topic,lang,mobile),svg in self.trees.items():
            grids = self.data[topic]['grids']
            seen = set()
            width,height = map(float,svg.attrib['viewBox'].split()[2:])
            for rect in svg.findall('.//s:rect[@data-kg-cell]',NS):
                a = rect.attrib
                key,i,j = a['data-kg-cell'].split(':')
                i,j = int(i),int(j)
                seen.add((key,i,j))
                value = grids[key]['values'][i][j]
                self.assertGreaterEqual(value,grids[key]['domain'][0])
                self.assertLessEqual(value,grids[key]['domain'][1])
                self.assertEqual(float(a['data-value']),value)
                self.assertAlmostEqual(float(a['fill-opacity']),abs(value)/max(map(abs,grids[key]['domain'])))
                self.assertEqual(a['fill'],f.ORANGE if value<0 else f.BLUE)
                self.assertEqual(svg.find(f'.//s:text[@data-kg-cell-label="{key}:{i}:{j}"]',NS).text,f'{value:.3g}')
                self.assertGreaterEqual(float(a['x']),0)
                self.assertGreaterEqual(float(a['y']),0)
                self.assertLessEqual(float(a['x'])+float(a['width']),width)
                self.assertLessEqual(float(a['y'])+float(a['height']),height)
            self.assertEqual(seen,{(k,i,j) for k,g in grids.items() for i,row in enumerate(g['values']) for j in range(len(row))})


if __name__ == '__main__':
    unittest.main()
